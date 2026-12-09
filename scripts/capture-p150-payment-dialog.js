#!/usr/bin/env node
// P150 session-310 sprint surface: the payment dialog on the reports
// page — the P149 payment API's first web surface (the FILED row's
// "Record payment" panel open, the amount defaulted from the return's
// net GST, the mandatory reference).
const path = require("path");
const { chromium } = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";
const OUT = path.join(
  __dirname,
  "..",
  "docs",
  "screenshots",
  "1592_gst_payment_dialog_session310.png"
);
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  page.on("pageerror", (e) => { console.error("[pay-capture] page error:", e.message); });

  await page.goto(`${BASE}/login`);
  await page.getByLabel(/email/i).fill(EMAIL);
  await page.getByLabel(/password/i).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });

  // the GST tab (the as-at year's returns)
  await page.getByRole("tab", { name: /gst f5/i }).click();
  await page.waitForTimeout(1500);

  // the FILED row's Record payment (an unpaid FILED return of the
  // canonical demo state)
  const payButton = page.getByRole("button", { name: /record payment/i }).first();
  await payButton.waitFor({ state: "visible", timeout: 20000 });
  await payButton.click();

  // the dialog with its defaults (the amount from the return's net
  // GST), then the reference — the actionable panel state
  const dialog = page.getByRole("dialog");
  await dialog.waitFor({ state: "visible", timeout: 10000 });
  await dialog.locator("#payment-amount").waitFor({ timeout: 10000 });
  await dialog.locator("#payment-reference").fill("GIRO-2026-06");
  await page.waitForTimeout(400);

  await page.screenshot({ path: OUT, fullPage: false });
  console.log(
    `[pay-capture] ${path.basename(OUT)} — the payment dialog captured`
  );
  await browser.close();
})().catch((e) => { console.error("[pay-capture] FAILED:", e.message); process.exit(1); });
