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
    try {
      const result = await fetch("/api/" + url, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!result.ok) throw Error();
      await cache.invalidateQueries();
      setMessage("Saved");
      return true;
    } catch {
      setMessage("Could not save. Check your schedule and connection.");
      return false;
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
            if (+deadline - +start < target * 60000) {
              setMessage("The target must fit inside the scheduled window.");
              return;
            }
            if (
              await save({
                title: f.get("title"),
                kind,
                priority: Number(f.get("priority")),
                category: f.get("category"),
                apps: String(f.get("apps") ?? "")
                  .split(",")
                  .map((a) => a.trim())
                  .filter(Boolean),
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
            <input name="category" required defaultValue="Personal" />
          </label>
          {kind !== "rest" && (
            <label>
              App names or package IDs
              <input name="apps" placeholder="Comma-separated" required />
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
          <button className="primary">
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
            <button>Apply weights</button>
          </form>
        </details>
      </article>
      {items.map(({ plan, progress: p, suggestion_ms }) => (
        <article key={plan.id}>
          <p>
            {plan.category} · {plan.kind} · {plan.status}
          </p>
          <h2>{plan.title}</h2>
          <p>
            {new Date(plan.start).toLocaleString()} –{" "}
            {new Date(plan.deadline).toLocaleString()}
          </p>
          {plan.kind === "rest" ? (
            <p>Planned rest · no score</p>
          ) : (
            <>
              <progress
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
              onClick={() =>
                save({
                  ...plan,
                  status: plan.status === "active" ? "completed" : "active",
                })
              }
            >
              {plan.status === "active" ? "Mark complete" : "Reopen"}
            </button>
            <button onClick={() => save({ ...plan, status: "archived" })}>
              Archive
            </button>
          </div>
        </article>
      ))}
    </div>
  );
}
