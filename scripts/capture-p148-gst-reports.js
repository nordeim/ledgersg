#!/usr/bin/env node
// P148 session-306 sprint surface: the GST reports page — the aligned
// statutory computation's user-facing surface (the twin's parity is
// proven by the suite; the page is where the same numbers meet the
// filer).
const path = require("path");
const { chromium } = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const FILE = path.join(OUT, "1560_gst_reports_twin_aligned_session306.png");
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.on("pageerror", (e) => { console.error("[gst-capture] page error:", e.message); });

  await page.goto(`${BASE}/login`);
  await page.getByLabel(/email/i).fill(EMAIL);
  await page.getByLabel(/password/i).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  // the GST return surface settles (the returns list + the generate panel)
  await page.waitForTimeout(1500);

  await page.screenshot({ path: FILE, fullPage: true });
  console.log(`[gst-capture] ${path.basename(FILE)} — the GST reports surface captured`);
  await browser.close();
})().catch((e) => { console.error("[gst-capture] FAILED:", e.message); process.exit(1); });
