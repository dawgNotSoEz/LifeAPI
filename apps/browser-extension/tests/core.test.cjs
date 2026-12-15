const test = require("node:test"),
  assert = require("node:assert/strict");
const { visibleDomain, transition, exclusions } = require("../core.js");
const { readFileSync } = require("node:fs");
const vm = require("node:vm");
const sample = {
  active: true,
  incognito: false,
  url: "https://shop.example.org/path?secret=123#hidden",
};
test("only domain persists", () => {
  assert.equal(visibleDomain(sample, true, true, []), "shop.example.org");
});
test("normalizes stored and new exclusions, including international names", () => {
  assert.deepEqual(exclusions([" Example.ORG.", "example.org", ""]), [
    "example.org",
  ]);
  assert.equal(visibleDomain(sample, true, true, ["EXAMPLE.ORG."]), null);
  const tab = { ...sample, url: "https://shop.xn--bcher-kva.example/" };
  assert.equal(visibleDomain(tab, true, true, ["bücher.example"]), null);
  assert.equal(
    visibleDomain(sample, true, true, ["ample.org"]),
    "shop.example.org",
  );
});
test("rejects malformed hosts before they can block a sync batch", () => {
  for (const host of ["test..org", ".example.org", "a".repeat(254)]) {
    assert.equal(
      visibleDomain({ ...sample, url: "https://" + host }, true, true, []),
      null,
    );
  }
  for (const entry of [
    "*.example.org",
    "https://example.org",
    "a/b",
    "example.org:80",
  ]) {
    assert.throws(() => exclusions([entry]));
    assert.equal(visibleDomain(sample, true, true, [entry]), null);
  }
});
test("invalid settings pause collection and retain the previous exclusion list", async () => {
  const state = { enabled: true, excluded: ["private.example"], config: {} };
  const event = { addListener() {} };
  let receive;
  const browser = {
    storage: {
      local: {
        get: async (defaults) => ({ ...defaults, ...state }),
        set: async (changes) => Object.assign(state, changes),
      },
    },
    tabs: { onActivated: event, onRemoved: event, onUpdated: event },
    windows: { onFocusChanged: event },
    idle: { setDetectionInterval() {}, onStateChanged: event },
    alarms: { onAlarm: event, get: async () => true },
    runtime: {
      id: "test",
      onStartup: event,
      onInstalled: event,
      onMessage: {
        addListener(handler) {
          receive = handler;
        },
      },
    },
    action: { setBadgeText() {} },
  };
  vm.runInNewContext(
    readFileSync(require.resolve("../background.js"), "utf8"),
    {
      browser,
      exclusions,
      transition,
      visibleDomain,
    },
  );
  await assert.rejects(
    receive(
      { action: "settings", enabled: true, excluded: "*.example.org" },
      { id: "test" },
    ),
    /Invalid exclusions/,
  );
  assert.equal(state.enabled, false);
  assert.deepEqual(state.excluded, ["private.example"]);
});
test("rejects hidden, idle, private, internal and excluded sites", () => {
  for (const tab of [
    { ...sample, incognito: true },
    { ...sample, active: false },
    { ...sample, url: "about:config" },
  ])
    assert.equal(visibleDomain(tab, true, true, []), null);
  assert.equal(visibleDomain(sample, true, true, ["example.org"]), null);
  assert.equal(visibleDomain(sample, false, true, []), null);
  assert.equal(visibleDomain(sample, true, false, []), null);
});
test("focus loss closes and gaps truncate to checkpoint", () => {
  const s = transition(null, "example.org", 1000).open;
  const open = transition(s, "example.org", 2000).open;
  assert.equal(transition(open, null, 3000).completed.ms, 2000);
  const recovered = transition(open, "example.org", 120000);
  assert.equal(recovered.completed.ms, 1000);
  assert.ok(recovered.completed.recovered);
});
test("short restart never claims offline time", () => {
  const s = transition(
    { domain: "example.org", start: 1000, last: 3000 },
    null,
    9000,
    true,
  );
  assert.equal(s.completed.ms, 2000);
  assert.equal(s.completed.recovered, true);
});
