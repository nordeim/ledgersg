#!/usr/bin/env node
// P155 session-320 sprint surfaces: the canonical 8 (the standing set on
// the compacted canonical substrate — the P153/P154 captures' own
// convention) + the sprint's own 1672 — the turnover monitor's CRITICAL
// banner (audit 2's M-07 rendered on the GST F5 tab: a REAL compute over
// a REAL substrate — a throwaway unregistered org whose APPROVED
// S$1.1M 9% invoice crosses the IRAS S$1M compulsory-registration
// threshold on the rolling 12-month window; the banner names the level,
// the pct and the IRAS 30-day duty; the state is minted through the live
// API and the throwaway org is deactivated in cleanup).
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

  // 1664 — credit notes (the canonical CN-00001)
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.locator("#invoice-type-filter").selectOption("SALES_CREDIT_NOTE");
  await page.getByRole("heading", { name: /^Credit notes$/, level: 1 }).waitFor({ timeout: 20000 });
  await page.getByRole("textbox", { name: /search credit notes/i }).fill("CN-00001");
  await page.getByText("CN-00001").first().waitFor({ timeout: 20000 });
  await shoot(page, "1664_credit_notes_canonical_substrate_session320", [
    [/CN-00001/, true],
  ]);

  // 1665 — invoices (the canonical set)
  await page.locator("#invoice-type-filter").selectOption("SALES_INVOICE");
  await page.getByRole("heading", { name: /^Invoices$/, level: 1 }).waitFor({ timeout: 20000 });
  await shoot(page, "1665_invoices_canonical_set_session320", [
    [/INV-00001/, true],
  ]);

  // 1666 — the GST F5 panel (a computed return's boxes)
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /GST F5/i }).click();
  await page.waitForTimeout(2000);
  const f5row = page.getByRole("row").filter({ hasText: "2026" }).first();
  await f5row.waitFor({ state: "visible", timeout: 20000 });
  const expandRow = f5row.getByRole("button", { name: /view boxes/i });
  if (await expandRow.count()) { await expandRow.click(); await page.waitForTimeout(600); }
  await shoot(page, "1666_gst_f5_computed_session320", [
    [/2026/, true],
    [/Due/, true],
  ]);

  // 1667 — aged AR (the netted 1417.00)
  await page.getByRole("tab", { name: /Aged AR \/ AP/i }).click();
  await page.waitForTimeout(2000);
  await page.getByText("1,417.00").first().waitFor({ timeout: 20000 });
  await shoot(page, "1667_aged_ar_canonical_netted_session320", [
    [/1,417\.00/, true],
  ]);

  // 1668 — trial balance
  await page.getByRole("tab", { name: /Trial Balance/i }).click();
  await page.waitForTimeout(2000);
  await shoot(page, "1668_trial_balance_session320", [
    [/trial balance/i, true],
  ]);

  // 1669 — dashboard (mirrors the aged total)
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await shoot(page, "1669_dashboard_canonical_mirror_session320", [
    [/1,417\.00/, true],
  ]);

  // 1670 — banking accounts
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByText(/Demo Operating/i).first().waitFor({ timeout: 20000 });
  await shoot(page, "1670_banking_accounts_canonical_session320", [
    [/Demo Operating/i, true],
  ]);

  // 1671 — the mobile nav open (the responsive surface)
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
  await shoot(mpage, "1671_mobile_nav_open_session320", [
    [/Dashboard/, true],
    [/Invoices/, true],
  ]);

  // 1672 — THE SPRINT'S OWN SURFACE: the turnover monitor's CRITICAL
  // banner. Mint the live state through the API: (1) a throwaway
  // UNREGISTERED org (the monitor's own target class — the demo org is
  // GST-registered and stays quiet by doctrine); (2) an APPROVED
  // S$1.1M 9% invoice issued today (inside the rolling 12-month
  // window); (3) the live compute — the sprint's own
  // GET /gst/turnover-status/ — must answer CRITICAL at 110.00% BEFORE
  // the browser walk; (4) the GST F5 tab renders the banner with the
  // level, the pct and the IRAS 30-day duty.
  const capEmail = `p155-capture-${Date.now()}@example.com`;
  const reg = await httpJson("/api/v1/auth/register/", "POST", {
    email: capEmail,
    password: "Capture!Pw155x",
    full_name: "P155 Capture Owner",
  });
  if (reg.status !== 201 || !reg.body.tokens || !reg.body.tokens.access) {
    throw new Error(
      `the register failed: ${reg.status} ${JSON.stringify(reg.body).slice(0, 400)}`
    );
  }
  const capToken = reg.body.tokens.access;
  // the ACRA "other entities" UEN format: T/S + YY + 2 letters + 4 digits
  // + letter (the P155MON… shape the first run tried is NOT an ACRA
  // format — the 400 this session caught live)
  const capUen = `T26KM${Date.now().toString().slice(-4)}L`;
  const orgCreate = await httpJson("/api/v1/organisations/", "POST", {
    name: "P155 Monitor Pte Ltd",
    legal_name: "P155 Monitor Pte Ltd",
    uen: capUen,
    gst_registered: false,
    fy_start_month: 1,
  }, capToken);
  if (orgCreate.status !== 201) {
    throw new Error(`the throwaway org create failed: ${orgCreate.status} ${JSON.stringify(orgCreate.body)}`);
  }
  const capOrgId = orgCreate.body.id;
  console.log(`[fixture] the throwaway unregistered org minted: ${capOrgId}`);

  // the seeded COA: pick the sales account; the seeded codes: the ZR
  // (zero-rated) row — the live catch: an UNREGISTERED org cannot
  // charge GST (the typed refusal names it), and the zero-rated
  // supplies ARE the monitor's Box 2 basis (Box 1 + Box 2 — the IRAS
  // taxable-turnover class), so a ZR line feeds the compute at full
  // value with zero GST charged.
  const accounts = await httpJson(`/api/v1/${capOrgId}/accounts/`, "GET", null, capToken);
  const salesAccount = (accounts.body.results || []).find(
    (a) => /sales|revenue/i.test(a.name || "")
  ) || (accounts.body.results || [])[0];
  if (!salesAccount) throw new Error("no account on the throwaway org's seeded COA");
  const codes = await httpJson(`/api/v1/${capOrgId}/gst/tax-codes/`, "GET", null, capToken);
  // the ZR (zero-rated) row — the catalogue's own shape is
  // is_gst_charged=True at rate 0 (a zero-rated supply IS a taxable
  // supply at 0%); the CONTRACT is the Box 2 supply mapping (the
  // monitor's own basis), so pick by f5_supply_box, never the flag
  // (this session's live catch)
  const zr = (codes.body.results || []).find(
    (c) => c.code === "ZR" && c.f5_supply_box === 2 && c.is_active
  );
  if (!zr) throw new Error("no ZR (zero-rated, box 2) tax code on the throwaway org");
  const contact = await httpJson(`/api/v1/${capOrgId}/invoicing/contacts/`, "POST", {
    name: "Meridian Trading",
    email: "meridian@example.com",
    is_customer: true,
  }, capToken);
  if (contact.status !== 201) {
    throw new Error(`the contact create failed: ${contact.status} ${JSON.stringify(contact.body)}`);
  }

  const inv = await httpJson(`/api/v1/${capOrgId}/invoicing/documents/`, "POST", {
    document_type: "SALES_INVOICE",
    contact_id: contact.body.id,
    issue_date: today,
    due_date: today,
    lines: [
      {
        account_id: salesAccount.id,
        description: "Consultancy retainer — the sprint capture fixture",
        quantity: 1,
        unit_price: "1100000.00",
        tax_code_id: zr.id,
      },
    ],
  }, capToken);
  if (inv.status !== 201) {
    throw new Error(`the invoice create failed: ${inv.status} ${JSON.stringify(inv.body)}`);
  }
  const approved = await httpJson(
    `/api/v1/${capOrgId}/invoicing/documents/${inv.body.id}/approve/`,
    "POST", {}, capToken
  );
  if (approved.status !== 200) {
    throw new Error(`the approve failed: ${approved.status} ${JSON.stringify(approved.body)}`);
  }
  console.log(`[fixture] the APPROVED S$1.1M zero-rated invoice minted: ${inv.body.id}`);

  // the sprint's own endpoint — the dogfood precheck: the live compute
  // must answer CRITICAL at 110.00% on the rolling window
  const status = await httpJson(
    `/api/v1/${capOrgId}/gst/turnover-status/`, "GET", null, capToken
  );
  if (status.status !== 200) {
    throw new Error(`the turnover-status read failed: ${status.status}`);
  }
  if (status.body.alert_level !== "CRITICAL" || status.body.monitored !== true) {
    throw new Error(
      `the live compute must answer CRITICAL/monitored — got ${status.body.alert_level}/${status.body.monitored}`
    );
  }
  console.log(
    `[fixture] the live compute: rolling ${status.body.rolling_12m_taxable} · ` +
    `${status.body.retrospective_pct}% · ${status.body.alert_level}`
  );

  // the browser walk: the throwaway owner's own F5 tab
  const capContext = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const cpage = await capContext.newPage();
  await cpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await cpage.fill('input[name="email"]', capEmail);
  await cpage.fill('input[name="password"]', "Capture!Pw155x");
  await cpage.click('button[type="submit"]');
  await cpage.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await cpage.goto(`${BASE}/reports`, { waitUntil: "networkidle" });
  await cpage.getByRole("tab", { name: /GST F5/i }).click();
  const banner = cpage.getByTestId("turnover-monitor-banner");
  await banner.waitFor({ timeout: 20000 });
  await shoot(cpage, "1672_turnover_banner_critical_session320", [
    [/GST registration threshold/i, true],
    [/compulsory registration reached/i, true],
    [/110\.00%/, true],
    [/within 30 days/i, true],
  ]);

  // cleanup: deactivate the throwaway org (soft delete — the sweep
  // targets is_active orgs only; the canonical substrate is untouched)
  const cleanup = await httpJson(`/api/v1/${capOrgId}/`, "DELETE", null, capToken);
  console.log(`[cleanup] the throwaway org deactivate: ${cleanup.status}`);
  await browser.close();
  console.log("ALL CAPTURES OK");
})().catch((e) => {
  console.error("CAPTURE FAILED:", e.message);
  process.exit(1);
});
