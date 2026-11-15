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
  // `next dev` compiles each route on its first request: too many workers at once outrun it
  // and time out. CI runs `next start`, which serves a finished build.
  workers: CI ? 4 : 2,
  reporter: CI ? [["github"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL: WEB_URL,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  // Never reuse a running server: it could be stale (old code, other env). A run fails fast
  // if :3000 or :8000 is taken, so stop your dev servers first.
  webServer: [
    {
      command: `uv run fastapi run app/main.py --port ${new URL(API_URL).port || 8000}`,
      cwd: "../api",
      url: `${API_URL}/health`,
      env: { CORS_ALLOW_ORIGINS: WEB_URL },
      reuseExistingServer: false,
      timeout: 60_000,
    },
    {
      // CI builds first and tests the production server, as the Next.js testing guide advises
      command: CI ? "npm run start" : "npm run dev",
      url: WEB_URL,
      reuseExistingServer: false,
      timeout: 120_000,
    },
  ],
});
