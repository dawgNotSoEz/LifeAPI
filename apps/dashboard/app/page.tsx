"use client";
import { Reports } from "./reports";
import { ChartColumn } from "lucide-react";
import { Goals } from "./goals";
import { Target } from "lucide-react";
import { Attention } from "./attention";
import { Consumption } from "./consumption";
import { useEffect, useState, type FormEvent } from "react";
import {
  QueryClient,
  QueryClientProvider,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import {
  Activity,
  ArrowDownToLine,
  ArrowRight,
  Clock3,
  LayoutDashboard,
  LogOut,
  Monitor,
  RefreshCw,
  ShieldCheck,
  Smartphone,
  TriangleAlert,
} from "lucide-react";
import {
  day,
  Device,
  domainTimes,
  duration,
  range,
  Session,
  summarize,
  type Row,
} from "../lib/activity";

async function request(route: string, method = "GET", body?: object) {
  const res = await fetch("/api/" + route, {
    method,
    cache: "no-store",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok)
    throw Error(
      res.status === 401
        ? "Sign in required"
        : "Could not reach LifeAPI. Check the local server.",
    );
  return res.json() as Promise<unknown>;
}
async function load(first: string, last: string, device: string) {
  const { start, end } = range(first, last);
  const params = new URLSearchParams({
    start: start.toISOString(),
    end: end.toISOString(),
    limit: "500",
  });
  if (device) params.set("device", device);
  const rows: Row[] = [];
  for (;;) {
    params.set("offset", String(rows.length));
    const page = Session.array().parse(
      await request("activity/sessions?" + params),
    );
    rows.push(...page);
    if (page.length < 500) break;
  }
  return summarize(
    [...new Map(rows.map((row) => [row.id, row])).values()],
    start,
    end,
  );
}
function Brand() {
  return (
    <strong className="brand">
      <Activity size={26} />
      LifeOS
    </strong>
  );
}
function SignIn({ done }: { done: () => void }) {
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  useEffect(() => {
    if (location.hash === "#local-signout") {
      setError(
        "Signed out on this browser. Server session revocation could not be confirmed.",
      );
      history.replaceState(null, "", location.pathname + location.search);
    }
  }, []);
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await request("auth/login", "POST", {
        password: new FormData(e.currentTarget).get("password"),
      });
      done();
    } catch (err) {
      setError(
        err instanceof Error && err.message === "Sign in required"
          ? "Check your password and try again."
          : "Local API unavailable. Check your connection.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="login">
      <form onSubmit={submit}>
        <Brand />
        <div className="pulse" aria-hidden>
          {[
            12, 32, 16, 45, 72, 22, 30, 62, 112, 80, 27, 49, 92, 44, 18, 33, 59,
            23, 10,
          ].map((h, i) => (
            <i key={i} style={{ height: h }} />
          ))}
        </div>
        <h1>Welcome back</h1>
        <p>Sign in to your private activity dashboard.</p>
        <label>
          Owner password
          <input
            type="password"
            autoComplete="current-password"
            required
            name="password"
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button className="primary" disabled={busy}>
          Sign in <ArrowRight size={17} />
        </button>
        <small>
          <ShieldCheck size={15} /> Local account
        </small>
      </form>
    </main>
  );
}
function Dashboard() {
  const client = useQueryClient();
  const [first, setFirst] = useState(""),
    [last, setLast] = useState(""),
    [device, setDevice] = useState(""),
    [tab, setTab] = useState("Overview"),
    [app, setApp] = useState(""),
    [notice, setNotice] = useState("");
  useEffect(() => {
    setFirst(day());
    setLast(day());
  }, []);
  const devices = useQuery({
    queryKey: ["devices"],
    queryFn: async () => Device.array().parse(await request("devices")),
    retry: false,
    refetchInterval: 60000,
  });
  const stats = useQuery({
    queryKey: ["stats", first, last, device],
    enabled: !!devices.data && !!first && !!last,
    queryFn: () => load(first, last, device),
    retry: false,
    refetchInterval: 60000,
  });
  const data = stats.data;
  const sites = useQuery({
    queryKey: ["websites", first, last, device, stats.dataUpdatedAt],
    enabled: tab === "Overview" && !!data?.items.length,
    retry: false,
    gcTime: 0,
    queryFn: () => {
      const { start, end } = range(first, last);
      return domainTimes(data?.items ?? [], (offset) => {
        const params = new URLSearchParams({
          start: start.toISOString(),
          end: end.toISOString(),
          limit: "500",
          offset: String(offset),
        });
        if (device) params.set("device", device);
        return request("activity/websites?" + params);
      });
    },
  });
  const refresh = () => client.invalidateQueries();
  if (
    devices.error?.message === "Sign in required" ||
    stats.error?.message === "Sign in required"
  )
    return (
      <SignIn
        done={() => {
          client.clear();
          location.reload();
        }}
      />
    );
  const failure = devices.error || stats.error;
  const max = Math.max(...(data?.hours ?? []), 1);
  const rows = data?.items.filter((row) => !app || row.app === app) ?? [];
  function download() {
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(data?.items, null, 2)], {
        type: "application/json",
      }),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = "LifeOS-" + first + "-" + last + ".json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
  }
  async function revoke(id: string) {
    if (
      !confirm(
        "Revoke this device? Its uploads will stop until you rotate its credentials.",
      )
    )
      return;
    try {
      await request("devices/" + id, "DELETE");
      await refresh();
    } catch {
      setNotice("Revocation failed. Retry when connected.");
    }
  }
  return (
    <>
      <header>
        <div>
          <Brand />
          <nav>
            {[
              ["Overview", LayoutDashboard],
              ["Timeline", Clock3],
              ["Goals", Target],
              ["Reports", ChartColumn],
              ["Devices", Monitor],
            ].map(([name, Icon]) => (
              <button
                key={String(name)}
                aria-pressed={tab === name}
                onClick={() => {
                  setTab(String(name));
                  setApp("");
                }}
              >
                <Icon size={16} />
                {String(name)}
              </button>
            ))}
          </nav>
          <button
            title="Sign out"
            aria-label="Sign out"
            onClick={async () => {
              try {
                const result = await request("auth/logout", "POST");
                client.clear();
                if (
                  result &&
                  typeof result === "object" &&
                  "revoked" in result &&
                  result.revoked === false
                )
                  location.hash = "local-signout";
                location.reload();
              } catch {
                setNotice("Sign out failed. Retry when connected.");
              }
            }}
          >
            <LogOut size={17} />
          </button>
        </div>
      </header>
      <main>
        <section className="heading">
          <div>
            <small>ACTIVITY / {tab.toUpperCase()}</small>
            <h1>{tab === "Overview" ? "Activity overview" : tab}</h1>
          </div>
          <div className="tools">
            <button aria-label="Refresh" onClick={() => refresh()}>
              <RefreshCw size={16} />
            </button>
            {tab !== "Devices" && tab !== "Goals" && tab !== "Reports" && (
              <button disabled={!data?.items.length} onClick={download}>
                <ArrowDownToLine size={16} />
                Export
              </button>
            )}
          </div>
        </section>
        {tab !== "Devices" && tab !== "Goals" && tab !== "Reports" && (
          <section className="filters">
            <input
              aria-label="Start date"
              type="date"
              value={first}
              onChange={(e) => setFirst(e.target.value)}
            />
            <span>to</span>
            <input
              type="date"
              aria-label="End date"
              value={last}
              onChange={(e) => setLast(e.target.value)}
            />
            <button
              onClick={() => {
                setFirst(day());
                setLast(day());
              }}
            >
              Today
            </button>
            <select
              aria-label="Device"
              value={device}
              onChange={(e) => setDevice(e.target.value)}
            >
              <option value="">All devices</option>
              {devices.data
                ?.filter((d) => d.platform !== "browser")
                .map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name}
                  </option>
                ))}
            </select>
          </section>
        )}
        {notice && <p role="alert">{notice}</p>}
        {failure ? (
          <article role="alert">
            <TriangleAlert /> {failure.message}
            <button onClick={() => refresh()}>Retry</button>
          </article>
        ) : !devices.data ? (
          <article>Connecting to LifeAPI…</article>
        ) : tab === "Reports" ? (
          <Reports />
        ) : tab === "Goals" ? (
          <Goals />
        ) : tab === "Devices" ? (
          <article>
            <h2>Collector health</h2>
            {!devices.data.length && <p>No paired devices yet.</p>}
            {devices.data.map((d) => (
              <div className="row" key={d.id}>
                {d.platform === "android" ? <Smartphone /> : <Monitor />}
                <div>
                  <b>{d.name}</b>
                  <p>
                    {d.platform} ·{" "}
                    {d.revoked
                      ? "Revoked"
                      : d.last_seen
                        ? "Last seen " + new Date(d.last_seen).toLocaleString()
                        : "Waiting for first sync"}
                  </p>
                </div>
                {!d.revoked && (
                  <button onClick={() => revoke(d.id)}>Revoke</button>
                )}
              </div>
            ))}
          </article>
        ) : !data ? (
          <article>
            {first && last ? "Loading sessions…" : "Select a date range."}
          </article>
        ) : !data.items.length ? (
          <article className="empty">
            <Clock3 />
            <h2>No sessions in this range</h2>
            <p>Choose another date or check the last sync under Devices.</p>
          </article>
        ) : (
          <>
            {tab === "Overview" && (
              <div className="grid">
                <article className="chart">
                  <p>Tracked device time</p>
                  <strong className="total">{duration(data.total)}</strong>
                  <p>
                    {data.items.length} sessions · {data.apps.length}{" "}
                    applications
                  </p>
                  <div className="bars">
                    {data.hours.map((value, i) => (
                      <div
                        key={i}
                        aria-label={i + ":00 " + duration(value)}
                        title={i + ":00 · " + duration(value)}
                      >
                        <i
                          style={{
                            height: value
                              ? Math.max(2, (100 * value) / max) + "%"
                              : "0",
                          }}
                        />
                        <span>
                          {i % 4 === 0 ? i.toString().padStart(2, "0") : ""}
                        </span>
                      </div>
                    ))}
                  </div>
                  <p>Hourly totals · Local time</p>
                </article>
                <article>
                  <h2>Applications</h2>
                  <div className="ranking">
                    {data.apps.map(([name, ms]) => (
                      <button
                        key={name}
                        onClick={() => {
                          setApp(name);
                          setTab("Timeline");
                        }}
                      >
                        <span>{name}</span>
                        <b>{duration(ms)}</b>
                        <i style={{ width: (100 * ms) / data.total + "%" }} />
                      </button>
                    ))}
                  </div>
                </article>
                <article>
                  <h2>Firefox websites</h2>
                  <p>
                    Matched to Firefox sessions and already included in device
                    time.
                  </p>
                  {sites.isError ? (
                    <p role="alert">
                      Website activity unavailable.{" "}
                      <button onClick={() => sites.refetch()}>Retry</button>
                    </p>
                  ) : sites.isPending ? (
                    <p>Loading websites…</p>
                  ) : !sites.data.length ? (
                    <p>No matching website intervals.</p>
                  ) : (
                    <div className="ranking">
                      {sites.data.map(({ domain, ms }) => (
                        <div className="row" key={domain}>
                          <div style={{ overflowWrap: "anywhere" }}>
                            {domain}
                          </div>
                          <b>{duration(ms)}</b>
                        </div>
                      ))}
                    </div>
                  )}
                </article>
                <article>
                  <h2>Time by device</h2>
                  <div className="ranking">
                    {data.devices.map(([id, ms]) => (
                      <button key={id} onClick={() => setDevice(id)}>
                        <span>
                          {devices.data.find((d) => d.id === id)?.name ??
                            "Unknown device"}
                        </span>
                        <b>{duration(ms)}</b>
                        <i style={{ width: (100 * ms) / data.total + "%" }} />
                      </button>
                    ))}
                  </div>
                </article>
              </div>
            )}
            {tab === "Overview" && (
              <Attention
                first={first}
                last={last}
                device={device}
                apps={data.apps}
              />
            )}
            {tab === "Overview" && (
              <Consumption first={first} last={last} device={device} />
            )}
            <article>
              <h2>{app || "Session timeline"}</h2>
              {app && <button onClick={() => setApp("")}>Show all apps</button>}
              {(tab === "Overview" ? rows.slice(0, 6) : rows).map((row) => (
                <div className="row" key={row.id}>
                  <span className="dot" />
                  <div>
                    <b>{row.app}</b>
                    <p>
                      {new Date(row.started).toLocaleString()} –{" "}
                      {new Date(row.ended).toLocaleTimeString()} ·{" "}
                      {devices.data.find((d) => d.id === row.device)?.name}
                      {row.estimated ? " · Estimated" : ""}
                    </p>
                  </div>
                  <b>{duration(row.ms)}</b>
                </div>
              ))}
              {!rows.length && <p>No matching sessions.</p>}
              {tab === "Overview" && (
                <button className="link" onClick={() => setTab("Timeline")}>
                  Full timeline <ArrowRight size={15} />
                </button>
              )}
            </article>
            <p>
              Completed sessions only · {duration(data.estimated)} flagged or
              recovered · Overlapping device time is counted separately.
            </p>
          </>
        )}
      </main>
    </>
  );
}
export default function Home() {
  const [client] = useState(() => new QueryClient());
  return (
    <QueryClientProvider client={client}>
      <Dashboard />
    </QueryClientProvider>
  );
}
