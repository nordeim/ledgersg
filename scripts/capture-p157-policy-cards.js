// P157 session-324 sprint surfaces: the canonical 8 (the standing set on
// the compacted canonical substrate — the P153/P154/P155/P156 captures'
// own convention) + the sprint's own 1690/1691 — the organisation policy
// surface's two cards (audit 1's M-12 + the reg-34 rider): a REAL PUT
// over a REAL substrate — a throwaway org whose owner saves the
// `require_mfa_for_roles` knob listing their own Owner role through the
// sprint's own policy endpoint (the response's stamped_enrolment_windows
// is 1 — the save-time grandfather stamps the factor-less owner's 14-day
// window; the card renders the coverage badge + the Required state),
// then the `gst_org_classification` knob (regulation_34_business — the
// DISCLOSURE-ONLY classification whose live notice rides the F5
// apportionment card); the whole state is minted through the live API —
// the sprint's own PUT /settings/policies/{key}/ endpoints — and the
// throwaway org is deactivated in cleanup).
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

  // 1682 — credit notes (the canonical CN-00001)
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.locator("#invoice-type-filter").selectOption("SALES_CREDIT_NOTE");
  await page.getByRole("heading", { name: /^Credit notes$/, level: 1 }).waitFor({ timeout: 20000 });
  await page.getByRole("textbox", { name: /search credit notes/i }).fill("CN-00001");
  await page.getByText("CN-00001").first().waitFor({ timeout: 20000 });
  await shoot(page, "1682_credit_notes_canonical_substrate_session324", [
    [/CN-00001/, true],
  ]);

  // 1683 — invoices (the canonical set)
  await page.locator("#invoice-type-filter").selectOption("SALES_INVOICE");
  await page.getByRole("heading", { name: /^Invoices$/, level: 1 }).waitFor({ timeout: 20000 });
  await shoot(page, "1683_invoices_canonical_set_session324", [
    [/INV-00001/, true],
  ]);

  // 1684 — the GST F5 panel (a computed return's boxes)
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /GST F5/i }).click();
  await page.waitForTimeout(2000);
  const f5row = page.getByRole("row").filter({ hasText: "2026" }).first();
  await f5row.waitFor({ state: "visible", timeout: 20000 });
  const expandRow = f5row.getByRole("button", { name: /view boxes/i });
  if (await expandRow.count()) { await expandRow.click(); await page.waitForTimeout(600); }
  await shoot(page, "1684_gst_f5_computed_session324", [
    [/2026/, true],
    [/Due/, true],
  ]);

  // 1685 — aged AR (the netted 1417.00)
  await page.getByRole("tab", { name: /Aged AR \/ AP/i }).click();
  await page.waitForTimeout(2000);
  await page.getByText("1,417.00").first().waitFor({ timeout: 20000 });
  await shoot(page, "1685_aged_ar_canonical_netted_session324", [
    [/1,417\.00/, true],
  ]);

  // 1686 — trial balance
  await page.getByRole("tab", { name: /Trial Balance/i }).click();
  await page.waitForTimeout(2000);
  await shoot(page, "1686_trial_balance_session324", [
    [/trial balance/i, true],
  ]);

  // 1687 — dashboard (mirrors the aged total)
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await shoot(page, "1687_dashboard_canonical_mirror_session324", [
    [/1,417\.00/, true],
  ]);

  // 1688 — banking accounts
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByText(/Demo Operating/i).first().waitFor({ timeout: 20000 });
  await shoot(page, "1688_banking_accounts_canonical_session324", [
    [/Demo Operating/i, true],
  ]);

  // 1689 — the mobile nav open (the responsive surface)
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
  await shoot(mpage, "1689_mobile_nav_open_session324", [
    [/Dashboard/, true],
    [/Invoices/, true],
  ]);

  // 1690 + 1691 — THE SPRINT'S OWN SURFACES: the organisation policy
  // cards. Mint the live state through the API on a throwaway org whose
  // owner saves the sprint's own two knobs: (1) require_mfa_for_roles
  // listing their own Owner role (the response's
  // stamped_enrolment_windows MUST be 1 — the save-time grandfather
  // stamps the factor-less owner's 14-day window, the dogfood precheck);
  // (2) gst_org_classification = regulation_34_business. The browser walk
  // renders the settings page's two cards with the saved states.
  const capEmail = `p157-capture-${Date.now()}@example.com`;
  const reg = await httpJson("/api/v1/auth/register/", "POST", {
    email: capEmail,
    password: "Capture!Pw157x",
    full_name: "P157 Capture Owner",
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
    name: "P157 Policy Pte Ltd",
    legal_name: "P157 Policy Pte Ltd",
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

  // the sprint's own policy save #1 — the MFA knob. The dogfood
  // precheck pins the NEVER-WEAKEN story: the org-creation bootstrap
  // (P150/H-01) already stamped the factor-less creator's 14-day window
  // at org-create, so the policy save stamps NOTHING (an ACTIVE window
  // is never moved) — stamped_enrolment_windows === 0 is the honest
  // expected answer here; the fresh-window stamping itself is pinned by
  // the backend suite (the NULL-deadline + past-deadline rescue rows).
  const mfaSave = await httpJson(
    `/api/v1/${capOrgId}/settings/policies/require_mfa_for_roles/`, "PUT",
    { roles: ["Owner"] }, capToken
  );
  if (mfaSave.status !== 200 || mfaSave.body.stamped_enrolment_windows !== 0) {
    throw new Error(
      `the save must answer 200 with stamped 0 (the creator's bootstrap window is ACTIVE — the never-weaken rule) — got ${mfaSave.status} ${JSON.stringify(mfaSave.body).slice(0, 300)}`
    );
  }
  console.log(`[fixture] the MFA knob saved: ${JSON.stringify(mfaSave.body.setting_value)} · stamped ${mfaSave.body.stamped_enrolment_windows} (the bootstrap window's never-weaken pin)`);

  // the policy list must carry the row (the GET surface's own dogfood)
  const list = await httpJson(
    `/api/v1/${capOrgId}/settings/policies/`, "GET", null, capToken
  );
  if (list.status !== 200 || (list.body.results || []).length !== 1) {
    throw new Error(`the policy list must carry the saved row — got ${list.status} ${JSON.stringify(list.body).slice(0, 200)}`);
  }

  // the browser walk #1: the settings page's MFA policy card
  const capContext = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const cpage = await capContext.newPage();
  await cpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await cpage.fill('input[name="email"]', capEmail);
  await cpage.fill('input[name="password"]', "Capture!Pw157x");
  await cpage.click('button[type="submit"]');
  await cpage.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await cpage.goto(`${BASE}/settings`, { waitUntil: "networkidle" });
  const mfaCard = cpage.getByTestId("mfa-policy-card");
  await mfaCard.waitFor({ timeout: 20000 });
  await cpage.waitForTimeout(500);
  // the owner is a MANAGER: the save control renders; the stored state
  // rides the coverage badge + the Required chip
  const ownerToggle = cpage.getByTestId("mfa-policy-role-Owner");
  await ownerToggle.waitFor({ timeout: 20000 });
  if ((await ownerToggle.getAttribute("aria-pressed")) !== "true") {
    throw new Error("the Owner toggle must render Required (the stored policy)");
  }
  await mfaCard.scrollIntoViewIfNeeded();
  await cpage.waitForTimeout(300);
  await shoot(cpage, "1690_mfa_policy_card_saved_session324", [
    [/MFA policy/i, true],
    [/1 role requires MFA/i, true],
    [/Owner/, true],
    [/enrolment window/i, true],
  ]);

  // the sprint's own policy save #2 — the classification knob
  const classSave = await httpJson(
    `/api/v1/${capOrgId}/settings/policies/gst_org_classification/`, "PUT",
    { classification: "regulation_34_business" }, capToken
  );
  if (classSave.status !== 200 ||
      classSave.body.setting_value.classification !== "regulation_34_business") {
    throw new Error(
      `the classification save failed: ${classSave.status} ${JSON.stringify(classSave.body).slice(0, 300)}`
    );
  }
  console.log(`[fixture] the classification saved: ${JSON.stringify(classSave.body.setting_value)}`);

  // the browser walk #2: the GST classification card (the reg-34 badge)
  await cpage.reload({ waitUntil: "networkidle" });
  const classCard = cpage.getByTestId("gst-classification-card");
  await classCard.waitFor({ timeout: 20000 });
  await classCard.scrollIntoViewIfNeeded();
  await cpage.waitForTimeout(400);
  await shoot(cpage, "1691_gst_classification_card_saved_session324", [
    [/GST classification/i, true],
    [/Regulation 34 business/i, true],
    [/box-override path/i, true],
    [/DISCLOSURE-ONLY|never change|never move/i, true],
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
