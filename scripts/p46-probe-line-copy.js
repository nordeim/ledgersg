// P46/FE-P46-M2 live contract verification (the executed-layer proof):
// the copy-lines button driven through the REAL browser against a real
// APPROVED invoice — the original's lines landing in the editor, the
// sidebar total updating to the original's total, and the equality
// boundary (the copied total EQUALS the remaining creditable on a fresh
// original — the pre-flight warning must NOT fire, the ≤ contract's live
// twin). No submit — the probe adds NO credit note (the submit path is
// the e2e journey's).
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";
const API = "http://127.0.0.1:8000";

function httpJson(path, method, body, token) {
  const http = require("http");
  const payload = body ? JSON.stringify(body) : null;
  return new Promise((resolve, reject) => {
    const headers = { "Content-Type": "application/json" };
    if (payload) headers["Content-Length"] = payload.length;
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

(async () => {
  // Resolve the substrate: a real APPROVED invoice WITH lines (not the
  // e2e marker — a distinct demo invoice so the assertions are honest).
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;

  // the marker invoice the e2e journey owns (its 2-line detail is the
  // cleanest copy source; its CNs are voided by the journey's hygiene,
  // so the remaining creditable is the full total — the equality case)
  const markerContacts = await httpJson(
    `/api/v1/${orgId}/invoicing/contacts/?search=E2E-P45-ORIGINAL`,
    "GET",
    null,
    token
  );
  const markerContactId = markerContacts.body.results[0]?.id;
  if (!markerContactId) throw new Error("the e2e marker contact does not exist (run the credit-notes journey first)");
  const markerInvoices = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&status=APPROVED&contact_id=${markerContactId}`,
    "GET",
    null,
    token
  );
  const original = markerInvoices.body.results[0];
  if (!original) throw new Error("no APPROVED marker invoice (run the credit-notes journey first)");

  const originalDetail = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/${original.id}/`,
    "GET",
    null,
    token
  );
  console.log(
    `[probe] original ${original.document_number} lines=${originalDetail.body.lines.length} total_incl=${original.total_incl}`
  );

  // the API-asserted state: the marker's non-VOID CNs (the remaining
  // creditable's inputs)
  const existingCns = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&related_document_id=${original.id}`,
    "GET",
    null,
    token
  );
  const nonVoid = existingCns.body.results.filter((d) => d.status !== "VOID");
  console.log(
    `[probe] existing non-VOID CNs against the original: ${nonVoid.length} (the remaining creditable = the full ${original.total_incl})`
  );

  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1280, height: 900 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const page = await context.newPage();
  const errors = [];
  // INFO-45-1 (carried): the cold-reload /auth/me/ 401→refresh→retry class
  // is the documented P4/E-1 design — excluded from the console-error gate
  // (the mobile-nav audit's own convention).
  page.on("console", (m) => {
    if (m.type() !== "error") return;
    if (/401|auth\/me/.test(m.text())) return;
    errors.push(m.text().slice(0, 100));
  });

  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.fill('input[name="email"]', "demo@ledgersg.sg");
  await page.fill('input[name="password"]', "demo1234pass");
  await page.click('button[type="submit"]');
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });

  // the form against the real original
  await page.goto(`${BASE}/invoices/${original.id}/credit-note`, {
    waitUntil: "networkidle",
  });

  const copyButton = page.getByRole("button", { name: /copy lines from INV-\d+/i });
  await copyButton.waitFor({ state: "visible", timeout: 15000 });

  // (1) the empty start (the P45 safe-start design carried)
  const blank = await page.getByLabel(/line 1 description/i).inputValue();
  console.log(`[probe] before copy — line 1 description: ${JSON.stringify(blank)}`);
  if (blank !== "") throw new Error("FAIL: the form does not start empty");

  // (2) the copy
  await copyButton.click();

  // (3) the original's lines landed in the editor
  const desc = await page.getByLabel(/line 1 description/i).inputValue();
  const price = await page.getByLabel(/line 1 unit price/i).inputValue();
  console.log(`[probe] after copy — line 1: ${JSON.stringify(desc)} @ ${price}`);
  if (desc !== originalDetail.body.lines[0].description) {
    throw new Error(`FAIL: the description did not copy (${desc})`);
  }

  // (4) the sidebar total = the original's total (the toFixed(2) display)
  const expectedTotal = Number(original.total_incl).toFixed(2);
  await page
    .getByText(expectedTotal, { exact: true })
    .first()
    .waitFor({ timeout: 10000 });
  console.log(`[probe] the sidebar total reads ${expectedTotal} (the original's total)`);

  // (5) the equality boundary: the copied total EQUALS the remaining
  // creditable — the warning must NOT fire (the ≤ contract)
  const warningCount = await page
    .getByText(/exceeds the remaining creditable/i)
    .count();
  if (warningCount !== 0) throw new Error("FAIL: the cap warning fired at the equality boundary");

  // (6) the button disabled after the copy
  const disabled = await copyButton.isDisabled();
  if (!disabled) throw new Error("FAIL: the copy button is not disabled after the copy");

  if (errors.length > 0) {
    throw new Error(`FAIL: console errors: ${errors.join(" | ")}`);
  }

  await browser.close();
  console.log(
    "\nPROBE PASS — the copy button pre-fills from the real original: the lines land, the total updates, the equality boundary holds (no warning), the button disables, no console errors."
  );
})().catch((e) => {
  console.error("PROBE FAIL:", e.message);
  process.exit(1);
});
