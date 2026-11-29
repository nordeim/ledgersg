// Session-98 screenshot capture — the P48 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/336-343_*_session98.png).
// P48 headline: the posting-basis truth — the creation-recognition
// double-post fixed (a payment created WITH partial allocations posts
// its allocated slice's AR leg exactly ONCE — provable by
// scripts/p48-probe-posting-basis.js), the FX basis made consistent
// (every posting leg in the base currency), and the unallocate return
// recognises the creation-backed slice.
// The captures: the receive-payment dialog carrying an inline PARTIAL
// allocation (the exact form payload whose posting this sprint fixes),
// the trial balance, the aged AR (netted), the dashboard, the general
// ledger (the entry-level view), the payments list, the invoices list,
// the mobile nav open.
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

  // The 336 ingredients: Demo Trading + an APPROVED outstanding invoice
  const contacts = await httpJson(
    `/api/v1/${orgId}/invoicing/contacts/?search=${encodeURIComponent("Demo Trading")}`,
    "GET", null, token
  );
  const contactId = contacts.body.results[0].id;
  const bankAccounts = await httpJson(
    `/api/v1/${orgId}/banking/bank-accounts/?is_active=true`,
    "GET", null, token
  );
  const bankAccountId = bankAccounts.body.results[0].id;
  const invoices = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&status=APPROVED&limit=100`,
    "GET", null, token
  );
  const target = invoices.body.results.find(
    (r) => r.contact_id === contactId && parseFloat(r.amount_due) >= 60
  );
  if (!target) throw new Error("no APPROVED Demo Trading invoice with >= 60.00 outstanding");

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

  // 336 FIRST (the P48 FEATURE surface): the receive-payment dialog
  // carrying an inline PARTIAL allocation — the exact form payload
  // whose posting this sprint fixes. The banking deep link prefills the
  // contact + document + amount (the P9/P44-guarded prefill); the
  // allocation input is then reduced to a PARTIAL slice (20 of 50) —
  // the money state the double-post used to corrupt.
  await page.goto(
    `${BASE}/banking?receive=1&contact=${contactId}&document=${target.id}&amount=50`,
    { waitUntil: "domcontentloaded" }
  );
  const receiveDialog = page.getByRole("dialog");
  await receiveDialog
    .getByRole("heading", { name: /receive payment/i })
    .waitFor({ timeout: 20000 });
  await receiveDialog
    .getByRole("combobox", { name: /bank account/i })
    .click({ timeout: 15000 });
  // the seeded demo bank account (any active account's option)
  await page.getByRole("option").first().click();
  await page.waitForTimeout(1200);
  const allocationInput = receiveDialog
    .getByRole("spinbutton", { name: /allocation for/i })
    .first();
  await allocationInput.waitFor({ timeout: 15000 });
  // the partial slice: 20 of the 50 payment (the double-post trigger)
  await allocationInput.fill("20");
  await page.waitForTimeout(600);
  await shoot(page, "336_receive_payment_partial_allocation_session98", [
    [/Receive Payment/, true],
    [/Allocat/, true],
    [new RegExp(target.document_number), true],
    [/Outstanding/, true],
  ]);
  // leave the form unsubmitted (a capture must never mutate the books)
  await receiveDialog.getByRole("button", { name: /cancel/i }).click();
  await page.waitForTimeout(800);

  // 337 — the aged AR (netted): the money story the P47 netting carries
  // forward unchanged by this sprint.
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /aged/i }).click();
  await page.waitForTimeout(1200);
  const agedDisplay = Number(agedTotal).toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  await shoot(page, "337_aged_ar_netted_session98", [
    [/Aged Receivables/, true],
    [/Demo Trading Pte Ltd/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 338 — the trial balance: the ledger basis the posting reconciles to.
  await page.getByRole("tab", { name: /trial balance/i }).click();
  await page.waitForTimeout(1200);
  await shoot(page, "338_trial_balance_ledger_basis_session98", [
    [/Trial Balance/, true],
    [/Accounts Receivable/, true],
    [/Bank Account/, true],
  ]);

  // 339 — the general ledger page: the entry-level view (the journal
  // entries whose single-entry posting the fix pins).
  await page.getByRole("link", { name: /^Ledger$/ }).click();
  await page.waitForURL(/\/ledger\/?$/, { timeout: 20000 });
  await page
    .getByRole("heading", { name: /general ledger/i })
    .waitFor({ timeout: 20000 });
  await page.waitForTimeout(1500);
  await shoot(page, "339_general_ledger_session98", [
    [/General Ledger/, true],
    [/Entry #/, true],
  ]);

  // 340 — the dashboard (the mirrored outstanding — netted and
  // unchanged by this sprint).
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1500);
  await shoot(page, "340_dashboard_session98", [
    [/Outstanding Receivables/, true],
    [new RegExp(agedDisplay.replace(".", "\\.").replace(",", ",")), true],
  ]);

  // 341 — the banking payments list (the standing set).
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /^Payments$/ }).click();
  await page.waitForTimeout(1500);
  await shoot(page, "341_banking_payments_session98", [
    [/RCP-\d+/, true],
  ]);

  // 342 — the invoices list (the standing set).
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1500);
  await shoot(page, "342_invoices_list_session98", [
    [/INV-\d+/, true],
  ]);

  // 343 — the mobile nav open (the standing set, 375px).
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
  // the mobile nav trigger (the hamburger — the P12/P13 contract)
  const trigger = mpage.getByRole("button", { name: /open navigation/i }).first();
  await trigger.click();
  await mpage.getByRole("dialog").waitFor({ timeout: 15000 });
  await mpage.waitForTimeout(900);
  await shoot(mpage, "343_mobile_nav_open_session98", [
    [/Dashboard/, true],
    [/Banking/, true],
  ]);

  await browser.close();
  console.log(
    "ALL 8 CAPTURES DONE — 336-343 (the P48 surfaces + the standing set)"
  );
  process.exit(0);
})().catch((e) => {
  console.error("[capture] FAIL — " + e.message);
  process.exit(1);
});
