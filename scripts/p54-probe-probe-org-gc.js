// P54/E2E-P54-M1 live contract verification (the executed-layer proof):
// the probes that mint scratch state to prove contracts (the p50/p51/p52
// standing gates' per-run users + orgs) accumulate that state forever —
// measured on the base tree: 33 probe users + 33 probe orgs (67% of the
// DB's users), carrying 1234 documents, 300 journal entries, 38 contacts,
// every one minted with the self-announcing signature
// p5?-probe-<tag>-<Date.now()>@ledgersg.example.sg (the orgs "P50/P51/P52
// Probe s? Pte Ltd") — the registered INFO-53-1, closed one sprint after
// its registration. The P53 compaction story completed at its second
// layer: the demo org's story is restorable (the compactor), and the
// probe substrate is collectable (this GC).
//
// Two scenarios:
//
// (S1) the probe set collected: measure the accumulation (the GC's
//      --report mode), run the REAL GC, then assert — the probe set at
//      0 users / 0 orgs / 0 documents post-GC, the IDEMPOTENCE (a second
//      GC run deletes 0), and the demo org's INTACTNESS (the login
//      works, the canonical 12 rows all present — INV-00001..00011 +
//      CN-00001 — the aged report answering). On the base tree this
//      FAILS: the accumulation documented and no GC tool in existence.
//
// (S2) the functional proof on the GC'd DB: run the REAL p52 probe (the
//      biggest scratch-org minter: the 210-CN and 101-CN scratch orgs +
//      the p11 spec x2) — the auth, the org creation, the mint, and the
//      spec must all still work post-GC (no FK/trigger/RLS damage).
//
// Usage: node scripts/p54-probe-probe-org-gc.js
//   (the full stack must be live: backend :8000, web dev :3000)
const { spawnSync } = require("child_process");
const path = require("path");
const fs = require("fs");

const REPO = path.join(__dirname, "..");
const GC = path.join(__dirname, "gc_probe_orgs.py");
const WEB_DIR = path.join(REPO, "apps", "web");
const GC_ENV = {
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

// the backend venv's python (Django lives there); PYTHON overrides it
function venvPython() {
  const p = path.join(REPO, "apps", "backend", ".venv", "bin", "python");
  return process.env.PYTHON || (fs.existsSync(p) ? p : "python3");
}

function runGC(args) {
  return spawnSync(
    venvPython(), [GC, ...(args || [])],
    { env: GC_ENV, encoding: "utf8", cwd: path.join(REPO, "apps", "backend"), timeout: 240000 }
  );
}

function parseReport(stdout) {
  const m = (stdout || "").match(/REPORT (\d+) users (\d+) orgs (\d+) documents (\d+) journal-entries/);
  if (!m) return null;
  return { users: +m[1], orgs: +m[2], docs: +m[3], jes: +m[4] };
}

function runP52Probe() {
  return spawnSync(
    "node", [path.join(REPO, "scripts", "p52-probe-full-set-contract.js")],
    { cwd: REPO, env: { ...process.env }, encoding: "utf8", timeout: 420000 }
  );
}

(async () => {
  // ---------- S1: the probe set collected --------------------------------
  {
    const pre = runGC(["--report"]);
    if (pre.status !== 0) {
      console.log("     GC --report output:", ((pre.stdout || "") + (pre.stderr || "")).split("\n").filter(Boolean).slice(-3).join("\n     "));
      fail("S1 the GC does not run (exit " + pre.status + ") — the probe substrate has no collection path (the registered INFO-53-1, open)");
    }
    const report = parseReport(pre.stdout);
    if (!report) fail("S1 the GC's report is unparseable: " + (pre.stdout || "").slice(-200));
    console.log(
      `[S1] accumulation measured: ${report.users} probe users / ${report.orgs} probe orgs / ` +
      `${report.docs} documents / ${report.jes} journal entries (the base tree's audit: 33/33/1234/300)`
    );

    const run = runGC([]);
    if (run.status !== 0) {
      console.log("     GC output:", ((run.stdout || "") + (run.stderr || "")).split("\n").filter(Boolean).slice(-4).join("\n     "));
      fail("S1 the GC did not collect (exit " + run.status + ")");
    }
    const deleted = (run.stdout || "").match(/DELETED (\d+) users (\d+) orgs (\d+) documents (\d+) journal-entries/);
    if (deleted) console.log(`[S1] collected: ${deleted[1]} users / ${deleted[2]} orgs / ${deleted[3]} documents / ${deleted[4]} journal entries`);

    const post = runGC(["--report"]);
    const after = parseReport(post.stdout);
    const collectedOk = after && after.users === 0 && after.orgs === 0 && after.docs === 0;

    // the idempotence proof: a second GC run deletes nothing
    const run2 = runGC([]);
    const deleted2 = run2.stdout.match(/DELETED (\d+) users (\d+) orgs/);
    const idempotent = run2.status === 0 && deleted2 && +deleted2[1] === 0;

    // the demo org's intactness: the login works, the canonical 12 rows present
    const login = await httpJson("/api/v1/auth/login/", "POST", {
      email: "demo@ledgersg.sg", password: "demo1234pass",
    });
    let demoOk = false;
    if (login.status === 200) {
      const token = login.body.tokens.access;
      const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
      const orgId = orgs.body.results[0].org.id;
      const docs = await httpJson(`/api/v1/${orgId}/invoicing/documents/`, "GET", null, token);
      const numbers = new Set((docs.body.results || []).map((d) => d.document_number));
      const canonical = ["CN-00001", ...Array.from({ length: 11 }, (_, i) => `INV-${String(i + 1).padStart(5, "0")}`)];
      const today = new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);
      const aged = await httpJson(
        `/api/v1/${orgId}/reports/aged/?type=receivables&as_at=${today}`, "GET", null, token);
      demoOk =
        canonical.every((n) => numbers.has(n)) &&
        aged.status === 200 &&
        typeof aged.body.totals.outstanding_total !== "undefined";
    }

    const ok = collectedOk && idempotent && demoOk;
    console.log(
      `[S1] post-GC: probe set ${after ? `${after.users}/${after.orgs}/${after.docs}` : "?"} (collected ${collectedOk}) · ` +
      `idempotent ${idempotent} · demo org intact ${demoOk} (login + the canonical 12 rows + the aged report)`
    );
    if (!ok) {
      fail("S1 the probe-set contract broken: " + JSON.stringify({ collectedOk, idempotent, demoOk }));
    }
  }

  // ---------- S2: the functional proof on the GC'd DB --------------------
  {
    const run = runP52Probe();
    const text = (run.stdout || "") + (run.stderr || "");
    const passed = run.status === 0 && /^PASS/m.test(text);
    console.log(`[S2] the p52 probe (the biggest scratch-org minter) on the GC'd DB: exit=${run.status}`);
    for (const l of text.split("\n").filter((l) => /^PASS|^FAIL|S1|S2/.test(l)).slice(-4)) {
      console.log(`     ${l.slice(0, 150)}`);
    }
    if (!passed) {
      fail("S2 the p52 probe did not run green on the GC'd DB — the DB is damaged");
    }
  }

  console.log(
    "\nPROBE PASS — the probe substrate is collectable:\n" +
    "             the signature-based GC (every @ledgersg.example.sg mint) takes the\n" +
    "             accumulation to 0, idempotent under re-collection, the demo org's\n" +
    "             canonical set intact, and the biggest scratch-org minter (the p52\n" +
    "             probe) runs green on the collected DB (the INFO-53-1, closed)."
  );
  process.exit(0);
})();
