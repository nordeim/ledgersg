/**
 * P194 screenshot capture (session 397).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate — the
 * backend must run the REMEDIATED tree: restart it before capturing).
 * The 2249-series continues the session-group numbering (session_397).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["2249_login_session397.png", "/login",
   "Login — the credential form (P194/H-05: the browser envelope carries access only — the refresh secret never renders in JS)"],
  ["2250_dashboard_session397.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart"],
  ["2251_reports_session397.png", "/reports",
   "Reports — the GST F5 tab (P193: the overlap-guarded periods; the filed_late surface)"],
  ["2252_invoices_session397.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["2253_banking_session397.png", "/banking",
   "Banking — the payments + accounts (P194/M-08: the bank-detail PATCH joins the step-up family)"],
  ["2254_ledger_session397.png", "/ledger",
   "Journal — the posted entries"],
  ["2255_settings_session397.png", "/settings",
   "Settings — the profile + security cards (P194/M-08: the passkey removal + the GST subset join the step-up family; M-3: the escalating lock ladder)"],
  ["2256_mobile_nav_session397.png", "/dashboard",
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
  await page.screenshot({ path: `${SHOTS}/2257_mobile_nav_open_session397.png`, fullPage: false });
  console.log("captured 2257_mobile_nav_open_session397.png — the open aside + overlay");
}

await browser.close();
console.log("P194 screenshot capture complete");
