#!/usr/bin/env node
// P154 session-318 sprint surfaces: the canonical 8 (the standing set
// on the compacted canonical substrate — the P153 capture's own
// convention) + the sprint's own 1656 — the segregation refusal dialog
// (audit 1's M-07's typed reviewer_filer_same refusal rendered in the
// filing dialog: a REVIEWED return reviewed by the demo Owner in a
// multi-filer org, refused at the Mark-as-filed click with the
// actionable copy; the state is minted through the live API).
const path = require("path");
const {
  chromium,
} = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const crypto = require("crypto");

const BASE = "http://localhost:3000";
const API = "http://127.0.0.1:8000";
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

  // 1648 — credit notes (the canonical CN-00001)
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.locator("#invoice-type-filter").selectOption("SALES_CREDIT_NOTE");
  await page.getByRole("heading", { name: /^Credit notes$/, level: 1 }).waitFor({ timeout: 20000 });
  await page.getByRole("textbox", { name: /search credit notes/i }).fill("CN-00001");
  await page.getByText("CN-00001").first().waitFor({ timeout: 20000 });
  await shoot(page, "1648_credit_notes_canonical_substrate_session318", [
    [/CN-00001/, true],
  ]);

  // 1649 — invoices (the canonical set)
  await page.locator("#invoice-type-filter").selectOption("SALES_INVOICE");
  await page.getByRole("heading", { name: /^Invoices$/, level: 1 }).waitFor({ timeout: 20000 });
  await shoot(page, "1649_invoices_canonical_set_session318", [
    [/INV-00001/, true],
  ]);

  // 1650 — the GST F5 panel (a computed return's boxes) — the P153
  // capture's own wait shape (the row filter, never a named table)
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /GST F5/i }).click();
  await page.waitForTimeout(2000);
  const f5row = page.getByRole("row").filter({ hasText: "2026" }).first();
  await f5row.waitFor({ state: "visible", timeout: 20000 });
  const expandRow = f5row.getByRole("button", { name: /view boxes/i });
  if (await expandRow.count()) { await expandRow.click(); await page.waitForTimeout(600); }
  await shoot(page, "1650_gst_f5_computed_session318", [
    [/2026/, true],
    [/Due/, true],
  ]);

  // 1651 — aged AR (the netted 1417.00)
  await page.getByRole("tab", { name: /Aged AR \/ AP/i }).click();
  await page.waitForTimeout(2000);
  await page.getByText("1,417.00").first().waitFor({ timeout: 20000 });
  await shoot(page, "1651_aged_ar_canonical_netted_session318", [
    [/1,417\.00/, true],
  ]);

  // 1652 — trial balance
  await page.getByRole("tab", { name: /Trial Balance/i }).click();
  await page.waitForTimeout(2000);
  await shoot(page, "1652_trial_balance_session318", [
    [/trial balance/i, true],
  ]);

  // 1653 — dashboard (mirrors the aged total)
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await shoot(page, "1653_dashboard_canonical_mirror_session318", [
    [/1,417\.00/, true],
  ]);

  // 1654 — banking accounts
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByText(/Demo Operating/i).first().waitFor({ timeout: 20000 });
  await shoot(page, "1654_banking_accounts_canonical_session318", [
    [/Demo Operating/i, true],
  ]);

  // 1655 — the mobile nav open (the responsive surface)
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
  // the session-188 convention: the open-navigation trigger → the dialog
  await mpage.getByRole("button", { name: /open navigation/i }).first().click();
  await mpage.getByRole("dialog").waitFor({ timeout: 15000 });
  await mpage.waitForTimeout(900);
  await shoot(mpage, "1655_mobile_nav_open_session318", [
    [/Dashboard/, true],
    [/Invoices/, true],
  ]);

  // 1656 — THE SPRINT'S OWN SURFACE: the segregation refusal dialog.
  // Mint the live state through the API: (1) a second filing-capable
  // member (the multi-filer org); (2) a REVIEWED return for a free
  // 2026 period, reviewed by the demo Owner; (3) the Owner's own
  // Mark-as-filed click meets the typed reviewer_filer_same refusal —
  // the dialog stays open with the actionable copy.
  const memberEmail = `p154-capture-${Date.now()}@example.com`;
  const reg = await httpJson("/api/v1/auth/register/", "POST", {
    email: memberEmail,
    password: "Capture!Pw154x",
    full_name: "P154 Capture Filer",
  });
  const memberToken = reg.body.tokens.access;
  // the demo org's roles: find the filing-capable role + invite the member
  const roles = await httpJson(`/api/v1/${orgId}/roles/`, "GET", null, token);
  const filerRole = (roles.body.results || []).find((r) => r.can_file_gst === true);
  if (!filerRole) { throw new Error("no filing-capable role on the demo org"); }
  const invite = await httpJson(`/api/v1/${orgId}/members/`, "POST", {
    email: memberEmail,
    role_id: filerRole.id,
  }, token);
  const inviteKind = invite.body.kind;
  console.log(`[fixture] the second filer invited (kind=${inviteKind})`);
  // the membership must be ACCEPTED for the census — the P87 direct
  // invite path (an existing user) creates PENDING; accept it via the
  // member's own accept endpoint
  const memberMemberships = await httpJson("/api/v1/auth/invitations/", "GET", null, memberToken);
  const pending = (memberMemberships.body.results || []).find(
    (m) => m.org && m.org.id === orgId
  );
  if (pending) {
    await httpJson(`/api/v1/auth/invitations/${pending.id}/accept/`, "POST", {}, memberToken);
    console.log("[fixture] the second filer accepted — the multi-filer org shape");
  } else {
    throw new Error("the pending membership was not found for the second filer");
  }

  // find a free 2026 period (no return yet) and mint the REVIEWED return
  // the substrate/P150 mint shapes: the creation is the periods
  // envelope {filing_frequency, start_date, periods} (the id rides
  // results[0]); the compute is the detail URL's own POST ?force=true
  let minted = null;
  const list0 = await httpJson(
    `/api/v1/${orgId}/gst/returns/?year=2026`, "GET", null, token
  );
  const taken = new Set((list0.body.results || []).map((r) => r.period_start));
  for (const month of [4, 6, 7, 8, 9, 10, 11]) {
    const start = `2026-${String(month).padStart(2, "0")}-01`;
    if (taken.has(start)) continue;
    const created = await httpJson(`/api/v1/${orgId}/gst/returns/`, "POST", {
      filing_frequency: "MONTHLY",
      start_date: start,
      periods: 1,
    }, token);
    if (created.status !== 201 && created.status !== 200) continue;
    const row = (created.body.results || [])[0];
    if (!row) continue;
    const computed = await httpJson(
      `/api/v1/${orgId}/gst/returns/${row.id}/?force=true`,
      "POST", {}, token
    );
    if (computed.status !== 200) { continue; }
    const reviewed = await httpJson(
      `/api/v1/${orgId}/gst/returns/${row.id}/review/`,
      "POST", {}, token
    );
    if (reviewed.status !== 200) { continue; }
    minted = row;
    break;
  }
  if (!minted) throw new Error("could not mint a REVIEWED return in a free 2026 period");
  console.log(`[fixture] the REVIEWED return minted: ${minted.id}`);

  // the dialog journey: File → the checklist dialog → Mark as filed →
  // the typed segregation refusal renders in-dialog
  // the fixture minted through the RAW API — the page's react-query
  // cache cannot know it (no mutation seam); a fresh reload forces the
  // network refetch (the stale-cache trap this session found live)
  await page.goto(`${BASE}/reports`, { waitUntil: "networkidle" });
  await page.getByRole("tab", { name: /GST F5/i }).click();
  await page.waitForTimeout(2500);
  const mintedRow = page
    .getByRole("row")
    .filter({ hasText: minted.period_start + " → " + minted.period_end })
    .first();
  await mintedRow.waitFor({ state: "visible", timeout: 20000 });
  await mintedRow.getByRole("button", { name: /^file$/i }).click();
  await page.getByRole("dialog").waitFor({ timeout: 20000 });
  await page.getByRole("button", { name: /mark as filed/i }).click();
  const refusal = page.getByTestId("segregation-refusal");
  await refusal.waitFor({ timeout: 20000 });
  await shoot(page, "1656_segregation_refusal_dialog_session318", [
    [/segregation of duties/i, true],
    [/another member with filing/i, true],
  ]);

  // cleanup: delete the minted REVIEWED return row (the substrate stays
  // canonical) — direct API delete is refused by the immutability
  // doctrine? A REVIEWED (not FILED) row may be deleted by the owner.
  const cleanup = await httpJson(`/api/v1/${orgId}/gst/returns/${minted.id}/`, "DELETE", null, token);
  console.log(`[cleanup] the REVIEWED return delete: ${cleanup.status}`);
  await browser.close();
  console.log("ALL CAPTURES OK");
})().catch((e) => {
  console.error("CAPTURE FAILED:", e.message);
  process.exit(1);
});
