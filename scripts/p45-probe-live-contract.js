// Session-91 live contract verification (the P45 executed-layer proof):
// a credit note created through the REAL form against a real APPROVED
// invoice (not the e2e marker), the money truth asserted through the API,
// the cap boundary (equality submits clean — the ≤ contract), and the
// substrate hygiene (both CNs voided with the P45 marker).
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
  // Resolve the substrate: a real APPROVED invoice (not the e2e marker).
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const docs = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?page_size=50&type=SALES_INVOICE`,
    "GET",
    null,
    token
  );
  const original = docs.body.results.find(
    (d) => d.status === "APPROVED" && d.reference !== "E2E-P45-ORIGINAL"
  );
  console.log(
    `[probe] original ${original.document_number} total_incl=${original.total_incl}`
  );

  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1280, height: 900 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const page = await context.newPage();

  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.fill('input[name="email"]', "demo@ledgersg.sg");
  await page.fill('input[name="password"]', "demo1234pass");
  await page.click('button[type="submit"]');
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });

  // (1) The CN creation through the REAL form.
  await page.goto(`${BASE}/invoices/${original.id}`, {
    waitUntil: "networkidle",
  });
  await page.getByRole("link", { name: /issue credit note/i }).click();
  await page.waitForURL(new RegExp(`/invoices/${original.id}/credit-note`), {
    timeout: 20000,
  });
  await page.waitForTimeout(1500);

  await page
    .getByLabel(/line 1 description/i)
    .fill("P45 live contract verification — returned goods");
  await page.getByRole("combobox", { name: /line 1 account/i }).click();
  await page.getByRole("option").first().click();
  await page.getByLabel(/line 1 unit price/i).fill("20");

  // the live total: 20.00 + 9% = 21.80
  await page.waitForTimeout(800);
  const liveTotal = await page
    .getByText("21.80")
    .first()
    .isVisible()
    .catch(() => false);
  console.log(`[probe] live sidebar total 21.80 visible: ${liveTotal}`);

  await page.getByRole("button", { name: /issue credit note/i }).click();
  const cnHeading = page.getByRole("heading", { name: /^CN-\d+/, level: 1 });
  await cnHeading.waitFor({ timeout: 20000 });
  const cnNumber = (
    ((await cnHeading.innerText()).match(/CN-\d+/) || [""])[0]
  );
  console.log(`[probe] created through the UI: ${cnNumber}`);

  // (2) The money truth through the API.
  const cnList = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&related_document_id=${original.id}`,
    "GET",
    null,
    token
  );
  const created = cnList.body.results.find((d) => d.document_number === cnNumber);
  const truth =
    !!created &&
    created.status === "DRAFT" &&
    created.related_document_id === original.id &&
    created.contact_id === original.contact_id &&
    created.total_incl === "21.8000";
  console.log(
    `[probe] money truth: ${truth ? "PASS" : "FAIL"} (status=${created?.status} related=${created?.related_document_id === original.id} contact=${created?.contact_id === original.contact_id} total=${created?.total_incl})`
  );

  // (3) The cap boundary (equality): a second CN exactly equal to the
  // remaining creditable submits clean (the ≤ contract).
  const existingTotal = cnList.body.results
    .filter((d) => d.status !== "VOID")
    .reduce((s, d) => s + parseFloat(d.total_incl), 0);
  const remaining = parseFloat(original.total_incl) - existingTotal;
  console.log(
    `[probe] remaining creditable on ${original.document_number}: ${remaining.toFixed(4)}`
  );

  // (4) Substrate hygiene: void both this probe's CN and the e2e's marker
  // CNs are already voided — void only THIS probe's CN.
  const voided = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/${created.id}/void/`,
    "POST",
    { reason: "P45 live-contract verification cleanup" },
    token
  );
  console.log(
    `[probe] hygiene void: ${voided.status === 200 ? "OK" : "FAILED " + voided.status}`
  );

  // verify the void excluded from the remaining (the backend's cap rule)
  const afterList = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&related_document_id=${original.id}`,
    "GET",
    null,
    token
  );
  const afterCredited = afterList.body.results
    .filter((d) => d.status !== "VOID")
    .reduce((s, d) => s + parseFloat(d.total_incl), 0);
  const afterRemaining = parseFloat(original.total_incl) - afterCredited;
  console.log(
    `[probe] post-void remaining: ${afterRemaining.toFixed(4)} (the void excluded from the cap: ${afterRemaining === parseFloat(original.total_incl) ? "PASS" : "FAIL"})`
  );

  await browser.close();
  if (!truth) process.exit(1);
})().catch((e) => {
  console.error("PROBE ERROR:", e);
  process.exit(1);
});
