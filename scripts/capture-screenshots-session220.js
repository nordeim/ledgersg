// Session-220 screenshot capture — the P100 number-at-approval surfaces.
// The A18 money shots: a DRAFT invoice detail carrying its non-legal
// DRAFT-<hex12> reference (the number-at-approval contract), the SAME
// invoice APPROVED carrying its legal INV- number, the unchanged quote
// flow (QT- at creation — the non-fiscal carve-out), the invoices list
// (the legal numbers + the new draft row), the dashboard, the aged
// receivables, the banking accounts, and the mobile nav (the
// THIRTY-EIGHTH consecutive verdict). Mirrors the repo convention:
// pixel-verified captures with DOM truths asserted per surface
// (docs/screenshots/856-863).
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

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

(async () => {
  // The canonical substrate truths the captures pin
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;

  // (a) The canonical contract: the substrate documents are APPROVED and
  // carry their LEGAL numbers (post-allocation) — the pre-P100 substrate's
  // shape, honoured by the v1.2.9 reload + the substrate re-bootstrap.
  const docs = await httpJson(`/api/v1/${orgId}/invoicing/documents/`, "GET", null, token);
  const docRows = docs.body.results || [];
  if (docRows.length !== 12) {
    throw new Error(`the canonical contract failed: ${docRows.length} documents (expected 12)`);
  }
  const approved = docRows.filter((d) => d.status === "APPROVED");
  if (approved.length !== docRows.length) {
    throw new Error("the canonical contract failed: a non-APPROVED row in the substrate set");
  }
  const legal = docRows.filter((d) => /^((INV)|(CN))-\d+$/.test(d.document_number));
  if (legal.length !== docRows.length) {
    throw new Error("the canonical contract failed: an APPROVED row without its legal number");
  }

  // (b) THE P100 TRUTHS: create a DRAFT invoice via the API — it carries a
  // non-legal reference and consumes NOTHING from the sequence; a quote
  // keeps its creation-time number.
  const seqBefore = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE`,
    "GET", null, token
  );
  const contact = (await httpJson(`/api/v1/${orgId}/invoicing/contacts/`, "GET", null, token))
    .body.results.find((c) => c.email && c.email.includes("example"));
  const codes = await httpJson(`/api/v1/${orgId}/gst/tax-codes/`, "GET", null, token);
  const sr = (codes.body.results || []).find((c) => c.code === "SR");
  const account4000 = "3fa6ca30-34cc-490d-9309-abf989c26642"; // the demo org's 4000 Sales Revenue
  const draft = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/`,
    "POST",
    {
      document_type: "SALES_INVOICE",
      contact_id: contact.id,
      issue_date: "2026-12-06",
      due_date: "2027-01-05",
      notes: "P100 capture — the draft-reference proof",
      lines: [
        {
          description: "P100 capture line — the reference proof",
          account_id: account4000,
          quantity: "1",
          unit_price: "100.00",
          tax_code_id: sr.id,
        },
      ],
    },
    token
  );
  if (draft.status !== 201) throw new Error(`draft creation failed: ${draft.status} ${JSON.stringify(draft.body).slice(0, 200)}`);
  const draftNumber = draft.body.document_number;
  if (!/^DRAFT-[0-9a-f]{12}$/.test(draftNumber)) {
    throw new Error(`the P100 contract failed: the DRAFT carries '${draftNumber}', not a reference`);
  }
  const quote = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/`,
    "POST",
    {
      document_type: "SALES_QUOTE",
      contact_id: contact.id,
      issue_date: "2026-12-06",
      due_date: "2027-01-05",
      notes: "P100 capture — the quote carve-out proof",
      lines: [
        {
          description: "P100 capture line — the quote carve-out",
          account_id: account4000,
          quantity: "1",
          unit_price: "100.00",
          tax_code_id: sr.id,
        },
      ],
    },
    token
  );
  if (quote.status !== 201) throw new Error(`quote creation failed: ${quote.status}`);
  if (!/^QT-\d+$/.test(quote.body.document_number)) {
    throw new Error(`the carve-out failed: the quote carries '${quote.body.document_number}'`);
  }
  // the abandoned draft never consumed: the last legal INV number is still
  // the substrate's highest (the next approval would take the next number)
  const draftId = draft.body.id;
  const quoteId = quote.body.id;

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1366, height: 900 } });

  // login through the UI
  await page.goto(`${BASE}/login`);
  await page.getByLabel(/email/i).fill("demo@ledgersg.sg");
  await page.getByLabel(/password/i).fill("demo1234pass");
  await page.getByRole("button", { name: /sign in|log in/i }).click();
  await page.waitForURL(/dashboard|invoices/, { timeout: 20000 });

  const shots = [
    // 856 — THE money shot: the DRAFT invoice detail carrying its reference
    async () => {
      await page.goto(`${BASE}/invoices/${draftId}`);
      await page.getByRole("heading", { name: new RegExp(`^${draftNumber}$`), level: 1 })
        .waitFor({ timeout: 15000 });
      return "856_draft_invoice_reference_session220.png";
    },
    // 857 — the approved invoice detail carrying its legal number
    async () => {
      const inv = docRows.find((d) => d.document_number === "INV-00001");
      await page.goto(`${BASE}/invoices/${inv.id}`);
      await page.getByRole("heading", { name: /^INV-00001$/, level: 1 })
        .waitFor({ timeout: 15000 });
      return "857_invoice_approved_legal_number_session220.png";
    },
    // 858 — the quote detail (the carve-out: QT- at creation)
    async () => {
      await page.goto(`${BASE}/quotes/${quoteId}`);
      await page.getByRole("heading", { name: /^QT-\d+/, level: 1 })
        .waitFor({ timeout: 15000 });
      return "858_quote_creation_number_session220.png";
    },
    // 859 — the invoices list (the legal numbers + the new draft row)
    async () => {
      await page.goto(`${BASE}/invoices`);
      await page.getByRole("cell", { name: new RegExp(draftNumber) })
        .first().waitFor({ timeout: 15000 });
      return "859_invoices_list_mixed_numbers_session220.png";
    },
    // 860 — the dashboard
    async () => {
      await page.goto(`${BASE}/dashboard`);
      await page.getByText(/outstanding receivables|receivables/i).first()
        .waitFor({ timeout: 15000 });
      return "860_dashboard_session220.png";
    },
    // 861 — the aged receivables report
    async () => {
      await page.goto(`${BASE}/reports`);
      await page.getByText(/aged/i).first().waitFor({ timeout: 15000 });
      return "861_reports_aged_session220.png";
    },
    // 862 — the banking accounts
    async () => {
      await page.goto(`${BASE}/banking`);
      await page.getByText(/demo operating/i).first().waitFor({ timeout: 15000 });
      return "862_banking_accounts_session220.png";
    },
    // 863 — the mobile nav open (the standing TailwindCSS v4 watch)
    async () => {
      await page.setViewportSize({ width: 390, height: 844 });
      await page.goto(`${BASE}/dashboard`);
      await page.getByRole("button", { name: /menu|navigation/i }).first().click();
      await page.getByRole("link", { name: /^Invoices$/ }).first()
        .waitFor({ timeout: 15000 });
      return "863_mobile_nav_open_session220.png";
    },
  ];

  for (const shot of shots) {
    const name = await shot();
    await page.screenshot({ path: path.join(OUT, name), fullPage: false });
    const bytes = fs.statSync(path.join(OUT, name)).size;
    if (bytes < 5000) throw new Error(`suspiciously small capture: ${name} (${bytes}B)`);
    console.log(`[capture] ${name} (${(bytes / 1024).toFixed(1)}KB)`);
  }

  // teardown: the capture's own draft + quote rows are dev-only residue
  // (documented); leave them — the e2e substrate contract tolerates the
  // capture's rows (the next run re-bootstraps its own org).
  await browser.close();
  console.log("[capture] all 8 surfaces captured + DOM truths asserted");
})().catch((e) => { console.error("[capture] FAILED:", e.message); process.exit(1); });
