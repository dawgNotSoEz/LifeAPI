import { z } from "zod";
export const Session = z.object({
  id: z.string().uuid(),
  device: z.string().uuid(),
  app: z.string(),
  started: z.string().datetime({ offset: true }),
  ended: z.string().datetime({ offset: true }),
  estimated: z.boolean(),
});
export const Device = z.object({
  id: z.string().uuid(),
  name: z.string(),
  platform: z.string(),
  revoked: z.boolean(),
  last_seen: z.string().nullable(),
});
export type Row = z.infer<typeof Session>;
export function day(d = new Date()) {
  return [
    d.getFullYear(),
    String(d.getMonth() + 1).padStart(2, "0"),
    String(d.getDate()).padStart(2, "0"),
  ].join("-");
}
const calendarDate = z.iso.date();
export function range(first: string, last: string) {
  if (
    !calendarDate.safeParse(first).success ||
    !calendarDate.safeParse(last).success
  )
    throw Error("Choose a valid date range");
  const start = new Date(first + "T00:00:00"),
    end = new Date(last + "T00:00:00");
  // A midnight DST jump can make the first valid time of the last day 01:00.
  end.setHours(24, 0, 0, 0);
  if (!(end > start)) throw Error("Choose a valid date range");
  return { start, end };
}
export function duration(ms: number) {
  const s = Math.floor(ms / 1000),
    m = Math.floor(s / 60);
  return m >= 60
    ? Math.floor(m / 60) + "h " + (m % 60) + "m"
    : m
      ? m + "m " + (s % 60) + "s"
      : s + "s";
}
export function summarize(rows: Row[], start: Date, end: Date) {
  const apps = new Map<string, number>(),
    devices = new Map<string, number>(),
    hours = Array<number>(24).fill(0);
  let total = 0,
    estimated = 0;
  const items = rows.flatMap((row) => {
    let t = Math.max(+start, Date.parse(row.started));
    const until = Math.min(+end, Date.parse(row.ended));
    if (until <= t) return [];
    const ms = until - t;
    total += ms;
    devices.set(row.device, (devices.get(row.device) ?? 0) + ms);
    if (row.estimated) estimated += ms;
    apps.set(row.app, (apps.get(row.app) ?? 0) + ms);
    const entry = {
      ...row,
      started: new Date(t).toISOString(),
      ended: new Date(until).toISOString(),
      ms,
    };
    while (t < until) {
      const point = new Date(t),
        hour = point.getHours();
      const next = Math.min(
        until,
        t +
          3600000 -
          point.getMinutes() * 60000 -
          point.getSeconds() * 1000 -
          point.getMilliseconds(),
      );
      hours[hour] += next - t;
      t = next;
    }
    return [entry];
  });
  return {
    items,
    hours,
    total,
    estimated,
    devices: [...devices.entries()].sort((a, b) => b[1] - a[1]),
    apps: [...apps.entries()].sort((a, b) => b[1] - a[1]),
  };
}

const Website = Session.pick({
  device: true,
  started: true,
  ended: true,
}).extend({
  parent: z.string().uuid(),
  domain: z.string().min(1).max(253),
});

// Parent sessions already reflect the selected device and local date boundaries.
export async function domainTimes(
  rows: Row[],
  fetchPage: (offset: number) => Promise<unknown>,
) {
  const parents = new Map(
    rows.filter((r) => r.app === "firefox.exe").map((r) => [r.id, r]),
  );
  const intervals = new Map<string, Map<string, [number, number][]>>();
  if (!parents.size) return [];
  for (let offset = 0; ; offset += 500) {
    const page = Website.array().parse(await fetchPage(offset));
    for (const site of page) {
      const parent = parents.get(site.parent);
      if (!parent || parent.device !== site.device) continue;
      const from = Math.max(
        Date.parse(site.started),
        Date.parse(parent.started),
      );
      const to = Math.min(Date.parse(site.ended), Date.parse(parent.ended));
      if (to <= from) continue;
      const devices =
        intervals.get(site.domain) ?? new Map<string, [number, number][]>();
      const spans = devices.get(site.device) ?? [];
      spans.push([from, to]);
      devices.set(site.device, spans);
      intervals.set(site.domain, devices);
    }
    if (page.length < 500) break;
  }
  return Array.from(intervals, ([domain, devices]) => {
    let ms = 0;
    for (const spans of devices.values()) {
      let end = -Infinity;
      for (const [from, to] of spans.sort((a, b) => a[0] - b[0])) {
        ms += Math.max(0, to - Math.max(from, end));
        end = Math.max(end, to);
      }
    }
    return { domain, ms };
  }).sort((a, b) => b.ms - a.ms);
}
