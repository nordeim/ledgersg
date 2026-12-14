/**
 * P208 screenshot capture (session 416 — the filing-seam four-eyes wave).
 *
 * The canonical surfaces, the repo convention (<n>_<surface>_session<N>.png).
 * Run from apps/web with both dev servers up (the demo substrate — the
 * backend must run the REMEDIATED tree: restart it before capturing —
 * the :8000 daemon is --noreload).
 * The 2321-series continues the session-group numbering (session_416,
 * following session 414's 2329 tail — the numbering is monotonic).
 */
import { chromium } from "playwright";

const WEB = "http://localhost:3000";
const SHOTS = "../../docs/screenshots";
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

const targets = [
  ["2330_login_session416.png", "/login",
   "Login — the credential form (the standing browser envelope: access only)"],
  ["2331_dashboard_session416.png", "/dashboard",
   "Dashboard — the GST truth cards + the revenue chart (the remediated tree: the four-eyes wave live (the policy registry + the filing gates))"],
  ["2332_reports_session416.png", "/reports",
   "Reports — the GST F5 tab (the remediated filing surfaces)"],
  ["2333_invoices_session416.png", "/invoices",
   "Documents — the approved invoice rows"],
  ["2334_banking_session416.png", "/banking",
   "Banking — the payments + accounts"],
  ["2335_ledger_session416.png", "/ledger",
   "Journal — the posted entries (the MANUAL-only create surface's own page)"],
  ["2336_settings_session416.png", "/settings",
   "Settings — the profile + security cards (the IGDS approval seam's own step-up page — the flag rides the API settings PATCH)"],
  ["2337_mobile_nav_session416.png", "/dashboard",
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
  await page.screenshot({ path: `${SHOTS}/2338_mobile_nav_open_session416.png`, fullPage: false });
  console.log("captured 2338_mobile_nav_open_session416.png — the open aside + overlay (the P23/FE-M1 translate contract live)");
}

await browser.close();
console.log("P207 screenshot capture complete");
