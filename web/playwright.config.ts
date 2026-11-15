import { defineConfig, devices } from "@playwright/test";

import { API_URL, WEB_URL } from "./e2e/env";

// End-to-end tests against the local stack. Supabase runs on its own (`npm run db:start`);
// Playwright starts the API and the web for every run.
const CI = Boolean(process.env.CI);

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  forbidOnly: CI,
  retries: CI ? 1 : 0,
  reporter: CI ? [["github"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL: WEB_URL,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      command: `uv run fastapi run app/main.py --port ${new URL(API_URL).port || 8000}`,
      cwd: "../api",
      url: `${API_URL}/health`,
      env: { CORS_ALLOW_ORIGINS: WEB_URL },
      reuseExistingServer: !CI,
      timeout: 60_000,
    },
    {
      command: "npm run dev",
      url: WEB_URL,
      reuseExistingServer: !CI,
      timeout: 120_000,
    },
  ],
});
