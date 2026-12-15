/**
 * P223 screenshot capture (session 451).
 *
 * Drives the real frontend dev server (localhost:3000) as the demo
 * user, walks the P223-remediated surfaces (the settings page's
 * truthful IGDS label — the L01 fix's read surface — plus the
 * canonical repo surfaces), and saves PNG captures under
 * docs/screenshots/ following the repo convention.
 *
 * Run from apps/web with both dev servers up (the demo substrate):
 *   node scripts/p223_screenshots.mjs
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["2704_login_session451.png", "/login",
   "Login — the branded form"],
  ["2705_dashboard_session451.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart"],
  ["2706_invoices_session451.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["2707_invoice_form_session451.png", "/invoices/new",
   "Invoice form — the GST preview"],
  ["2708_ledger_session451.png", "/ledger",
   "Journal — the posted entries"],
  ["2709_settings_session451.png", "/settings",
   "Settings — the L01 truthful IGDS label surface"],
  ["2710_banking_session451.png", "/banking",
   "Banking — the accounts + payments"],
  ["2711_reports_session451.png", "/reports",
   "Reports — the GST F5 tab"],
];

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
await page.goto(`${WEB}/login`, { waitUntil: "networkidle" }).catch(() => {});
await page.getByLabel("Email").fill(EMAIL);
await page.getByLabel("Password").fill(PASSWORD);
await page.getByRole("button", { name: /sign in|log in/i }).click();
await page.waitForTimeout(2500);

for (const [file, path, comment] of targets) {
  await page.goto(`${WEB}${path}`, { waitUntil: "networkidle" }).catch(() => {});
  await page.waitForTimeout(900);
  await page.screenshot({ path: `${SHOTS}/${file}`, fullPage: false });
  console.log(`captured ${file} — ${comment}`);
}

// the 375px mobile-nav drawer pair (the standing owner ask): CLOSED then OPEN
await page.setViewportSize({ width: 375, height: 667 });
await page.goto(`${WEB}/dashboard`, { waitUntil: "networkidle" }).catch(() => {});
await page.waitForTimeout(900);
await page.screenshot({ path: `${SHOTS}/2712_mobile_nav_session451.png`, fullPage: false });
console.log("captured 2712_mobile_nav_session451.png — the 375px drawer CLOSED (the standing TailwindCSS v4 verdict surface)");

await page.getByRole("button", { name: /open navigation/i }).click();
await page.waitForTimeout(600);
await page.screenshot({ path: `${SHOTS}/2713_mobile_nav_open_session451.png`, fullPage: false });
console.log("captured 2713_mobile_nav_open_session451.png — the 375px drawer OPEN (the P23/FE-M1 translate contract)");

await browser.close();
console.log("P223 capture set complete: 2704-2713 (10 files)");
