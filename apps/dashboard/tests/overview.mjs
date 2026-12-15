import { expect } from "@playwright/test";
import { randomUUID } from "node:crypto";
export async function checkOverview(
  page,
  token,
  base = process.env.LIFEAPI_API_URL,
) {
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
