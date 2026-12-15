"use strict";
const local = browser.storage.local;
let tail = Promise.resolve(),
  uploading = false;
function serial(job) {
  const pending = tail.then(job);
  tail = pending.catch(() => browser.action.setBadgeText({ text: "!" }));
  return pending;
}
async function state() {
  return local.get({
    enabled: false,
    excluded: [],
    open: null,
    seq: 0,
    acked: 0,
    config: null,
    status: "Not paired",
  });
}
async function record(domain, restarting = false) {
  const s = await state();
  const { open, completed } = transition(
    s.open,
    domain,
    Date.now(),
    restarting,
  );
  const update = { open };
  if (completed && s.config) {
    const key = crypto.randomUUID(),
      seq = s.seq + 1;
    update.seq = seq;
    update["event" + seq] = {
      event_id: key,
      schema_version: 1,
      user_id: s.config.user_id,
      device_id: s.config.device_id,
      collector_id: "firefox",
      platform: "browser",
      event_type: "browser.session.completed",
      occurred_at: new Date(completed.end).toISOString(),
      session_id: key,
      sequence_number: seq,
      duration_ms: completed.ms,
      timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
      metadata: { domain: completed.domain, desktop: s.config.desktop },
      quality_flags: completed.recovered ? ["recovered"] : [],
      source_version: "0.1.0",
    };
  }
  await local.set(update);
}
async function observe() {
  const s = await state();
  if (!s.enabled || !s.config) return;
  let domain = null;
  try {
    const win = await browser.windows.getLastFocused();
    if (win.focused && !win.incognito) {
      const [tab] = await browser.tabs.query({
        active: true,
        windowId: win.id,
      });
      domain = visibleDomain(
        tab,
        true,
        (await browser.idle.queryState(120)) === "active",
        s.excluded,
      );
    }
  } finally {
    await record(domain);
  }
}
async function call(url, path, token, body) {
  const res = await fetch(url + path, {
    method: body ? "POST" : "GET",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: "Bearer " + token } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(15000),
    redirect: "error",
    credentials: "omit",
    cache: "no-store",
  });
  if (!res.ok) throw Error(String(res.status));
  return res.json();
}
async function sync() {
  if (uploading) return;
  uploading = true;
  try {
    const s = await state();
    if (!s.config || s.status === "Re-pair required") return;
    const token = await reveal(s.config.secret);
    const keys = Array.from(
      { length: Math.min(100, s.seq - s.acked) },
      (_, i) => "event" + (s.acked + i + 1),
    );
    if (keys.length) {
      const stored = await local.get(keys),
        events = keys.map((k) => stored[k]);
      const reply = await call(s.config.url, "/events/batch", token, {
        events,
      });
      if (
        JSON.stringify(reply.acknowledged) !==
        JSON.stringify(events.map((e) => e.event_id))
      )
        throw Error("ack");
      await local.set({ acked: s.acked + keys.length });
      await local.remove(keys);
    } else await call(s.config.url, "/collectors/heartbeat", token, {});
    await local.set({ status: "Synced", lastSync: Date.now() });
  } catch (error) {
    await local.set({
      status: ["401", "403"].includes(error.message)
        ? "Re-pair required"
        : "Offline · retry pending",
    });
  } finally {
    uploading = false;
  }
}
async function connect(msg) {
  const target = new URL(msg.url);
  if (
    target.protocol !== "http:" ||
    target.hostname !== "127.0.0.1" ||
    target.username ||
    target.password ||
    target.pathname.replace(/\/$/, "") !== "/api/v1"
  )
    throw Error("Use local API");
  const url = target.origin + "/api/v1";
  const login = await call(url, "/auth/login", null, {
    password: msg.password,
  });
  try {
    const desktops = (await call(url, "/devices", login.token)).filter(
      (d) => d.platform === "windows" && !d.revoked,
    );
    const desktop =
      desktops.length === 1
        ? desktops[0]
        : desktops.find((d) => d.id === msg.desktop);
    if (!desktop)
      return { desktops: desktops.map((d) => ({ id: d.id, name: d.name })) };
    const s = await state();
    if (
      s.config &&
      (s.config.user_id !== login.user_id || s.config.desktop !== desktop.id)
    )
      throw Error("Identity mismatch");
    const issued = s.config
      ? await call(
          url,
          "/devices/" + s.config.device_id + "/rotate-token",
          login.token,
          {},
        )
      : await call(url, "/devices/pair", login.token, {
          device_id: crypto.randomUUID(),
          name: "Firefox",
          platform: "browser",
        });
    await local.set({
      config: {
        url,
        desktop: desktop.id,
        user_id: issued.user_id,
        device_id: issued.device_id,
        secret: await protect(issued.token),
      },
      status: "Paired",
    });
    return { paired: true };
  } finally {
    await call(url, "/auth/logout", login.token, {});
  }
}
function sample() {
  return serial(observe);
}
browser.tabs.onActivated.addListener(sample);
browser.tabs.onRemoved.addListener(sample);
browser.tabs.onUpdated.addListener(
  (id, change, tab) => {
    if (tab.active && change.url) sample();
  },
  { properties: ["url"] },
);
browser.windows.onFocusChanged.addListener((id) =>
  serial(() =>
    id === browser.windows.WINDOW_ID_NONE ? record(null) : observe(),
  ),
);
browser.idle.setDetectionInterval(120);
browser.idle.onStateChanged.addListener((state) =>
  serial(() => (state === "active" ? observe() : record(null))),
);
browser.alarms.onAlarm.addListener(async () => {
  await sample();
  await sync();
});
browser.alarms.get("pulse").then((alarm) => {
  if (!alarm) browser.alarms.create("pulse", { periodInMinutes: 1 });
});
browser.runtime.onStartup.addListener(() =>
  serial(async () => {
    await record(null, true);
    await observe();
  }),
);
browser.runtime.onMessage.addListener(async (msg, sender) => {
  if (sender.id !== browser.runtime.id) throw Error("Invalid sender");
  if (msg.action === "pair") return connect(msg);
  if (msg.action === "sync") await sync();
  if (msg.action === "settings")
    await serial(async () => {
      await record(null);
      let excluded;
      try {
        excluded = exclusions(msg.excluded.split(","));
      } catch {
        await local.set({ enabled: false });
        await browser.action.setBadgeText({ text: "" });
        throw Error("Invalid exclusions");
      }
      const enabled = !!msg.enabled && !!(await state()).config;
      await local.set({ enabled, excluded });
      await browser.action.setBadgeText({ text: enabled ? "ON" : "" });
      await observe();
    });
  const s = await state();
  return {
    enabled: s.enabled,
    excluded: s.excluded.join(", "),
    paired: !!s.config,
    pending: s.seq - s.acked,
    status: s.status,
    lastSync: s.lastSync,
  };
});
browser.runtime.onInstalled.addListener(({ reason }) => {
  if (reason === "install") browser.runtime.openOptionsPage();
});
