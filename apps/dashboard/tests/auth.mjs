import { chromium, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import next from "next";
import { randomUUID } from "node:crypto";

async function checkOverview(page, token) {
  const base = process.env.LIFEAPI_API_URL;
  if (new URL(base).hostname !== "127.0.0.1")
    throw Error("Test API must be local");
  const desktop = randomUUID();
  const end = new Date();
  end.setHours(12, 0, 0, 0);
  for (const [platform, name, seconds] of [
    ["windows", "Test desktop", 90],
    ["android", "Test phone", 30],
    ["browser", "Test browser", 45],
  ]) {
    const device_id = platform === "windows" ? desktop : randomUUID();
    const pairing = await page.request.post(base + "/devices/pair", {
      headers: { Authorization: "Bearer " + token },
      data: { device_id, name, platform },
    });
    expect(pairing.ok()).toBe(true);
    const key = await pairing.json();
    const web = platform === "browser";
    const result = await page.request.post(base + "/events/batch", {
      headers: { Authorization: "Bearer " + key.token },
      data: {
        events: [
          {
            event_id: randomUUID(),
            schema_version: 1,
            device_id,
            user_id: key.user_id,
            platform,
            collector_id: web ? "firefox" : platform,
            event_type: web
              ? "browser.session.completed"
              : "app.session.completed",
            session_id: randomUUID(),
            sequence_number: 1,
            occurred_at: end.toISOString(),
            timezone: "UTC",
            source_version: "0.1.0",
            duration_ms: seconds * 1000,
            ...(web
              ? { metadata: { domain: "example.org", desktop } }
              : {
                  application_id:
                    platform === "windows"
                      ? "firefox.exe"
                      : "org.mozilla.firefox",
                }),
          },
        ],
      },
    });
    expect(result.ok()).toBe(true);
  }
  await page.reload();
  await expect(page.locator(".total").first()).toHaveText("2m 0s");
  await expect(page.getByText("example.org", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: /Test phone/ }).click();
  await expect(page.locator(".total").first()).toHaveText("30s");
  await expect(page.getByText("No matching website intervals.")).toBeVisible();
}

const password = readFileSync(0, "utf8");
const app = next({ dev: false, hostname: "127.0.0.1" });
await app.prepare();
const server = createServer(app.getRequestHandler());
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
let browser;
try {
  browser = await chromium.launch({ headless: true, args: ["--disable-gpu"] });
  const page = await browser.newPage();
  page.setDefaultTimeout(8000);
  const origin = "http://127.0.0.1:" + server.address().port;
  const field = page.getByLabel("Owner password");
  await page.goto(origin);
  for (const outage of [false, true]) {
    await field.fill(password);
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page.getByText("No sessions in this range")).toBeVisible();
    const cookies = await page.context().cookies();
    expect(cookies.some((c) => c.name === "lifeapi" && c.httpOnly)).toBe(true);
    if (outage)
      await checkOverview(
        page,
        cookies.find((c) => c.name === "lifeapi").value,
      );
    const rejected = await page.request.post(origin + "/api/auth/logout", {
      headers: { Origin: "null" },
    });
    expect(rejected.status()).toBe(403);
    expect((await page.request.get(origin + "/api/devices")).status()).toBe(
      200,
    );
    await page.getByRole("button", { name: "Sign out" }).click();
    await expect(field).toBeVisible();
    const warning = page.getByText(/revocation could not be confirmed/);
    if (outage) await expect(warning).toBeVisible();
    else await expect(warning).toHaveCount(0);
    const after = await page.context().cookies();
    expect(after.some((c) => c.name === "lifeapi")).toBe(false);
    await page.reload();
    await expect(field).toBeVisible();
  }
  console.log("Normal and unavailable API sign-out passed in Chromium.");
} finally {
  await browser?.close();
  server.closeAllConnections();
  server.close();
  await app.close();
}
