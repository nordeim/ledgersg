// P47/BE-P47-M1 + BE-P47-M2 live contract verification (the
// executed-layer proof): the AR-basis reconciliation, through the real
// API on the remediated stack.
//
// (1) The netting: the aged receivables total NETS the approved credit
//     notes' unapplied amounts against their original invoices — the
//     aged total must be exactly (the un-netted invoice outstanding)
//     − (the approved CNs' unapplied), and the dashboard's outstanding
//     receivables must MATCH the aged total (the mirrored surfaces).
// (2) The deposit posting: a NEW unallocated RECEIVED payment through
//     the real API posts Dr Bank / Cr 2510 Deposits Received with the
//     ledger AR control account UNTOUCHED (the pre-P47 posting would
//     have dropped AR by the full amount — the divergence source).
//     The payment is voided at the end (the substrate hygiene — the
//     reversal covers the whole entry set).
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

  // ---- (1a) the raw ingredients (the API's own lists) ----
  // P52/E2E-P52-M1: the reads are UNBOUNDED (the additive full-set
  // mode) — this probe computes its aged-AR EXPECTATION over these
  // lists, and a bounded read would silently mis-verify on an
  // accumulated substrate beyond 100 rows (a green gate over a
  // subset-computed expectation).
  const invoices = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&status=APPROVED`,
    "GET", null, auth
  );
  // PARTIALLY_PAID + OVERDUE join the outstanding set
  const partial = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&status=PARTIALLY_PAID`,
    "GET", null, auth
  );
  const overdue = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&status=OVERDUE`,
    "GET", null, auth
  );
  const outstandingRows = [
    ...invoices.body.results,
    ...partial.body.results,
    ...overdue.body.results,
  ];
  let unnetted = 0;
  const outstandingByDoc = new Map();
  for (const row of outstandingRows) {
    const o = parseFloat(row.amount_due);
    if (o > 0) {
      unnetted += o;
      outstandingByDoc.set(row.id, o);
    }
  }

  const cns = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE`,
    "GET", null, auth
  );
  let cnUnappliedNetting = 0;
  for (const cn of cns.body.results) {
    if (cn.status === "VOID" || cn.status === "DRAFT") continue;
    if (!cn.related_document_id) continue;
    if (!outstandingByDoc.has(cn.related_document_id)) continue;
    const unapplied = parseFloat(cn.total_incl) - parseFloat(cn.amount_paid);
    // the per-invoice floor: the netting can never exceed the invoice's
    // own outstanding
    const room = outstandingByDoc.get(cn.related_document_id);
    cnUnappliedNetting += Math.min(unapplied, room);
  }
  const expectedAged = unnetted - cnUnappliedNetting;

  // ---- (1b) the aged report nets ----
  // P50/TOOLING-P50-M7: `today` must be the SERVER'S ORG-LOCAL DATE, not
  // UTC — the settings pin TIME_ZONE="Asia/Singapore" (USE_TZ=true), so
  // every server-side as-of surface (the dashboard's
  // query_outstanding_receivables via timezone.localdate(),
  // dashboard_service.py; the convert flow's issue_date stamping) runs on
  // the SGT calendar, which is AHEAD of UTC by 8 hours. In the 16:00-24:00
  // UTC window a UTC `today` lags the server date by one day: converted
  // invoices stamped with the org-local date (executed this session:
  // INV-00022 issue_date 2026-11-30 while UTC was 2026-11-29 16:45) are
  // excluded by an as_at=UTC-today aged query while the dashboard includes
  // them — the probe's arithmetic split across two dates and failed by
  // exactly the converted invoice's 10.90. All prior probe runs (P47-P49)
  // executed before 16:00 UTC, where localdate() == the UTC date and the
  // boundary never fired. Compute the SGT date the way the server does
  // (UTC + 8h — keep in lockstep with the settings' TIME_ZONE).
  const today = new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);
  const aged = await httpJson(
    `/api/v1/${orgId}/reports/aged/?type=receivables&as_at=${today}`,
    "GET", null, auth
  );
  if (aged.status !== 200) fail("aged endpoint: " + aged.status);
  const agedTotal = parseFloat(aged.body.totals.outstanding_total);
  console.log(`[probe] aged AR total: ${agedTotal.toFixed(2)} (un-netted ${unnetted.toFixed(2)} − CN netting ${cnUnappliedNetting.toFixed(2)} = ${expectedAged.toFixed(2)})`);
  if (Math.abs(agedTotal - expectedAged) > 0.01) {
    fail(`the aged total ${agedTotal} does not match the netted expectation ${expectedAged.toFixed(2)}`);
  }

  // ---- (1c) the dashboard mirrors the aged total ----
  const metrics = await httpJson(`/api/v1/${orgId}/reports/dashboard/metrics/`, "GET", null, auth);
  if (metrics.status !== 200) fail("metrics endpoint: " + metrics.status);
  const outstanding = parseFloat(
    metrics.body.outstanding_receivables.replace("SGD ", "").replace(/,/g, "")
  );
  console.log(`[probe] dashboard outstanding receivables: ${outstanding.toFixed(2)}`);
  if (Math.abs(outstanding - agedTotal) > 0.01) {
    fail(
      `the mirrored surfaces disagree: dashboard ${outstanding.toFixed(2)} vs aged ${agedTotal.toFixed(2)}`
    );
  }

  // ---- (2) the deposit posting (a real unallocated payment) ----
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

  // the control-account balances BEFORE (through the ledger endpoint)
  async function accountNet(code) {
    const ledger = await httpJson(
      `/api/v1/${orgId}/journal-entries/ledger/?account_id=${
        (await httpJson(`/api/v1/${orgId}/accounts/?search=${code}`, "GET", null, auth))
          .body.results[0].id
      }&limit=1`,
      "GET", null, auth
    );
    return ledger;
  }
  // A lighter read: the trial balance carries the control nets
  async function trialBalance() {
    const tb = await httpJson(
      `/api/v1/${orgId}/reports/financial/?report_type=trial_balance&start_date=2024-01-01&end_date=${today}`,
      "GET", null, auth
    );
    return tb;
  }
  function tbLines(resp) {
    return resp.body.data.lines || [];
  }
  function lineNet(lines, code) {
    const l = lines.find((r) => r.account_code === code);
    if (!l) return 0;
    return parseFloat(l.total_debits) - parseFloat(l.total_credits);
  }
  const tbBefore = await trialBalance();
  if (tbBefore.status !== 200) fail("trial balance before: " + tbBefore.status);
  const linesBefore = tbLines(tbBefore);
  const arNetBefore = lineNet(linesBefore, "1200");
  const bankNetBefore = lineNet(linesBefore, "1100");
  const depNetBefore = lineNet(linesBefore, "2510");

  // receive an UNALLOCATED payment through the real API
  const PAY = "12.34";
  const received = await httpJson(
    `/api/v1/${orgId}/banking/payments/receive/`,
    "POST",
    {
      contact_id: contactId,
      bank_account_id: bankAccountId,
      payment_date: today,
      amount: PAY,
      currency: "SGD",
      payment_method: "BANK_TRANSFER",
      payment_reference: "P47-PROBE-DEPOSIT",
    },
    auth
  );
  if (received.status !== 201 && received.status !== 200) {
    fail("the unallocated receive failed: " + received.status + " " + JSON.stringify(received.body));
  }
  const paymentId = received.body.id;

  const tbAfter = await trialBalance();
  if (tbAfter.status !== 200) fail("trial balance after: " + tbAfter.status);
  const linesAfter = tbLines(tbAfter);
  const arNetDelta = lineNet(linesAfter, "1200") - arNetBefore;
  const bankNetDelta = lineNet(linesAfter, "1100") - bankNetBefore;
  const depNetDelta = lineNet(linesAfter, "2510") - depNetBefore;

  console.log(
    `[probe] unallocated payment ${PAY}: AR net delta ${arNetDelta.toFixed(2)} · bank net delta ${bankNetDelta.toFixed(2)} · 2510 net delta ${depNetDelta.toFixed(2)}`
  );
  if (Math.abs(arNetDelta) > 0.001) {
    fail(
      `the AR control account moved ${arNetDelta} for an UNALLOCATED payment — the deposit posting did not land (expected Cr 2510, AR untouched)`
    );
  }
  if (Math.abs(bankNetDelta - parseFloat(PAY)) > 0.001) {
    fail(`the bank did not take the full debit (delta ${bankNetDelta})`);
  }
  if (Math.abs(depNetDelta + parseFloat(PAY)) > 0.001) {
    fail(`the 2510 deposit did not take the full credit (delta ${depNetDelta})`);
  }

  // the aged AR is UNTOUCHED by the unallocated receive (no invoice moved)
  const agedAfter = await httpJson(
    `/api/v1/${orgId}/reports/aged/?type=receivables&as_at=${today}`,
    "GET", null, auth
  );
  const agedTotalAfter = parseFloat(agedAfter.body.totals.outstanding_total);
  if (Math.abs(agedTotalAfter - agedTotal) > 0.001) {
    fail(
      `the aged total moved ${agedTotalAfter} after an unallocated receive (expected ${agedTotal})`
    );
  }
  // ...and so the control account (AR untouched) and the subledger AGREE
  console.log(
    "[probe] the subledger (aged) and the control basis agree through the unallocated receive"
  );

  // the substrate hygiene: void the probe payment (the reversal covers
  // the whole entry set — bank + deposit)
  const voided = await httpJson(
    `/api/v1/${orgId}/banking/payments/${paymentId}/void/`,
    "POST",
    { reason: "P47 probe substrate hygiene — voided after the assertions" },
    auth
  );
  if (voided.status !== 200 && voided.status !== 201) {
    fail(
      "the probe payment void failed: " + voided.status + " " +
      JSON.stringify(voided.body)
    );
  }
  const tbFinal = await trialBalance();
  const linesFinal = tbLines(tbFinal);
  if (Math.abs(lineNet(linesFinal, "1200") - arNetBefore) > 0.001) {
    fail("the void did not restore the AR control account");
  }
  if (Math.abs(lineNet(linesFinal, "1100") - bankNetBefore) > 0.001) {
    fail("the void did not restore the bank account");
  }
  if (Math.abs(lineNet(linesFinal, "2510") - depNetBefore) > 0.001) {
    fail("the void did not restore the 2510 deposit account");
  }

  console.log(
    "PROBE PASS — the aged AR nets the approved CNs; the dashboard mirrors it; an unallocated payment posts to 2510 with AR untouched; the void reverses the whole entry set"
  );
})().catch((e) => {
  console.error("[probe] ERROR — " + e.message);
  process.exit(1);
});
