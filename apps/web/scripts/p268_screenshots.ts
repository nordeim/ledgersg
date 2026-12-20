/**
 * P268 — the session's screenshot capture (the docs/screenshots family).
 * Runs against the LOCAL dev stack (backend :8000 + web :3000, the demo
 * substrate bootstrapped) and captures the wave's own surfaces: the
 * reports surface (the Wave C p198 deterministic-settle redesign's
 * pagination rows ride the returns list), the banking surface, the
 * settings + dashboard surfaces (the corpus-claim honesty build), and
 * the mobile navigation (the standing Tailwind v4 translate-transition
 * probe at the true 375×812 viewport — re-proving the no-bug posture).
 */
import { chromium } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

// P268: resolved from THIS script's own location (apps/web/scripts/) — never the CWD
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
  await page.screenshot({ path: path.join(OUT, "p268_01_login_page.png"), fullPage: true });
  console.log("captured: login page");

  // 2 — the demo sign-in → the dashboard
  await page.getByLabel(/email/i).first().fill(EMAIL);
  await page.getByLabel(/password/i).first().fill(PASSWORD);
  await page.getByRole("button", { name: /sign in|log in/i }).first().click();
  await page.waitForURL(/dashboard/, { timeout: 30000 });
  await page.waitForLoadState("networkidle");
  await page.screenshot({ path: path.join(OUT, "p268_02_dashboard.png"), fullPage: true });
  console.log("captured: dashboard");

  // 3 — the banking surface (the settlement cash arm — the
  // F7-family settlement evidence's home)
  await page.goto(`${BASE}/banking/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p268_03_banking.png"), fullPage: true });
  console.log("captured: banking");

  // 4 — the reports surface (the Wave A coverage staleness read's
  // family surface — the returns list)
  await page.goto(`${BASE}/reports/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p268_04_reports.png"), fullPage: true });
  console.log("captured: reports");

  // 5 — the settings surface (the corpus-claim honesty build's
  // registration mirror)
  await page.goto(`${BASE}/settings/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p268_05_settings.png"), fullPage: true });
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
  await mpage.screenshot({ path: path.join(OUT, "p268_06_mobile_dashboard.png"), fullPage: true });
  console.log("captured: mobile dashboard");
  const hamburger = mpage
    .getByRole("button", { name: /menu|navigation|open/i })
    .first();
  try {
    await hamburger.click({ timeout: 5000 });
    await mpage.waitForTimeout(900);
    await mpage.screenshot({ path: path.join(OUT, "p268_07_mobile_nav_drawer.png"), fullPage: true });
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
  console.log("P268 captures complete.");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
