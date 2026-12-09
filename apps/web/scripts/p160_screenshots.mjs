/**
 * P160 screenshot capture (session 330).
 *
 * Drives the real frontend dev server (localhost:3000) as the demo
 * user, walks the P160-remediated surfaces (the reports banner with
 * the late-flag badge, the F5 boxes panel, plus the canonical repo
 * surfaces), and saves PNG captures under docs/screenshots/ following
 * the repo convention (<n>_<surface>_session<N>.png).
 *
 * Run from apps/web with both dev servers up (the demo substrate):
 *   node scripts/p160_screenshots.mjs
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  // [file, path, comment]
  ["1720_login_session330.png", "/login",
   "Login — the branded form (the passkey/MFA paths behind it carry the v1.2.44 select policies)"],
  ["1721_dashboard_session330.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart"],
  ["1722_reports_session330.png", "/reports",
   "Reports — the GST F5 tab (the filing_late banner + the whole-dollar filing_amounts + the warnings envelope)"],
  ["1723_invoices_session330.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["1724_invoice_form_session330.png", "/invoices/new",
   "Invoice form — the GST preview (the P152 parity engine)"],
  ["1725_ledger_session330.png", "/ledger",
   "Journal — the posted entries"],
  ["1726_settings_session330.png", "/settings",
   "Settings — the profile + security cards (the MFA/passkey surfaces)"],
  ["1727_mobile_nav_session330.png", "/dashboard",
   "Mobile nav — the 375px viewport (the P12/P13 contract; verdict #121: NO TailwindCSS v4 bug)"],
];

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
const page = await ctx.newPage();

// log in through the real UI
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

// the mobile nav OPEN state (the toggle exercise)
await page.setViewportSize({ width: 375, height: 812 });
await page.goto(`${WEB}/dashboard`, { waitUntil: "networkidle" }).catch(() => {});
const toggle = page.getByRole("button", { name: /open navigation/i });
if (await toggle.isVisible().catch(() => false)) {
  await toggle.click();
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${SHOTS}/1728_mobile_nav_open_session330.png`, fullPage: false });
  console.log("captured 1728_mobile_nav_open_session330.png — the open aside + overlay");
}

await browser.close();
console.log("P160 screenshot capture complete");
