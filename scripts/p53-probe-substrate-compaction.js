// P53/E2E-P53-M1 live contract verification (the executed-layer proof):
// the demo substrate's canonical story is a NAMED, RESTORABLE state — the
// e2e journeys mint their fodder per run (fresh-unique rows, the
// run-stability contract), and the drift is honest load; but the demo
// book's STORY (the aged-AR total, the cash position, the payments list)
// must be resettable to the canonical contract: 12 documents (the §9
// bootstrap's INV-00001 + CN-00001 + the aged seed's
// INV-00002..00011), 1417.00 of NETTED outstanding (1635.00 raw —
// INV-00001 1090.00 in full + the aged set's 54.50 × 10; the substrate
// CN's 218.00 credit nets at the REPORT layer, the aged report's and
// the dashboard's own rule), and ZERO payments (the canonical story
// carries none). The registered INFO-46-2,
// measured this session on the base tree: 43 documents (26 fodder — every
// one carrying an e2e-prefixed line description, the journeys' own
// signatures), 24 payments (all journey/probe mints), 54 journal entries,
// and a netted outstanding total of 2605.10 = 1417.00 canonical + 1188.10
// fodder. The fix is scripts/compact_demo_substrate.py — the
// signature-based, FK-safe, idempotent reset (it also speaks two truths
// the GREEN execution surfaced: the ledger's line-immutability trigger
// bypassed surgically inside its atomic block, and the dashboard cache
// invalidated — the ORM bypasses the API-layer invalidation).
//
// Two scenarios:
//
// (S1) the canonical contract: measure the drift, run the REAL compactor,
//      then assert the canonical state via the API — exactly 12 documents
//      (INV-00001..00011 + CN-00001, no others), the raw outstanding sum
//      1635.00, the NETTED total 1417.00 with the aged-AR report AND the
//      dashboard mirroring it, the payments count 0, the substrate
//      CN-00001 APPROVED 218.00 — plus
//      the IDEMPOTENCE proof (a second compactor run deletes 0, the
//      counts unchanged). On the base tree this FAILS: the state fails
//      the canonical contract (43 / 2605.10 / 24) and no restoration tool
//      exists.
//
// (S2) the self-healing proof on the compacted substrate: run the REAL
//      credit-notes + quotes specs (the two marker journeys whose rows the
//      compactor deleted) against the compacted demo org — both journeys
//      re-create their markers and pass (the contact-if-missing and
//      invoice-if-missing branches, verified in the specs' sources).
//
// Usage: node scripts/p53-probe-substrate-compaction.js
//   (the full stack must be live: backend :8000, web dev :3000)
const { spawnSync } = require("child_process");
const path = require("path");

const REPO = path.join(__dirname, "..");
const COMPACTOR = path.join(__dirname, "compact_demo_substrate.py");
const WEB_DIR = path.join(REPO, "apps", "web");
const COMPACTOR_ENV = {
  ...process.env,
  DB_NAME: process.env.DB_NAME || "ledgersg_dev",
  DB_USER: process.env.DB_USER || "ledgersg",
  DB_PASSWORD: process.env.DB_PASSWORD || "ledgersg_secret_to_change",
  DB_HOST: process.env.DB_HOST || "127.0.0.1",
  DB_PORT: process.env.DB_PORT || "5432",
  LOG_LEVEL: "ERROR",
};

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

function fail(msg) {
  console.error(`\nPROBE FAIL — ${msg}`);
  process.exit(1);
}

function runCompactor(extraArgs) {
  // the backend venv's python (Django lives there); PYTHON overrides it
  const venvPython = path.join(REPO, "apps", "backend", ".venv", "bin", "python");
  const interpreter = process.env.PYTHON || (require("fs").existsSync(venvPython) ? venvPython : "python3");
  return spawnSync(
    interpreter,
    [COMPACTOR, ...(extraArgs || [])],
    { env: COMPACTOR_ENV, encoding: "utf8", cwd: path.join(REPO, "apps", "backend"), timeout: 120000 }
  );
}

function runSpecs() {
  return spawnSync(
    "npx", ["playwright", "test", "e2e/credit-notes.spec.ts", "e2e/quotes.spec.ts", "--reporter=line"],
    {
      cwd: WEB_DIR,
      env: {
        ...process.env,
        E2E_API_URL: "http://127.0.0.1:8000",
        E2E_DEMO_EMAIL: "demo@ledgersg.sg",
        E2E_DEMO_PASSWORD: "demo1234pass",
        PLAYWRIGHT_BASE_URL: "http://localhost:3000",
      },
      encoding: "utf8",
      timeout: 420000,
    }
  );
}

// The canonical contract (the truth the compaction restores):
//   12 documents — the §9 bootstrap's INV-00001 + CN-00001 + the aged
//   seed's INV-00002..00011 — ZERO payments (the canonical story carries
//   no cash side). The outstanding arithmetic has TWO layers (both the
//   product's own rules, verified this session): the RAW sum of the
//   invoices' amount_due = 1635.00 (INV-00001 1090.00 in full + the aged
//   set's 54.50 × 10 — the CN's credit does NOT reduce the invoice's
//   amount_due), and the NETTED total the aged report and the dashboard
//   both speak = 1417.00 (1635.00 − the substrate CN's 218.00 — the
//   credit nets at the REPORT layer, the P14 netting). The mirror
//   contract: aged == dashboard == 1417.00 (the compactor invalidates
//   the dashboard cache on the org, the API mutations' own invalidation).
const CANONICAL_RAW = 1635.0;
const CANONICAL_NETTED = 1417.0;

async function orgState(token, orgId) {
  const docs = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/`, "GET", null, token);
  const payments = await httpJson(
    `/api/v1/${orgId}/banking/payments/`, "GET", null, token);
  const today = new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);
  const aged = await httpJson(
    `/api/v1/${orgId}/reports/aged/?type=receivables&as_at=${today}`, "GET", null, token);
  const metrics = await httpJson(
    `/api/v1/${orgId}/reports/dashboard/metrics/`, "GET", null, token);
  const docRows = docs.body.results || [];
  const numbers = docRows.map((d) => d.document_number).sort();
  const cn = docRows.find((d) => d.document_number === "CN-00001");
  const outstandingRows = docRows.filter(
    (d) => d.document_type === "SALES_INVOICE" &&
      ["APPROVED", "PARTIALLY_PAID", "OVERDUE"].includes(d.status) &&
      parseFloat(d.amount_due) > 0
  );
  const outstanding = outstandingRows.reduce((s, d) => s + parseFloat(d.amount_due), 0);
  return {
    docCount: docRows.length,
    numbers,
    cn,
    outstanding: Math.round(outstanding * 100) / 100,
    agedTotal: parseFloat(aged.body.totals.outstanding_total).toFixed(2),
    dashboard: metrics.body.outstanding_receivables,
    paymentCount: (payments.body.results || []).length,
  };
}

(async () => {
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg", password: "demo1234pass",
  });
  if (login.status !== 200) fail(`demo login failed: ${login.status}`);
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;

  // ---------- S1: the canonical contract --------------------------------
  {
    const before = await orgState(token, orgId);
    console.log(
      `[S1] drift measured: ${before.docCount} documents (canonical 12) · ` +
      `netted outstanding ${before.agedTotal} (canonical ${CANONICAL_NETTED.toFixed(2)}) · ` +
      `${before.paymentCount} payments (canonical 0)`
    );

    const run = runCompactor([]);
    if (run.status !== 0) {
      console.log("     compactor output:", ((run.stdout || "") + (run.stderr || "")).split("\n").filter(Boolean).slice(-4).join("\n     "));
      fail("S1 the compactor did not run (exit " + run.status + ") — the canonical story has no restoration path (the registered INFO-46-2, open)");
    }

    const after = await orgState(token, orgId);
    const expectedNumbers = ["CN-00001", ...Array.from({ length: 11 }, (_, i) => `INV-${String(i + 1).padStart(5, "0")}`)].sort();
    const numbersOk = JSON.stringify(after.numbers) === JSON.stringify(expectedNumbers);
    // the mirror contract: the aged report and the dashboard BOTH speak
    // the netted total (the CN's 218.00 nets at the report layer)
    const netted = CANONICAL_NETTED.toFixed(2);
    const mirrorOk =
      after.agedTotal === netted &&
      after.dashboard.replace("SGD ", "").replace(/,/g, "") === netted;
    const cnOk = after.cn && after.cn.status === "APPROVED" && parseFloat(after.cn.total_incl) === 218.0;

    // the idempotence proof: a second run deletes nothing
    const run2 = runCompactor([]);
    const after2 = await orgState(token, orgId);
    const idempotent =
      run2.status === 0 &&
      after2.docCount === after.docCount &&
      after2.paymentCount === after.paymentCount &&
      JSON.stringify(after2.numbers) === JSON.stringify(after.numbers);

    const ok =
      numbersOk && after.docCount === 12 && mirrorOk &&
      Math.abs(after.outstanding - CANONICAL_RAW) < 0.005 &&
      after.paymentCount === 0 && cnOk && idempotent;
    console.log(
      `[S1] post-compaction: ${after.docCount} documents (numbers ${numbersOk ? "exact" : "MISMATCH"}) · ` +
      `raw outstanding ${after.outstanding.toFixed(2)} · aged ${after.agedTotal} · dashboard ${after.dashboard} (mirror ${mirrorOk}) · ` +
      `payments ${after.paymentCount} · CN-00001 ${cnOk ? "APPROVED 218.00" : "BROKEN"} · idempotent ${idempotent}`
    );
    if (!ok) {
      fail(
        "S1 the canonical contract broken: " +
        JSON.stringify({ numbers: after.numbers, outstanding: after.outstanding, payments: after.paymentCount, mirrorOk, cnOk, idempotent })
      );
    }
  }

  // ---------- S2: the self-healing proof on the compacted substrate -----
  {
    const run = runSpecs();
    const text = (run.stdout || "") + (run.stderr || "");
    const passed = run.status === 0 && /\d+ passed/.test(text);
    console.log(`[S2] the marker journeys on the compacted substrate: exit=${run.status}`);
    for (const l of text.split("\n").filter((l) => /passed|failed|Error:/i.test(l)).slice(-3)) {
      console.log(`     ${l.slice(0, 150)}`);
    }
    if (!passed) {
      fail("S2 the marker journeys did not self-heal on the compacted substrate");
    }
  }

  console.log(
    "\nPROBE PASS — the demo book's canonical story is a named, restorable state:\n" +
    "             12 documents / 1417.00 netted outstanding (1635.00 raw — the CN nets\n" +
    "             at the report layer) / 0 payments, mirrored on the aged report and\n" +
    "             the dashboard, idempotent under re-compaction, and the marker\n" +
    "             journeys self-heal their rows on it (the INFO-46-2, closed)."
  );
  process.exit(0);
})();
