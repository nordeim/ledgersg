// P158 session-326 sprint surfaces: the canonical 8 (the standing set on
// the compacted canonical substrate — the P153-P157 captures' own
// convention) + the sprint's own 1700/1701 — the buyer-side debit-note
// netting (audit 1's L-08): a REAL state over a REAL substrate — a
// throwaway org carrying an approved purchase invoice (1,000 + 90) and
// an approved PURCHASE_DEBIT_NOTE correcting it (200 + 18, the
// related_document pairing), both minted through the live API; the aged
// AP tab renders the netted 872.00 (1,090 - 218 — the P47 allocation
// doctrine extended to the buyer's debit note), and the generated F5
// carries the netted boxes (Box 5 = 800.00, Box 7 = 72.00 — the audit's
// own named boxes); the throwaway org is deactivated in cleanup.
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

  // 1692 — credit notes (the canonical CN-00001)
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.locator("#invoice-type-filter").selectOption("SALES_CREDIT_NOTE");
  await page.getByRole("heading", { name: /^Credit notes$/, level: 1 }).waitFor({ timeout: 20000 });
  await page.getByRole("textbox", { name: /search credit notes/i }).fill("CN-00001");
  await page.getByText("CN-00001").first().waitFor({ timeout: 20000 });
  await shoot(page, "1692_credit_notes_canonical_substrate_session326", [
    [/CN-00001/, true],
  ]);

  // 1693 — invoices (the canonical set)
  await page.locator("#invoice-type-filter").selectOption("SALES_INVOICE");
  await page.getByRole("heading", { name: /^Invoices$/, level: 1 }).waitFor({ timeout: 20000 });
  await shoot(page, "1693_invoices_canonical_set_session326", [
    [/INV-00001/, true],
  ]);

  // 1694 — the GST F5 panel (a computed return's boxes)
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /GST F5/i }).click();
  await page.waitForTimeout(2000);
  const f5row = page.getByRole("row").filter({ hasText: "2026" }).first();
  await f5row.waitFor({ state: "visible", timeout: 20000 });
  const expandRow = f5row.getByRole("button", { name: /view boxes/i });
  if (await expandRow.count()) { await expandRow.click(); await page.waitForTimeout(600); }
  await shoot(page, "1694_gst_f5_computed_session326", [
    [/2026/, true],
    [/Due/, true],
  ]);

  // 1695 — aged AR (the netted 1417.00)
  await page.getByRole("tab", { name: /Aged AR \/ AP/i }).click();
  await page.waitForTimeout(2000);
  await page.getByText("1,417.00").first().waitFor({ timeout: 20000 });
  await shoot(page, "1695_aged_ar_canonical_netted_session326", [
    [/1,417\.00/, true],
  ]);

  // 1696 — trial balance
  await page.getByRole("tab", { name: /Trial Balance/i }).click();
  await page.waitForTimeout(2000);
  await shoot(page, "1696_trial_balance_session326", [
    [/trial balance/i, true],
  ]);

  // 1697 — dashboard (mirrors the aged total)
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await shoot(page, "1697_dashboard_canonical_mirror_session326", [
    [/1,417\.00/, true],
  ]);

  // 1698 — banking accounts
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByText(/Demo Operating/i).first().waitFor({ timeout: 20000 });
  await shoot(page, "1698_banking_accounts_canonical_session326", [
    [/Demo Operating/i, true],
  ]);

  // 1699 — the mobile nav open (the responsive surface)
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
  await shoot(mpage, "1699_mobile_nav_open_session326", [
    [/Dashboard/, true],
    [/Invoices/, true],
  ]);

  // ── 1700 + 1701 — THE SPRINT'S OWN SURFACES: the buyer-side
  // debit-note netting (audit 1's L-08). Mint the live state through the
  // API on a throwaway org: an approved PURCHASE_INVOICE (1,000 + 90 =
  // 1,090 incl) and an approved PURCHASE_DEBIT_NOTE correcting it
  // (200 + 18 = 218 incl, the related_document pairing) — the aged AP
  // nets 1,090 - 218 = 872.00 (the P47 allocation doctrine extended to
  // the buyer's debit note) and the generated F5 carries the netted
  // boxes (Box 5 = 800.00, Box 7 = 72.00 — the audit's named boxes).
  const capEmail = `p158-capture-${Date.now()}@example.com`;
  const reg = await httpJson("/api/v1/auth/register/", "POST", {
    email: capEmail,
    password: "Capture!Pw158x",
    full_name: "P158 Capture Owner",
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
    name: "P158 RC Pte Ltd",
    legal_name: "P158 RC Pte Ltd",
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
  console.log(`[fixture] the throwaway org minted: ${capOrgId}`);

  // the supplier contact
  const contactCreate = await httpJson(
    `/api/v1/${capOrgId}/invoicing/contacts/`, "POST",
    { name: "Overseas Parts Pte Ltd", contact_type: "SUPPLIER",
      email: "ap@overseasparts.example.sg", uen: "519234567K",
      address_line_1: "1 Jurong East", city: "Singapore", country: "SG" },
    capToken
  );
  if (contactCreate.status !== 201) {
    throw new Error(`the supplier contact failed: ${contactCreate.status} ${JSON.stringify(contactCreate.body).slice(0, 300)}`);
  }
  const contactId = contactCreate.body.id;

  // the org-seeded catalogue + chart (the org-creation seed's own 8
  // codes + the SFRS chart): TX + the 6100 expense account
  const codes = await httpJson(
    `/api/v1/${capOrgId}/gst/tax-codes/?is_active=true`, "GET", null, capToken
  );
  const tx = (codes.body.results || []).find((c) => c.code === "TX");
  if (!tx) throw new Error("the org seed must carry TX");
  const accounts = await httpJson(
    `/api/v1/${capOrgId}/accounts/?is_active=true`, "GET", null, capToken
  );
  const expense = (accounts.body.results || []).find(
    (a) => a.code === "6100" || /Rent Expense/i.test(a.name || "")
  );
  if (!expense) throw new Error("the org chart must carry the 6100 expense account");

  // the purchase invoice (1,000 + 90 = 1,090 incl) — approved
  const piCreate = await httpJson(
    `/api/v1/${capOrgId}/invoicing/documents/`, "POST",
    { document_type: "PURCHASE_INVOICE", contact_id: contactId,
      issue_date: "2026-06-10", due_date: "2026-07-10",
      lines: [{ account_id: expense.id, description: "P158 capture purchase",
                quantity: 1, unit_price: "1000.00", tax_code_id: tx.id }] },
    capToken
  );
  if (piCreate.status !== 201) {
    throw new Error(`the PI failed: ${piCreate.status} ${JSON.stringify(piCreate.body).slice(0, 300)}`);
  }
  const piId = piCreate.body.id;
  const piApprove = await httpJson(
    `/api/v1/${capOrgId}/invoicing/documents/${piId}/approve/`, "POST", {}, capToken
  );
  if (piApprove.status !== 200) {
    throw new Error(`the PI approve failed: ${piApprove.status} ${JSON.stringify(piApprove.body).slice(0, 300)}`);
  }

  // the purchase debit note (200 + 18 = 218 incl) against it — approved
  const pdnCreate = await httpJson(
    `/api/v1/${capOrgId}/invoicing/documents/`, "POST",
    { document_type: "PURCHASE_DEBIT_NOTE", contact_id: contactId,
      issue_date: "2026-06-20", due_date: "2026-07-20",
      related_document_id: piId,
      lines: [{ account_id: expense.id, description: "P158 capture shortfall debit note",
                quantity: 1, unit_price: "200.00", tax_code_id: tx.id }] },
    capToken
  );
  if (pdnCreate.status !== 201) {
    throw new Error(`the PDN failed: ${pdnCreate.status} ${JSON.stringify(pdnCreate.body).slice(0, 300)}`);
  }
  const pdnId = pdnCreate.body.id;
  const pdnApprove = await httpJson(
    `/api/v1/${capOrgId}/invoicing/documents/${pdnId}/approve/`, "POST", {}, capToken
  );
  if (pdnApprove.status !== 200) {
    throw new Error(`the PDN approve failed: ${pdnApprove.status} ${JSON.stringify(pdnApprove.body).slice(0, 300)}`);
  }
  console.log(`[fixture] PI ${piId} + PDN ${pdnId} approved — the netting substrate`);

  // the F5 period + the compute (Box 5 = 800, Box 7 = 72)
  const periods = await httpJson(
    `/api/v1/${capOrgId}/gst/returns/`, "POST",
    { filing_frequency: "QUARTERLY", start_date: "2026-04-01", periods: 1 },
    capToken
  );
  if (periods.status !== 201 || !(periods.body.results || []).length) {
    throw new Error(`the return period failed: ${periods.status} ${JSON.stringify(periods.body).slice(0, 300)}`);
  }
  const returnId = periods.body.results[0].id;
  const gen = await httpJson(
    `/api/v1/${capOrgId}/gst/returns/${returnId}/`, "POST", {}, capToken
  );
  if (gen.status !== 200) {
    throw new Error(`the generate failed: ${gen.status} ${JSON.stringify(gen.body).slice(0, 300)}`);
  }
  console.log(`[fixture] the F5 generated — Box 5 ${gen.body.boxes.box5_total_taxable_purchases} · Box 7 ${gen.body.boxes.box7_input_tax_claimable}`);
  if (gen.body.boxes.box5_total_taxable_purchases !== "800.0000" && gen.body.boxes.box5_total_taxable_purchases !== "800.00") {
    throw new Error(`the netted Box 5 failed: ${gen.body.boxes.box5_total_taxable_purchases} (expected 800)`);
  }
  if (gen.body.boxes.box7_input_tax_claimable !== "72.0000" && gen.body.boxes.box7_input_tax_claimable !== "72.00") {
    throw new Error(`the netted Box 7 failed: ${gen.body.boxes.box7_input_tax_claimable} (expected 72)`);
  }

  // the aged AP dogfood — 872.00 netted (1,090 - 218)
  const agedAp = await httpJson(
    `/api/v1/${capOrgId}/reports/aged/?type=payables&as_at=2026-12-09`,
    "GET", null, capToken
  );
  const apTotal = parseFloat(agedAp.body.totals.outstanding_total).toFixed(2);
  if (apTotal !== "872.00") {
    throw new Error(`the netted aged AP failed: ${apTotal} (expected 872.00)`);
  }
  console.log(`[fixture] the aged AP nets ${apTotal} (1,090 - 218)`);

  // the browser walk — the throwaway org's owner sees the two surfaces
  const capContext = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const cpage = await capContext.newPage();
  await cpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await cpage.fill('input[name="email"]', capEmail);
  await cpage.fill('input[name="password"]', "Capture!Pw158x");
  await cpage.click('button[type="submit"]');
  await cpage.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });

  // 1700 — the aged AP tab: the netted payable (872.00)
  await cpage.getByRole("link", { name: /^Reports$/ }).click();
  await cpage.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await cpage.getByRole("tab", { name: /Aged AR \/ AP/i }).click();
  await cpage.waitForTimeout(2500);
  await cpage.getByText("872.00").first().waitFor({ timeout: 20000 });
  await shoot(cpage, "1700_aged_ap_pdn_netted_session326", [
    [/872\.00/, true],
    [/Overseas Parts/i, true],
  ]);

  // 1701 — the F5 panel: the netted boxes (Box 5 = 800, Box 7 = 72)
  await cpage.getByRole("tab", { name: /GST F5/i }).click();
  await cpage.waitForTimeout(2000);
  const capRow = cpage.getByRole("row").filter({ hasText: "2026" }).first();
  await capRow.waitFor({ state: "visible", timeout: 20000 });
  const capExpand = capRow.getByRole("button", { name: /view boxes/i });
  if (await capExpand.count()) { await capExpand.click(); await cpage.waitForTimeout(800); }
  // the panel renders the P146 whole-dollar FILING presentation (the
  // value boxes drop cents toward zero — Box 5 reads "800") while the
  // tax boxes keep their exact figures (Box 7 reads "72.00")
  await shoot(cpage, "1701_gst_f5_pdn_netted_boxes_session326", [
    [/Total taxable purchases\s*800/, true],
    [/Input tax claimed\s*72\.00/, true],
  ]);

  // the cleanup — the throwaway org is deactivated (the P157 convention)
  const cleanup = await httpJson(`/api/v1/${capOrgId}/`, "DELETE", null, capToken);
  console.log(`[cleanup] the throwaway org deactivate: ${cleanup.status}`);

  await browser.close();
  console.log("[capture] P158 complete — 8 canonical + the sprint's own 2");
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
