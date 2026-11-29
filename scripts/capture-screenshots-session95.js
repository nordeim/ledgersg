// Session-95 screenshot capture — the P47 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/328-335_*_session95.png).
// P47 headline: the AR-reconciliation truth — the credit-note netting
// (the aged AR/AP + the dashboard's outstanding figures net the approved
// credit notes' unapplied amounts against their original invoices —
// provable by scripts/p47-probe-ar-reconciliation.js) + the deposit-based
// payment posting (an unallocated payment's remainder posts to 2510
// Deposits Received, never the AR control account).
// The captures: the aged AR tab (netted), the dashboard (the mirrored
// outstanding), the trial balance (the ledger basis), the receive-payment
// dialog (the posting's money-flow surface), the payments list, the
// invoices list, the credit-notes list, the mobile nav open.
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

function httpJson(pathname, method, body, token) {
  const http = require("http");
  const payload = body ? JSON.stringify(body) : null;
  return new Promise((resolve, reject) => {
    const headers = { "Content-Type": "application/json" };
    if (payload) headers["Content-Length"] = Buffer.byteLength(payload);
    if (token) headers["Authorization"] = "Bearer " + token;
    const req = http.request(
      { host: "127.0.0.1", port: 8000, path: pathname, method, headers },
      (res) => {
        let data = "";
        res.on("data", (c) => (data += c));
        res.on("end", () => {
          try { resolve({ status: res.statusCode, body: JSON.parse(data) }); }
          catch (e) { resolve({ status: res.statusCode, body: data }); }
        });
      }
    );
    req.on("error", reject);
    if (payload) req.write(payload);
    req.end();
  });
}

(async () => {
  // The reconciliation truths the captures pin (the probe's own numbers)
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const today = new Date().toISOString().slice(0, 10);
  const aged = await httpJson(
    `/api/v1/${orgId}/reports/aged/?type=receivables&as_at=${today}`,
    "GET", null, token
  );
  const agedTotal = parseFloat(aged.body.totals.outstanding_total).toFixed(2);
  const metrics = await httpJson(
    `/api/v1/${orgId}/reports/dashboard/metrics/`, "GET", null, token
  );
  const outstanding = metrics.body.outstanding_receivables
    .replace("SGD ", "")
    .replace(/,/g, "");
  if (outstanding !== agedTotal) {
    throw new Error(
      `the mirrored surfaces disagree before the captures: ${outstanding} vs ${agedTotal}`
    );
  }
  console.log(`[substrate] aged AR total = dashboard outstanding = ${agedTotal}`);

  const browser = await chromium.launch();
  const hashes = new Set();

  async function shoot(page, name, truths) {
    // DOM-truth assertions per surface (the repo convention)
    const bodyText = (await page.textContent("body")) || "";
    for (const [re, should] of truths) {
      const has = re.test(bodyText);
      if (has !== should) {
        throw new Error(
          `DOM truth failed for ${name}: /${re.source}/ expected=${should} got=${has}`
        );
      }
    }
    const file = path.join(OUT, `${name}.png`);
    await page.screenshot({ path: file, fullPage: false });
    const md5 = crypto.createHash("md5").update(fs.readFileSync(file)).digest("hex");
    if (hashes.has(md5)) throw new Error(`duplicate capture: ${name}`);
    hashes.add(md5);
    console.log(`[capture] ${name} — truths OK, md5 ${md5.slice(0, 8)}`);
  }

  // Login (a session on a desktop viewport)
  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const page = await context.newPage();
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.fill('input[name="email"]', "demo@ledgersg.sg");
  await page.fill('input[name="password"]', "demo1234pass");
  await page.click('button[type="submit"]');
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });

  // 329 first (we are on the dashboard): the mirrored outstanding (the
  // UI renders the en-SG thousands separator — 15,597.90).
  const agedDisplay = Number(agedTotal).toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  await page.waitForTimeout(1500);
  await shoot(page, "329_dashboard_netted_outstanding_session95", [
    [/Outstanding Receivables/, true],
    [new RegExp(agedDisplay.replace(".", "\\.").replace(",", ",")), true],
  ]);

  // 328 — the P47 FEATURE surface: the aged AR tab, the netted rows.
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /aged/i }).click();
  await page.waitForTimeout(1200);
  await shoot(page, "328_aged_ar_netted_session95", [
    [/Aged Receivables/, true],
    [/Demo Trading Pte Ltd/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 330 — the trial balance: the ledger basis the reports reconcile to.
  await page.getByRole("tab", { name: /trial balance/i }).click();
  await page.waitForTimeout(1200);
  await shoot(page, "330_trial_balance_ledger_basis_session95", [
    [/Trial Balance/, true],
    [/Accounts Receivable/, true],
    [/Bank Account/, true],
  ]);

  // 331 — the receive-payment dialog: the money-flow surface whose
  // posting changed (the unallocated remainder now posts to 2510).
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  // the Receive Payment affordance lives on the Payments tab
  await page.getByRole("tab", { name: /^Payments$/ }).click();
  await page.waitForTimeout(900);
  await page.getByRole("button", { name: /receive payment/i }).first().click();
  const receiveDialog = page.getByRole("dialog");
  await receiveDialog.getByRole("heading", { name: /receive payment/i }).waitFor({
    timeout: 15000,
  });
  await page.waitForTimeout(800);
  await shoot(page, "331_receive_payment_dialog_session95", [
    [/Receive Payment/, true],
    [/Amount/, true],
    [/Bank Account/, true],
  ]);
  await receiveDialog.getByRole("button", { name: /cancel/i }).click();
  await page.waitForTimeout(600);

  // 332 — the payments list (the standing set).
  await page.getByRole("tab", { name: /^Payments$/ }).click();
  await page.waitForTimeout(1200);
  await shoot(page, "332_banking_payments_session95", [
    [/RCP-\d+/, true],
  ]);

  // 333 — the invoices list (the standing set).
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1200);
  await shoot(page, "333_invoices_list_session95", [
    [/INV-\d+/, true],
  ]);

  // 334 — the credit-notes list (the entry path; the journey's DRAFT row
  // pinned by its own number through the search — the P47/FE-P47-M3 form).
  const typeFilter = page.getByLabel(/filter by document type/i);
  await typeFilter.selectOption("SALES_CREDIT_NOTE");
  await page.waitForTimeout(1000);
  const drafts = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&status=DRAFT`,
    "GET", null, token
  );
  const journeyDraft = drafts.body.results.find(
    (d) => d.related_document_id !== null
  );
  if (!journeyDraft) throw new Error("no DRAFT credit note for the capture");
  await page
    .getByRole("textbox", { name: /search credit notes/i })
    .fill(journeyDraft.document_number);
  await page.waitForTimeout(1500);
  await shoot(page, "334_credit_notes_list_session95", [
    [new RegExp(journeyDraft.document_number), true],
    [/Credit notes/, true],
  ]);

  // 335 — the mobile nav open (the standing set, 375px).
  const mobile = await browser.newContext({
    viewport: { width: 375, height: 667 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
    isMobile: true,
    hasTouch: true,
  });
  const mpage = await mobile.newPage();
  await mpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await mpage.fill('input[name="email"]', "demo@ledgersg.sg");
  await mpage.fill('input[name="password"]', "demo1234pass");
  await mpage.click('button[type="submit"]');
  await mpage.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await mpage.waitForTimeout(1200);
  await mpage.getByRole("button", { name: /open navigation/i }).click();
  await mpage.waitForTimeout(900);
  await shoot(mpage, "335_mobile_nav_open_session95", [
    [/Invoices/, true],
    [/Banking/, true],
  ]);

  await browser.close();
  console.log("All 8 session-95 captures done (DOM-truth + md5-unique).");
})().catch((e) => {
  console.error("CAPTURE FAILED — " + e.message);
  process.exit(1);
});
