"use strict";
function validHost(host) {
  return host.length <= 253 && /^[a-z0-9-]+(?:\.[a-z0-9-]+)*$/.test(host);
}
function exclusions(entries) {
  const hosts = new Set();
  for (const item of entries) {
    const value = item.trim();
    if (!value) continue;
    if (/[\s/@:#?*%\\]/.test(value)) throw Error("Expected a domain");
    const host = new URL("https://" + value).hostname.replace(/\.$/, "");
    if (!validHost(host)) throw Error("Invalid domain");
    hosts.add(host);
  }
  return [...hosts];
}
function visibleDomain(tab, focused, active, excluded) {
  if (!tab || tab.incognito !== false || !focused || !active || !tab.active)
    return null;
  try {
    const url = new URL(tab.url);
    if (!["http:", "https:"].includes(url.protocol)) return null;
    const host = url.hostname.toLowerCase().replace(/\.$/, "");
    if (
      !validHost(host) ||
      exclusions(excluded).some((e) => host === e || host.endsWith("." + e))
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
  module.exports = { visibleDomain, transition, exclusions };
