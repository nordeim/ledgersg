#!/usr/bin/env node
// P146 session-302 sprint surface: the whole-dollar filing presentation —
// the filer-facing F5 panel now renders filing_amounts (Box 4 included,
// cents dropped toward zero) with the IRAS caption. Login as the demo
// user, open /reports, click the GST F5 tab, open the computed return's
// boxes panel, capture.
const path = require("path");
const { chromium } = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const FILE = path.join(OUT, "1528_whole_dollar_filing_panel_session302.png");
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.on("pageerror", (e) => { console.error("[panel-capture] page error:", e.message); });

  await page.goto(`${BASE}/login`);
  await page.getByLabel(/email/i).fill(EMAIL);
  await page.getByLabel(/password/i).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /gst f5/i }).click();

  // open the computed return's boxes panel (the F5BoxesPanel)
  const viewBoxes = page.getByRole("button", { name: /view boxes/i }).first();
  await viewBoxes.waitFor({ state: "visible", timeout: 20000 });
  await viewBoxes.click();

  // the whole-dollar caption is the P146 marker
  await page
    .getByText(/whole dollars — the iras filing presentation/i)
    .waitFor({ timeout: 10000 });
  await page.screenshot({ path: FILE, fullPage: true });
  console.log(`[panel-capture] ${path.basename(FILE)} — the filing presentation rendered`);
  await browser.close();
})().catch((e) => { console.error("[panel-capture] FAILED:", e.message); process.exit(1); });
