// Session-168 screenshot capture — the P74 remediated surfaces (the
// e2e run-stability sprint: the banking statement-import spec's
// substrate-state strict-mode flake closed, the click scoped to the
// section-header CTA — the page's SECOND "Import Statement" button
// inside the transactions empty-state card no longer collides on a
// zero-transactions substrate). The rendered surfaces are byte-stable
// — the fix touches ONE spec file, zero production files; the standing
// set re-captured on the reset canonical substrate as the sprint's
// proof the UI truth is unchanged through the remediation — the
// ELEVENTH consecutive sprint of the mobile-nav verdict.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/536-543_*_session166.png).
// The captures run on the COMPACTED canonical state: 12 documents
// (INV-00001..00011 + CN-00001), the aged AR netted at 1,417.00 (the
// raw 1,635.00 less the substrate CN's 218.00 report-layer netting),
// the dashboard mirroring it, and the banking payments list in its
// TRUTHFUL EMPTY state (the canonical story carries no cash side).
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
  // The substrate truths the captures pin (the canonical contract)
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const today = new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);

  // THE canonical assertions (the P53 contract the captures prove):
  const docs = await httpJson(`/api/v1/${orgId}/invoicing/documents/`, "GET", null, token);
  const docRows = docs.body.results || [];
  if (docRows.length !== 12) {
    throw new Error(`the canonical contract failed: ${docRows.length} documents (expected 12) — run the compactor first`);
  }
  const substrateCn = docRows.find((d) => d.document_number === "CN-00001");
  if (!substrateCn || substrateCn.status !== "APPROVED") {
    throw new Error("the canonical contract failed: no APPROVED CN-00001");
  }
  const aged = await httpJson(
    `/api/v1/${orgId}/reports/aged/?type=receivables&as_at=${today}`,
    "GET", null, token
  );
  const agedTotal = parseFloat(aged.body.totals.outstanding_total).toFixed(2);
  if (agedTotal !== "1417.00") {
    throw new Error(`the canonical aged total failed: ${agedTotal} (expected 1417.00)`);
  }
  const metrics = await httpJson(
    `/api/v1/${orgId}/reports/dashboard/metrics/`, "GET", null, token
  );
  const dashboard = metrics.body.outstanding_receivables.replace("SGD ", "").replace(/,/g, "");
  if (dashboard !== agedTotal) {
    throw new Error(`the mirrored surfaces disagree: dashboard ${dashboard} vs aged ${agedTotal}`);
  }
  const payments = await httpJson(`/api/v1/${orgId}/banking/payments/`, "GET", null, token);
  if ((payments.body.results || []).length !== 0) {
    throw new Error(`the canonical contract failed: ${(payments.body.results || []).length} payments (expected 0)`);
  }
  console.log(
    `[substrate] the canonical contract holds: 12 documents · aged ${agedTotal} · dashboard ${dashboard} · 0 payments`
  );

  const browser = await chromium.launch();
  const hashes = new Set();

  async function shoot(page, name, truths) {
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

  // 544 FIRST (the P74 FEATURE surface): the compacted credit-notes
  // list carrying the canonical CN-00001 — the only credit note in the
  // canonical book, the row the compactor preserved (the P40 entry path
  // + the P26 server-side search, the session-166 conventions).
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
  await shoot(page, "544_credit_notes_canonical_substrate_session168", [
    [/Credit notes/, true],
    [/CN-00001/, true],
    [/Approved/i, true],
    [/218\.00/, true],
  ]);

  // 545 — the compacted invoices list — the 11 canonical rows
  // (INV-00001..00011, the §9 bootstrap + the aged seed).
  await page.locator("#invoice-type-filter").selectOption("SALES_INVOICE");
  await page
    .getByRole("heading", { name: /^Invoices$/, level: 1 })
    .waitFor({ timeout: 20000 });
  await page.getByRole("textbox", { name: /search invoices/i }).fill("");
  await page.waitForTimeout(1500);
  await shoot(page, "545_invoices_canonical_set_session168", [
    [/Invoices/, true],
    [/INV-00001/, true],
    [/INV-0001\d/, true],
    [/Demo Trading/, true],
  ]);

  // 546 — the GST F5 tab carrying the COMPUTED return's real boxes (the
  // canonical postings only).
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /GST F5/i }).click();
  const view = page.getByRole("button", { name: /view boxes/i }).first();
  await view.waitFor({ timeout: 20000 });
  await view.click();
  await page
    .getByText(/Box 1 — Standard-rated supplies/i)
    .first()
    .waitFor({ timeout: 15000 });
  await page.waitForTimeout(900);
  const mainText = await page.locator("main").innerText();
  if (!/Box 1[\s\S]*\d+\.\d\d/.test(mainText)) {
    throw new Error("the boxes panel shows no monetary Box 1 value");
  }
  await shoot(page, "546_gst_f5_computed_session168", [
    [/GST F5/, true],
    [/Box 1 — Standard-rated supplies/i, true],
  ]);

  // 547 — the aged AR netted at the canonical 1,417.00 (the P47 netting
  // on the compacted book).
  await page.getByRole("tab", { name: /aged/i }).click();
  await page.waitForTimeout(1200);
  const agedDisplay = Number(agedTotal).toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  await shoot(page, "547_aged_ar_canonical_netted_session168", [
    [/Aged Receivables/, true],
    [/Demo Trading Pte Ltd/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 548 — the trial balance: the canonical ledger basis.
  await page.getByRole("tab", { name: /trial balance/i }).click();
  await page.waitForTimeout(1200);
  // P58 note: the canonical trial balance carries NO bank row (the
  // canonical story has no cash side — the accounts with balances are
  // AR 1200, GST Output 2600, Service Revenue 4100). The truths pin
  // the BALANCED state itself.
  await shoot(page, "548_trial_balance_session168", [
    [/Trial Balance/, true],
    [/Balanced/, true],
    [/Accounts Receivable/, true],
    [/1,853\.00/, true],
  ]);

  // 549 — the dashboard mirroring the canonical 1,417.00 (the P41
  // mirror contract on the compacted book).
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1500);
  await shoot(page, "549_dashboard_canonical_mirror_session168", [
    [/Outstanding Receivables/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 550 — THE P74 HEADLINE SURFACE: the banking transactions tab in
  // its TRUTHFUL EMPTY state — the exact substrate shape the remediated
  // spec now pins (BOTH the header CTA and the empty-state card render
  // their Import Statement buttons; the capture proves the twin-button
  // UI the spec's scoped locator was built against). The canonical
  // story carries no cash side (the P26-era truthful-empty convention:
  // never mocks).
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /transactions/i }).click();
  await page
    .getByTestId("transactions-empty")
    .waitFor({ timeout: 20000 });
  // The twin-button truth: BOTH the header CTA and the empty-state
  // button render — count them (the DOM truth the P74 fix targets).
  const importButtons = await page
    .getByRole("button", { name: /import statement/i })
    .count();
  if (importButtons !== 2) {
    throw new Error(
      `the twin-button truth failed: ${importButtons} Import Statement buttons (expected 2 on the empty substrate)`
    );
  }
  await page.waitForTimeout(900);
  await shoot(page, "550_banking_transactions_twin_buttons_session168", [
    [/Banking/, true],
    [/No transactions imported/i, true],
    [/first bank statement/i, true],
    [/Import Statement/, true],
  ]);

  // 551 — the mobile nav open (the standing set, 375px — the surface
  // the session's standing verdict re-settled: 17/17 + the translate
  // probe).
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
  const trigger = mpage.getByRole("button", { name: /open navigation/i }).first();
  await trigger.click();
  await mpage.getByRole("dialog").waitFor({ timeout: 15000 });
  await mpage.waitForTimeout(900);
  await shoot(mpage, "551_mobile_nav_open_session168", [
    [/Dashboard/, true],
    [/Banking/, true],
  ]);

  await browser.close();
  console.log(
    "ALL 8 CAPTURES DONE — 544-551 (the standing surfaces on the reset canonical state)"
  );
  process.exit(0);
})().catch((e) => {
  console.error("[capture] FAIL — " + e.message);
  process.exit(1);
});
