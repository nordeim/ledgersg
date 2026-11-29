// P50/TOOLING-P50-M1+M2+M3 live contract verification (the executed-layer
// proof): the demo-substrate bootstrap's GUARDS must speak the SUBSTRATE
// CONTRACT — "an APPROVED credit note exists against an invoice that can
// carry it, with the invoice's own contact" — on every re-run state, not
// just the fresh host.
//
// Three scratch-org scenarios, each running the REAL script
// (scripts/bootstrap_demo_substrate_session40.sh) against a substrate the
// probe builds through the public API:
//
// (S1) the guard-contract mask (M1): an org whose only credit note is VOID
//      (a voided substrate CN, or the create-approve window interrupted —
//      the recovery path). The script must leave an APPROVED credit note
//      behind. The pre-P50 guard counted ANY credit note (`?type=
//      SALES_CREDIT_NOTE` with no status filter), so the VOID row satisfied
//      it, the creation block was skipped, and the script echoed
//      "credit note OK (reused: 1 existing)" while NO APPROVED credit note
//      existed — the exact §11 assertion failing under a green echo (the
//      P49 mask class through a different predicate).
//
// (S2) the cap-aware pick (M2 — the registered INFO-49-1, executed): an
//      org with OLD invoice 1000.00 (issue 2026-01-10) + NEW invoice
//      100.00 (issue 2026-01-20), both APPROVED, no credit notes. The
//      list orders by -issue_date, so the pre-P50 reuse handed the NEWEST
//      invoice to the credit note — whose 218.00 gross exceeds NEW's
//      109.00 total (the P14/H-4 cumulative cap: total_incl - Σ non-VOID
//      credit-note totals >= this note's gross). The script must leave an
//      APPROVED credit note; the fix picks the first APPROVED invoice with
//      real headroom (here OLD) instead of failing loudly on the wrong one.
//
// (S3) the contact derivation (M3 — the P49 p11-helper gap, still present
//      in the script): contacts AAA Trading (created first) + ZZZ Trading,
//      and ONE APPROVED 1000.00 invoice belonging to ZZZ. The pre-P50 CN
//      creation passed contacts.results[0] (AAA) against ZZZ's invoice —
//      the backend's P14/H-4 same-contact rule rejects the pair (executed:
//      400 "The credit note contact must match the original invoice's
//      contact."). The fix derives the CN's contact from the picked
//      invoice's own contact_id — the E2E-P49-M2 precedent mirrored.
//
// Usage: node scripts/p50-probe-substrate-contract.js   (stack on :8000)
const { spawnSync } = require("child_process");
const path = require("path");

const SCRIPT = path.join(__dirname, "bootstrap_demo_substrate_session40.sh");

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
  const email = `p50-probe-${tag}-${Date.now()}@ledgersg.example.sg`;
  const password = "p50probe1234pass";
  const reg = await httpJson("POST", "/api/v1/auth/register/", {
    full_name: "P50 Probe", email, password,
  });
  if (reg.status !== 201) fail(`scratch register failed: ${reg.status} ${JSON.stringify(reg.body)}`);
  const token = reg.body.tokens.access;
  const org = await httpJson("POST", "/api/v1/organisations/", {
    name: `P50 Probe ${tag} Pte Ltd`,
    uen: `2026${String(10000 + ((Number(Date.now().toString().slice(-5)) + orgSeq * 137) % 89999))}Z`,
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

async function makeDocument(token, orgId, payload) {
  const res = await httpJson("POST", `/api/v1/${orgId}/invoicing/documents/`, payload, token);
  if (res.status !== 201) fail(`document create failed: ${res.status} ${JSON.stringify(res.body)}`);
  const ap = await httpJson("POST",
    `/api/v1/${orgId}/invoicing/documents/${res.body.id}/approve/`, {}, token);
  if (ap.status !== 200) fail(`document approve failed: ${ap.status} ${JSON.stringify(ap.body)}`);
  return res.body.id;
}

async function makeVoidedCn(token, orgId, invoiceId, contactId, revenueId, taxCodeId) {
  const cn = await httpJson("POST", `/api/v1/${orgId}/invoicing/documents/`, {
    document_type: "SALES_CREDIT_NOTE", contact_id: contactId,
    issue_date: "2026-01-15", due_date: "2026-01-15", currency: "SGD",
    related_document_id: invoiceId,
    lines: [{ account_id: revenueId, description: "P50 probe credit note",
      quantity: 1, unit_price: "200.00", tax_code_id: taxCodeId }],
  }, token);
  if (cn.status !== 201) fail(`probe CN create failed: ${cn.status} ${JSON.stringify(cn.body)}`);
  const ap = await httpJson("POST",
    `/api/v1/${orgId}/invoicing/documents/${cn.body.id}/approve/`, {}, token);
  if (ap.status !== 200) fail(`probe CN approve failed: ${ap.status} ${JSON.stringify(ap.body)}`);
  const vd = await httpJson("POST",
    `/api/v1/${orgId}/invoicing/documents/${cn.body.id}/void/`,
    { reason: "P50 probe S1 — simulating the voided-substrate-CN state" }, token);
  if (vd.status !== 200) fail(`probe CN void failed: ${vd.status} ${JSON.stringify(vd.body)}`);
}

async function approvedCnCount(token, orgId) {
  const res = await httpJson("GET",
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED`, null, token);
  return (res.body.results || []).length;
}

function runScript(email, password) {
  return spawnSync("bash", [SCRIPT, "http://127.0.0.1:8000"], {
    env: { ...process.env, E2E_DEMO_EMAIL: email, E2E_DEMO_PASSWORD: password },
    encoding: "utf8", timeout: 240000,
  });
}

function scenarioResult(name, run, approvedCount) {
  const ok = run.status === 0 && approvedCount >= 1;
  console.log(`[S:${name}] script exit=${run.status} · APPROVED credit notes after=${approvedCount}`);
  const tail = (run.stdout || "").trim().split("\n").filter((l) => l.includes("credit note"));
  if (tail.length) console.log(`          script echo: ${tail[tail.length - 1]}`);
  if (run.status !== 0) {
    const err = (run.stdout || "") + (run.stderr || "");
    const line = err.trim().split("\n").filter((l) => l.startsWith("FAIL"));
    if (line.length) console.log(`          script FAIL line: ${line[line.length - 1]}`);
  }
  return ok;
}

(async () => {
  const outcomes = [];

  // ---------- S1: the guard-contract mask (VOID-only credit notes) --------
  {
    const s = await scratchOrg("s1");
    const { revenueId, taxCodeId } = await seedIds(s.token, s.orgId);
    const contactId = await makeContact(s.token, s.orgId, "S1 Demo Trading");
    const inv = await makeDocument(s.token, s.orgId, {
      document_type: "SALES_INVOICE", contact_id: contactId,
      issue_date: "2026-01-10", due_date: "2026-01-10", currency: "SGD",
      lines: [{ account_id: revenueId, description: "S1 invoice",
        quantity: 1, unit_price: "1000.00", tax_code_id: taxCodeId }],
    });
    await makeVoidedCn(s.token, s.orgId, inv, contactId, revenueId, taxCodeId);
    const run = runScript(s.email, s.password);
    outcomes.push(["S1 guard-contract (VOID-only CNs)", scenarioResult("S1", run, await approvedCnCount(s.token, s.orgId))]);
  }

  // ---------- S2: the cap-aware pick (newest invoice too small) -----------
  {
    const s = await scratchOrg("s2");
    const { revenueId, taxCodeId } = await seedIds(s.token, s.orgId);
    const contactId = await makeContact(s.token, s.orgId, "S2 Demo Trading");
    await makeDocument(s.token, s.orgId, {
      document_type: "SALES_INVOICE", contact_id: contactId,
      issue_date: "2026-01-10", due_date: "2026-01-10", currency: "SGD",
      lines: [{ account_id: revenueId, description: "S2 old invoice (headroom)",
        quantity: 1, unit_price: "1000.00", tax_code_id: taxCodeId }],
    });
    await makeDocument(s.token, s.orgId, {
      document_type: "SALES_INVOICE", contact_id: contactId,
      issue_date: "2026-01-20", due_date: "2026-01-20", currency: "SGD",
      lines: [{ account_id: revenueId, description: "S2 new invoice (109.00 < 218.00)",
        quantity: 1, unit_price: "100.00", tax_code_id: taxCodeId }],
    });
    const run = runScript(s.email, s.password);
    outcomes.push(["S2 cap-aware pick (newest lacks headroom)", scenarioResult("S2", run, await approvedCnCount(s.token, s.orgId))]);
  }

  // ---------- S3: the contact derivation (picked invoice's own contact) ---
  {
    const s = await scratchOrg("s3");
    const { revenueId, taxCodeId } = await seedIds(s.token, s.orgId);
    const aaa = await makeContact(s.token, s.orgId, "AAA Trading");
    const zzz = await makeContact(s.token, s.orgId, "ZZZ Trading");
    await makeDocument(s.token, s.orgId, {
      document_type: "SALES_INVOICE", contact_id: zzz,
      issue_date: "2026-01-10", due_date: "2026-01-10", currency: "SGD",
      lines: [{ account_id: revenueId, description: "S3 ZZZ invoice",
        quantity: 1, unit_price: "1000.00", tax_code_id: taxCodeId }],
    });
    void aaa; // AAA exists only to occupy contacts.results[0] — the wrong-contact trap
    const run = runScript(s.email, s.password);
    outcomes.push(["S3 contact derivation (results[0] != invoice contact)", scenarioResult("S3", run, await approvedCnCount(s.token, s.orgId))]);
  }

  const failed = outcomes.filter(([, ok]) => !ok);
  console.log("");
  for (const [name, ok] of outcomes) console.log(`${ok ? "PASS" : "FAIL"} — ${name}`);
  if (failed.length) {
    fail(`${failed.length} of ${outcomes.length} substrate-contract scenarios broken — the bootstrap's guards do not speak the substrate contract on re-run states`);
  }
  console.log(
    "\nPROBE PASS — the bootstrap leaves an APPROVED credit note on every re-run state:\n" +
    "             the guard counts APPROVED credit notes (not any row), the pick is\n" +
    "             cap-aware (total_incl - non-VOID credited >= 218.00), and the CN's\n" +
    "             contact derives from the picked invoice's own row."
  );
  process.exit(0);
})().catch((e) => fail(e.message));
