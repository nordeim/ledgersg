/**
 * P193 screenshot capture (session 395).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate — the
 * backend must run the REMEDIATED tree: restart it before capturing).
 * The 2240-series continues the session-group numbering (session_395).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["2240_login_session395.png", "/login",
   "Login — the credential form (P193/H-01: method=post — the no-JS password-in-URL leak closed)"],
  ["2241_dashboard_session395.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart"],
  ["2242_reports_session395.png", "/reports",
   "Reports — the GST F5 tab (P193: the overlap-guarded periods; the filed_late surface)"],
  ["2243_invoices_session395.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["2244_banking_session395.png", "/banking",
   "Banking — the payments + accounts"],
  ["2245_ledger_session395.png", "/ledger",
   "Journal — the posted entries"],
  ["2246_settings_session395.png", "/settings",
   "Settings — the profile + security cards (the MFA/passkey surfaces)"],
  ["2247_mobile_nav_session395.png", "/dashboard",
   "Mobile nav — the 375px viewport (verdict #171: NO TailwindCSS v4 bug)"],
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
  await page.screenshot({ path: `${SHOTS}/2248_mobile_nav_open_session395.png`, fullPage: false });
  console.log("captured 2248_mobile_nav_open_session395.png — the open aside + overlay");
}

await browser.close();
console.log("P193 screenshot capture complete");
