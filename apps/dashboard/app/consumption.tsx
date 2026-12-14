"use client";
import { useState, useEffect } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { z } from "zod";
import { duration, range } from "../lib/activity";

const Report = z.object({
  settings: z.object({
    reminders: z.boolean(),
    reduction: z.number(),
    cooldown_minutes: z.number(),
    weights: z.array(z.number()),
  }),
  items: z.array(
    z.object({
      id: z.string(),
      app: z.string(),
      started: z.number(),
      duration_ms: z.number(),
      label: z.string(),
      score: z.number().nullable(),
      coverage: z.number(),
      evidence: z.record(z.string(), z.number()),
      missing: z.array(z.string()),
      feedback: z.string().nullable(),
      suggest_break: z.boolean(),
      reclaimable_ms: z.number(),
    }),
  ),
});
export function Consumption({
  first,
  last,
  device,
}: {
  first: string;
  last: string;
  device: string;
}) {
  const cache = useQueryClient(),
    [error, setError] = useState(false),
    [suggest, setSuggest] = useState(false);
  const report = useQuery({
    queryKey: ["consumption", first, last, device],
    refetchInterval: 60000,
    retry: false,
    queryFn: async () => {
      const { start, end } = range(first, last);
      const query = new URLSearchParams({
        start: start.toISOString(),
        end: end.toISOString(),
      });
      if (device) query.set("device", device);
      const res = await fetch("/api/analytics/consumption?" + query, {
        cache: "no-store",
      });
      if (!res.ok) throw Error("Review unavailable");
      return Report.parse(await res.json());
    },
  });
  const settings = report.data?.settings,
    items = report.data?.items;
  useEffect(() => {
    if (!settings?.reminders) {
      setSuggest(false);
      return;
    }
    const now = Date.now();
    if (
      items?.some(
        (row) =>
          row.suggest_break && now - row.started - row.duration_ms < 900000,
      ) &&
      now > Number(localStorage.getItem("nextReminder"))
    ) {
      localStorage.setItem(
        "nextReminder",
        String(now + settings.cooldown_minutes * 60000),
      );
      setSuggest(true);
    }
  }, [items, settings]);
  async function post(route: string, data: object) {
    setError(false);
    try {
      const r = await fetch("/api/analytics/" + route, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      if (!r.ok) throw Error();
      await report.refetch();
      await cache.invalidateQueries({ queryKey: ["attention"] });
    } catch {
      setError(true);
    }
  }
  if (!settings || !items)
    return (
      <article>
        {report.error ? "Consumption review unavailable" : "Checking patterns…"}
      </article>
    );
  return (
    <article className="attention">
      {suggest && (
        <div className="row" role="status">
          <span>Would a short break help right now?</span>
          <button onClick={() => setSuggest(false)}>Dismiss</button>
        </div>
      )}
      <details>
        <summary>Consumption review · {items.length} sessions</summary>
        <p>
          Only apps you classify as passive consumption or potential
          doomscrolling are reviewed. Scores are estimates. Missing signals
          reduce evidence coverage.
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const fields = new FormData(e.currentTarget);
            post("preferences", {
              ...settings,
              reminders: fields.has("reminders"),
              reduction: Number(fields.get("reduction")) / 100,
            });
          }}
        >
          <label>
            Reduction target (%)
            <input
              type="number"
              name="reduction"
              min="0"
              max="100"
              required
              defaultValue={settings.reduction * 100}
            />
          </label>
          <label>
            <input
              type="checkbox"
              name="reminders"
              defaultChecked={settings.reminders}
            />{" "}
            Break reminders
          </label>
          <button>Save</button>
        </form>
        {error && <p role="alert">Could not save. Retry when connected.</p>}
        {items.map((i) => (
          <section className="review" key={i.id}>
            <b>
              {i.app} · {duration(i.duration_ms)}
            </b>
            <p>
              {new Date(i.started).toLocaleString()} · {i.label}{" "}
              {i.score === null ? "" : i.score + "/100"} · Evidence {i.coverage}
              %
            </p>
            <p>
              Points by signal ·{" "}
              {Object.entries(i.evidence)
                .map(([k, v]) => k + " " + v)
                .join(", ")}
            </p>
            {i.missing.length > 0 && (
              <p>Unavailable · {i.missing.join(", ")}</p>
            )}
            {i.feedback === "unplanned" && (
              <p>Potential time to reallocate · {duration(i.reclaimable_ms)}</p>
            )}
            <div className="filters">
              {["intentional", "unplanned", "clear"].map((label) => (
                <button
                  key={label}
                  aria-pressed={i.feedback === label}
                  onClick={() => post("feedback", { session: i.id, label })}
                >
                  {label}
                </button>
              ))}
            </div>
          </section>
        ))}
      </details>
    </article>
  );
}
