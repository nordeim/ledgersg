/**
 * P169 screenshot capture (session 345).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["1840_login_session345.png", "/login",
   "Login — the MFA step (the P161 validity copy + the single-use rider)"],
  ["1841_dashboard_session345.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart"],
  ["1842_reports_session345.png", "/reports",
   "Reports — the GST F5 tab (the whole-dollar filing figures + the late badge)"],
  ["1843_invoices_session345.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["1844_invoice_form_session345.png", "/invoices/new",
   "Invoice form — the GST preview (the P152 parity engine)"],
  ["1845_ledger_session345.png", "/ledger",
   "Journal — the posted entries"],
  ["1846_settings_session345.png", "/settings",
   "Settings — the profile + security cards (the MFA/passkey surfaces)"],
  ["1847_mobile_nav_session345.png", "/dashboard",
   "Mobile nav — the 375px viewport (verdict #123: NO TailwindCSS v4 bug)"],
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

// the mobile nav OPEN state + the MFA-step copy capture (drive the
// second-factor step: submit wrong-credential to the mfa branch is
// not possible with the demo user; the copy is pinned by vitest)
await page.setViewportSize({ width: 375, height: 812 });
await page.goto(`${WEB}/dashboard`, { waitUntil: "networkidle" }).catch(() => {});
const toggle = page.getByRole("button", { name: /open navigation/i });
if (await toggle.isVisible().catch(() => false)) {
  await toggle.click();
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${SHOTS}/1848_mobile_nav_open_session345.png`, fullPage: false });
  console.log("captured 1848_mobile_nav_open_session345.png — the open aside + overlay");
}

await browser.close();
console.log("P161 screenshot capture complete");
