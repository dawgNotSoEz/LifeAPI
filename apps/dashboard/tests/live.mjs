import { chromium, expect } from "@playwright/test";
import { createServer } from "node:http";
import next from "next";
import { readFileSync } from "node:fs";
const password = readFileSync(0, "utf8").trim();
const app = next({ dev: false, hostname: "127.0.0.1" });
await app.prepare();
const server = createServer(app.getRequestHandler());
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const browser = await chromium.launch({
  headless: true,
  args: ["--disable-gpu"],
});
try {
  const page = await browser.newPage();
  page.setDefaultTimeout(8000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.name));
  page.on("response", (res) => {
    if (res.status() >= 400)
      console.log(new URL(res.url()).pathname, res.status());
  });
  await page.goto("http://127.0.0.1:" + server.address().port);
  await page.getByLabel("Owner password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Tracked device time")).toBeVisible({
    timeout: 10000,
  });
  await expect(
    page.locator("article:has(h2:text-is('Session timeline')) .row").first(),
  ).toBeVisible();
  await expect(page.getByText("Time without overlaps")).toBeVisible();
  await page
    .locator("summary:text-is('Categories and app corrections')")
    .click();
  await page
    .locator(".attention input[name=category]")
    .first()
    .fill("Learning");
  await page
    .locator(".attention form:has(input[name=category]) button")
    .first()
    .click();
  await expect(
    page.locator(".attention .row").getByText("Learning"),
  ).toBeVisible();
  await page
    .locator("summary:text-is('Categories and app corrections')")
    .click();
  await expect(page.getByText(/Consumption review/)).toBeVisible();
  const file = page.waitForEvent("download");
  await page.getByText("Export", { exact: true }).click();
  const downloaded = await file;
  const rows = JSON.parse(readFileSync(await downloaded.path(), "utf8"));
  if (!rows.length || !rows[0].ms) throw Error("Empty export");
  await page.setViewportSize({ width: 375, height: 800 });
  if (
    await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)
  )
    throw Error("Mobile overflow");
  await page.getByRole("button", { name: "Timeline", exact: true }).click();
  await expect(page.getByText("Session timeline")).toBeVisible();
  await page.getByRole("button", { name: "Goals", exact: true }).click();
  await page.getByLabel("Plan type").selectOption("rest");
  await page.getByLabel("Intention", { exact: true }).fill("Test break");
  await page.getByRole("button", { name: "Add plan" }).click();
  await expect(page.getByText("Planned rest · no score")).toBeVisible();
  await page.getByRole("button", { name: "Archive", exact: true }).click();
  await expect(page.getByText("Planned rest · no score")).toHaveCount(0);
  await page.getByRole("button", { name: "Reports", exact: true }).click();
  await page.getByLabel("Question").fill("What was my focus time?");
  await page.getByRole("button", { name: "Generate report" }).click();
  await expect(page.getByText("Limitations", { exact: true })).toBeVisible({
    timeout: 15000,
  });
  if (process.env.LIFEAPI_OLLAMA_MODEL)
    await expect(
      page.getByText(process.env.LIFEAPI_OLLAMA_MODEL, { exact: true }),
    ).toBeVisible();
  await page.getByRole("button", { name: "Devices", exact: true }).click();
  await expect(page.getByText(/Last seen/)).toBeVisible();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByLabel("Owner password")).toBeVisible();
  if (errors.length) throw Error(errors.join(","));
  console.log(
    "Dashboard login, measured data, export, mobile width, timeline, devices and logout passed",
  );
} catch (error) {
  process.exitCode = 1;
  console.error(
    "Dashboard test failed",
    String(error.message).split("\n")[0],
    String(error.stack)
      .split("\n")
      .filter((line) => line.includes("live.mjs:"))
      .slice(-1),
  );
} finally {
  await browser.close();
  server.closeAllConnections();
  server.close();
  await app.close();
}
