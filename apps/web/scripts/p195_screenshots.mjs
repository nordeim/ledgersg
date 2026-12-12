/**
 * P195 screenshot capture (session 398).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate — the
 * backend must run the REMEDIATED tree: restart it before capturing).
 * The 2258-series continues the session-group numbering (session_398).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["2258_login_session398.png", "/login",
   "Login — the credential form (the standing P194 contract: the browser envelope carries access only)"],
  ["2259_dashboard_session398.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart"],
  ["2260_reports_session398.png", "/reports",
   "Reports — the GST F5 tab (the P193 overlap-guarded periods + the filed_late surface)"],
  ["2261_invoices_session398.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["2262_banking_session398.png", "/banking",
   "Banking — the payments + accounts (the P194/M-08 bank-detail step-up seam stands)"],
  ["2263_ledger_session398.png", "/ledger",
   "Journal — the posted entries"],
  ["2264_settings_session398.png", "/settings",
   "Settings — the profile + security cards (the P194 step-up family + the escalating lock ladder stand)"],
  ["2265_mobile_nav_session398.png", "/dashboard",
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
  await page.screenshot({ path: `${SHOTS}/2266_mobile_nav_open_session398.png`, fullPage: false });
  console.log("captured 2266_mobile_nav_open_session398.png — the open aside + overlay");
}

await browser.close();
console.log("P195 screenshot capture complete");
