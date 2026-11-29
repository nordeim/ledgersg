// Session-88 audit probe — the P44 candidate: the banking receive-payment
// form's URL `?document={any-id}` prefill (the P43 register's deferred
// chain producer). The P43 fix closed the CTA producer at both routes;
// this probe tests the remaining URL surface directly: a crafted
// /banking/?receive=1&contact=…&document={quoteId}&amount=… link.
//
// Expected (if the hazard is live): the receive-payment form opens with
// the contact picked, the open-documents list shows ONLY invoices (the
// quote is NOT in it), and the prefilled quote allocation rides the
// submit invisibly — the quote flips PAID.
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
  // Resolve the substrate: an APPROVED quote + its contact + a bank account.
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const quotes = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_QUOTE`, "GET", null, token
  );
  const quote = quotes.body.results.find((q) => q.status === "APPROVED");
  const contactId = quote.contact_id;
  console.log(
    `[probe] quote ${quote.document_number} (${quote.id}) status=${quote.status} amount_due=${quote.amount_due} paid=${quote.amount_paid} contact=${contactId}`
  );

  const browser = await chromium.launch();
  const page = await browser.newPage();
  page.setDefaultTimeout(15000);

  // Login through the UI.
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill("demo@ledgersg.sg");
  await page.locator("input[type='password']").fill("demo1234pass");
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/);

  // The crafted URL — the quote id in the document param (the P43
  // register's exact chain producer, now direct instead of behind a CTA).
  const url = `${BASE}/banking/?receive=1&contact=${contactId}&document=${quote.id}&amount=10.90`;
  console.log(`[probe] navigating to the crafted URL`);
  await page.goto(url);

  // (1) The receive-payment dialog opens with the contact prefilled.
  const dialog = page.getByRole("dialog");
  await dialog.waitFor({ state: "visible" });
  console.log(`[probe] receive-payment dialog visible`);
  await page.waitForTimeout(1500); // let the open-documents query land

  // (2) The open-documents list must NOT contain the quote (it lists
  // only outstanding SALES_INVOICEs — the quote is invisible).
  const quoteRows = await dialog.getByText(/QT-\d+/).count();
  console.log(`[probe] QT rows visible in the allocation list: ${quoteRows} (expected 0 — the invisibility)`);
  const invRows = await dialog.getByText(/INV-\d+/).count();
  console.log(`[probe] INV rows visible in the allocation list: ${invRows}`);

  // (3) The payment Amount field is empty (the prefill only seeds the
  // allocation + contact). Fill it to complete the chain.
  const amount = dialog.locator("input[type='text']").first();
  const amountInput = dialog.getByLabel(/payment amount/i);
  await amountInput.fill("10.90");

  // (4) Pick a bank account (required).
  await dialog.getByRole("combobox").first().click();
  await page.waitForTimeout(500);
  const option = page.getByRole("option").first();
  await option.click();

  // (5) Submit — the invisible allocation rides the payload.
  await dialog.getByRole("button", { name: /receive payment/i }).click();
  await page.waitForTimeout(2500);

  // (6) Check the money state: did the quote flip PAID?
  const after = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/${quote.id}/`, "GET", null, token
  );
  const doc = after.body;
  console.log(
    `[probe] AFTER SUBMIT: ${doc.document_number} status=${doc.status} amount_paid=${doc.amount_paid} (pre-probe: APPROVED / 0.0000)`
  );
  if (doc.status === "PAID" || parseFloat(doc.amount_paid) > 0) {
    console.log(
      `[probe] HAZARD CONFIRMED — the URL-prefilled invisible allocation executed: the quote ${doc.document_number} flipped ${doc.status} (${doc.amount_paid}) through the receive-payment form's invisible prefill`
    );
  } else {
    console.log(`[probe] the quote did NOT flip — the chain did not execute`);
  }

  await page.screenshot({ path: "/tmp/p44-probe-after.png", fullPage: false });
  await browser.close();
})().catch((e) => {
  console.error("[probe] FAILED:", e.message);
  process.exit(1);
});
