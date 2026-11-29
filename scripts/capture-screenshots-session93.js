// Session-93 screenshot capture — the P46 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/320-327_*_session93.png).
// P46 headline: the green-gate-over-a-broken-state truth — the e2e
// marker-reuse contract (now provable by scripts/p46-probe-marker-reuse.js)
// + the credit-line pre-copy (the opt-in "Copy lines from {original}"
// button — the P45 register's own "suggested next").
// The captures: the form blank WITH the copy button, the form after the
// copy (the original's lines + the live total), the copy-button-disabled
// state, the copy-then-reduce created-CN detail, the credit-notes list,
// the dashboard, the invoices list, the mobile nav open.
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
  // Resolve the substrate: an APPROVED demo invoice WITH lines and NO
  // non-VOID credit notes (the copy's full total lands exactly on the
  // remaining creditable — the equality boundary, no warning) — NOT the
  // e2e marker's invoice (excluded by its dedicated marker contact).
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;

  const markerContacts = await httpJson(
    `/api/v1/${orgId}/invoicing/contacts/?search=E2E-P45-ORIGINAL`,
    "GET",
    null,
    token
  );
  const markerContactId = markerContacts.body.results[0]?.id ?? null;

  const invoices = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&status=APPROVED`,
    "GET",
    null,
    token
  );
  let original = null;
  for (const row of invoices.body.results) {
    if (markerContactId && row.contact_id === markerContactId) continue;
    const detail = await httpJson(
      `/api/v1/${orgId}/invoicing/documents/${row.id}/`,
      "GET",
      null,
      token
    );
    if (!detail.body.lines || detail.body.lines.length === 0) continue;
    const cns = await httpJson(
      `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&related_document_id=${row.id}`,
      "GET",
      null,
      token
    );
    const nonVoid = cns.body.results.filter((d) => d.status !== "VOID");
    if (nonVoid.length === 0) {
      original = detail.body;
      break;
    }
  }
  if (!original) throw new Error("no clean APPROVED invoice for the captures");
  const expectedTotal = Number(original.total_incl).toFixed(2);
  console.log(
    `[substrate] ${original.document_number} lines=${original.lines.length} total=${expectedTotal}`
  );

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

  // 320 — the P46 FEATURE surface: the form blank WITH the copy button.
  await page.goto(`${BASE}/invoices/${original.id}/credit-note`, {
    waitUntil: "networkidle",
  });
  await page.waitForTimeout(1500);
  await shoot(page, "320_credit_note_form_copy_button_session93", [
    [new RegExp(`Credit note against ${original.document_number}`), true],
    [/Customer \(locked\)/, true],
    [/Remaining creditable/, true],
    [new RegExp(`Copy lines from ${original.document_number}`), true],
  ]);
  // the empty start (the P45 safe-start design carried) — via the input API
  const blankDesc = await page.getByLabel(/line 1 description/i).inputValue();
  if (blankDesc !== "") throw new Error(`320: the form does not start empty: ${blankDesc}`);

  // 321 — the form after the copy: the original's lines + the live total.
  await page
    .getByRole("button", { name: new RegExp(`copy lines from ${original.document_number}`, "i") })
    .click();
  await page.waitForTimeout(1000);
  const copiedDesc = await page.getByLabel(/line 1 description/i).inputValue();
  if (copiedDesc !== original.lines[0].description) {
    throw new Error(`321: the description did not copy: ${copiedDesc}`);
  }
  await shoot(page, "321_credit_note_form_after_copy_session93", [
    [new RegExp(`Copy lines from ${original.document_number}`), true],
    [/Remaining creditable/, true],
    // the sidebar total = the original's total (toFixed(2), no comma);
    // equality with the remaining creditable → NO cap warning
    [new RegExp(`(?<!,)${expectedTotal.replace(".", "\\.")}`), true],
    [/exceeds the remaining creditable/, false],
  ]);

  // 322 — the copy-then-reduce flow in action: the copied line edited
  // down (the price-correction correction: 10 → 5), the total recomputes
  // (1 × 5.00 + 9% = 5.45), the remaining creditable unchanged, no
  // warning (within the cap). Also the button's terminal state: disabled
  // (verified via the API — a disabled button is visually near-identical
  // to 321, so the capture pins the REDUCED total instead).
  const copyButton = page.getByRole("button", {
    name: new RegExp(`copy lines from ${original.document_number}`, "i"),
  });
  if (!(await copyButton.isDisabled())) {
    throw new Error("322: the copy button is not disabled after the copy");
  }
  const copyTitle = await copyButton.getAttribute("title");
  if (!/already copied/i.test(copyTitle || "")) {
    throw new Error(`322: the copy button title does not explain the disabled state: ${copyTitle}`);
  }
  await page.getByLabel(/line 1 unit price/i).fill("5");
  await page.waitForTimeout(800);
  await shoot(page, "322_credit_note_form_reduced_session93", [
    [new RegExp(`Copy lines from ${original.document_number}`), true],
    [/Remaining creditable/, true],
    [/5\.45/, true],
    [/exceeds the remaining creditable/, false],
  ]);

  // 323 — the copy-then-edit flow's product: submit the corrected line,
  // the created CN detail (the P40 credit framing + the Original badge).
  await page.getByRole("button", { name: /issue credit note/i }).click();
  const cnHeading = page.getByRole("heading", { name: /^CN-\d+/, level: 1 });
  await cnHeading.waitFor({ timeout: 20000 });
  await page.waitForTimeout(800);
  const cnNumber = ((await cnHeading.innerText()).match(/CN-\d+/) || [""])[0];
  await shoot(page, "323_created_credit_note_detail_session93", [
    [new RegExp(cnNumber), true],
    [/Amount Applied/, true],
    [/Amount Unapplied/, true],
    [new RegExp(`Original ${original.document_number}`), true],
  ]);

  // 324 — the credit-notes list (the type filter): the new CN row.
  await page.getByRole("link", { name: /^Invoices$/ }).first().click();
  await page.waitForTimeout(1200);
  await page.getByLabel(/filter by document type/i).selectOption("SALES_CREDIT_NOTE");
  await page.waitForTimeout(1500);
  await shoot(page, "324_credit_notes_list_session93", [
    [/Credit notes/, true],
    [new RegExp(cnNumber), true],
  ]);

  // 325 — the dashboard (the standing set).
  await page.getByRole("link", { name: /^Dashboard$/ }).first().click();
  await page.waitForTimeout(1500);
  await shoot(page, "325_dashboard_session93", [
    [/Command Center/, true],
  ]);

  // 326 — the invoices list (the standing set).
  await page.getByRole("link", { name: /^Invoices$/ }).first().click();
  await page.waitForTimeout(1500);
  await page.getByLabel(/filter by document type/i).selectOption("SALES_INVOICE");
  await page.waitForTimeout(1500);
  await shoot(page, "326_invoices_list_session93", [
    [/Invoices/, true],
    [new RegExp(original.document_number), true],
  ]);

  // 327 — the mobile nav open (the standing set, the named focus's view).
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
  await shoot(mpage, "327_mobile_nav_open_session93", [
    [/Dashboard/, true],
  ]);

  // The substrate hygiene: void the capture's credit note (the P46 marker).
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
      { reason: "P46 screenshot-capture cleanup" },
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
