#!/usr/bin/env node
// P156 session-322 sprint surfaces: the canonical 8 (the standing set on
// the compacted canonical substrate — the P153/P154/P155 captures' own
// convention) + the sprint's own 1681 — the COMPLETED standard method's
// apportionment card (audit 1's M-09 rendered on the F5 panel: a REAL
// compute over a REAL substrate — a throwaway registered org whose
// Apr-Jun 2026 quarter carries the IRAS guide's own worked shape
// [SR 100,000 + ES33 10,000 + ES 3,000 + a TX-RE residual pool 450] so
// the Regulation 35 Test passes and the reg-33 value rides the NUMERATOR
// at the 97% branch, plus the operator's reg 29(3) incidental
// declaration (1,000) moving the recompute to 98%; the card names the
// reg-33 split, the declared incidental value, the Reg-35 verdict, and
// para 8.2's PROVISIONAL label, and the Apr-Jun quarter carries the
// longer-period-adjustment hint; the whole state is minted through the
// live API — the sprint's own generate + incidental-exempt endpoints —
// and the throwaway org is deactivated in cleanup).
const path = require("path");
const {
  chromium,
} = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const crypto = require("crypto");

const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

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
  // the canonical contract: 12 documents, the netted 1417.00, 0 payments
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: EMAIL,
    password: PASSWORD,
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const docs = await httpJson(`/api/v1/${orgId}/invoicing/documents/`, "GET", null, token);
  if ((docs.body.results || []).length !== 12) {
    throw new Error(`the canonical contract failed: ${(docs.body.results || []).length} documents (expected 12) — run the compactor first`);
  }
  const today = new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);
  const aged = await httpJson(
    `/api/v1/${orgId}/reports/aged/?type=receivables&as_at=${today}`,
    "GET", null, token
  );
  const agedTotal = parseFloat(aged.body.totals.outstanding_total).toFixed(2);
  if (agedTotal !== "1417.00") {
    throw new Error(`the canonical aged total failed: ${agedTotal} (expected 1417.00)`);
  }
  console.log(`[substrate] the canonical contract holds: 12 documents · aged ${agedTotal}`);

  const browser = await chromium.launch();
  const hashes = new Set();

  async function shoot(page, name, truths) {
    const bodyText = (await page.textContent("body")) || "";
    for (const [re, should] of truths) {
      const has = re.test(bodyText);
      if (has !== should) {
        throw new Error(`DOM truth failed for ${name}: /${re.source}/ expected=${should} got=${has}`);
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
  await page.fill('input[name="email"]', EMAIL);
  await page.fill('input[name="password"]', PASSWORD);
  await page.click('button[type="submit"]');
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });

  // 1673 — credit notes (the canonical CN-00001)
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.locator("#invoice-type-filter").selectOption("SALES_CREDIT_NOTE");
  await page.getByRole("heading", { name: /^Credit notes$/, level: 1 }).waitFor({ timeout: 20000 });
  await page.getByRole("textbox", { name: /search credit notes/i }).fill("CN-00001");
  await page.getByText("CN-00001").first().waitFor({ timeout: 20000 });
  await shoot(page, "1673_credit_notes_canonical_substrate_session322", [
    [/CN-00001/, true],
  ]);

  // 1674 — invoices (the canonical set)
  await page.locator("#invoice-type-filter").selectOption("SALES_INVOICE");
  await page.getByRole("heading", { name: /^Invoices$/, level: 1 }).waitFor({ timeout: 20000 });
  await shoot(page, "1674_invoices_canonical_set_session322", [
    [/INV-00001/, true],
  ]);

  // 1675 — the GST F5 panel (a computed return's boxes)
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /GST F5/i }).click();
  await page.waitForTimeout(2000);
  const f5row = page.getByRole("row").filter({ hasText: "2026" }).first();
  await f5row.waitFor({ state: "visible", timeout: 20000 });
  const expandRow = f5row.getByRole("button", { name: /view boxes/i });
  if (await expandRow.count()) { await expandRow.click(); await page.waitForTimeout(600); }
  await shoot(page, "1675_gst_f5_computed_session322", [
    [/2026/, true],
    [/Due/, true],
  ]);

  // 1676 — aged AR (the netted 1417.00)
  await page.getByRole("tab", { name: /Aged AR \/ AP/i }).click();
  await page.waitForTimeout(2000);
  await page.getByText("1,417.00").first().waitFor({ timeout: 20000 });
  await shoot(page, "1676_aged_ar_canonical_netted_session322", [
    [/1,417\.00/, true],
  ]);

  // 1677 — trial balance
  await page.getByRole("tab", { name: /Trial Balance/i }).click();
  await page.waitForTimeout(2000);
  await shoot(page, "1677_trial_balance_session322", [
    [/trial balance/i, true],
  ]);

  // 1678 — dashboard (mirrors the aged total)
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await shoot(page, "1678_dashboard_canonical_mirror_session322", [
    [/1,417\.00/, true],
  ]);

  // 1679 — banking accounts
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByText(/Demo Operating/i).first().waitFor({ timeout: 20000 });
  await shoot(page, "1679_banking_accounts_canonical_session322", [
    [/Demo Operating/i, true],
  ]);

  // 1680 — the mobile nav open (the responsive surface)
  const mobile = await browser.newContext({
    viewport: { width: 375, height: 667 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
    hasTouch: true,
    isMobile: true,
  });
  const mpage = await mobile.newPage();
  await mpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await mpage.fill('input[name="email"]', EMAIL);
  await mpage.fill('input[name="password"]', PASSWORD);
  await mpage.click('button[type="submit"]');
  await mpage.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await mpage.waitForTimeout(1200);
  await mpage.getByRole("button", { name: /open navigation/i }).first().click();
  await mpage.getByRole("dialog").waitFor({ timeout: 15000 });
  await mpage.waitForTimeout(900);
  await shoot(mpage, "1680_mobile_nav_open_session322", [
    [/Dashboard/, true],
    [/Invoices/, true],
  ]);

  // 1681 — THE SPRINT'S OWN SURFACE: the completed standard method's
  // apportionment card. Mint the live state through the API on a
  // throwaway REGISTERED org: (1) the Apr-Jun 2026 quarter (the LPA
  // hint's own quarter — the first return after the 1 Apr–31 Mar tax
  // year); (2) the guide's own shape — SR 100,000 + ES33 10,000 + ES
  // 3,000 + a TX-RE residual purchase (GST 450); (3) the sprint's own
  // compute must answer the 97% SATISFIED branch (the reg-33 value in
  // the numerator, the Reg-35 flag TRUE) BEFORE the declaration; (4)
  // the sprint's own incidental-exempt endpoint declares 1,000 and the
  // force recompute moves the rate to 98%; (5) the browser walk renders
  // the card with the reg-33 row, the incidental row, the Reg-35 chip,
  // para 8.2's provisional label and the LPA hint.
  const capEmail = `p156-capture-${Date.now()}@example.com`;
  const reg = await httpJson("/api/v1/auth/register/", "POST", {
    email: capEmail,
    password: "Capture!Pw156x",
    full_name: "P156 Capture Owner",
  });
  if (reg.status !== 201 || !reg.body.tokens || !reg.body.tokens.access) {
    throw new Error(
      `the register failed: ${reg.status} ${JSON.stringify(reg.body).slice(0, 400)}`
    );
  }
  const capToken = reg.body.tokens.access;
  // the ACRA "other entities" UEN format: T/S + YY + 2 letters + 4 digits + letter
  const capUen = `T26KM${Date.now().toString().slice(-4)}L`;
  const orgCreate = await httpJson("/api/v1/organisations/", "POST", {
    name: "P156 Apportion Pte Ltd",
    legal_name: "P156 Apportion Pte Ltd",
    uen: capUen,
    gst_registered: true,
    gst_reg_number: "M9" + Date.now().toString().slice(-6) + "X",
    gst_reg_date: "2026-01-01",
    fy_start_month: 1,
  }, capToken);
  if (orgCreate.status !== 201) {
    throw new Error(`the throwaway org create failed: ${orgCreate.status} ${JSON.stringify(orgCreate.body)}`);
  }
  const capOrgId = orgCreate.body.id;
  console.log(`[fixture] the throwaway registered org minted: ${capOrgId}`);

  // the quarter: Apr-Jun 2026 (the LPA hint's own quarter)
  const periods = await httpJson(`/api/v1/${capOrgId}/gst/returns/`, "POST", {
    filing_frequency: "QUARTERLY",
    start_date: "2026-04-01",
    periods: 1,
  }, capToken);
  if (periods.status !== 201) {
    throw new Error(`the period create failed: ${periods.status} ${JSON.stringify(periods.body).slice(0, 300)}`);
  }
  const created = periods.body.created || periods.body.results || [];
  const quarter = created[0] || created;
  if (!quarter || !quarter.id) {
    throw new Error(`no quarter minted: ${JSON.stringify(periods.body).slice(0, 300)}`);
  }

  // the seeded COA + the catalogue's own rows
  const accounts = await httpJson(`/api/v1/${capOrgId}/accounts/`, "GET", null, capToken);
  const salesAccount = (accounts.body.results || []).find(
    (a) => /sales|revenue/i.test(a.name || "")
  ) || (accounts.body.results || [])[0];
  const expenseAccount = (accounts.body.results || []).find(
    (a) => /expense|cost|advertis/i.test(a.name || "")
  ) || (accounts.body.results || [])[0];
  if (!salesAccount) throw new Error("no sales account on the throwaway org's seeded COA");
  const codes = await httpJson(`/api/v1/${capOrgId}/gst/tax-codes/`, "GET", null, capToken);
  const codeOf = (code) => (codes.body.results || []).find(
    (c) => c.code === code && c.is_active
  );
  const sr = codeOf("SR"), es33 = codeOf("ES33"), es = codeOf("ES"), txre = codeOf("TX-RE");
  if (!sr || !es33 || !es || !txre) {
    throw new Error(`the catalogue rows are missing: ${JSON.stringify({sr: !!sr, es33: !!es33, es: !!es, txre: !!txre})}`);
  }

  const customer = await httpJson(`/api/v1/${capOrgId}/invoicing/contacts/`, "POST", {
    name: "Meridian Trading", email: "meridian@example.com", is_customer: true,
    address_line_1: "8 Marina View", city: "Singapore", postal_code: "018960",
  }, capToken);
  const supplier = await httpJson(`/api/v1/${capOrgId}/invoicing/contacts/`, "POST", {
    name: "Corvus Supplies", email: "corvus@example.com", is_customer: true,
  }, capToken);
  if (customer.status !== 201 || supplier.status !== 201) {
    throw new Error(
      `the contact creates failed: ${customer.status} ${JSON.stringify(customer.body).slice(0, 200)} / ${supplier.status} ${JSON.stringify(supplier.body).slice(0, 200)}`
    );
  }

  async function mintSale(code, account, net, gst) {
    const inv = await httpJson(`/api/v1/${capOrgId}/invoicing/documents/`, "POST", {
      document_type: "SALES_INVOICE",
      contact_id: customer.body.id,
      issue_date: "2026-04-15",
      due_date: "2026-05-15",
      lines: [
        {
          account_id: account.id,
          description: "The guide's own shape — the P156 capture fixture",
          quantity: 1,
          unit_price: net.toFixed(2),
          tax_code_id: code.id,
        },
      ],
    }, capToken);
    if (inv.status !== 201) {
      throw new Error(`the sale create failed: ${inv.status} ${JSON.stringify(inv.body).slice(0, 300)}`);
    }
    const approved = await httpJson(
      `/api/v1/${capOrgId}/invoicing/documents/${inv.body.id}/approve/`,
      "POST", {}, capToken
    );
    if (approved.status !== 200) {
      throw new Error(`the sale approve failed: ${approved.status} ${JSON.stringify(approved.body).slice(0, 300)}`);
    }
    return inv.body.id;
  }

  async function mintPurchase(net, gst) {
    const inv = await httpJson(`/api/v1/${capOrgId}/invoicing/documents/`, "POST", {
      document_type: "PURCHASE_INVOICE",
      contact_id: supplier.body.id,
      issue_date: "2026-04-10",
      due_date: "2026-05-10",
      lines: [
        {
          account_id: (expenseAccount || salesAccount).id,
          description: "The mixed-use residual pool — the P156 capture fixture",
          quantity: 1,
          unit_price: net.toFixed(2),
          tax_code_id: txre.id,
        },
      ],
    }, capToken);
    if (inv.status !== 201) {
      throw new Error(`the purchase create failed: ${inv.status} ${JSON.stringify(inv.body).slice(0, 300)}`);
    }
    const approved = await httpJson(
      `/api/v1/${capOrgId}/invoicing/documents/${inv.body.id}/approve/`,
      "POST", {}, capToken
    );
    if (approved.status !== 200) {
      throw new Error(`the purchase approve failed: ${approved.status} ${JSON.stringify(approved.body).slice(0, 300)}`);
    }
    return inv.body.id;
  }

  await mintSale(sr, salesAccount, 100000, 9000);
  await mintSale(es33, salesAccount, 10000, 0);
  await mintSale(es, salesAccount, 3000, 0);
  await mintPurchase(10000, 450);
  console.log("[fixture] the guide's shape minted: SR 100,000 + ES33 10,000 + ES 3,000 + TX-RE 450");

  // the sprint's own compute — the dogfood precheck #1: the 97% branch
  const computed = await httpJson(
    `/api/v1/${capOrgId}/gst/returns/${quarter.id}/`, "POST", {}, capToken
  );
  if (computed.status !== 200) {
    throw new Error(`the generate failed: ${computed.status} ${JSON.stringify(computed.body).slice(0, 300)}`);
  }
  const app1 = computed.body.apportionment || (computed.body.return && computed.body.return.apportionment) || {};
  if (app1.recovery_rate !== 97 || app1.reg35_test_satisfied !== true) {
    throw new Error(
      `the live compute must answer the 97% SATISFIED branch — got ${JSON.stringify(app1).slice(0, 200)}`
    );
  }
  console.log(`[fixture] the live compute: rate ${app1.recovery_rate}% · reg35 ${app1.reg35_test_satisfied} · reg33 ${app1.exempt_reg33_supplies}`);

  // the sprint's own declaration endpoint — the dogfood precheck #2: the
  // declared 1,000 leaves the denominator; the force recompute → 98%
  const declared = await httpJson(
    `/api/v1/${capOrgId}/gst/returns/${quarter.id}/incidental-exempt/`, "POST",
    {
      value: "1000.00",
      reason: "Interest income from an inter-company loan, no dedicated staff (para 9.2(b)).",
    },
    capToken
  );
  if (declared.status !== 200) {
    throw new Error(`the declaration failed: ${declared.status} ${JSON.stringify(declared.body).slice(0, 300)}`);
  }
  const recomputed = await httpJson(
    `/api/v1/${capOrgId}/gst/returns/${quarter.id}/?force=true`, "POST", {}, capToken
  );
  const app2 = recomputed.body.apportionment || (recomputed.body.return && recomputed.body.return.apportionment) || {};
  if (app2.recovery_rate !== 98 || app2.exempt_incidental_supplies !== "1000.00") {
    throw new Error(
      `the recompute must answer the 98% branch with the declared 1,000 — got ${JSON.stringify(app2).slice(0, 200)}`
    );
  }
  console.log(`[fixture] the declared incidental honored: rate ${app2.recovery_rate}% · incidental ${app2.exempt_incidental_supplies}`);

  // the browser walk: the throwaway owner's own F5 panel
  const capContext = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const cpage = await capContext.newPage();
  await cpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await cpage.fill('input[name="email"]', capEmail);
  await cpage.fill('input[name="password"]', "Capture!Pw156x");
  await cpage.click('button[type="submit"]');
  await cpage.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await cpage.goto(`${BASE}/reports`, { waitUntil: "networkidle" });
  await cpage.getByRole("tab", { name: /GST F5/i }).click();
  await cpage.waitForTimeout(1500);
  const capRow = cpage.getByRole("row").filter({ hasText: "2026" }).first();
  await capRow.waitFor({ state: "visible", timeout: 20000 });
  await capRow.getByRole("button", { name: /view boxes/i }).click();
  const card = cpage.getByTestId("f5-apportionment-card");
  await card.waitFor({ timeout: 20000 });
  await cpage.waitForTimeout(400);
  await shoot(cpage, "1681_apportionment_card_completed_session322", [
    [/Regulation 33 exempt supplies/i, true],
    [/10000\.00/, true],
    [/Declared incidental exempt/i, true],
    [/1000\.00/, true],
    [/Regulation 35 Test satisfied/i, true],
    [/provisional/i, true],
    [/lpa-proposal/i, true],
    [/98%/, true],
  ]);

  // cleanup: deactivate the throwaway org (soft delete — the canonical
  // substrate is untouched)
  const cleanup = await httpJson(`/api/v1/${capOrgId}/`, "DELETE", null, capToken);
  console.log(`[cleanup] the throwaway org deactivate: ${cleanup.status}`);
  await browser.close();
  console.log("ALL CAPTURES OK");
})().catch((e) => {
  console.error("CAPTURE FAILED:", e.message);
  process.exit(1);
});
