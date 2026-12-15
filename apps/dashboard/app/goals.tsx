"use client";
import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { z } from "zod";
import { duration } from "../lib/activity";
const GoalsData = z.object({
  weights: z.array(z.number()),
  items: z.array(
    z.object({
      plan: z.object({
        id: z.string(),
        title: z.string(),
        category: z.string(),
        kind: z.string(),
        apps: z.array(z.string()),
        target_minutes: z.number(),
        priority: z.number(),
        status: z.string(),
        start: z.string(),
        deadline: z.string(),
      }),
      suggestion_ms: z.number(),
      progress: z.object({
        matched_ms: z.number(),
        other_ms: z.number(),
        ambiguous_ms: z.number(),
        unobserved_ms: z.number(),
        score: z.number().nullable(),
        components: z.record(z.string(), z.number().nullable()),
      }),
    }),
  ),
});
const names = ["Completion", "Focus", "Intent", "Recovery"];
export function Goals() {
  const [message, setMessage] = useState(""),
    [saving, setSaving] = useState(false),
    [kind, setKind] = useState("goal");
  const cache = useQueryClient();
  const query = useQuery({
    queryKey: ["goals"],
    refetchInterval: 60000,
    queryFn: async () =>
      GoalsData.parse(
        await (await fetch("/api/goals", { cache: "no-store" })).json(),
      ),
    retry: false,
  });
  async function save(body: object, url = "goals") {
    if (saving) return false;
    setSaving(true);
    setMessage("Saving…");
    try {
      const result = await fetch("/api/" + url, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!result.ok) throw Error();
      await Promise.all(
        ["goals", "consumption"].map((key) =>
          cache.invalidateQueries({ queryKey: [key] }),
        ),
      );
      setMessage("Saved");
      return true;
    } catch {
      setMessage("Could not save. Check your schedule and connection.");
      return false;
    } finally {
      setSaving(false);
    }
  }
  if (!query.data)
    return (
      <article>
        {query.error ? "Could not load goals" : "Loading goals…"}
      </article>
    );
  const { items, weights } = query.data;
  return (
    <div className="plans">
      <article>
        <h2>Plan your time</h2>
        <p>
          Choose a target and the apps you expect to use. Rest is never scored.
          Times use your local clock. Without a deadline the plan ends after the
          target minutes.
        </p>
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            const form = e.currentTarget,
              f = new FormData(form);
            const start =
              kind === "focus" || !f.get("start")
                ? new Date()
                : new Date(String(f.get("start")));
            const target = Number(f.get("minutes"));
            const deadline =
              kind !== "focus" && f.get("deadline")
                ? new Date(String(f.get("deadline")))
                : new Date(+start + target * 60000);
            const windowMs = +deadline - +start;
            if (!Number.isFinite(windowMs) || windowMs > 366 * 86400000) {
              setMessage("Choose a valid schedule of up to 366 days.");
              return;
            }
            if (windowMs < target * 60000) {
              setMessage("The target must fit inside the scheduled window.");
              return;
            }
            const title = String(f.get("title")).trim();
            const category = String(f.get("category")).trim();
            const apps = [
              ...new Set(
                String(f.get("apps") ?? "")
                  .split(",")
                  .map((a) => a.trim())
                  .filter(Boolean),
              ),
            ];
            if (!title || !category) {
              setMessage("Enter an intention and category.");
              return;
            }
            if (kind !== "rest" && (!apps.length || apps.length > 50)) {
              setMessage(
                "Enter between 1 and 50 app names, separated by commas.",
              );
              return;
            }
            if (
              await save({
                title,
                kind,
                priority: Number(f.get("priority")),
                category,
                apps,
                target_minutes: target,
                start: start.toISOString(),
                deadline: deadline.toISOString(),
              })
            ) {
              form.reset();
              setKind("goal");
            }
          }}
        >
          <label>
            Plan type
            <select value={kind} onChange={(e) => setKind(e.target.value)}>
              <option value="goal">Scheduled goal</option>
              <option value="focus">Focus now</option>
              <option value="rest">Intentional rest</option>
            </select>
          </label>
          <label>
            Intention
            <input name="title" required maxLength={100} />
          </label>
          <label>
            Category
            <input
              name="category"
              required
              maxLength={50}
              defaultValue="Personal"
            />
          </label>
          {kind !== "rest" && (
            <label>
              App names or package IDs
              <input name="apps" placeholder="firefox.exe, code.exe" required />
            </label>
          )}
          <label>
            Target minutes
            <input
              type="number"
              name="minutes"
              min="1"
              max="525600"
              required
              defaultValue="25"
            />
          </label>
          <label>
            Priority (5 is highest)
            <input
              type="number"
              min="1"
              max="5"
              name="priority"
              required
              defaultValue="3"
            />
          </label>
          {kind !== "focus" && (
            <>
              <label>
                Start (defaults to now)
                <input name="start" type="datetime-local" />
              </label>
              <label>
                Deadline (optional)
                <input name="deadline" type="datetime-local" />
              </label>
            </>
          )}
          <button className="primary" disabled={saving}>
            {kind === "focus" ? "Start focus" : "Add plan"}
          </button>
        </form>
        <p role="status">{message}</p>
        <details>
          <summary>Score weights</summary>
          <p>
            Weights must total 100. Components without evidence are omitted and
            the remaining weights are normalized.
          </p>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const f = new FormData(e.currentTarget);
              const values = names.map((n) => Number(f.get(n)));
              if (values.reduce((a, b) => a + b, 0) !== 100) {
                setMessage("Weights must total 100.");
                return;
              }
              save({ values }, "goals/weights");
            }}
          >
            {names.map((n, i) => (
              <label key={n}>
                {n}
                <input
                  type="number"
                  name={n}
                  min={0}
                  max={100}
                  required
                  defaultValue={weights[i]}
                />
              </label>
            ))}
            <button disabled={saving}>Apply weights</button>
          </form>
        </details>
      </article>
      {items.map(({ plan, progress: p, suggestion_ms }) => (
        <article key={plan.id}>
          <p>
            {plan.category} · {plan.kind} · {plan.status}
          </p>
          <h2>{plan.title}</h2>
          {plan.apps.length > 0 && (
            <p>Matching apps · {plan.apps.join(", ")}</p>
          )}
          <p>
            {new Date(plan.start).toLocaleString()} –{" "}
            {new Date(plan.deadline).toLocaleString()}
          </p>
          {plan.kind === "rest" ? (
            <p>Planned rest · no score</p>
          ) : (
            <>
              <progress
                aria-label={plan.title + " progress"}
                value={Math.min(p.matched_ms, plan.target_minutes * 60000)}
                max={plan.target_minutes * 60000}
              />
              <p>
                {duration(p.matched_ms)} matched of {plan.target_minutes}m ·{" "}
                {duration(p.other_ms)} other activity ·{" "}
                {duration(p.ambiguous_ms)} ambiguous ·{" "}
                {duration(p.unobserved_ms)} unobserved
              </p>
              <p>
                {p.score === null
                  ? "Waiting for activity"
                  : "Score " + p.score + "/100"}{" "}
                ·{" "}
                {Object.entries(p.components)
                  .map(([k, v]) => k + " " + (v ?? "—"))
                  .join(" · ")}
              </p>
              {suggestion_ms > 0 && (
                <p>
                  Consider allocating {duration(suggestion_ms)} from your last
                  seven days of confirmed unplanned activity.
                </p>
              )}
            </>
          )}
          <div className="filters">
            <button
              disabled={saving}
              onClick={() =>
                save({
                  ...plan,
                  status: plan.status === "active" ? "completed" : "active",
                })
              }
            >
              {plan.status === "active" ? "Mark complete" : "Reopen"}
            </button>
            <button
              disabled={saving}
              onClick={() => save({ ...plan, status: "archived" })}
            >
              Archive
            </button>
          </div>
        </article>
      ))}
    </div>
  );
}
