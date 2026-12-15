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
  useIsFetching,
} from "@tanstack/react-query";
import {
  Activity,
  ArrowDownToLine,
  ArrowRight,
  Clock3,
  LayoutDashboard,
  LogOut,
  Layers,
  Timer,
  Sun,
  Globe,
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
    [search, setSearch] = useState(""),
    [limit, setLimit] = useState(50),
    [hour, setHour] = useState<number | null>(null),
    [notice, setNotice] = useState("");
  useEffect(() => {
    setFirst(day());
    setLast(day());
  }, []);
  const fetching = useIsFetching();
  const activity = tab === "Overview" || tab === "Timeline";
  const days = (Date.parse(last) - Date.parse(first)) / 86400000;
  const invalid = first && last && (!(days >= 0) || days >= 366);
  function navigate(next: string, selected = "") {
    setTab(next);
    setApp(selected);
    setSearch("");
    setNotice("");
    setLimit(50);
    window.scrollTo({ top: 0 });
  }
  const devices = useQuery({
    queryKey: ["devices"],
    queryFn: async () => Device.array().parse(await request("devices")),
    retry: false,
    refetchInterval: 60000,
  });
  const stats = useQuery({
    queryKey: ["stats", first, last, device],
    enabled: activity && !!devices.data && !!first && !!last && !invalid,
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
  const failure = devices.error || (activity && stats.error);
  const max = Math.max(...(data?.hours ?? []), 1);
  const peak = data?.hours.indexOf(max) ?? 0;
  const rows =
    data?.items.filter(
      (row) =>
        (!app || row.app === app) &&
        row.app.toLowerCase().includes(search.trim().toLowerCase()),
    ) ?? [];
  function clock(i: number) {
    return String(i).padStart(2, "0") + ":00";
  }
  function download() {
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(rows, null, 2)], {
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
                  navigate(String(name));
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
            {tab !== "Reports" && (
              <button
                aria-label="Refresh"
                title="Refresh"
                disabled={!!fetching}
                onClick={() => {
                  setNotice("");
                  void refresh();
                }}
              >
                <RefreshCw size={16} />
              </button>
            )}
            {activity && (
              <button disabled={!rows.length} onClick={download}>
                <ArrowDownToLine size={16} />
                Export
              </button>
            )}
          </div>
        </section>
        {activity && (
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
            <button
              onClick={() => {
                const week = new Date();
                week.setDate(week.getDate() - 6);
                setFirst(day(week));
                setLast(day());
              }}
            >
              Last 7 days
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
        {activity && invalid ? (
          <article role="alert">
            Choose up to 366 days. The end date must be on or after the start
            date.
          </article>
        ) : failure ? (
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
            {!devices.data.length && (
              <>
                <p>No paired devices yet.</p>
                <p>
                  In LifeAPI Desktop, open Connect to LifeOS. Paste the API
                  address shown in Host, enter your owner password and choose
                  Pair and sync. Use your private HTTPS address on Android.
                </p>
              </>
            )}
            {devices.data.map((d) => (
              <div className="row" key={d.id}>
                {d.platform === "browser" ? (
                  <Globe />
                ) : d.platform === "android" ? (
                  <Smartphone />
                ) : (
                  <Monitor />
                )}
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
            <p>
              {devices.data.length
                ? "Only completed sessions appear here. Try another date or check the last sync."
                : "Pair your monitor to start seeing activity here."}
            </p>
            <button onClick={() => navigate("Devices")}>
              View devices <ArrowRight size={16} />
            </button>
          </article>
        ) : (
          <>
            {tab === "Overview" && (
              <>
                <section className="insights" aria-label="Activity highlights">
                  <article>
                    <Layers size={19} />
                    <small>Top application</small>
                    <strong>{data.apps[0][0]}</strong>
                    <p>
                      {duration(data.apps[0][1])} ·{" "}
                      {Math.round((100 * data.apps[0][1]) / data.total)}% of
                      device time
                    </p>
                  </article>
                  <article>
                    <Sun size={19} />
                    <small>Busiest hour</small>
                    <strong>
                      {clock(peak)} – {clock((peak + 1) % 24)}
                    </strong>
                    <p>{duration(max)} across selected days</p>
                  </article>
                  <article>
                    <Timer size={19} />
                    <small>Average session</small>
                    <strong>{duration(data.total / data.items.length)}</strong>
                    <p>{data.items.length} completed sessions</p>
                  </article>
                </section>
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
                        <button
                          onClick={() => setHour(hour === i ? null : i)}
                          aria-pressed={hour === i}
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
                        </button>
                      ))}
                    </div>
                    <p aria-live="polite">
                      {hour === null
                        ? "Select an hour to see its total · Local time"
                        : clock(hour) +
                          " – " +
                          clock((hour + 1) % 24) +
                          " · " +
                          duration(data.hours[hour]) +
                          " tracked"}
                    </p>
                  </article>
                  <article>
                    <h2>Applications</h2>
                    <div className="ranking">
                      {data.apps.map(([name, ms]) => (
                        <button
                          key={name}
                          onClick={() => {
                            navigate("Timeline", name);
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
                        <button
                          key={id}
                          aria-pressed={device === id}
                          onClick={() => setDevice(device === id ? "" : id)}
                        >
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
              </>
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
              {tab === "Timeline" && (
                <div className="timeline-tools">
                  <input
                    type="search"
                    aria-label="Search applications"
                    placeholder="Search applications"
                    value={search}
                    onChange={(e) => {
                      setSearch(e.target.value);
                      setLimit(50);
                    }}
                  />
                  <small>{rows.length} matches</small>
                  {(app || search) && (
                    <button onClick={() => navigate("Timeline")}>
                      Show all apps
                    </button>
                  )}
                </div>
              )}
              {(tab === "Overview"
                ? rows.slice(0, 6)
                : rows.slice(0, limit)
              ).map((row) => (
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
              {tab === "Timeline" && rows.length > limit && (
                <button onClick={() => setLimit(limit + 50)}>
                  Show more sessions
                </button>
              )}
              {!rows.length && <p>No matching sessions.</p>}
              {tab === "Overview" && (
                <button className="link" onClick={() => navigate("Timeline")}>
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
