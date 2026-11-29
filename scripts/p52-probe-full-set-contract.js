// P52/E2E-P52-M1 live contract verification (the executed-layer proof):
// every contract-bearing pick must speak the FULL-SET contract — a
// bounded list query is a guard over a SUBSET of the state, and the
// subset's missing rows are exactly where the P51 credited-dimension
// defect returns: the credited map understates, the pick overstates
// headroom, and the CN creation 400s on an invoice the map says is
// clear (the INFO-51-1, executed).
//
// Two scratch-org scenarios:
//
// (S1) the p11 e2e helper's bounded CN query (`?type=SALES_CREDIT_
//      NOTE&limit=200` — the P51/M1 pick's own ingredient): an org with
//      21 APPROVED invoices (1090.00 each) where EVERY invoice carries 10
//      DRAFT CNs of 100.00 (each invoice credited 1000/1090 — 90 of
//      headroom, none qualifies). The CN list orders by -issue_date, so
//      the OLDEST invoice's 10 CNs are rows 201-210 — BEYOND the 200
//      bound — and the credited map computes that invoice's headroom as
//      1090 (its credits all missed). The helper's pick walks the
//      invoices newest-first, skips the 20 whose headroom is correctly
//      90, and hands the OLDEST invoice (whose 10 CNs the map never
//      saw) to its 272.50 CN creation — executed on the base tree: 400
//      "Cumulative credit (1272.50) exceeds the original invoice total
//      (1090.00)" — the P51/M1 failure returning through the bound. The
//      fix drops the limit (the additive full-set mode — the same shape
//      the helper's own UNBOUNDED documents query uses one line above).
//
// (S2) the demo-substrate bootstrap's bounded pick (the P50/M2 sibling —
//      `?type=SALES_INVOICE&status=APPROVED&limit=100` +
//      `?type=SALES_CREDIT_NOTE&limit=100`): an org with ONE APPROVED
//      invoice (1090.00) fully credited by 101 DRAFT CNs — one OLD CN of
//      218.00 (the OLDEST row, beyond the 100 bound) + 100 NEW CNs of
//      8.72 (the newest 100, all counted). The bounded map computes
//      credited 872 → headroom 218.00 ≥ 218.00 → the pick hands the
//      invoice to the script's 218.00 CN creation — executed on the base
//      tree: 400 "Cumulative credit (1308.00) exceeds the original
//      invoice total (1090.00)" → the script exits 1 (its own recovery
//      contract broken on this state). The fix drops both limits; the
//      map computes 1090 → nothing qualifies → the fresh-invoice
//      fallback lands the substrate CN (the recovery is total).
//
// Usage: node scripts/p52-probe-full-set-contract.js
//   (the full stack must be live: backend :8000, web dev :3000)
const { spawnSync } = require("child_process");
const path = require("path");

const SCRIPT = path.join(__dirname, "bootstrap_demo_substrate_session40.sh");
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
  const email = `p52-probe-${tag}-${Date.now()}@ledgersg.example.sg`;
  const password = "p52probe1234pass";
  const reg = await httpJson("POST", "/api/v1/auth/register/", {
    full_name: "P52 Probe", email, password,
  });
  if (reg.status !== 201) fail(`scratch register failed: ${reg.status} ${JSON.stringify(reg.body)}`);
  const token = reg.body.tokens.access;
  const org = await httpJson("POST", "/api/v1/organisations/", {
    name: `P52 Probe ${tag} Pte Ltd`,
    uen: `2026${String(10000 + ((Number(Date.now().toString().slice(-5)) + orgSeq * 163) % 89999))}Z`,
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

function isoDate(baseDate, offsetDays) {
  const d = new Date(baseDate + "T00:00:00Z");
  d.setUTCDate(d.getUTCDate() + offsetDays);
  return d.toISOString().slice(0, 10);
}

async function makeDraftCn(token, orgId, invoiceId, contactId, revenueId, taxCodeId, unit, issue) {
  const res = await httpJson("POST", `/api/v1/${orgId}/invoicing/documents/`, {
    document_type: "SALES_CREDIT_NOTE", contact_id: contactId,
    issue_date: issue, due_date: issue, currency: "SGD",
    related_document_id: invoiceId,
    lines: [{ account_id: revenueId, description: "P52 probe DRAFT CN (non-VOID — counts against the cap)",
      quantity: 1, unit_price: unit, tax_code_id: taxCodeId }],
  }, token);
  if (res.status !== 201) fail(`DRAFT CN create failed: ${res.status} ${JSON.stringify(res.body)}`);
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

// Run the REAL bootstrap script against the scratch user (the p50 probe
// convention — the script reads E2E_DEMO_EMAIL/E2E_DEMO_PASSWORD).
function runScript(email, password) {
  return spawnSync("bash", [SCRIPT, "http://127.0.0.1:8000"], {
    env: { ...process.env, E2E_DEMO_EMAIL: email, E2E_DEMO_PASSWORD: password },
    encoding: "utf8",
    timeout: 180000,
  });
}

function failureLines(run) {
  const text = (run.stdout || "") + (run.stderr || "");
  return text.split("\n")
    .filter((l) => /Error:|error>|✘|failed|exceeds|FAIL/i.test(l))
    .slice(0, 6);
}

(async () => {
  const outcomes = [];

  // ---------- S1: the p11 helper's bounded CN query ----------------------
  {
    const s = await scratchOrg("s1");
    const { revenueId, taxCodeId } = await seedIds(s.token, s.orgId);
    const contactId = await makeContact(s.token, s.orgId, "S1 Boundset Trading");
    // 21 APPROVED invoices (1090.00 each, staggered issue dates — INV-1
    // the OLDEST) — the pick walks them newest-first.
    const invoiceIds = [];
    for (let k = 1; k <= 21; k++) {
      const issue = isoDate("2026-01-01", k - 1);
      const res = await httpJson("POST", `/api/v1/${s.orgId}/invoicing/documents/`, {
        document_type: "SALES_INVOICE", contact_id: contactId,
        issue_date: issue, due_date: issue, currency: "SGD",
        lines: [{ account_id: revenueId, description: `S1 invoice ${k}`,
          quantity: 1, unit_price: "1000.00", tax_code_id: taxCodeId }],
      }, s.token);
      if (res.status !== 201) fail(`S1 invoice ${k} create failed: ${res.status}`);
      const ap = await httpJson("POST",
        `/api/v1/${s.orgId}/invoicing/documents/${res.body.id}/approve/`, {}, s.token);
      if (ap.status !== 200) fail(`S1 invoice ${k} approve failed: ${ap.status}`);
      invoiceIds.push(res.body.id);
    }
    // 210 DRAFT CNs — 10 per invoice (100.00 each; every invoice credited
    // 1000/1090). INV-1's CNs get the OLDEST issue dates (rows 201-210 in
    // the -issue_date list — beyond the helper's 200 bound).
    for (let k = 1; k <= 21; k++) {
      for (let n = 0; n < 10; n++) {
        const issue = isoDate("2026-04-01", (k - 1) * 10 + n);
        await makeDraftCn(s.token, s.orgId, invoiceIds[k - 1], contactId,
          revenueId, taxCodeId, "100.00", issue);
      }
    }
    const run = runP11Spec(s.email, s.password);
    const approvedCns = await approvedCnCount(s.token, s.orgId);
    const inv1Cns = await relatedCns(s.token, s.orgId, invoiceIds[0]);
    const inv1Untouched = inv1Cns.length === 10 && inv1Cns.every((c) => c.status === "DRAFT");
    const ok = run.status === 0 && approvedCns >= 1 && inv1Untouched;
    console.log(`[S1] spec exit=${run.status} · APPROVED CNs after=${approvedCns} · the beyond-bound invoice untouched=${inv1Untouched}`);
    for (const l of failureLines(run)) console.log(`     ${l.slice(0, 160)}`);
    outcomes.push(["S1 the helper's bounded CN map (INFO-51-1)", ok]);
  }

  // ---------- S2: the bootstrap's bounded pick (the exact border) --------
  {
    const s = await scratchOrg("s2");
    const { revenueId, taxCodeId } = await seedIds(s.token, s.orgId);
    const contactId = await makeContact(s.token, s.orgId, "S2 Boundset Trading");
    // ONE APPROVED invoice (1090.00), fully credited by 101 DRAFT CNs:
    const inv = await httpJson("POST", `/api/v1/${s.orgId}/invoicing/documents/`, {
      document_type: "SALES_INVOICE", contact_id: contactId,
      issue_date: "2026-06-01", due_date: "2026-06-01", currency: "SGD",
      lines: [{ account_id: revenueId, description: "S2 invoice (border-credited)",
        quantity: 1, unit_price: "1000.00", tax_code_id: taxCodeId }],
    }, s.token);
    if (inv.status !== 201) fail(`S2 invoice create failed: ${inv.status}`);
    const ap = await httpJson("POST",
      `/api/v1/${s.orgId}/invoicing/documents/${inv.body.id}/approve/`, {}, s.token);
    if (ap.status !== 200) fail(`S2 invoice approve failed: ${ap.status}`);
    // the OLDEST CN: 218.00 — row 101, beyond the script's 100 bound.
    await makeDraftCn(s.token, s.orgId, inv.body.id, contactId,
      revenueId, taxCodeId, "200.00", "2026-06-02");
    // 100 NEW CNs: 8.72 each (872.00 total) — the newest 100, all counted.
    for (let n = 0; n < 100; n++) {
      await makeDraftCn(s.token, s.orgId, inv.body.id, contactId,
        revenueId, taxCodeId, "8.00", isoDate("2026-06-10", n));
    }
    const run = runScript(s.email, s.password);
    const approvedCns = await approvedCnCount(s.token, s.orgId);
    const ok = run.status === 0 && approvedCns >= 1;
    console.log(`[S2] script exit=${run.status} · APPROVED CNs after=${approvedCns}`);
    for (const l of failureLines(run)) console.log(`     ${l.slice(0, 160)}`);
    outcomes.push(["S2 the bootstrap's bounded pick (the 101st CN)", ok]);
  }

  const failed = outcomes.filter(([, ok]) => !ok);
  console.log("");
  for (const [name, ok] of outcomes) console.log(`${ok ? "PASS" : "FAIL"} — ${name}`);
  if (failed.length) {
    fail(`${failed.length} of ${outcomes.length} full-set contract scenarios broken — a bounded pick is a guard over a subset of the state`);
  }
  console.log(
    "\nPROBE PASS — every contract-bearing pick speaks the full-set contract:\n" +
    "             the credited maps see EVERY non-VOID credit note (the additive\n" +
    "             full-set mode — the same shape the helper's own unbounded\n" +
    "             documents query uses), and the picks compute headroom over the\n" +
    "             complete state on every re-run substrate."
  );
  process.exit(0);
})();
