/**
 * P264 — the session's screenshot capture (the docs/screenshots family).
 * Runs against the LOCAL dev stack (backend :8000 + web :3000, the demo
 * substrate bootstrapped) and captures the wave's own surfaces: the
 * settings page (the render-time server-value mirror — the Wave G
 * react-hooks v6 alignment), the banking statement-import surface (the
 * Wave D import identity), the invoices + reports surfaces (the
 * Wave B coverage semantics ride the reports dialog), and the mobile
 * navigation (the standing Tailwind v4 translate-transition family).
 */
import { chromium } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

const OUT = path.resolve("docs/screenshots");
const BASE = process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000";
const EMAIL = process.env.E2E_DEMO_EMAIL || "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD || "demo1234pass";

async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const page = await ctx.newPage();

  // 1 — the branded login page
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p264_01_login_page.png"), fullPage: true });
  console.log("captured: login page");

  // 2 — the demo sign-in → the dashboard
  await page.getByLabel(/email/i).first().fill(EMAIL);
  await page.getByLabel(/password/i).first().fill(PASSWORD);
  await page.getByRole("button", { name: /sign in|log in/i }).first().click();
  await page.waitForURL(/dashboard/, { timeout: 30000 });
  await page.waitForLoadState("networkidle");
  await page.screenshot({ path: path.join(OUT, "p264_02_dashboard.png"), fullPage: true });
  console.log("captured: dashboard");

  // 3 — the banking surface (the Wave D import identity + the exact
  // reconcile contract's home)
  await page.goto(`${BASE}/banking/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p264_03_banking.png"), fullPage: true });
  console.log("captured: banking");

  // 4 — the reports surface (the coverage ledger + the settlement
  // cash arm's dialogs ride this page)
  await page.goto(`${BASE}/reports/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p264_04_reports.png"), fullPage: true });
  console.log("captured: reports");

  // 5 — the settings surface (the render-time GST registration mirror —
  // the Wave G restructure)
  await page.goto(`${BASE}/settings/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p264_05_settings.png"), fullPage: true });
  console.log("captured: settings");

  // 6 — the mobile navigation (the standing Tailwind v4
  // translate-transition probe at the true 375×812 viewport)
  const mobile = await ctx.browser()!.newContext({
    viewport: { width: 375, height: 812 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const mpage = await mobile.newPage();
  await mpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await mpage.getByLabel(/email/i).first().fill(EMAIL);
  await mpage.getByLabel(/password/i).first().fill(PASSWORD);
  await mpage.getByRole("button", { name: /sign in|log in/i }).first().click();
  await mpage.waitForURL(/dashboard/, { timeout: 30000 });
  await mpage.waitForLoadState("networkidle");
  await mpage.screenshot({ path: path.join(OUT, "p264_06_mobile_dashboard.png"), fullPage: true });
  console.log("captured: mobile dashboard");
  const hamburger = mpage
    .getByRole("button", { name: /menu|navigation|open/i })
    .first();
  try {
    await hamburger.click({ timeout: 5000 });
    await mpage.waitForTimeout(900);
    await mpage.screenshot({ path: path.join(OUT, "p264_07_mobile_nav_drawer.png"), fullPage: true });
    console.log("captured: mobile nav drawer");
    const transitionProp = await mpage.evaluate(() => {
      const el = document.querySelector("aside");
      return el ? getComputedStyle(el).transitionProperty : "none";
    });
    console.log(`the mobile nav transition-property: ${transitionProp}`);
    const hasTranslate = /translate/.test(transitionProp);
    console.log(`the Tailwind v4 translate family intact: ${hasTranslate}`);
  } catch {
    console.log("NOTE: the drawer trigger selector missed — see the p263 capture for the probe");
  }

  await browser.close();
  console.log("P264 captures complete.");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
