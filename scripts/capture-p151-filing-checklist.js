#!/usr/bin/env node
// P151 session-312 sprint surface: the filing checklist dialog — the
// P145 filing-confirmation dialog with the new three-step checklist
// (transcribe → confirm → the receipt disclosure) on a REVIEWED row.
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
  "1608_filing_checklist_dialog_session312.png"
);
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  page.on("pageerror", (e) => { console.error("[checklist-capture] page error:", e.message); });

  await page.goto(`${BASE}/login`);
  await page.getByLabel(/email/i).fill(EMAIL);
  await page.getByLabel(/password/i).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /gst f5/i }).click();
  await page.waitForTimeout(1500);

  // a COMPUTED or REVIEWED row offers File (the demo book has one)
  // an ENABLED File button (a COMPUTED or REVIEWED row — the demo
  // book's DRAFT rows render the disabled shape)
  const fileButton = page
    .locator("button:not([disabled])")
    .filter({ hasText: "File" })
    .first();
  await fileButton.waitFor({ state: "visible", timeout: 20000 });
  await fileButton.click();

  // the checklist dialog
  const dialog = page.getByRole("dialog");
  await dialog.waitFor({ state: "visible", timeout: 10000 });
  await page.waitForTimeout(400);

  await page.screenshot({ path: OUT, fullPage: false });
  console.log(`[checklist-capture] ${path.basename(OUT)} — the filing checklist dialog captured`);
  await browser.close();
})().catch((e) => { console.error("[checklist-capture] FAILED:", e.message); process.exit(1); });
