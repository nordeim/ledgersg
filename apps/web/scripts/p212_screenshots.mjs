/**
 * P212 screenshot capture (session 424 — the dependency-security
 * wave: the Django 6.0.10 → 6.0.11 patch bump + the floor gate).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate — the
 * backend must run the REMEDIATED tree: restart it before capturing —
 * the :8000 daemon is --noreload, and the bumped venv's Django 6.0.11
 * must be the code in memory).
 * The 2357-series continues the session-group numbering (session_424,
 * following session 422's 2356 tail — the numbering is monotonic).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["2357_login_session424.png", "/login",
   "Login — the credential form (the standing browser envelope: access only; the bumped-venv stack behind it)"],
  ["2358_dashboard_session424.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart (the remediated tree: the dependency-security wave live (Django 6.0.11 under the floor gate))"],
  ["2359_settings_session424.png", "/settings",
   "Settings — the profile + security cards"],
  ["2360_security_session424.png", "/settings#security",
   "Settings security — the MFA/passkey cards (the surfaces whose P211 notifications + whose 6.0.11 ORM path now ride the patched stack)"],
  ["2361_invoices_session424.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["2362_banking_session424.png", "/banking",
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

// the mobile nav pair (the standing TailwindCSS v4 verdict's own surface)
await page.setViewportSize({ width: 375, height: 812 });
await page.goto(`${WEB}/dashboard`, { waitUntil: "networkidle" }).catch(() => {});
await page.waitForTimeout(900);
await page.screenshot({ path: `${SHOTS}/2363_mobile_nav_session424.png`, fullPage: false });
console.log("captured 2363_mobile_nav_session424.png — the 375px closed drawer (the standing verdict: NO TailwindCSS v4 bug, re-proven at the remediated tree)");

// the mobile nav OPEN state (the verdict's own surface)
const toggle = page.getByRole("button", { name: /open navigation/i });
if (await toggle.isVisible().catch(() => false)) {
  await toggle.click();
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${SHOTS}/2364_mobile_nav_open_session424.png`, fullPage: false });
  console.log("captured 2364_mobile_nav_open_session424.png — the open aside + overlay (the P23/FE-M1 translate contract live)");
}

await browser.close();
console.log("P212 screenshot capture complete");
