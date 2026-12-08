#!/usr/bin/env node
// P144 sprint surface capture — the doctrine's exhibit A: the tax
// invoice PDF route (a GET — now provably read-only) viewed through
// its UI entry (the invoice detail page's Download PDF affordance)
// + the HTTP truth probe (the PDF GET answers 200 with the
// application/pdf content type and the %PDF magic bytes through
// the SET TRANSACTION READ ONLY request transaction).
// The 1488 numbering rides the canonical 1480-1487 set's next slot.
const http = require("http");
const { chromium } = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const path = require("path");
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const NUM = 1496;
const SESSION = "298";

function httpJson(pathname, method, body, token) {
  const payload = body ? JSON.stringify(body) : null;
  return new Promise((resolve, reject) => {
    const headers = { "Content-Type": "application/json" };
    if (payload) headers["Content-Length"] = Buffer.byteLength(payload);
    if (token) headers["Authorization"] = "Bearer " + token;
    const req = http.request(
      { host: "127.0.0.1", port: 8000, path: pathname, method, headers },
      (res) => {
        const chunks = [];
        res.on("data", (c) => chunks.push(c));
        res.on("end", () => {
          const buf = Buffer.concat(chunks);
          try { resolve({ status: res.statusCode, headers: res.headers, body: JSON.parse(buf) }); }
          catch (e) { resolve({ status: res.statusCode, headers: res.headers, body: buf }); }
        });
      }
    );
    req.on("error", reject);
    if (payload) req.write(payload);
    req.end();
  });
}

(async () => {
  // 1. the HTTP truth — the doctrine's exhibit route live through the
  // read-only transaction: login (POST, read-write), then the PDF GET
  // (the safe-method request) answers 200 + application/pdf + %PDF-.
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const docs = await httpJson(`/api/v1/${orgId}/invoicing/documents/`, "GET", null, token);
  const invoice = docs.body.results.find((d) => d.document_type === "SALES_INVOICE" && d.status === "APPROVED");
  if (!invoice) throw new Error("no APPROVED invoice in the canonical substrate");
  const pdf = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/${invoice.id}/pdf/`,
    "GET",
    null,
    token
  );
  const magic = Buffer.isBuffer(pdf.body) ? pdf.body.slice(0, 5).toString("latin1") : "";
  if (pdf.status !== 200) throw new Error(`PDF GET answered ${pdf.status} — expected 200`);
  if ((pdf.headers["content-type"] || "").indexOf("application/pdf") !== 0) {
    throw new Error(`PDF GET content-type is ${pdf.headers["content-type"]} — expected application/pdf`);
  }
  if (magic !== "%PDF-") throw new Error(`PDF GET body does not start with %PDF- (got ${JSON.stringify(magic)})`);
  console.log(
    `[capture] HTTP truth: the PDF GET (the read-only transaction's exhibit) answered 200 · ${pdf.headers["content-type"]} · ${pdf.body.length} bytes · ${invoice.document_number}`
  );

  // 2. the UI surface — the invoice detail page (a GET surface) with
  // the Download PDF affordance visible (the doctrine's named route's
  // UI entry point). Client-side navigation only (the dev host-split
  // cookie doctrine — never a full goto after login).
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  await page.goto("http://localhost:3000/login", { waitUntil: "networkidle" });
  await page.getByLabel(/email/i).fill("demo@ledgersg.sg");
  await page.locator("input[type='password']").fill("demo1234pass");
  await page.getByRole("button", { name: /^sign in$/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 15000 });
  const row = page.getByRole("link", { name: new RegExp(invoice.document_number, "i") }).first();
  await row.click();
  await page.waitForURL(new RegExp(`/invoices/${invoice.id}`), { timeout: 15000 });

  const pdfAffordance = page.getByRole("button", { name: /^pdf$/i });
  await pdfAffordance.waitFor({ state: "visible", timeout: 20000 });
  if (!(await pdfAffordance.isVisible())) {
    throw new Error("DOM truth failed — the PDF affordance is missing on the invoice detail page");
  }
  const heading = page.getByRole("heading", { name: new RegExp(invoice.document_number, "i") });
  if (!(await heading.isVisible())) {
    throw new Error("DOM truth failed — the invoice detail heading is missing");
  }
  const file = path.join(OUT, `${NUM}_invoice_pdf_readonly_get_session${SESSION}.png`);
  await page.screenshot({ path: file, fullPage: false });
  console.log(
    `[capture] ${path.basename(file)} — the invoice detail + the PDF affordance (the doctrine's exhibit route)`
  );
  await browser.close();
  console.log("DONE — the sprint surface captured (the read-only GET exhibit)");
})().catch((e) => {
  console.error(`[capture] FAILED: ${e.message}`);
  process.exit(1);
});
