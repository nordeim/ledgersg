// Session-108 screenshot capture — the P51 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/360-367_*_session108.png).
// P51 headline: the e2e-helper contract completion — the p11
// ensureDemoActivity helper now speaks the contracts the P49/P50
// sprints taught the bootstrap script: the invoice pick subtracts the
// non-VOID credited total (the P14/H-4 cumulative cap, DRAFT included —
// the registered INFO-50-1 closed), and the F5 return-creation id rides
// the P21/BE-M6 LIST envelope's results[0] (the pre-P51 `data[0]` read a
// key the response never carried and THREW on any fresh-database run).
// The captures: the credit-notes list carrying the substrate's APPROVED
// CN (the surface the helper's own CN feeds — 360), the invoices list
// with the type filter on Invoices (the rows the helper's pick walks —
// 361), the GST F5 tab with the COMPUTED return (the truth the fixed
// creation branch guarantees — 362), then the standing set (the aged AR
// netted, the trial balance, the dashboard, the banking payments, the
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
  // The substrate truths the captures pin (the P51 contract's inputs)
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  // P50/M7 convention: the server's org-local date (TIME_ZONE
  // Asia/Singapore) — a UTC `today` lags it in the 16:00-24:00 UTC
  // window and splits the mirrored-surfaces check across two dates.
  const today = new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);

  // THE substrate assertion: the APPROVED credit note EXISTS (the
  // contract the helper's own creation feeds on a fresh org — queried
  // exactly as the guard and DEPLOYMENT §11 do).
  const approvedCns = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED`,
    "GET", null, token
  );
  const substrateCn = approvedCns.body.results[0];
  if (!substrateCn || substrateCn.status !== "APPROVED") {
    throw new Error("the substrate contract failed: no APPROVED credit note");
  }
  console.log(
    `[substrate] the contract holds: ${substrateCn.document_number} APPROVED ${substrateCn.total_incl}`
  );

  // THE M2 truth input: the substrate's F5 return is COMPUTED (the
  // status the helper's fixed creation branch guarantees on a fresh org
  // — the state the pre-P51 crash left created-but-uncomputed).
  const returns = await httpJson(`/api/v1/${orgId}/gst/returns/`, "GET", null, token);
  const computed = (returns.body.results || []).filter((r) => r.status === "COMPUTED");
  if (!computed.length) {
    throw new Error("the F5 truth failed: no COMPUTED F5 return in the substrate");
  }
  console.log(
    `[substrate] the F5 truth holds: ${computed.map((r) => `${r.period_start} ${r.status} net ${r.net_gst}`).join("; ")}`
  );

  // The mirrored money truths (the session-98/101/104 convention)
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

  // 360 FIRST (the P51 FEATURE surface): the credit-notes list carrying
  // the substrate's APPROVED CN — the row the helper's own creation
  // branch lands on a fresh org and re-uses on every re-run (the P40
  // entry path + the P26 server-side search, the session-104
  // conventions).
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
  await shoot(page, "360_credit_notes_helper_substrate_session108", [
    [/Credit notes/, true],
    [new RegExp(substrateCn.document_number), true],
    [/Approved/i, true],
    [new RegExp(cnTotalDisplay.replace(".", "\\.")), true],
  ]);

  // 361 — the M1 FEATURE surface: the invoices list with the type
  // filter on Invoices — the APPROVED rows the helper's cap-aware pick
  // walks (the pick subtracts each row's non-VOID credited total before
  // choosing the CN's original).
  await page.locator("#invoice-type-filter").selectOption("SALES_INVOICE");
  await page
    .getByRole("heading", { name: /^Invoices$/, level: 1 })
    .waitFor({ timeout: 20000 });
  await page.getByRole("textbox", { name: /search invoices/i }).fill("");
  await page.waitForTimeout(1500);
  await shoot(page, "361_invoices_pick_candidates_session108", [
    [/Invoices/, true],
    [/INV-\d+/, true],
    [/Approved/i, true],
  ]);

  // 362 — the M2 FEATURE surface: the GST F5 tab carrying the COMPUTED
  // return's real boxes (the status the helper's fixed creation branch
  // guarantees on a fresh org — the pre-P51 crash left it DRAFT).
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
  await shoot(page, "362_gst_f5_computed_session108", [
    [/GST F5/, true],
    [/Box 1 — Standard-rated supplies/i, true],
  ]);

  // 363 — the aged AR (netted): the money story the P47 netting carries.
  await page.getByRole("tab", { name: /aged/i }).click();
  await page.waitForTimeout(1200);
  const agedDisplay = Number(agedTotal).toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  await shoot(page, "363_aged_ar_netted_session108", [
    [/Aged Receivables/, true],
    [/Demo Trading Pte Ltd/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 364 — the trial balance: the ledger basis the substrate reconciles to.
  await page.getByRole("tab", { name: /trial balance/i }).click();
  await page.waitForTimeout(1200);
  await shoot(page, "364_trial_balance_session108", [
    [/Trial Balance/, true],
    [/Accounts Receivable/, true],
    [/Bank Account/, true],
  ]);

  // 365 — the dashboard (the mirrored outstanding).
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1500);
  await shoot(page, "365_dashboard_session108", [
    [/Outstanding Receivables/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 366 — the banking payments list (the standing set).
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /^Payments$/ }).click();
  await page.waitForTimeout(1500);
  await shoot(page, "366_banking_payments_session108", [
    [/RCP-\d+/, true],
  ]);

  // 367 — the mobile nav open (the standing set, 375px — the surface the
  // session's standing verdict re-settled: 17/17 + the translate probe).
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
  await shoot(mpage, "367_mobile_nav_open_session108", [
    [/Dashboard/, true],
    [/Banking/, true],
  ]);

  await browser.close();
  console.log(
    "ALL 8 CAPTURES DONE — 360-367 (the P51 surfaces + the standing set)"
  );
  process.exit(0);
})().catch((e) => {
  console.error("[capture] FAIL — " + e.message);
  process.exit(1);
});
