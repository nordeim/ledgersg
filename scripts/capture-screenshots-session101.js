// Session-101 screenshot capture — the P49 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/344-351_*_session101.png).
// P49 headline: the fresh-host substrate truth — the bootstrap script's
// documents queries spoke a filter param the API does not read
// (`document_type=` where the contract is `type=`), so the demo
// substrate's APPROVED credit note NEVER landed on a cold start (the
// CN_COUNT guard counted all documents) and the p11 e2e trio failed
// 45/48 on every fresh host while every accumulated-substrate run
// stayed green. Fixed: the 4 sites speak `type`, the CN creation fails
// LOUD (the P25 convention), and the p11 helper derives the CN's
// contact from its original invoice (the P14/H-4 same-contact rule).
// The captures: the credit-notes list carrying the bootstrap's APPROVED
// CN-00001 (the substrate row this sprint restores — capture 344), then
// the standing set (the aged AR netted, the trial balance, the general
// ledger, the dashboard, the payments list, the invoices list, the
// mobile nav open).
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
  // The substrate truths the captures pin (the P49 contract itself)
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const today = new Date().toISOString().slice(0, 10);

  // THE P49 assertion: the APPROVED credit note EXISTS on the fresh host
  // (queried with the `type` param the bootstrap now speaks). Pre-P49
  // this query's guard counted all documents and the CN never landed.
  const approvedCns = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED`,
    "GET", null, token
  );
  const substrateCn = approvedCns.body.results[0];
  if (!substrateCn || substrateCn.status !== "APPROVED") {
    throw new Error("the substrate contract failed: no APPROVED credit note");
  }
  console.log(
    `[substrate] the P49 contract holds: ${substrateCn.document_number} APPROVED ${substrateCn.total_incl}`
  );

  // The mirrored money truths (the session-98 convention)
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

  // 344 FIRST (the P49 FEATURE surface): the credit-notes list carrying
  // the bootstrap's APPROVED CN — the substrate row the pre-P49
  // bootstrap silently never created on a fresh host. The P40 entry
  // path (the invoices page's type filter) surfaces the view; the P26
  // server-side search pins the bootstrap's own row.
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.locator("#invoice-type-filter").selectOption("SALES_CREDIT_NOTE");
  await page
    .getByRole("heading", { name: /^Credit notes$/, level: 1 })
    .waitFor({ timeout: 20000 });
  await page
    .getByRole("textbox", { name: /search credit notes/i })
    .fill(substrateCn.document_number);
  await page.waitForTimeout(1200);
  const cnTotalDisplay = parseFloat(substrateCn.total_incl).toFixed(2);
  await shoot(page, "344_credit_notes_substrate_cn_session101", [
    [/Credit notes/, true],
    [new RegExp(substrateCn.document_number), true],
    [/Approved/i, true],
    [new RegExp(cnTotalDisplay.replace(".", "\\.")), true],
  ]);

  // 345 — the aged AR (netted): the money story the P47 netting carries
  // (the approved CN's unapplied nets against its original invoice).
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /aged/i }).click();
  await page.waitForTimeout(1200);
  const agedDisplay = Number(agedTotal).toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  await shoot(page, "345_aged_ar_netted_session101", [
    [/Aged Receivables/, true],
    [/Demo Trading Pte Ltd/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 346 — the trial balance: the ledger basis the substrate reconciles to.
  await page.getByRole("tab", { name: /trial balance/i }).click();
  await page.waitForTimeout(1200);
  await shoot(page, "346_trial_balance_session101", [
    [/Trial Balance/, true],
    [/Accounts Receivable/, true],
    [/Bank Account/, true],
  ]);

  // 347 — the general ledger page: the entry-level view.
  await page.getByRole("link", { name: /^Ledger$/ }).click();
  await page.waitForURL(/\/ledger\/?$/, { timeout: 20000 });
  await page
    .getByRole("heading", { name: /general ledger/i })
    .waitFor({ timeout: 20000 });
  await page.waitForTimeout(1500);
  await shoot(page, "347_general_ledger_session101", [
    [/General Ledger/, true],
    [/Entry #/, true],
  ]);

  // 348 — the dashboard (the mirrored outstanding).
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1500);
  await shoot(page, "348_dashboard_session101", [
    [/Outstanding Receivables/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 349 — the banking payments list (the standing set).
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /^Payments$/ }).click();
  await page.waitForTimeout(1500);
  await shoot(page, "349_banking_payments_session101", [
    [/RCP-\d+/, true],
  ]);

  // 350 — the invoices list (the standing set).
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1500);
  await shoot(page, "350_invoices_list_session101", [
    [/INV-\d+/, true],
  ]);

  // 351 — the mobile nav open (the standing set, 375px).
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
  await shoot(mpage, "351_mobile_nav_open_session101", [
    [/Dashboard/, true],
    [/Banking/, true],
  ]);

  await browser.close();
  console.log(
    "ALL 8 CAPTURES DONE — 344-351 (the P49 surfaces + the standing set)"
  );
  process.exit(0);
})().catch((e) => {
  console.error("[capture] FAIL — " + e.message);
  process.exit(1);
});
