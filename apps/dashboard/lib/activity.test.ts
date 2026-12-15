import { it, expect } from "vitest";
import { summarize, range, duration, domainTimes } from "./activity";
it("clips midnight, splits hours and marks uncertain time", () => {
  const { start, end } = range("2026-01-10", "2026-01-10");
  const data = summarize(
    [
      {
        app: "test",
        device: "device",
        id: "test",
        started: new Date(+start - 2000).toISOString(),
        ended: new Date(+start + 3605000).toISOString(),
        estimated: true,
      },
    ],
    start,
    end,
  );
  expect(data.hours.slice(0, 2)).toEqual([3600000, 5000]);
  expect(data.estimated).toBe(3605000);
  expect(duration(data.total)).toBe("1h 0m");
});
it("rejects reversed ranges", () =>
  expect(() => range("2026-02-03", "2026-01-01")).toThrow());

it("rejects impossible dates instead of shifting activity into another month", () => {
  expect(() => range("2026-02-29", "2026-03-02")).toThrow();
  expect(() => range("2026-02-01", "2026-02-31")).toThrow();
  expect(range("2024-02-29", "2024-02-29").end.getDate()).toBe(1);
});

it("clips website intervals to measured desktop sessions and merges duplicates across pages", async () => {
  const at = (second: number) => new Date(second * 1000).toISOString();
  const device = "ea27ce8b-7cf1-45d7-897f-1f22579f3f27";
  const id = "d5d859b0-a3f3-4d07-89fe-6d1cc02342c0";
  const row = {
    id,
    device,
    app: "firefox.exe",
    started: at(0),
    ended: at(10),
    estimated: false,
  };
  const data = summarize(
    [row, { ...row, id: device, device: id, app: "editor" }],
    new Date(at(2)),
    new Date(at(8)),
  );
  expect(data.devices).toEqual([
    [device, 6000],
    [id, 6000],
  ]);
  const site = {
    parent: id,
    device,
    domain: "example.org",
    started: at(0),
    ended: at(5),
  };
  const totals = await domainTimes(data.items, async (offset) =>
    offset === 0
      ? Array(500).fill(site)
      : [
          { ...site, started: at(4), ended: at(10) },
          { ...site, device: id, domain: "other.test" },
          { ...site, parent: device, device: id, domain: "unrelated.test" },
        ],
  );
  expect(totals).toEqual([{ domain: "example.org", ms: 6000 }]);
  expect(data.total).toBe(12000);
});
it("skips the website request without Firefox sessions", async () => {
  expect(
    await domainTimes([], async () => {
      throw Error("Unexpected request");
    }),
  ).toEqual([]);
});
