// P51/E2E-P51-M1+M2 live contract verification (the executed-layer proof):
// the p11 e2e helper's OWN substrate pick and F5-creation extraction must
// speak the backend's contracts — the exact lessons the P49/P50 sprints
// taught the BOOTSTRAP script, still unapplied to the helper (the
// registered INFO-50-1 + the P50/M6 mask class).
//
// Two scratch-org scenarios, each running the REAL p11 spec
// (apps/web/e2e/p11.spec.ts, the suite's own `ensureDemoActivity` surface)
// against a substrate the probe builds through the public API:
//
// (S1) the credited-dimension pick (M1 — the registered INFO-50-1,
//      executed): an org whose ONLY invoice passes the helper's
//      `total_incl - amount_paid >= cnGross + 1` predicate but is ALREADY
//      fully credited by a DRAFT credit note (the P14/H-4 cumulative cap
//      counts NON-VOID credit notes — DRAFT included — against the
//      original: document_service.py sums existing credits excluding only
//      VOID). The helper must NOT hand that invoice to its 272.50 credit
//      note (executed on the base tree: 400 "Cumulative credit (1362.50)
//      exceeds the original invoice total (1090.00)" — the p11 trio
//      fails). The fix subtracts the non-VOID credited total from each
//      candidate's headroom and falls back to the fresh-invoice branch —
//      the P50/TOOLING-P50-M2 pick mirrored into the helper.
//
// (S2) the F5 return-creation envelope (M2 — the P50/M6 mask class, in the
//      helper): an org with the full document substrate (an APPROVED
//      invoice + an APPROVED credit note with cap headroom) and NO GST
//      returns. The helper's F5-creation branch reads
//      `createdBody.data[0]?.id` — but the 201 response carries the
//      P21/BE-M6 list envelope {message, count, results[]} — `data` is
//      undefined, so `data[0]` THROWS (TypeError) and the helper crashes
//      on any fresh-database run (the exact scenario the P14-era branch
//      was written for — "on a fresh database NO return exists"). Masked
//      since P21 only because the §9 bootstrap pre-creates the return
//      before the suite runs. The fix reads `results[0].id` — the P50/M6
//      extraction mirrored into the helper.
//
// Usage: node scripts/p51-probe-e2e-helper-contracts.js
//   (the full stack must be live: backend :8000, web dev :3000)
const { spawnSync } = require("child_process");
const path = require("path");

const WEB_DIR = path.join(__dirname, "..", "apps", "web");
const SPEC = "e2e/p11.spec.ts";

function httpJson(method, urlPath, body, token) {
  const http = require("http");
  const payload = body ? JSON.stringify(body) : null;
  return new Promise((resolve, reject) => {
    const headers = { "Content-Type": "application/json" };
    if (payload) headers["Content-Length"] = Buffer.byteLength(payload);
    if (token) headers["Authorization"] = "Bearer " + token;
    const req = http.request(
      { host: "127.0.0.1", port: 8000, path: urlPath, method, headers },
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

function fail(msg) {
  console.error(`\nPROBE FAIL — ${msg}`);
  process.exit(1);
}

let orgSeq = 0;

async function scratchOrg(tag) {
  orgSeq++;
  const email = `p51-probe-${tag}-${Date.now()}@ledgersg.example.sg`;
  const password = "p51probe1234pass";
  const reg = await httpJson("POST", "/api/v1/auth/register/", {
    full_name: "P51 Probe", email, password,
  });
  if (reg.status !== 201) fail(`scratch register failed: ${reg.status} ${JSON.stringify(reg.body)}`);
  const token = reg.body.tokens.access;
  const org = await httpJson("POST", "/api/v1/organisations/", {
    name: `P51 Probe ${tag} Pte Ltd`,
    uen: `2026${String(10000 + ((Number(Date.now().toString().slice(-5)) + orgSeq * 149) % 89999))}Z`,
    entity_type: "PRIVATE_LIMITED",
    gst_registered: true,
    gst_reg_number: "M9034567K",
    gst_reg_date: "2026-01-01",
    fy_start_month: 1,
    base_currency: "SGD",
  }, token);
  if (org.status !== 201) fail(`scratch org failed: ${org.status} ${JSON.stringify(org.body)}`);
  return { email, password, token, orgId: org.body.id };
}

async function makeContact(token, orgId, name) {
  const res = await httpJson("POST", `/api/v1/${orgId}/invoicing/contacts/`, {
    name, contact_type: "CUSTOMER", email: `ap@${name.split(" ")[0].toLowerCase()}.example.sg`,
  }, token);
  if (res.status !== 201) fail(`contact create failed: ${res.status} ${JSON.stringify(res.body)}`);
  return res.body.id;
}

async function seedIds(token, orgId) {
  const accounts = await httpJson("GET", `/api/v1/${orgId}/accounts/?is_active=true`, null, token);
  const revenue = (accounts.body.results || []).find(
    (a) => a.code === "4100" && a.account_type === "REVENUE");
  const codes = await httpJson("GET", `/api/v1/${orgId}/gst/tax-codes/?is_active=true`, null, token);
  const sr = (codes.body.results || []).find((c) => c.code === "SR" && c.rate === "0.0900");
  if (!revenue || !sr) fail("scratch org seed incomplete (4100/SR missing)");
  return { revenueId: revenue.id, taxCodeId: sr.id };
}

async function makeDocument(token, orgId, payload, approve) {
  const res = await httpJson("POST", `/api/v1/${orgId}/invoicing/documents/`, payload, token);
  if (res.status !== 201) fail(`document create failed: ${res.status} ${JSON.stringify(res.body)}`);
  if (approve) {
    const ap = await httpJson("POST",
      `/api/v1/${orgId}/invoicing/documents/${res.body.id}/approve/`, {}, token);
    if (ap.status !== 200) fail(`document approve failed: ${ap.status} ${JSON.stringify(ap.body)}`);
  }
  return res.body.id;
}

async function approvedCnCount(token, orgId) {
  const res = await httpJson("GET",
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED`, null, token);
  return (res.body.results || []).length;
}

async function relatedCns(token, orgId, invoiceId) {
  const res = await httpJson("GET",
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&related_document_id=${invoiceId}`, null, token);
  return (res.body.results || []).map((d) => ({ status: d.status, total_incl: d.total_incl }));
}

async function returnStates(token, orgId) {
  const res = await httpJson("GET", `/api/v1/${orgId}/gst/returns/`, null, token);
  return (res.body.results || []).map((r) => ({ id: r.id, status: r.status }));
}

// Run the REAL p11 spec (the helper under test) against the scratch user.
function runP11Spec(email, password) {
  return spawnSync("npx", ["playwright", "test", SPEC, "--reporter=line"], {
    cwd: WEB_DIR,
    env: {
      ...process.env,
      E2E_API_URL: "http://127.0.0.1:8000",
      E2E_DEMO_EMAIL: email,
      E2E_DEMO_PASSWORD: password,
      PLAYWRIGHT_BASE_URL: "http://localhost:3000",
    },
    encoding: "utf8",
    timeout: 300000,
  });
}

// The last playwright error lines (the named failure for the verdict echo).
function failureLines(run) {
  const text = (run.stdout || "") + (run.stderr || "");
  return text.split("\n")
    .filter((l) => /Error:|error>|✘|failed|exceeds|TypeError|expect\(received\)/i.test(l))
    .slice(0, 6);
}

(async () => {
  const outcomes = [];

  // ---------- S1: the credited-dimension pick (INFO-50-1, executed) ------
  {
    const s = await scratchOrg("s1");
    const { revenueId, taxCodeId } = await seedIds(s.token, s.orgId);
    const contactId = await makeContact(s.token, s.orgId, "S1 Credited Trading");
    // The ONLY invoice: passes the helper's amount_paid predicate
    // (1090.00 >= 272.50 + 1) but fully credited by a DRAFT CN.
    const invId = await makeDocument(s.token, s.orgId, {
      document_type: "SALES_INVOICE", contact_id: contactId,
      issue_date: "2026-06-30", due_date: "2026-06-30", currency: "SGD",
      lines: [{ account_id: revenueId, description: "S1 invoice (credited out)",
        quantity: 1, unit_price: "1000.00", tax_code_id: taxCodeId }],
    }, true);
    await makeDocument(s.token, s.orgId, {
      document_type: "SALES_CREDIT_NOTE", contact_id: contactId,
      issue_date: "2026-07-05", due_date: "2026-07-05", currency: "SGD",
      related_document_id: invId,
      lines: [{ account_id: revenueId, description: "S1 full credit (DRAFT — non-VOID, counts against the cap)",
        quantity: 1, unit_price: "1000.00", tax_code_id: taxCodeId }],
    }, false); // DRAFT: non-VOID (counts against the cap) but not APPROVED
    const run = runP11Spec(s.email, s.password);
    const approvedCns = await approvedCnCount(s.token, s.orgId);
    const invCns = await relatedCns(s.token, s.orgId, invId);
    const invUntouched = invCns.length === 1 && invCns[0].status === "DRAFT";
    const ok = run.status === 0 && approvedCns >= 1 && invUntouched;
    console.log(`[S1] spec exit=${run.status} · APPROVED CNs after=${approvedCns} · the credited-out invoice untouched=${invUntouched}`);
    for (const l of failureLines(run)) console.log(`     ${l.slice(0, 160)}`);
    outcomes.push(["S1 credited-dimension pick (INFO-50-1)", ok]);
  }

  // ---------- S2: the F5 creation envelope (the P50/M6 class, in the helper)
  {
    const s = await scratchOrg("s2");
    const { revenueId, taxCodeId } = await seedIds(s.token, s.orgId);
    const contactId = await makeContact(s.token, s.orgId, "S2 Envelope Trading");
    // The full document substrate (headroom intact — M1 must not fire here):
    const invId = await makeDocument(s.token, s.orgId, {
      document_type: "SALES_INVOICE", contact_id: contactId,
      issue_date: "2026-06-30", due_date: "2026-06-30", currency: "SGD",
      lines: [{ account_id: revenueId, description: "S2 invoice (headroom)",
        quantity: 1, unit_price: "1000.00", tax_code_id: taxCodeId }],
    }, true);
    await makeDocument(s.token, s.orgId, {
      document_type: "SALES_CREDIT_NOTE", contact_id: contactId,
      issue_date: "2026-07-05", due_date: "2026-07-05", currency: "SGD",
      related_document_id: invId,
      lines: [{ account_id: revenueId, description: "S2 approved CN (small)",
        quantity: 1, unit_price: "200.00", tax_code_id: taxCodeId }],
    }, true);
    // NO GST return exists — the helper's F5-creation branch must run.
    const before = await returnStates(s.token, s.orgId);
    if (before.length !== 0) fail("S2 setup broken — the scratch org already has a return");
    const run = runP11Spec(s.email, s.password);
    const returns = await returnStates(s.token, s.orgId);
    const computed = returns.some((r) => r.status === "COMPUTED");
    const ok = run.status === 0 && computed;
    console.log(`[S2] spec exit=${run.status} · returns after=${returns.map((r) => r.status).join(",") || "none"} · COMPUTED present=${computed}`);
    for (const l of failureLines(run)) console.log(`     ${l.slice(0, 160)}`);
    outcomes.push(["S2 F5-creation envelope (data[] vs results[])", ok]);
  }

  const failed = outcomes.filter(([, ok]) => !ok);
  console.log("");
  for (const [name, ok] of outcomes) console.log(`${ok ? "PASS" : "FAIL"} — ${name}`);
  if (failed.length) {
    fail(`${failed.length} of ${outcomes.length} p11-helper contract scenarios broken — the helper does not speak the backend's cap/envelope contracts`);
  }
  console.log(
    "\nPROBE PASS — the p11 helper speaks the contracts on every substrate state:\n" +
    "             the invoice pick subtracts the non-VOID credited total (the P14/H-4\n" +
    "             cap, DRAFT included — the P50/M2 pick mirrored), and the F5-creation\n" +
    "             id rides the list envelope's results[0] (the P50/M6 fix mirrored)."
  );
  process.exit(0);
})();
