import { chromium, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { checkOverview } from "./overview.mjs";
const origin = process.argv[2];
if (new URL(origin).hostname !== "127.0.0.1")
  throw Error("Expected disposable host");
const password = readFileSync(0, "utf8");
const browser = await chromium.launch({ args: ["--disable-gpu"] });
const page = await browser.newPage({ viewport: { width: 1366, height: 870 } });
page.setDefaultTimeout(6500);
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
page.on("response", (r) => {
  if (r.status() >= 400 && r.status() !== 401)
    errors.push([new URL(r.url()).pathname, r.status()]);
});
const button = (name) => page.getByRole("button", { name, exact: true });
const click = (name) => button(name).click();
const field = (name) => page.getByLabel(name, { exact: true });
async function inspect(name) {
  console.log(name);
  if (name !== "login") {
    const label = await page
      .locator("nav button[aria-pressed=true]")
      .innerText();
    await expect(page.locator("h1")).toContainText(new RegExp(label, "i"));
  }
  await page.mouse.move(0, 0);
  await expect(page.locator("body")).not.toContainText(
    /activity unavailable|review unavailable|could not load|could not save/i,
  );
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth - innerWidth,
    ),
  ).toBeLessThanOrEqual(0);
  if (process.env.LIFEAPI_TEST_SCREENSHOTS)
    await page.screenshot({
      animations: "disabled",
      path: "../../.tools/" + name + ".png",
    });
}
try {
  await page.goto(origin);
  await field("Owner password").fill("invalid");
  await click("Sign in");
  await expect(page.locator("main [role=alert]")).toContainText("password");
  await field("Owner password").fill(password);
  await click("Sign in");
  await click("View devices");
  await expect(page.getByText("No paired devices yet.")).toBeVisible();
  await checkOverview(
    page,
    (await page.context().cookies()).find((c) => c.name === "lifeapi").value,
    origin + "/api/v1",
  );
  await field("Device").selectOption("");
  await click("Last 7 days");
  await expect(page.locator(".total")).toHaveText("2m 0s");
  await click("Today");
  await click("Refresh");
  await page.locator(".bars button").nth(11).click();
  await expect(page.locator(".chart")).toContainText("11:00");
  await expect(page.getByText("Time without overlaps")).toBeVisible();
  await inspect("overview");
  await page.getByText("Categories and app corrections").click();
  const form = page
    .locator(".attention form:has(input[name=category])")
    .first();
  await form.locator("input").fill("Passive consumption");
  await form.locator("button").click();
  await page
    .locator("summary")
    .filter({ hasText: "Consumption review · 1" })
    .click();
  await field("Minutes between reminders").fill("50");
  await page.locator("form:has(input[name=cooldown]) button").click();
  await expect(page.getByText("Saved.", { exact: true })).toBeVisible();
  for (const name of ["intentional", "unplanned", "clear"]) {
    await click(name);
    await expect(button(name)).toBeEnabled();
    if (name !== "clear")
      await expect(button(name)).toHaveAttribute("aria-pressed", "true");
  }
  await page.locator(".ranking button").first().click();
  await expect(page.locator("h1")).toHaveText("Timeline");
  const pending = page.waitForEvent("download");
  await click("Export");
  const exported = JSON.parse(
    readFileSync(await (await pending).path(), "utf8"),
  );
  expect(exported).toHaveLength(1);
  await click("Show all apps");
  await field("Search applications").fill("missing");
  await expect(button("Export")).toBeDisabled();
  await click("Show all apps");
  await expect(page.locator("article .row")).toHaveCount(2);
  await field("End date").fill("2001-01-01");
  await expect(page.locator("main [role=alert]")).toContainText("end date");
  await click("Goals");
  await page.getByText("Score weights").click();
  await field("Completion").fill("0");
  await click("Apply weights");
  await expect(page.getByRole("status")).toContainText("total 100");
  for (const label of ["Completion", "Focus", "Intent", "Recovery"])
    await field(label).fill("25");
  await click("Apply weights");
  await expect(page.getByRole("status")).toContainText("Saved");
  await field("Intention").fill("   ");
  await page.locator("[name=apps]").fill("firefox.exe");
  await click("Add plan");
  await expect(page.getByRole("status")).toContainText("Enter an intention");
  await field("Intention").fill("Read documentation");
  await inspect("goals");
  for (const kind of ["goal", "focus", "rest"]) {
    await page.getByLabel("Plan type").selectOption(kind);
    await field("Intention").fill("Weekend " + kind);
    if (kind !== "rest") await page.locator("[name=apps]").fill("firefox.exe");
    await click(kind === "focus" ? "Start focus" : "Add plan");
    await click("Mark complete");
    await click("Reopen");
    await click("Archive");
    await expect(button("Archive")).toHaveCount(0);
  }
  await click("Reports");
  for (const period of ["daily", "weekly", "monthly"]) {
    await page.locator("select[name=period]").selectOption(period);
    await expect(page.getByText("Limitations", { exact: true })).toHaveCount(0);
    await field("Question").fill("What was my focus time?");
    await click("Generate report");
    await expect(page.getByText("Limitations", { exact: true })).toBeVisible({
      timeout: 25000,
    });
  }
  await inspect("reports");
  await click("Overview");
  await click("Today");
  await expect(page.locator(".total")).toBeVisible();
  await page.setViewportSize({ width: 375, height: 812 });
  await page.evaluate(() => window.scrollTo(0, 0));
  await inspect("mobile");
  await click("Full timeline");
  await inspect("timeline");
  await click("Goals");
  await expect(page.getByLabel("Plan type")).toBeVisible();
  await inspect("mobile-goals");
  await click("Reports");
  await click("Generate report");
  await expect(page.getByText("Limitations", { exact: true })).toBeVisible({
    timeout: 25000,
  });
  await inspect("mobile-reports");
  await click("Devices");
  await inspect("devices");
  page.once("dialog", (dialog) => dialog.accept());
  await button("Revoke").first().click();
  await expect(button("Revoke")).toHaveCount(2);
  await click("Sign out");
  await expect(field("Owner password")).toBeVisible();
  await inspect("login");
  expect(errors).toEqual([]);
} catch (e) {
  console.error(
    errors,
    await page.locator("[role=status],[role=alert]").allTextContents(),
  );
  throw e;
} finally {
  await browser.close();
}
