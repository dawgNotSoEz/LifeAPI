"use strict";
function visibleDomain(tab, focused, active, excluded) {
  if (!tab || tab.incognito !== false || !focused || !active || !tab.active)
    return null;
  try {
    const url = new URL(tab.url);
    if (!["http:", "https:"].includes(url.protocol)) return null;
    const host = url.hostname.toLowerCase().replace(/\.$/, "");
    if (
      !/^[a-z0-9.-]+$/.test(host) ||
      excluded.some((e) => host === e || host.endsWith("." + e))
    )
      return null;
    return host;
  } catch {
    return null;
  }
}
function transition(current, domain, now, restarting = false) {
  const gap =
    current && (restarting || now - current.last > 90000 || now < current.last);
  if (
    current &&
    !gap &&
    domain === current.domain &&
    now - current.start < 3600000
  )
    return { open: { ...current, last: now } };
  const end = gap ? current.last : now;
  return {
    open: domain ? { domain, start: now, last: now } : null,
    completed:
      current && end > current.start
        ? {
            domain: current.domain,
            end,
            ms: end - current.start,
            recovered: !!gap,
          }
        : null,
  };
}
if (typeof module !== "undefined")
  module.exports = { visibleDomain, transition };
