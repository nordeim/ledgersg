/**
 * P200 screenshot capture (session 405).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up. The 2294-series continues
 * the session-group numbering (session_405).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["2303_login_session405.png", "/login",
   "Login — the credential form (the standing P194 contract)"],
  ["2304_dashboard_session405.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart"],
  ["2305_reports_session405.png", "/reports",
   "Reports — the GST F5 tab (the P198 pager + the P199 RC/OVR regime note stand)"],
  ["2306_invoices_session405.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["2307_banking_session405.png", "/banking",
   "Banking — the payments + accounts"],
  ["2308_ledger_session405.png", "/ledger",
   "Journal — the posted entries"],
  ["2309_settings_session405.png", "/settings",
   "Settings — the profile + security cards"],
  ["2310_mobile_nav_session405.png", "/dashboard",
   "Mobile nav — the 375px viewport (the standing verdict: NO TailwindCSS v4 bug)"],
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
  await page.screenshot({ path: `${SHOTS}/2311_mobile_nav_open_session405.png`, fullPage: false });
  console.log("captured 2311_mobile_nav_open_session405.png — the open aside + overlay");
}

await browser.close();
console.log("P200 screenshot capture complete");
