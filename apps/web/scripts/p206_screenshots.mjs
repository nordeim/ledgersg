/**
 * P206 screenshot capture (session 413).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate — the
 * backend must run the REMEDIATED tree: restart it before capturing).
 * The 2312-series continues the session-group numbering (session_413,
 * following session 405's 2311 tail — the numbering is monotonic).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["2312_login_session413.png", "/login",
   "Login — the credential form (the standing browser envelope: access only)"],
  ["2313_dashboard_session413.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart (the remediated tree)"],
  ["2314_reports_session413.png", "/reports",
   "Reports — the GST F5 tab (the P206 file-seam refusal tree live)"],
  ["2315_invoices_session413.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["2316_banking_session413.png", "/banking",
   "Banking — the payments + accounts"],
  ["2317_ledger_session413.png", "/ledger",
   "Journal — the posted entries (the MANUAL-only create surface's own page)"],
  ["2318_settings_session413.png", "/settings",
   "Settings — the profile + security cards"],
  ["2319_mobile_nav_session413.png", "/dashboard",
   "Mobile nav — the 375px viewport (the standing verdict: NO TailwindCSS v4 bug, re-proven at the remediated tree)"],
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
  if (file.includes("mobile")) {
    await page.setViewportSize({ width: 375, height: 812 });
  } else {
    await page.setViewportSize({ width: 1440, height: 900 });
  }
  await page.goto(`${WEB}${path}`, { waitUntil: "networkidle" }).catch(() => {});
  await page.waitForTimeout(900);
  await page.screenshot({ path: `${SHOTS}/${file}`, fullPage: false });
  console.log(`captured ${file} — ${comment}`);
}

// the mobile nav OPEN state (the verdict's own surface)
await page.setViewportSize({ width: 375, height: 812 });
await page.goto(`${WEB}/dashboard`, { waitUntil: "networkidle" }).catch(() => {});
const toggle = page.getByRole("button", { name: /open navigation/i });
if (await toggle.isVisible().catch(() => false)) {
  await toggle.click();
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${SHOTS}/2320_mobile_nav_open_session413.png`, fullPage: false });
  console.log("captured 2320_mobile_nav_open_session413.png — the open aside + overlay (the P23/FE-M1 translate contract live)");
}

await browser.close();
console.log("P206 screenshot capture complete");
