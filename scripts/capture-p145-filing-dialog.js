#!/usr/bin/env node
// P145 session-300 sprint surface: the filing-confirmation dialog —
// the remediated one-click-FILED closure (audit 1's H-02/H-03). Login
// as the demo user, open /reports, click the GST F5 tab, click File on
// the COMPUTED return row, capture the open dialog (the period-lock +
// myTax transcription disclosure + the optional acknowledgement).
const path = require("path");
const { chromium } = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const FILE = path.join(OUT, "1512_filing_confirmation_dialog_session300.png");
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.on("pageerror", (e) => { console.error("[dialog-capture] page error:", e.message); });

  await page.goto(`${BASE}/login`);
  await page.getByLabel(/email/i).fill(EMAIL);
  await page.getByLabel(/password/i).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /gst f5/i }).click();

  // the COMPUTED row's File button (P145: gated to COMPUTED/REVIEWED,
  // opens the confirmation dialog instead of mutating)
  const fileButton = page.getByRole("button", { name: "File" }).first();
  await fileButton.waitFor({ state: "visible", timeout: 20000 });
  await fileButton.click();

  await page.getByText(/does not submit to IRAS/i).waitFor({ timeout: 10000 });
  await page.screenshot({ path: FILE, fullPage: true });
  console.log(`[dialog-capture] ${path.basename(FILE)} — the dialog open, the disclosure visible`);

  await browser.close();
})().catch((e) => { console.error("[dialog-capture] FAILED:", e.message); process.exit(1); });
