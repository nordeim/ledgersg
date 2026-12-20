/**
 * P273 — the session's screenshot capture (the docs/screenshots family).
 * Runs against the LOCAL dev stack (backend :8000 + web :3000, the demo
 * substrate bootstrapped) and captures the wave's own surfaces: the
 * reports surface (the Wave B coverage dialog's full-vocabulary
 * declaration form — this wave's own remediated surface), the banking
 * surface, the settings + dashboard surfaces, and the mobile
 * navigation (the standing Tailwind v4 translate-transition probe at
 * the true 375×812 viewport — re-proving the no-bug posture).
 */
import { chromium } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

// P273: resolved from THIS script's own location (apps/web/scripts/) — never the CWD
// (the P265/P267 lesson: a CWD-relative OUT landed captures in apps/web/docs/screenshots)
const OUT = path.resolve(__dirname, "../../../docs/screenshots");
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
  await page.screenshot({ path: path.join(OUT, "p273_01_login_page.png"), fullPage: true });
  console.log("captured: login page");

  // 2 — the demo sign-in → the dashboard
  await page.getByLabel(/email/i).first().fill(EMAIL);
  await page.getByLabel(/password/i).first().fill(PASSWORD);
  await page.getByRole("button", { name: /sign in|log in/i }).first().click();
  await page.waitForURL(/dashboard/, { timeout: 30000 });
  await page.waitForLoadState("networkidle");
  await page.screenshot({ path: path.join(OUT, "p273_02_dashboard.png"), fullPage: true });
  console.log("captured: dashboard");

  // 3 — the banking surface
  await page.goto(`${BASE}/banking/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p273_03_banking.png"), fullPage: true });
  console.log("captured: banking");

  // 4 — the reports surface (the returns list the coverage dialog reads)
  await page.goto(`${BASE}/reports/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p273_04_reports.png"), fullPage: true });
  console.log("captured: reports");

  // 4b — the coverage dialog itself, with the P273 full-vocabulary
  // declaration form open (this wave's own remediated surface — the
  // direction/document-type/supply-type selects + the period-bounded
  // date input; the supply-type select moved to OUT_OF_SCOPE so the
  // exclusion-reason input rides the capture). The returns table
  // (and its Coverage actions) live under the GST F5 tab.
  try {
    await page.getByRole("tab", { name: /gst f5/i }).click({ timeout: 8000 });
    const coverageAction = page
      .getByRole("button", { name: /^Coverage$/ })
      .first();
    await coverageAction.click({ timeout: 8000 });
    await page.waitForTimeout(1200);
    try {
      await page
        .getByLabel(/Supply type/i)
        .selectOption("OUT_OF_SCOPE", { timeout: 5000 });
      await page.waitForTimeout(400);
    } catch {
      console.log("NOTE: the supply-type select flip missed — the form captures at its default");
    }
    await page.screenshot({ path: path.join(OUT, "p273_04b_coverage_dialog.png"), fullPage: true });
    console.log("captured: the coverage dialog (the full-vocabulary declaration form)");
  } catch {
    console.log("NOTE: the coverage action not reachable this run — the reports capture carries the surface");
  }

  // 5 — the settings surface
  await page.goto(`${BASE}/settings/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p273_05_settings.png"), fullPage: true });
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
  await mpage.screenshot({ path: path.join(OUT, "p273_06_mobile_dashboard.png"), fullPage: true });
  console.log("captured: mobile dashboard");
  const hamburger = mpage
    .getByRole("button", { name: /menu|navigation|open/i })
    .first();
  try {
    await hamburger.click({ timeout: 5000 });
    await mpage.waitForTimeout(900);
    await mpage.screenshot({ path: path.join(OUT, "p273_07_mobile_nav_drawer.png"), fullPage: true });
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
  console.log("P273 captures complete.");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
