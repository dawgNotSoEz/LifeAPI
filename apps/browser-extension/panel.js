const el = (id) => document.getElementById(id);
async function send(action, fields = {}) {
  try {
    const state = await browser.runtime.sendMessage({ action, ...fields });
    if (state.desktops) {
      el("desktop").replaceChildren(
        ...state.desktops.map(
          (d) => new Option(d.name + " " + d.id.slice(0, 8), d.id),
        ),
      );
      el("desktop").hidden = !state.desktops.length;
      el("status").textContent = state.desktops.length
        ? "Select the paired PC and enter the password again."
        : "Pair a Windows collector first.";
      return;
    }
    if (action === "pair") return send("status");
    el("status").textContent =
      state.status +
      " · " +
      state.pending +
      " pending" +
      (state.lastSync
        ? " · " + new Date(state.lastSync).toLocaleTimeString()
        : "");
    el("pair").hidden = state.paired && state.status !== "Re-pair required";
    el("controls").hidden = !state.paired;
    el("enabled").checked = state.enabled;
    el("excluded").value = state.excluded;
  } catch (error) {
    if (error.message === "Invalid exclusions") {
      el("enabled").checked = false;
      el("status").textContent =
        "Tracking paused. Enter domains only, without URLs, paths or wildcards.";
      return;
    }
    el("status").textContent =
      "Request failed. Check API access and credentials.";
  }
}
el("pair").onsubmit = (e) => {
  e.preventDefault();
  send("pair", {
    url: el("url").value,
    password: el("password").value,
    desktop: el("desktop").value,
  });
  el("password").value = "";
};
el("save").onclick = () =>
  send("settings", {
    enabled: el("enabled").checked,
    excluded: el("excluded").value,
  });
el("sync").onclick = () => send("sync");
send("status");
