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
export function range(first: string, last: string) {
  const start = new Date(first + "T00:00:00"),
    end = new Date(last + "T00:00:00");
  end.setDate(end.getDate() + 1);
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
    hours = Array<number>(24).fill(0);
  let total = 0,
    estimated = 0;
  const items = rows.flatMap((row) => {
    let t = Math.max(+start, Date.parse(row.started));
    const until = Math.min(+end, Date.parse(row.ended));
    if (until <= t) return [];
    const ms = until - t;
    total += ms;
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
    apps: [...apps.entries()].sort((a, b) => b[1] - a[1]),
  };
}
