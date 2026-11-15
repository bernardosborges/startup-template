import { existsSync } from "node:fs";
import { join } from "node:path";

// The config and the tests read the same env as the web: `web/.env.local` locally, the job
// env in CI. Loading it here runs it before either reads a URL.
const envFile = join(__dirname, "..", ".env.local");
if (existsSync(envFile)) process.loadEnvFile(envFile);

// Where the servers Playwright starts listen. The web stays on :3000, the origin the API's
// CORS allows in `api/.env.example`; the API URL is the one the web calls in the browser.
export const WEB_URL = "http://localhost:3000";
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
