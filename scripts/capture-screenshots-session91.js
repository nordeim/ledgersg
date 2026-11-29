// Session-91 screenshot capture — the P45 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/312-319_*_session91.png).
// P45 headline: the follow-through truth — the credit-note creation UI.
// The void dialog's own instruction ("paid invoices require a credit note
// instead", the P8/G-3 posture) finally has an in-app producer: the
// Issue-credit-note CTA on issued invoices, the locked-contact form
// against a specific original, the remaining-creditable display (the
// advisory mirror of the backend's locked cumulative cap), and the
// related_document_id list filter (the already-credited query).
// The captures: the CTA on the invoice detail, the form blank, the form
// filled with the live total, the cap-warning state, the created
// credit-note detail (the P40 credit framing + the Original badge), the
// credit-notes list, the dashboard, the mobile nav open.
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
    if (payload) headers["Content-Length"] = payload.length;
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
  // Resolve the substrate: an APPROVED invoice (not the e2e marker) + token.
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const docs = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?page_size=50&type=SALES_INVOICE`,
    "GET",
    null,
    token
  );
  const original = docs.body.results.find(
    (d) => d.status === "APPROVED" && d.reference !== "E2E-P45-ORIGINAL"
  );
  if (!original) throw new Error("no APPROVED invoice for the captures");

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

  // 312 — the P45 FEATURE surface: the invoice detail with the new CTA.
  await page.goto(`${BASE}/invoices/${original.id}`, { waitUntil: "networkidle" });
  await page.waitForTimeout(1200);
  await shoot(page, "312_invoice_detail_credit_note_cta_session91", [
    [/Issue credit note/, true],
    [new RegExp(original.document_number), true],
    [/Record Payment/, true],
  ]);

  // 313 — the credit-note form, blank: the original context, the locked
  // contact, the remaining creditable.
  await page.getByRole("link", { name: /issue credit note/i }).click();
  await page.waitForURL(new RegExp(`/invoices/${original.id}/credit-note`), {
    timeout: 20000,
  });
  await page.waitForTimeout(1500);
  await shoot(page, "313_credit_note_form_blank_session91", [
    [new RegExp(`Credit note against ${original.document_number}`), true],
    [/Customer \(locked\)/, true],
    [/Remaining creditable/, true],
    [/Credit Lines/, true],
  ]);

  // 314 — the form filled: a line entered, the live total (30.00 + 9% =
  // 32.70), the remaining creditable alongside.
  await page
    .getByLabel(/line 1 description/i)
    .fill("P45 capture — returned goods");
  await page.getByRole("combobox", { name: /line 1 account/i }).click();
  await page.getByRole("option").first().click();
  await page.getByLabel(/line 1 unit price/i).fill("30");
  await page.waitForTimeout(800);
  // input VALUES never appear in textContent — read the line's inputs
  // directly (the repo's DOM-truth convention covers rendered text; the
  // entered values get asserted through the input API).
  const descValue = await page
    .getByLabel(/line 1 description/i)
    .inputValue();
  if (descValue !== "P45 capture — returned goods") {
    throw new Error(`314: description input value wrong: ${descValue}`);
  }
  await shoot(page, "314_credit_note_form_filled_session91", [
    [/32\.70/, true],
    [/Remaining creditable/, true],
  ]);

  // 315 — the cap-warning state: an entry beyond the remaining creditable
  // (999999 × 30 + 9% ≫ the remaining).
  await page.getByLabel(/line 1 quantity/i).fill("999999");
  await page.waitForTimeout(800);
  await shoot(page, "315_credit_note_cap_warning_session91", [
    [/exceeds the remaining creditable/, true],
  ]);
  // reset the entry for the creation captures
  await page.getByLabel(/line 1 quantity/i).fill("1");

  // 316 — the created credit-note detail: create through the real form.
  await page.getByRole("button", { name: /issue credit note/i }).click();
  const cnHeading = page.getByRole("heading", { name: /^CN-\d+/, level: 1 });
  await cnHeading.waitFor({ timeout: 20000 });
  await page.waitForTimeout(800);
  const cnNumber = ((await cnHeading.innerText()).match(/CN-\d+/) || [""])[0];
  await shoot(page, "316_created_credit_note_detail_session91", [
    [new RegExp(cnNumber), true],
    [/Amount Applied/, true],
    [/Amount Unapplied/, true],
    [new RegExp(`Original ${original.document_number}`), true],
  ]);

  // 317 — the credit-notes list (the type filter): the new CN row.
  await page.getByRole("link", { name: /^Invoices$/ }).first().click();
  await page.waitForTimeout(1200);
  await page.getByLabel(/filter by document type/i).selectOption("SALES_CREDIT_NOTE");
  await page.waitForTimeout(1500);
  await shoot(page, "317_credit_notes_list_session91", [
    [/Credit notes/, true],
    [new RegExp(cnNumber), true],
  ]);

  // 318 — the dashboard (the standing set).
  await page.getByRole("link", { name: /^Dashboard$/ }).first().click();
  await page.waitForTimeout(1500);
  await shoot(page, "318_dashboard_session91", [
    [/Command Center/, true],
  ]);

  // 319 — the mobile nav open (the standing set, the named focus's view).
  const mobile = await browser.newContext({
    viewport: { width: 375, height: 800 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const mpage = await mobile.newPage();
  await mpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await mpage.fill('input[name="email"]', "demo@ledgersg.sg");
  await mpage.fill('input[name="password"]', "demo1234pass");
  await mpage.click('button[type="submit"]');
  await mpage.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await mpage.waitForTimeout(1200);
  const navToggle = mpage.getByRole("button", { name: /toggle menu|open menu|menu/i }).first();
  if (await navToggle.count()) {
    await navToggle.click();
    await mpage.waitForTimeout(600);
  }
  await shoot(mpage, "319_mobile_nav_open_session91", [
    [/Dashboard/, true],
  ]);

  // The substrate hygiene: void the capture's credit note (the P45 marker).
  const cnList = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&related_document_id=${original.id}`,
    "GET",
    null,
    token
  );
  const created = cnList.body.results.find((d) => d.document_number === cnNumber);
  if (created) {
    const voided = await httpJson(
      `/api/v1/${orgId}/invoicing/documents/${created.id}/void/`,
      "POST",
      { reason: "P45 screenshot-capture cleanup" },
      token
    );
    console.log(`[hygiene] void ${cnNumber}: ${voided.status === 200 ? "OK" : voided.status}`);
  }

  console.log(`\n[done] 8 captures, all DOM-truth-asserted, ${hashes.size} md5-unique`);
  await browser.close();
})().catch((e) => {
  console.error("CAPTURE ERROR:", e);
  process.exit(1);
});
