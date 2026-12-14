"use client";
import { useState } from "react";
import { z } from "zod";
import { day } from "../lib/activity";
const Report = z.object({
  summary: z.string(),
  model_name: z.string().nullable(),
  observations: z.record(z.string(), z.string()),
  evidence_refs: z.array(z.string()),
  recommendations: z.array(z.string()),
  data_limitations: z.array(z.string()),
  period_start: z.string(),
  period_end: z.string(),
});
export function Reports() {
  const [report, setReport] = useState<z.infer<typeof Report>>(),
    [message, setMessage] = useState(""),
    [busy, setBusy] = useState(false);
  return (
    <div className="plans">
      <article>
        <h2>Ask about your activity</h2>
        <p>
          Choose a calendar period and ask about focus, app switching, coverage,
          time, comparisons or goal status. When configured, local Ollama
          selects a finding and suggestion from verified options.
        </p>
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            const fields = new FormData(e.currentTarget);
            setBusy(true);
            setMessage("");
            setReport(undefined);
            try {
              const res = await fetch("/api/intelligence/report", {
                method: "POST",
                headers: { "content-type": "application/json" },
                body: JSON.stringify({
                  anchor: fields.get("anchor"),
                  period: fields.get("period"),
                  question: fields.get("question"),
                  timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
                }),
              });
              if (!res.ok) throw Error();
              setReport(Report.parse(await res.json()));
            } catch {
              setMessage(
                "Could not prepare the report. Check your connection and dates.",
              );
            } finally {
              setBusy(false);
            }
          }}
        >
          <label>
            Period
            <select name="period">
              <option value="daily">Day</option>
              <option value="weekly">Week</option>
              <option value="monthly">Month</option>
            </select>
          </label>
          <label>
            Containing date
            <input type="date" name="anchor" required defaultValue={day()} />
          </label>
          <label>
            Question
            <input
              name="question"
              placeholder="How much focus time?"
              maxLength={500}
            />
          </label>
          <button className="primary" disabled={busy}>
            {busy ? "Preparing…" : "Generate report"}
          </button>
        </form>
        <p role="status">{message}</p>
      </article>
      {report && (
        <article className="review">
          <small>{report.model_name ?? "Deterministic report"}</small>
          <h2>{report.summary}</h2>
          <p>Evidence · {report.evidence_refs.join(", ")}</p>
          {Object.entries(report.observations).map(([key, value]) => (
            <div key={key} className="row">
              <b>{key}</b>
              <p style={{ whiteSpace: "normal" }}>{value}</p>
            </div>
          ))}
          <h2>Suggested next step</h2>
          <p>{report.recommendations.join(" ")}</p>
          <h2>Limitations</h2>
          {report.data_limitations.map((s) => (
            <p key={s}>{s}</p>
          ))}
        </article>
      )}
    </div>
  );
}
