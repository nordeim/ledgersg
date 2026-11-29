// P46/FE-P46-M1 probe — the marker-reuse contract, verified the only way a
// reuse contract CAN be verified: by executing the REAL journeys twice and
// counting the markers across runs (a reuse contract spans runs; no
// single-run assertion can see it).
//
// The broken base-tree contract (verified live, session 93): both marker
// lookups key on `reference`, a field the documents-list rows NEVER return
// (row keys: amount_due, amount_paid, contact_id, contact_name, currency,
// document_number, document_type, due_date, id, issue_date,
// related_document_id, status, status_display, total_incl) — so the find
// never matches and every run creates a NEW APPROVED 1,090.00 invoice
// (E2E-P45-ORIGINAL) + a NEW converted quote (E2E-P41-CONVERTED).
//
// This probe: (1) counts the markers by scanning the APPROVED rows through
// the DETAIL endpoint (the list rows carry no `reference`); (2) runs the
// two journeys via the real Playwright specs (never a re-implementation);
// (3) counts again; (4) asserts NO GROWTH. Exit non-zero with the
// before/after evidence when the contract is broken.
const { execFileSync } = require("child_process");
const path = require("path");

const API_HOST = "127.0.0.1";
const API_PORT = 8000;
const WEB_DIR = path.join(__dirname, "..", "apps", "web");
const JOURNEY_GREP =
  "the issue-credit-note CTA creates|the quote detail links to the converted invoice";

function httpJson(pathname, method, body, token) {
  const http = require("http");
  const payload = body ? JSON.stringify(body) : null;
  return new Promise((resolve, reject) => {
    const headers = { "Content-Type": "application/json" };
    if (payload) headers["Content-Length"] = payload.length;
    if (token) headers["Authorization"] = "Bearer " + token;
    const req = http.request(
      { host: API_HOST, port: API_PORT, path: pathname, method, headers },
      (res) => {
        let data = "";
        res.on("data", (c) => (data += c));
        res.on("end", () => {
          try {
            resolve({ status: res.statusCode, body: JSON.parse(data) });
          } catch (e) {
            resolve({ status: res.statusCode, body: data });
          }
        });
      }
    );
    req.on("error", reject);
    if (payload) req.write(payload);
    req.end();
  });
}

// Count the reference-marked documents of a type by reading the APPROVED
// rows' details (the marker documents are APPROVED by construction; the
// list rows carry no `reference`, so the detail endpoint is the only way).
async function countMarkers(token, orgId, type, marker) {
  const list = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=${type}&status=APPROVED`,
    "GET",
    null,
    token
  );
  if (list.status !== 200) throw new Error("documents list " + list.status);
  let count = 0;
  const numbers = [];
  for (const row of list.body.results) {
    const detail = await httpJson(
      `/api/v1/${orgId}/invoicing/documents/${row.id}/`,
      "GET",
      null,
      token
    );
    if (detail.status === 200 && detail.body.reference === marker) {
      count += 1;
      numbers.push(detail.body.document_number);
    }
  }
  return { count, numbers };
}

async function runJourneys() {
  // The REAL spec code — spawned, never re-implemented (the probe proves
  // the specs' own behavior; the grep pins the two self-stocking tests).
  const env = {
    ...process.env,
    E2E_API_URL: "http://127.0.0.1:8000",
    E2E_DEMO_EMAIL: "demo@ledgersg.sg",
    E2E_DEMO_PASSWORD: "demo1234pass",
  };
  execFileSync(
    "npx",
    [
      "playwright",
      "test",
      "e2e/credit-notes.spec.ts",
      "e2e/quotes.spec.ts",
      "--grep",
      JOURNEY_GREP,
    ],
    { cwd: WEB_DIR, env, stdio: "inherit" }
  );
}

(async () => {
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  if (login.status !== 200) throw new Error("login failed " + login.status);
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;

  const before = {
    invoices: await countMarkers(token, orgId, "SALES_INVOICE", "E2E-P45-ORIGINAL"),
    quotes: await countMarkers(token, orgId, "SALES_QUOTE", "E2E-P41-CONVERTED"),
  };
  console.log(
    `[probe] before: ${before.invoices.count} marker invoice(s) [${before.invoices.numbers.join(", ")}] · ${before.quotes.count} marker quote(s) [${before.quotes.numbers.join(", ")}]`
  );

  await runJourneys();

  const after = {
    invoices: await countMarkers(token, orgId, "SALES_INVOICE", "E2E-P45-ORIGINAL"),
    quotes: await countMarkers(token, orgId, "SALES_QUOTE", "E2E-P41-CONVERTED"),
  };
  console.log(
    `[probe] after:  ${after.invoices.count} marker invoice(s) [${after.invoices.numbers.join(", ")}] · ${after.quotes.count} marker quote(s) [${after.quotes.numbers.join(", ")}]`
  );

  const invGrowth = after.invoices.count - before.invoices.count;
  const qtGrowth = after.quotes.count - before.quotes.count;
  if (invGrowth !== 0 || qtGrowth !== 0) {
    console.error(
      `\nPROBE FAIL — the marker-reuse contract is broken: this run created ${invGrowth} marker invoice(s) and ${qtGrowth} marker quote(s). ` +
        `The check-then-create lookup never matched (the documents-list rows carry no \`reference\` field), so the "created once, reused across runs" contract is false in fact.`
    );
    process.exit(1);
  }
  console.log(
    "\nPROBE PASS — the marker set did not grow: the journeys reused their existing markers."
  );
})().catch((e) => {
  console.error("PROBE ERROR:", e.message);
  process.exit(1);
});
