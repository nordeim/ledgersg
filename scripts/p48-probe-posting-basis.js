// P48/BE-P48-M1+M2 live contract verification (the executed-layer
// proof): the posting-basis truth, through the real API on the
// remediated stack.
//
// (1) The creation-recognition single-entry contract: a payment created
//     THROUGH THE REAL API with an INLINE PARTIAL allocation (the exact
//     receive-payment-form payload) posts the allocated slice's AR leg
//     exactly ONCE — the trial-balance deltas must be AR -allocated,
//     2510 -(remainder), bank +full. The pre-P48 tree posted AR
//     -2xallocated and 2510 -(full-2xallocated) through the spurious
//     follow-on clearing (the double-post).
// (2) The void restoration: voiding the payment returns every account
//     (bank, AR, 2510) to its pre-payment balance (the whole entry set
//     reversed).
//
// The unallocate path (BE-P48-M3) is service-level only (no HTTP
// surface rides it today) — its executed proof is the P48 pytest gates.
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const API = "http://127.0.0.1:8000";

function httpJson(path, method, body, token) {
  const http = require("http");
  const payload = body ? JSON.stringify(body) : null;
  return new Promise((resolve, reject) => {
    const headers = { "Content-Type": "application/json" };
    if (payload) headers["Content-Length"] = Buffer.byteLength(payload);
    if (token) headers["Authorization"] = "Bearer " + token;
    const req = http.request(
      { host: "127.0.0.1", port: 8000, path, method, headers },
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
  console.error("[probe] FAIL — " + msg);
  process.exit(1);
}

(async () => {
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  if (login.status !== 200) fail("login failed: " + login.status);
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const auth = token;
  const today = new Date().toISOString().slice(0, 10);

  // ---- the ingredients ----
  const contacts = await httpJson(
    `/api/v1/${orgId}/invoicing/contacts/?search=${encodeURIComponent("Demo Trading")}`,
    "GET", null, auth
  );
  const contactId = contacts.body.results[0].id;

  const bankAccounts = await httpJson(
    `/api/v1/${orgId}/banking/bank-accounts/?is_active=true`,
    "GET", null, auth
  );
  const bankAccountId = bankAccounts.body.results[0].id;

  // an APPROVED Demo Trading invoice with enough outstanding (the list
  // rows carry contact_id + contact_name, not a nested contact object).
  // P52/E2E-P52-M1: the read is UNBOUNDED (the additive full-set mode)
  // — the P48 form's `limit=100` missed qualifying rows beyond the
  // bound on an accumulated substrate and the pick false-failed.
  const invoices = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&status=APPROVED`,
    "GET", null, auth
  );
  const target = invoices.body.results.find(
    (r) => r.contact_id === contactId && parseFloat(r.amount_due) >= 60
  );
  if (!target) fail("no APPROVED invoice with >= 60.00 outstanding");
  const ALLOC = "20.00";
  const FULL = "50.00";
  if (parseFloat(target.amount_due) < parseFloat(FULL)) {
    fail(`target invoice outstanding ${target.amount_due} < payment ${FULL}`);
  }

  async function trialBalance() {
    const tb = await httpJson(
      `/api/v1/${orgId}/reports/financial/?report_type=trial_balance&start_date=2024-01-01&end_date=${today}`,
      "GET", null, auth
    );
    if (tb.status !== 200) fail("trial balance: " + tb.status);
    return tb.body.data.lines || [];
  }
  function lineNet(lines, code) {
    const l = lines.find((r) => r.account_code === code);
    if (!l) return 0;
    return parseFloat(l.total_debits) - parseFloat(l.total_credits);
  }

  const linesBefore = await trialBalance();
  const arBefore = lineNet(linesBefore, "1200");
  const bankBefore = lineNet(linesBefore, "1100");
  const depBefore = lineNet(linesBefore, "2510");

  // ---- (1) the partial-allocation-at-creation single entry ----
  const received = await httpJson(
    `/api/v1/${orgId}/banking/payments/receive/`,
    "POST",
    {
      contact_id: contactId,
      bank_account_id: bankAccountId,
      payment_date: today,
      amount: FULL,
      currency: "SGD",
      payment_method: "BANK_TRANSFER",
      payment_reference: "P48-PROBE-BASIS",
      allocations: [
        { document_id: target.id, allocated_amount: ALLOC }
      ],
    },
    auth
  );
  if (received.status !== 201 && received.status !== 200) {
    fail(
      "the partial-at-creation receive failed: " + received.status + " " +
      JSON.stringify(received.body)
    );
  }
  const paymentId = received.body.id;
  const paymentNumber = received.body.payment_number;

  // the payment detail carries the allocation (the subledger truth)
  const detail = await httpJson(`/api/v1/${orgId}/banking/payments/${paymentId}/`, "GET", null, auth);
  if (detail.status !== 200) fail("payment detail: " + detail.status);
  if (!detail.body.allocations || detail.body.allocations.length !== 1) {
    fail("the payment detail does not carry the inline allocation");
  }
  if (parseFloat(detail.body.allocations[0].allocated_amount) !== parseFloat(ALLOC)) {
    fail("the allocation amount drifted: " + JSON.stringify(detail.body.allocations[0]));
  }

  const linesAfter = await trialBalance();
  const arDelta = lineNet(linesAfter, "1200") - arBefore;
  const bankDelta = lineNet(linesAfter, "1100") - bankBefore;
  const depDelta = lineNet(linesAfter, "2510") - depBefore;

  console.log(
    `[probe] ${paymentNumber} (${FULL} with ${ALLOC} allocated at creation): AR delta ${arDelta.toFixed(2)} · bank delta ${bankDelta.toFixed(2)} · 2510 delta ${depDelta.toFixed(2)}`
  );
  if (Math.abs(arDelta + parseFloat(ALLOC)) > 0.001) {
    fail(
      `the AR recognition is ${arDelta.toFixed(2)} — expected exactly -${ALLOC} ONCE ` +
      `(the pre-P48 double-post posted ${(-2 * parseFloat(ALLOC)).toFixed(2)})`
    );
  }
  if (Math.abs(depDelta + (parseFloat(FULL) - parseFloat(ALLOC))) > 0.001) {
    fail(
      `the deposit standing is ${depDelta.toFixed(2)} — expected -(remainder) ${(-(parseFloat(FULL) - parseFloat(ALLOC))).toFixed(2)}`
    );
  }
  if (Math.abs(bankDelta - parseFloat(FULL)) > 0.001) {
    fail(`the bank did not take the full debit (delta ${bankDelta})`);
  }

  // the subledger agrees: the document's amount_paid grew by the
  // allocated slice (visible through the documents list)
  const targetAfter = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/${target.id}/`,
    "GET", null, auth
  );
  if (targetAfter.status !== 200) fail("the target document detail: " + targetAfter.status);
  const paidDelta =
    parseFloat(targetAfter.body.amount_paid) - parseFloat(target.amount_paid);
  if (Math.abs(paidDelta - parseFloat(ALLOC)) > 0.001) {
    fail(`the document amount_paid moved ${paidDelta} — expected ${ALLOC}`);
  }

  // ---- (2) the void restores every account ----
  const voided = await httpJson(
    `/api/v1/${orgId}/banking/payments/${paymentId}/void/`,
    "POST",
    { reason: "P48 probe substrate hygiene — voided after the assertions" },
    auth
  );
  if (voided.status !== 200 && voided.status !== 201) {
    fail("the probe payment void failed: " + voided.status + " " + JSON.stringify(voided.body));
  }
  const linesFinal = await trialBalance();
  if (Math.abs(lineNet(linesFinal, "1200") - arBefore) > 0.001) {
    fail("the void did not restore the AR control account");
  }
  if (Math.abs(lineNet(linesFinal, "1100") - bankBefore) > 0.001) {
    fail("the void did not restore the bank account");
  }
  if (Math.abs(lineNet(linesFinal, "2510") - depBefore) > 0.001) {
    fail("the void did not restore the 2510 deposit account");
  }

  console.log(
    "PROBE PASS — the partial-at-creation payment posts its allocated slice ONCE (AR exactly the allocated total, the remainder on 2510); the document's amount_paid carries the same slice; the void reverses the whole entry set"
  );
  process.exit(0);
})().catch((e) => {
  console.error("[probe] ERROR — " + e.message);
  process.exit(1);
});
