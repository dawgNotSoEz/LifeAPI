"use client";
import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { z } from "zod";
import { duration, range } from "../lib/activity";

const Metrics = z.object({
  unique_ms: z.number(),
  unknown_attention_ms: z.number(),
  switches: z.number(),
  fragmentation: z.number().nullable(),
  observed_fraction: z.number(),
  focus_ms: z.number(),
  categories_ms: z.record(z.string(), z.number()),
});
const Report = z.object({
  current: Metrics,
  previous: Metrics,
  categories: z.array(z.string()),
  rules: z.record(z.string(), z.object({ category: z.string() })),
});
export function Attention({
  first,
  last,
  device,
  apps,
}: {
  first: string;
  last: string;
  device: string;
  apps: [string, number][];
}) {
  const cache = useQueryClient();
  const [message, setMessage] = useState("");
  const [saving, setSaving] = useState(false);
  const report = useQuery({
    queryKey: ["attention", first, last, device],
    refetchInterval: 60000,
    retry: false,
    queryFn: async () => {
      const { start, end } = range(first, last);
      const query = new URLSearchParams({
        start: start.toISOString(),
        end: end.toISOString(),
      });
      if (device) query.set("device", device);
      const response = await fetch("/api/analytics/attention?" + query, {
        cache: "no-store",
      });
      if (!response.ok)
        throw Error("Unable to load attention metrics. Select up to 366 days.");
      return Report.parse(await response.json());
    },
  });
  if (!report.data)
    return (
      <article>{report.error?.message ?? "Calculating attention…"}</article>
    );
  const { current: m, previous, categories, rules } = report.data;
  return (
    <article className="attention">
      <h2>Attention</h2>
      <div className="metrics">
        {[
          ["Time without overlaps", duration(m.unique_ms)],
          ["Previous period", duration(previous.unique_ms)],
          ["Switches", m.switches],
          ["Estimated focus", duration(m.focus_ms)],
          [
            "Fragmentation estimate",
            m.fragmentation === null ? "—" : m.fragmentation + "/100",
          ],
        ].map(([label, value]) => (
          <div key={label}>
            <p>{label}</p>
            <b>{value}</b>
          </div>
        ))}
      </div>
      <p>
        {(100 * m.observed_fraction).toFixed(1)}% of selected time has measured
        activity · {duration(m.unknown_attention_ms)} with ambiguous attention
      </p>
      <details>
        <summary>Categories and app corrections</summary>
        {Object.entries(m.categories_ms).map(([label, ms]) => (
          <div className="row" key={label}>
            <span>{label}</span>
            <b>{duration(ms)}</b>
          </div>
        ))}
        <p>
          Corrections apply to this application across all dates. Enter a new
          category or choose an existing one.
        </p>
        <datalist id="categories">
          {categories.map((c) => (
            <option key={c} value={c} />
          ))}
        </datalist>
        {apps.map(([app]) => (
          <form
            key={JSON.stringify([app, rules[app.toLowerCase()]?.category])}
            onSubmit={async (e) => {
              e.preventDefault();
              if (saving) return;
              const category = String(
                new FormData(e.currentTarget).get("category") ?? "",
              ).trim();
              if (!category) {
                setMessage("Enter a category for " + app + ".");
                return;
              }
              setSaving(true);
              setMessage("Saving…");
              try {
                const res = await fetch("/api/analytics/classification", {
                  method: "POST",
                  headers: { "content-type": "application/json" },
                  body: JSON.stringify({ app, category }),
                });
                if (!res.ok) throw Error();
                await Promise.all(
                  ["attention", "consumption", "goals"].map((key) =>
                    cache.invalidateQueries({ queryKey: [key] }),
                  ),
                );
                setMessage("Saved " + app + " as " + category + ".");
              } catch {
                setMessage("Could not save correction. Try again.");
              } finally {
                setSaving(false);
              }
            }}
          >
            <label>
              {app}
              <input
                name="category"
                maxLength={50}
                list="categories"
                required
                defaultValue={rules[app.toLowerCase()]?.category ?? "Unknown"}
              />
            </label>
            <button disabled={saving}>Save</button>
          </form>
        ))}
        <p role="status">{message}</p>
      </details>
    </article>
  );
}
