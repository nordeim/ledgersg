// P55/E2E-P55-M1 live contract verification (the executed-layer proof):
// the substrate tools are siblings with no single entry point (the
// registered INFO-54-1, closed one sprint after its registration) —
// the P53 compactor (scripts/compact_demo_substrate.py) resets the
// demo book's canonical story, the P54 GC (scripts/gc_probe_orgs.py)
// collects the probes' scratch substrate, the session-40 bootstrap
// (scripts/bootstrap_demo_substrate_session40.sh) mints-or-reuses the
// canonical story on a fresh DB — three tools, three invocations, and
// NO single command that takes the whole substrate to the canonical
// world (the demo book canonical + the probe set at 0) and VERIFIES it
// did. A half-run (the GC without the compactor, or vice versa) leaves
// the world half-reset and nothing fails.
//
// Two scenarios:
//
// (S1) the single command: drift the demo book deterministically (the
//      p47 probe — an unallocated payment + its void + the JEs),
//      assert the drift is real, run `make substrate-reset`, then
//      assert the canonical contract (exactly 12 documents with the
//      exact numbers CN-00001 + INV-00001..00011, 0 payments, the
//      arithmetic raw 1635.00 / netted 1417.00) + the probe set at 0.
//      On the base tree this FAILS: `make: *** No rule to make target
//      'substrate-reset'`.
//
// (S2) the full-path idempotence + the functional proof: run `make
//      substrate-reset-full` (the idempotent bootstrap prepended — a
//      no-op reuse on a healthy book) and assert the SAME canonical
//      contract (the full path idempotent over its own recovery); then
//      the p53 probe re-run green on the reset state (its S2 IS the
//      marker-journeys-on-the-compacted-substrate gate — the DB fully
//      alive post-reset; the p46 probe's no-growth contract is NOT the
//      right proof here: it requires existing markers, which the reset
//      just compacted away, so the self-healing mint would read as
//      growth); then the final `make substrate-reset` (the delivered
//      state: canonical + 0).
//
// Usage: node scripts/p55-probe-substrate-reset.js
//   (the full stack must be live: backend :8000, web dev :3000)
const { spawnSync } = require("child_process");
const path = require("path");

const REPO = path.join(__dirname, "..");
const P47 = path.join(REPO, "scripts", "p47-probe-ar-reconciliation.js");
const P53 = path.join(REPO, "scripts", "p53-probe-substrate-compaction.js");

function fail(msg) {
  console.error(`\nPROBE FAIL — ${msg}`);
  process.exit(1);
}

function run(cmd, args, opts) {
  return spawnSync(cmd, args, { cwd: REPO, encoding: "utf8", timeout: 420000, ...(opts || {}) });
}

function makeReset(full) {
  const args = full ? ["substrate-reset-full"] : ["substrate-reset"];
  return run("make", args, {
    env: {
      ...process.env,
      DB_NAME: process.env.DB_NAME || "ledgersg_dev",
      DB_USER: process.env.DB_USER || "ledgersg",
      DB_PASSWORD: process.env.DB_PASSWORD || "ledgersg_secret_to_change",
      DB_HOST: process.env.DB_HOST || "127.0.0.1",
      DB_PORT: process.env.DB_PORT || "5432",
      LOG_LEVEL: "ERROR",
    },
  });
}

const http = require("http");
function httpJson(pathname, method, body, token) {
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

async function demoState() {
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg", password: "demo1234pass",
  });
  if (login.status !== 200) return null;
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const docs = await httpJson(`/api/v1/${orgId}/invoicing/documents/`, "GET", null, token);
  const pays = await httpJson(`/api/v1/${orgId}/banking/payments/`, "GET", null, token);
  const rows = docs.body.results || [];
  const numbers = new Set(rows.map((d) => d.document_number));
  const canonical = ["CN-00001", ...Array.from({ length: 11 }, (_, i) => `INV-${String(i + 1).padStart(5, "0")}`)];
  const raw = rows
    .filter((d) => d.document_number.startsWith("INV"))
    .reduce((s, d) => s + (parseFloat(d.total_incl) || parseFloat(d.total_amount) || 0), 0);
  const cn = rows
    .filter((d) => d.document_number === "CN-00001")
    .reduce((s, d) => s + (parseFloat(d.total_incl) || parseFloat(d.total_amount) || 0), 0);
  return {
    token, orgId, count: rows.length, payments: pays.body.count,
    canonical: canonical.every((n) => numbers.has(n)) && numbers.size === canonical.length && rows.length === 12,
    raw: Math.round(raw * 100) / 100, netted: Math.round((raw - cn) * 100) / 100,
    cnStatus: (rows.find((d) => d.document_number === "CN-00001") || {}).status,
  };
}

function assertResetOutput(stdout) {
  // P74/E2E-P74-M2: the RESET OK line gained the bank-transaction count
  // (the canonical story carries no cash side — 0 after a true reset).
  // P75/TOOLING-P75-M2: it gained the bank-ACCOUNT segment too (the
  // canonical world carries exactly 1 — the bootstrap-minted "Demo
  // Operating"). P76/TOOLING-P76-M2: it gained the CONTACT segment
  // (the canonical world carries exactly 4 — the bootstrap's row + the
  // three e2e markers). The pattern tolerates EVERY historical shape
  // (pre-P74 bare · P74 transactions · P75 accounts · P76 contacts ·
  // P78 audit orphans) so the probe can parse every historical output
  // contract.
  const m = (stdout || "").match(
    /RESET OK — canonical (\d+) documents · (\d+) payments · (?:\d+ bank transactions · )?(?:\d+ bank account\(s\) · )?(?:\d+ contact\(s\) · )?probe set (\d+) users \/ (\d+) orgs · (?:audit orphan\(s\) \d+ · )?aged ([\d.]+)/
  );
  if (!m) return null;
  return { docs: +m[1], payments: +m[2], users: +m[3], orgs: +m[4], aged: m[5] };
}

(async () => {
  // ---------- S1: the single command --------------------------------------
  {
    // (1) drift the demo book deterministically (the p47 probe: an
    // unallocated payment + its void + the JEs)
    const drift = run("node", [P47]);
    if (drift.status !== 0) fail("S1 the drift step (the p47 probe) did not run green: " + (drift.stderr || "").slice(-200));
    const before = await demoState();
    if (!before) fail("S1 the demo login failed before the reset");
    console.log(
      `[S1] drifted state: ${before.count} documents (canonical 12) · ${before.payments} payments (canonical 0)`
    );

    // (2) the single command
    const reset = makeReset(false);
    if (reset.status !== 0) {
      const text = ((reset.stdout || "") + (reset.stderr || "")).split("\n").filter(Boolean);
      console.log("     make substrate-reset output:", text.slice(-3).join("\n     "));
      fail("S1 `make substrate-reset` failed (exit " + reset.status + ") — the substrate tools have no single entry point (the registered INFO-54-1, open)");
    }
    const line = assertResetOutput(reset.stdout);
    const after = await demoState();
    const ok =
      line && line.docs === 12 && line.payments === 0 && line.users === 0 && line.orgs === 0 &&
      after && after.canonical && after.count === 12 && after.payments === 0 &&
      after.cnStatus === "APPROVED" && after.raw === 1635 && after.netted === 1417;

    console.log(
      `[S1] reset line: ${line ? `canonical ${line.docs} · ${line.payments} payments · probe set ${line.users}/${line.orgs} · aged ${line.aged}` : "UNPARSEABLE"}` +
      ` · live: ${after ? `${after.count} docs · ${after.payments} payments · CN-00001 ${after.cnStatus} · raw ${after.raw} · netted ${after.netted}` : "?"}`
    );
    if (!ok) {
      fail("S1 the reset contract broken: " + JSON.stringify({ line, after: after && { count: after.count, payments: after.payments, canonical: after.canonical, cnStatus: after.cnStatus, raw: after.raw, netted: after.netted } }));
    }
  }

  // ---------- S2: the full-path idempotence + the functional proof ---------
  {
    // (1) --full: the idempotent bootstrap prepended — a no-op reuse on a
    // healthy book; the SAME canonical contract (the full path
    // idempotent over its own recovery)
    const full = makeReset(true);
    const fullLine = assertResetOutput(full.stdout);
    const afterFull = await demoState();
    const fullOk =
      full.status === 0 && fullLine && fullLine.docs === 12 && fullLine.payments === 0 &&
      fullLine.users === 0 && fullLine.orgs === 0 &&
      afterFull && afterFull.canonical && afterFull.count === 12;
    console.log(
      `[S2] full reset: exit=${full.status} · ${fullLine ? `canonical ${fullLine.docs} · ${fullLine.payments} payments · probe set ${fullLine.users}/${fullLine.orgs}` : "UNPARSEABLE"}`
    );
    if (!fullOk) fail("S2 the full path is not idempotent over the healthy book: " + JSON.stringify({ fullLine }));

    // (2) the functional proof: the p53 probe (its S2 IS the
    // marker-journeys-on-the-compacted-substrate gate — the DB fully
    // alive post-reset; the p46 probe's no-growth contract is NOT the
    // right proof here: it requires existing markers, which the reset
    // just compacted away, so the self-healing mint would read as
    // growth)
    const marker = run("node", [P53]);
    const markerOk = marker.status === 0 && /PROBE PASS/.test(marker.stdout || "");
    console.log(`[S2] the p53 probe (the compacted-substrate journeys) on the reset state: exit=${marker.status} ${markerOk ? "· PASS" : "· FAIL"}`);
    if (!markerOk) fail("S2 the p53 probe did not run green on the reset state");

    // (3) the final reset (the delivered state: canonical + 0)
    const final = makeReset(false);
    const finalLine = assertResetOutput(final.stdout);
    const finalOk =
      final.status === 0 && finalLine && finalLine.docs === 12 && finalLine.payments === 0 &&
      finalLine.users === 0 && finalLine.orgs === 0;
    console.log(`[S2] the final reset: exit=${final.status} · ${finalLine ? "canonical + 0" : "UNPARSEABLE"}`);
    if (!finalOk) fail("S2 the final reset did not leave the delivered canonical world");
  }

  console.log(
    "\nPROBE PASS — the substrate trilogy is composed:\n" +
    "             `make substrate-reset` — one gated command (the GC -> the compactor\n" +
    "             -> the verification: the canonical 12 with the exact numbers, 0\n" +
    "             payments, raw 1635.00 / netted 1417.00, the probe set at 0) — with\n" +
    "             `--full` idempotent over its own recovery (the bootstrap prepended,\n" +
    "             a no-op reuse on a healthy book), the marker journeys green on the\n" +
    "             reset state, and the final reset leaving the delivered canonical\n" +
    "             world (the INFO-54-1, closed)."
  );
  process.exit(0);
})();
