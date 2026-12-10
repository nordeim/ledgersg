/**
 * P172 screenshot capture (session 353).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate).
 * The 1870-series continues the session-group numbering (session_353).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["1870_login_session353.png", "/login",
   "Login — the MFA step (the P161 validity copy + the single-use rider)"],
  ["1871_dashboard_session353.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart"],
  ["1872_reports_session353.png", "/reports",
   "Reports — the GST F5 tab (the whole-dollar filing figures + the late badge)"],
  ["1873_invoices_session353.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["1874_invoice_form_session353.png", "/invoices/new",
   "Invoice form — the GST preview (the P152 parity engine)"],
  ["1875_ledger_session353.png", "/ledger",
   "Journal — the posted entries"],
  ["1876_settings_session353.png", "/settings",
   "Settings — the profile + security cards (the MFA/passkey surfaces)"],
  ["1877_mobile_nav_session353.png", "/dashboard",
   "Mobile nav — the 375px viewport (verdict #138: NO TailwindCSS v4 bug)"],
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
  await page.screenshot({ path: `${SHOTS}/1878_mobile_nav_open_session353.png`, fullPage: false });
  console.log("captured 1878_mobile_nav_open_session353.png — the open aside + overlay");
}

await browser.close();
console.log("P172 screenshot capture complete");
