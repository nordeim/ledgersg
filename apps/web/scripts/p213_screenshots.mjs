/**
 * P213 screenshot capture (session 426 — the unpinned-surface truth
 * wave: the poster's stat-tile family + the Hostinger skill's live
 * rows re-aimed + the standing gate).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate — the
 * backend must run the REMEDIATED tree).
 * The 2365-series continues the session-group numbering (session_426,
 * following session 424's 2364 tail — the numbering is monotonic).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["2365_login_session426.png", "/login",
   "Login — the credential form (the standing browser envelope: access only)"],
  ["2366_dashboard_session426.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart (the remediated tree: the unpinned-surface truth wave live — the corpus badge 5151 behind it)"],
  ["2367_settings_session426.png", "/settings",
   "Settings — the profile + security cards"],
  ["2368_security_session426.png", "/settings#security",
   "Settings security — the MFA/passkey cards (the surfaces whose P211 notifications ride the patched stack)"],
  ["2369_invoices_session426.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["2370_banking_session426.png", "/banking",
   "Banking — the payments + accounts"],
];

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
const page = await ctx.newPage();

await page.goto(`${WEB}/login`, { waitUntil: "networkidle" });
await page.locator("input[type='email']").fill(EMAIL);
await page.locator("input[type='password']").fill(PASSWORD);
await page.getByRole("button", { name: /sign in/i }).click();
await page.waitForURL(/dashboard/, { timeout: 30000 });
await page.waitForTimeout(800);

for (const [file, path, comment] of targets) {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(`${WEB}${path}`, { waitUntil: "networkidle" }).catch(() => {});
  await page.waitForTimeout(900);
  await page.screenshot({ path: `${SHOTS}/${file}`, fullPage: false });
  console.log(`captured ${file} — ${comment}`);
}

// the 375px mobile-nav drawer pair (the standing owner ask): CLOSED then OPEN
await page.setViewportSize({ width: 375, height: 667 });
await page.goto(`${WEB}/dashboard`, { waitUntil: "networkidle" }).catch(() => {});
await page.waitForTimeout(900);
await page.screenshot({ path: `${SHOTS}/2371_mobile_nav_session426.png`, fullPage: false });
console.log("captured 2371_mobile_nav_session426.png — the 375px drawer CLOSED (the standing TailwindCSS v4 verdict surface)");

await page.getByRole("button", { name: /open navigation/i }).click();
await page.waitForTimeout(600);
await page.screenshot({ path: `${SHOTS}/2372_mobile_nav_open_session426.png`, fullPage: false });
console.log("captured 2372_mobile_nav_open_session426.png — the 375px drawer OPEN (the P23/FE-M1 translate contract)");

await browser.close();
console.log("P213 capture set complete: 2365-2372 (8 files)");
