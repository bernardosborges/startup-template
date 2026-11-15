import { expect, test } from "@playwright/test";

import { API_URL } from "./env";

// Holds for any project born from the template: the home page renders, and a browser on the
// web's origin can call the API (so the API is up and its CORS allows the web).
test("the home page loads and the web reaches the API", async ({ page }) => {
  const response = await page.goto("/");
  expect(response?.ok()).toBe(true);
  await expect(page.locator("body")).toBeVisible();

  // Nothing on the page calls the API yet, so call /health from the page itself
  const health = await page.evaluate(async (url) => {
    const res = await fetch(`${url}/health`);
    return { status: res.status, body: (await res.json()) as unknown };
  }, API_URL);
  expect(health).toEqual({ status: 200, body: { status: "ok" } });
});
