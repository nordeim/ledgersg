// Session-90 ground-truth probe: does the form-owner's watch("lines")
// re-render drive the sidebar totals in a REAL browser? (jsdom shows the
// row total updating but the sidebar staying 0.00 — checking whether the
// production InvoiceForm's live totals preview actually works in a real
// browser, on both the invoice form and the new P45 credit-note form.)
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";

(async () => {
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1280, height: 900 },
  });
  const page = await context.newPage();
  page.on("console", (m) => { if (m.type() === "error") console.log(`[console-error] ${m.text().slice(0, 150)}`); });

  // Login
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.fill('input[name="email"]', "demo@ledgersg.sg");
  await page.fill('input[name="password"]', "demo1234pass");
  await page.click('button[type="submit"]');
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });

  // (A) The production InvoiceForm — /invoices/new
  await page.goto(`${BASE}/invoices/new`, { waitUntil: "networkidle" });
  await page.waitForTimeout(1500);
  const qty = page.getByLabel(/line 1 quantity/i);
  await qty.fill("10");
  const price = page.getByLabel(/line 1 unit price/i);
  await price.fill("200");
  await page.waitForTimeout(1200);
  const invBody = (await page.textContent("body")) || "";
  const invRowTotal = await page
    .getByLabel(/line 1 total/i)
    .textContent()
    .catch(() => "n/a");
  console.log(`[A] invoice form — ROW total: ${invRowTotal}`);
  console.log(
    `[A] invoice form — sidebar carries "S$ 2180.00"? ${invBody.includes("2180.00")}`
  );
  console.log(`[A] invoice form — body still has S$ 0.00 (dead sidebar): ${invBody.includes("S$ 0.00")}`);

  // (B) The P45 credit-note form — via a KNOWN APPROVED invoice (from the API)
  const http = require("http");
  const httpJson = (path, method, body, token) => new Promise((resolve, reject) => {
    const payload = body ? JSON.stringify(body) : null;
    const headers = { "Content-Type": "application/json" };
    if (payload) headers["Content-Length"] = payload.length;
    if (token) headers["Authorization"] = "Bearer " + token;
    const req = http.request({ host: "127.0.0.1", port: 8000, path, method, headers }, (res) => {
      let data = "";
      res.on("data", (c) => (data += c));
      res.on("end", () => { try { resolve(JSON.parse(data)); } catch (e) { resolve(data); } });
    });
    req.on("error", reject);
    if (payload) req.write(payload);
    req.end();
  });
  const login = await httpJson("/api/v1/auth/login/", "POST", { email: "demo@ledgersg.sg", password: "demo1234pass" });
  const token = login.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.results[0].org.id;
  const docs = await httpJson(`/api/v1/${orgId}/invoicing/documents/?page_size=50&type=SALES_INVOICE`, "GET", null, token);
  const approved = docs.results.find((d) => d.status === "APPROVED");
  console.log(`[B] APPROVED invoice: ${approved.document_number} (${approved.id})`);
  await page.goto(`${BASE}/invoices/${approved.id}`, { waitUntil: "networkidle" });
  await page.waitForTimeout(1500);
  const cta = page.getByRole("link", { name: /issue credit note/i });
  const ctaCount = await cta.count();
  console.log(`[B] CTA visible: ${ctaCount > 0}`);
  if (ctaCount > 0) {
    await cta.click();
    await page.waitForTimeout(1800);
    const cnQty = page.getByLabel(/line 1 quantity/i);
    await cnQty.fill("10");
    const cnPrice = page.getByLabel(/line 1 unit price/i);
    await cnPrice.fill("200");
    await page.waitForTimeout(1200);
    const cnBody = (await page.textContent("body")) || "";
    const cnRowTotal = await page
      .getByLabel(/line 1 total/i)
      .textContent()
      .catch(() => "n/a");
    console.log(`[B] credit-note form — ROW total: ${cnRowTotal}`);
    console.log(
      `[B] credit-note form — sidebar carries 2180.00? ${cnBody.includes("2180.00")}`
    );
    console.log(
      `[B] credit-note form — remaining creditable visible? ${/Remaining creditable/i.test(cnBody)}`
    );
    const remainingText = await page
      .locator("text=/Remaining creditable/")
      .first()
      .textContent()
      .catch(() => "n/a");
    console.log(`[B] remaining-creditable row: ${remainingText}`);
  }

  await browser.close();
})().catch((e) => {
  console.error("PROBE ERROR:", e);
  process.exit(1);
});
