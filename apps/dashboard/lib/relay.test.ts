import { NextRequest } from "next/server";
import { afterEach, expect, it, vi } from "vitest";
import { GET, POST } from "../app/api/[...path]/route";

const origin = "https://dashboard.test";
function request(path: string, source = origin) {
  return new NextRequest(origin + "/api/auth/" + path, {
    method: "POST",
    headers: { origin: source, host: "dashboard.test", cookie: "lifeapi=old" },
    body: JSON.stringify({ password: "fixture" }),
  });
}

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

it.each(["127.0.0.1:3210", "localhost:3000", "[::1]:3210"])(
  "allows local host sign-in on %s",
  async (host) => {
    vi.stubEnv("LIFEAPI_API_URL", "http://127.0.0.1:3210/api/v1");
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(Response.json({ token: "local-token" })),
    );
    const req = new NextRequest(`http://${host}/api/auth/login`, {
      method: "POST",
      headers: { host, origin: `http://${host}` },
      body: JSON.stringify({ password: "fixture" }),
    });
    expect((await POST(req)).cookies.get("lifeapi")?.value).toBe("local-token");
  },
);

it("refuses a non-loopback plaintext dashboard before forwarding credentials", async () => {
  vi.stubEnv("LIFEAPI_API_URL", "https://backend.test/api/v1");
  const send = vi.fn();
  vi.stubGlobal("fetch", send);
  const req = new NextRequest("http://dashboard.test/api/auth/login", {
    method: "POST",
    headers: { host: "dashboard.test", origin: "http://dashboard.test" },
    body: JSON.stringify({ password: "fixture" }),
  });
  expect((await POST(req)).status).toBe(403);
  expect(send).not.toHaveBeenCalled();
});

it("rejects an empty login token before claiming sign-in succeeded", async () => {
  vi.stubEnv("LIFEAPI_API_URL", "https://backend.test/api/v1");
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(Response.json({ token: "" })),
  );
  const reply = await POST(request("login"));
  expect(reply.status).toBe(503);
  expect(reply.cookies.has("lifeapi")).toBe(false);
});

it("keeps session failures out of caches", async () => {
  const reply = await GET(
    new NextRequest(origin + "/api/devices", {
      headers: { host: "dashboard.test" },
    }),
  );
  expect(reply.status).toBe(401);
  expect(reply.headers.get("Cache-Control")).toBe("no-store");
});

it("sets Secure for HTTPS terminated by the private proxy", async () => {
  vi.stubEnv("LIFEAPI_API_URL", "https://backend.test/api/v1");
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(Response.json({ token: "new" })),
  );
  const req = new NextRequest("http://127.0.0.1/api/auth/login", {
    method: "POST",
    headers: { origin, host: "dashboard.test", "x-forwarded-proto": "https" },
    body: JSON.stringify({ password: "fixture" }),
  });
  expect((await POST(req)).cookies.get("lifeapi")?.secure).toBe(true);
});

it.each(["null", "http://dashboard.test", "https://other.test"])(
  "rejects invalid origin %s before forwarding",
  async (source) => {
    const send = vi.fn();
    vi.stubGlobal("fetch", send);
    expect((await POST(request("login", source))).status).toBe(403);
    expect(send).not.toHaveBeenCalled();
  },
);

it("requires an explicit API destination before sending credentials", async () => {
  vi.stubEnv("LIFEAPI_API_URL", undefined);
  const send = vi.fn();
  vi.stubGlobal("fetch", send);
  expect((await POST(request("login"))).status).toBe(503);
  expect(send).not.toHaveBeenCalled();
});

it("expires the browser cookie even if the API is offline", async () => {
  vi.stubEnv("LIFEAPI_API_URL", "https://backend.test/api/v1");
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("offline")));
  const reply = await POST(request("logout"));
  expect(reply.cookies.get("lifeapi")?.expires?.valueOf()).toBe(0);
  expect(await reply.json()).toEqual({ ok: true, revoked: false });
});

it("keeps the login token in a secure HttpOnly cookie", async () => {
  vi.stubEnv("LIFEAPI_API_URL", "https://backend.test/api/v1");
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(Response.json({ token: "new" })),
  );
  const reply = await POST(request("login"));
  expect(await reply.json()).toEqual({ ok: true });
  expect(reply.cookies.get("lifeapi")).toMatchObject({
    secure: true,
    httpOnly: true,
    sameSite: "strict",
    value: "new",
  });
});
