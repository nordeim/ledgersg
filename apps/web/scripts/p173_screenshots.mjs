/**
 * P173 screenshot capture (session 355).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate).
 * The 1880-series continues the session-group numbering (session_355).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["1880_login_session355.png", "/login",
   "Login — the MFA step (the P161 validity copy + the single-use rider)"],
  ["1881_dashboard_session355.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart"],
  ["1882_reports_session355.png", "/reports",
   "Reports — the GST F5 tab (the sid-repaired pay flow's own surface)"],
  ["1883_invoices_session355.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["1884_invoice_form_session355.png", "/invoices/new",
   "Invoice form — the GST preview (the P152 parity engine)"],
  ["1885_ledger_session355.png", "/ledger",
   "Journal — the posted entries"],
  ["1886_settings_session355.png", "/settings",
   "Settings — the profile + security cards (the MFA/passkey surfaces)"],
  ["1887_mobile_nav_session355.png", "/dashboard",
   "Mobile nav — the 375px viewport (verdict #139: NO TailwindCSS v4 bug)"],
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
  await page.screenshot({ path: `${SHOTS}/1888_mobile_nav_open_session355.png`, fullPage: false });
  console.log("captured 1888_mobile_nav_open_session355.png — the open aside + overlay");
}

await browser.close();
console.log("P173 screenshot capture complete");
