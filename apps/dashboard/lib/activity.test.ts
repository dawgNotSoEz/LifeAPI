import { it, expect } from "vitest";
import { summarize, range, duration } from "./activity";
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
