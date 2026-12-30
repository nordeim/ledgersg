/**
 * P333 screenshots — the dev server running the P333 tree (session 671).
 *
 * Run from apps/web with the backend (:8000) + web (:3000) dev servers up:
 *   PLAYWRIGHT_BASE_URL=http://127.0.0.1:3000 npx tsx scripts/p333_screenshots.ts
 * (or: node --experimental-strip-types). Each capture waits for its own
 * readiness signal so a slow dev compile never captures the previous page
 * (the P332 lesson: three "desktop" captures that were the login page).
 */
import { chromium } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

const OUT = path.resolve(__dirname, "../../../docs/screenshots");
const BASE = process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000";
const EMAIL = process.env.E2E_DEMO_EMAIL || "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD || "demo1234pass";

async function login(page: import("@playwright/test").Page): Promise<void> {
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.getByLabel(/email/i).first().fill(EMAIL);
  await page.getByLabel(/password/i).first().fill(PASSWORD);
  await page.getByRole("button", { name: /sign in|log in/i }).first().click();
  await page.waitForURL(/dashboard/, { timeout: 60_000 });
  await page.waitForLoadState("networkidle");
}

async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const desktop = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const page = await desktop.newPage();

  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p333_login_desktop.png"), fullPage: true });
  console.log("captured: login");

  await login(page);
  await page.getByRole("heading").first().waitFor({ timeout: 30_000 });
  await page.screenshot({ path: path.join(OUT, "p333_dashboard_desktop.png"), fullPage: true });
  console.log("captured: dashboard");

  await page.goto(`${BASE}/invoices/`, { waitUntil: "networkidle" });
  await page.waitForTimeout(800);
  await page.screenshot({ path: path.join(OUT, "p333_invoices_desktop.png"), fullPage: true });
  console.log("captured: invoices");

  await page.goto(`${BASE}/reports/`, { waitUntil: "networkidle" });
  await page.getByRole("tab", { name: /gst f5/i }).click({ timeout: 15_000 });
  await page.waitForTimeout(1200);
  await page.screenshot({ path: path.join(OUT, "p333_reports_f5_desktop.png"), fullPage: true });
  console.log("captured: reports (GST F5)");

  await page.goto(`${BASE}/settings/`, { waitUntil: "networkidle" });
  await page.waitForTimeout(800);
  await page.screenshot({ path: path.join(OUT, "p333_settings_desktop.png"), fullPage: true });
  console.log("captured: settings");

  const mobile = await browser.newContext({
    viewport: { width: 375, height: 812 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const mpage = await mobile.newPage();
  await login(mpage);
  await mpage.screenshot({ path: path.join(OUT, "p333_mobile_dashboard.png"), fullPage: false });
  console.log("captured: mobile dashboard (drawer closed)");
  const toggle = mpage.locator("header button[aria-controls], header button[aria-label]").first();
  await toggle.click({ timeout: 10_000 });
  await mpage.waitForTimeout(700);
  const asideVisible = await mpage.evaluate(() => {
    const el = document.querySelector("aside");
    return el ? getComputedStyle(el).visibility : "missing";
  });
  await mpage.screenshot({ path: path.join(OUT, "p333_mobile_nav_open.png"), fullPage: false });
  console.log(`captured: mobile nav open (aside visibility=${asideVisible})`);

  await browser.close();
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
