// Session-104 screenshot capture — the P50 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/352-359_*_session104.png).
// P50 headline: the substrate-contract completion — the bootstrap's
// guards now speak the substrate contract on every re-run state: the
// step-4b guard counts APPROVED credit notes (never "any row"), the
// step-4a pick is cap-aware (total_incl − non-VOID credited ≥ 218.00),
// and the CN's contact derives from the picked invoice's own row. The
// M4 loud-failure completion caught two latent defects on its first
// executed run (M5: the contact-profile PATCH's Peppol ID was never
// valid — the truthful profile never landed on any fresh host; M6: the
// F5 return-creation id extraction read the wrong envelope — the
// compute never ran on any fresh host) — both fixed. M7: the P47
// probe's UTC `today` lagged the server's org-local date in the
// 16:00-24:00 UTC window — the probe now computes the SGT date.
// The captures: the credit-notes list carrying the substrate's APPROVED
// CN (the contract the guard speaks — 352), the contacts edit dialog
// prefilled with the truthful profile the bootstrap now actually lands
// (M5 — 353), the GST F5 tab with the COMPUTED return's real boxes
// (M6 — 354), then the standing set (the aged AR netted, the trial
// balance, the dashboard, the banking payments, the mobile nav open).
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
  // The substrate truths the captures pin (the P50 contract itself)
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  // P50/M7: the server's org-local date (TIME_ZONE Asia/Singapore) — a
  // UTC `today` lags it in the 16:00-24:00 UTC window and splits the
  // mirrored-surfaces check across two dates.
  const today = new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);

  // THE P50 assertion: the APPROVED credit note EXISTS (the guard's own
  // contract — queried exactly as the guard and DEPLOYMENT §11 do).
  const approvedCns = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED`,
    "GET", null, token
  );
  const substrateCn = approvedCns.body.results[0];
  if (!substrateCn || substrateCn.status !== "APPROVED") {
    throw new Error("the substrate contract failed: no APPROVED credit note");
  }
  console.log(
    `[substrate] the P50 contract holds: ${substrateCn.document_number} APPROVED ${substrateCn.total_incl}`
  );

  // THE M5 truth: the contact's profile carries the bootstrap's own
  // values (the PATCH that never landed pre-P50). The p11 e2e spec
  // overwrites the profile with its own values on every run — re-apply
  // the bootstrap's exact PATCH payload first so the capture pins THE
  // BOOTSTRAP's truthful profile (the values the fixed script writes).
  const contacts = await httpJson(
    `/api/v1/${orgId}/invoicing/contacts/`, "GET", null, token
  );
  const contactId = contacts.body.results[0].id;
  const profilePatch = await httpJson(
    `/api/v1/${orgId}/invoicing/contacts/${contactId}/`, "PATCH",
    { uen: "519234567K", gst_reg_number: "M9123456X", peppol_id: "0195:519234567K" },
    token
  );
  if (profilePatch.status !== 200 || profilePatch.body.uen !== "519234567K") {
    throw new Error("the M5 profile PATCH failed: " + JSON.stringify(profilePatch.body));
  }
  console.log(
    `[substrate] the M5 truth landed: uen ${profilePatch.body.uen} · gst ${profilePatch.body.gst_reg_number} · peppol ${profilePatch.body.peppol_id}`
  );

  // THE M6 truth: the substrate's F5 return is COMPUTED (the compute
  // that never ran pre-P50).
  const returns = await httpJson(`/api/v1/${orgId}/gst/returns/`, "GET", null, token);
  const computed = (returns.body.results || []).filter((r) => r.status === "COMPUTED");
  if (!computed.length) {
    throw new Error("the M6 truth failed: no COMPUTED F5 return in the substrate");
  }
  console.log(
    `[substrate] the M6 truth holds: ${computed.map((r) => `${r.period_start} ${r.status} net ${r.net_gst}`).join("; ")}`
  );

  // The mirrored money truths (the session-98/101 convention)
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

  // 352 FIRST (the P50 FEATURE surface): the credit-notes list carrying
  // the substrate's APPROVED CN — the row the guard-contract fix
  // guarantees on every re-run state (the P40 entry path + the P26
  // server-side search, the session-101 conventions).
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
  await shoot(page, "352_credit_notes_substrate_cn_session104", [
    [/Credit notes/, true],
    [new RegExp(substrateCn.document_number), true],
    [/Approved/i, true],
    [new RegExp(cnTotalDisplay.replace(".", "\\.")), true],
  ]);

  // 353 — the M5 FEATURE surface: the contacts edit dialog PREFILLED
  // with the truthful profile the fixed bootstrap actually lands (the
  // P11 prefill contract — pre-P50 the profile PATCH 400'd silently and
  // these fields arrived blank on every fresh host).
  await page.getByRole("link", { name: /^Contacts$/ }).click();
  await page.waitForURL(/\/contacts\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1200);
  await page.getByRole("button", { name: /^Edit /i }).first().click();
  await page.getByRole("dialog").waitFor({ timeout: 15000 });
  await page.waitForTimeout(900);
  const uenValue = await page.getByLabel(/^uen$/i).inputValue();
  const gstValue = await page.getByLabel(/gst reg(istration)? no/i).inputValue();
  const peppolValue = await page.getByLabel(/^peppol id/i).inputValue();
  if (uenValue !== "519234567K" || peppolValue !== "0195:519234567K" || !gstValue) {
    throw new Error(
      `the M5 prefill failed: uen=${uenValue} gst=${gstValue} peppol=${peppolValue}`
    );
  }
  await shoot(page, "353_contact_profile_prefill_session104", [
    [/Edit Contact/i, true],
    [new RegExp("519234567K"), true],
    [new RegExp("0195:519234567K"), true],
  ]);

  // 354 — the M6 FEATURE surface: the GST F5 tab carrying the COMPUTED
  // return's real boxes (the compute that never ran pre-P50; the P11
  // View-boxes flow).
  await page.getByRole("button", { name: /cancel/i }).first().click().catch(() => {});
  await page.keyboard.press("Escape").catch(() => {});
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
    throw new Error("the M6 boxes panel shows no monetary Box 1 value");
  }
  await shoot(page, "354_gst_f5_computed_session104", [
    [/GST F5/, true],
    [/Box 1 — Standard-rated supplies/i, true],
  ]);

  // 355 — the aged AR (netted): the money story the P47 netting carries.
  await page.getByRole("tab", { name: /aged/i }).click();
  await page.waitForTimeout(1200);
  const agedDisplay = Number(agedTotal).toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  await shoot(page, "355_aged_ar_netted_session104", [
    [/Aged Receivables/, true],
    [/Demo Trading Pte Ltd/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 356 — the trial balance: the ledger basis the substrate reconciles to.
  await page.getByRole("tab", { name: /trial balance/i }).click();
  await page.waitForTimeout(1200);
  await shoot(page, "356_trial_balance_session104", [
    [/Trial Balance/, true],
    [/Accounts Receivable/, true],
    [/Bank Account/, true],
  ]);

  // 357 — the dashboard (the mirrored outstanding).
  await page.getByRole("link", { name: /^Dashboard$/ }).click();
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1500);
  await shoot(page, "357_dashboard_session104", [
    [/Outstanding Receivables/, true],
    [new RegExp(agedDisplay.replace(".", "\\.")), true],
  ]);

  // 358 — the banking payments list (the standing set).
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /^Payments$/ }).click();
  await page.waitForTimeout(1500);
  await shoot(page, "358_banking_payments_session104", [
    [/RCP-\d+/, true],
  ]);

  // 359 — the mobile nav open (the standing set, 375px).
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
  await shoot(mpage, "359_mobile_nav_open_session104", [
    [/Dashboard/, true],
    [/Banking/, true],
  ]);

  await browser.close();
  console.log(
    "ALL 8 CAPTURES DONE — 352-359 (the P50 surfaces + the standing set)"
  );
  process.exit(0);
})().catch((e) => {
  console.error("[capture] FAIL — " + e.message);
  process.exit(1);
});
