import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";

async function relay(req: NextRequest) {
  const path = req.nextUrl.pathname.slice(5);
  const login = path === "auth/login",
    logout = path === "auth/logout";
  const allowed =
    req.method === "GET"
      ? [
          "devices",
          "activity/sessions",
          "activity/websites",
          "analytics/attention",
          "analytics/consumption",
          "goals",
        ].includes(path)
      : req.method === "POST"
        ? login ||
          logout ||
          [
            "analytics/classification",
            "analytics/preferences",
            "analytics/feedback",
            "goals",
            "goals/weights",
            "intelligence/report",
          ].includes(path)
        : req.method === "DELETE" && /^devices\/[a-f0-9-]{36}$/.test(path);
  const deny = (status: number) =>
    NextResponse.json(
      { error: "Request unavailable" },
      { status, headers: { "Cache-Control": "no-store" } },
    );
  if (!allowed) return deny(404);
  const protocol =
    req.headers.get("x-forwarded-proto") ?? req.nextUrl.protocol.slice(0, -1);
  const host = req.headers.get("host");
  if (
    !host ||
    (protocol !== "https" &&
      !(
        protocol === "http" &&
        /^(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?$/i.test(host)
      )) ||
    (req.method !== "GET" &&
      req.headers.get("origin") !== `${protocol}://${host}`)
  )
    return deny(403);
  const signedOut = (revoked: boolean) => {
    const reply = NextResponse.json(
      { ok: true, revoked },
      {
        headers: { "Cache-Control": "no-store" },
      },
    );
    reply.cookies.delete("lifeapi");
    return reply;
  };
  const unavailable = () => (logout ? signedOut(false) : deny(503));
  const token = req.cookies.get("lifeapi")?.value;
  if (!token && logout) return signedOut(false);
  if (!token && !login) return deny(401);
  const raw = process.env.LIFEAPI_API_URL;
  if (!raw) return unavailable();
  try {
    const base = new URL(raw);
    if (
      base.username ||
      base.password ||
      base.search ||
      base.hash ||
      (base.protocol !== "https:" &&
        !(
          base.protocol === "http:" &&
          ["127.0.0.1", "[::1]"].includes(base.hostname)
        ))
    )
      return unavailable();
    const body = login
      ? JSON.stringify(
          z.object({ password: z.string().max(512) }).parse(await req.json()),
        )
      : logout
        ? "{}"
        : path === "analytics/classification"
          ? JSON.stringify(
              z
                .object({
                  category: z.string().trim().min(1).max(50),
                  app: z.string().max(256),
                })
                .parse(await req.json()),
            )
          : req.method === "POST"
            ? JSON.stringify(await req.json())
            : undefined;
    const upstream = await fetch(
      raw.replace(/\/$/, "") + "/" + path + req.nextUrl.search,
      {
        method: req.method,
        headers: {
          "content-type": "application/json",
          ...(!login ? { Authorization: "Bearer " + token } : {}),
        },
        body,
        cache: "no-store",
        redirect: "error",
        signal: AbortSignal.timeout(15000),
      },
    );
    if (logout) return signedOut(upstream.ok || upstream.status === 401);
    if (!upstream.ok) return deny(upstream.status);
    const data = await upstream.json();
    const reply = NextResponse.json(login ? { ok: true } : data, {
      headers: { "Cache-Control": "no-store" },
    });
    if (login)
      reply.cookies.set(
        "lifeapi",
        z
          .string()
          .regex(/^[a-zA-Z0-9_-]+$/)
          .parse(data.token),
        {
          httpOnly: true,
          sameSite: "strict",
          secure: protocol === "https",
          maxAge: 28800,
          path: "/",
        },
      );
    return reply;
  } catch {
    return unavailable();
  }
}
export { relay as GET, relay as POST, relay as DELETE };
