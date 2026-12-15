import { chromium, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import next from "next";
import { checkOverview } from "./overview.mjs";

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
