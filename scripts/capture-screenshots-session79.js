// Session-79 screenshot capture — the P40 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/272-279_*_session79.png).
// P40 headline: the credit-note web presentation truth — the entry path
// (the invoices page's type filter — pre-P40 NO UI navigation reached a
// credit note), the original-invoice reference block (the linked badge —
// the detail serializer omitted related_document), and the payment-state
// semantics (Applied/Unapplied — the invoice labels presented the credit
// as a customer debt) + the void dialog's type-true noun. The standing
// set follows (the invoices list default view, the byte-stable invoice
// detail, the banking payments, the dashboard, the mobile nav open).
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

// The credit note's id, resolved through the API once (the newest-first
// list ordering may push CN-00001 past page 1 — the deterministic route).
function resolveDocumentId(docType) {
  const http = require("http");
  const payload = JSON.stringify({
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  return new Promise((resolve, reject) => {
    const req = http.request(
      { host: "127.0.0.1", port: 8000, path: "/api/v1/auth/login/", method: "POST",
        headers: { "Content-Type": "application/json", "Content-Length": payload.length } },
      (res) => {
        let body = "";
        res.on("data", (c) => (body += c));
        res.on("end", () => {
          try {
            const token = JSON.parse(body).tokens.access;
            resolve(token);
          } catch (e) { reject(e); }
        });
      }
    );
    req.on("error", reject);
    req.write(payload);
    req.end();
  }).then(
    (token) =>
      new Promise((resolve, reject) => {
        const req = http.request(
          { host: "127.0.0.1", port: 8000, path: "/api/v1/organisations/", method: "GET",
            headers: { Authorization: `Bearer ${token}` } },
          (res) => {
            let body = "";
            res.on("data", (c) => (body += c));
            res.on("end", () => {
              try {
                resolve({ token, orgId: JSON.parse(body).results[0].id });
              } catch (e) { reject(e); }
            });
          }
        );
        req.on("error", reject);
        req.end();
      })
  ).then(
    ({ token, orgId }) =>
      new Promise((resolve, reject) => {
        const req = http.request(
          { host: "127.0.0.1", port: 8000,
            path: `/api/v1/${orgId}/invoicing/documents/?limit=50`, method: "GET",
            headers: { Authorization: `Bearer ${token}` } },
          (res) => {
            let body = "";
            res.on("data", (c) => (body += c));
            res.on("end", () => {
              try {
                const doc = JSON.parse(body).results.find(
                  (d) => d.document_type === docType && d.status === "APPROVED"
                );
                resolve(doc.id);
              } catch (e) { reject(e); }
            });
          }
        );
        req.on("error", reject);
        req.end();
      })
  );
}

const SHOTS = [
  // 272 — the invoices list page 1 (the standing documents surface, now
  // carrying the type filter — asserted at its Invoices default).
  {
    name: "272_invoices_page1_session79",
    url: "/invoices/",
    viewport: [1280, 800],
    truths: [
      ["nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–20 of \d+ rows/],
      ["#invoice-type-filter", "value", "SALES_INVOICE"],
      ["table", null, null],
    ],
    prevDisabled: true,
  },
  // 273 — the P40 FEATURE surface: the credit-notes list view (the entry
  // path that never existed pre-P40 — the type filter on Credit notes).
  {
    name: "273_credit_notes_list_session79",
    url: "/invoices/",
    viewport: [1280, 800],
    typeFilter: "SALES_CREDIT_NOTE",
    truths: [
      ["h1", null, /^Credit notes$/],
      ["#invoice-type-filter", "value", "SALES_CREDIT_NOTE"],
      ["main", null, /CN-\d+/],
    ],
  },
  // 274 — the P40 FEATURE surface: the credit-note detail page — the
  // Applied/Unapplied payment state + the linked Original Invoice badge.
  {
    name: "274_credit_note_detail_session79",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: "SALES_CREDIT_NOTE",
    truths: [
      ["main", null, /CN-\d+/],
      ["text=Amount Applied", null, null],
      ["text=Amount Unapplied", null, null],
      ["a[aria-label^='Original invoice INV-']", null, null],
    ],
  },
  // 275 — the P40 FEATURE surface: the credit-note void dialog — the
  // type-true noun ("Void credit note CN-…?", never "Void invoice").
  {
    name: "275_credit_note_void_dialog_session79",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: "SALES_CREDIT_NOTE",
    voidDialog: true,
    truths: [
      ["[role=dialog] h2", null, /Void credit note CN-\d+\?/],
    ],
  },
  // 276 — the byte-stable invoice detail page (the P6/F-11 payment state:
  // "Amount Paid / Amount Due" keeps its vocabulary + styling).
  {
    name: "276_invoice_detail_session79",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: "SALES_INVOICE",
    truths: [
      ["main", null, /INV-\d+/],
      ["text=Amount Due", null, null],
    ],
  },
  // 277 — the banking payments tab (the standing payment surface).
  {
    name: "277_banking_payments_session79",
    url: "/banking/",
    viewport: [1280, 800],
    paymentsTab: true,
    truths: [
      ["[data-testid='payments-list'] nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–\d+ of \d+ rows/],
      ["[data-testid='payments-list']", null, null],
    ],
  },
  // 278 — the dashboard (the standard post-closure regression).
  {
    name: "278_dashboard_session79",
    url: "/dashboard/",
    viewport: [1280, 800],
    truths: [["h1", null, /command center/i]],
  },
  // 279 — mobile regression: the nav open as the modal overlay.
  {
    name: "279_mobile_nav_open_session79",
    url: "/dashboard/",
    viewport: [375, 812],
    openNav: true,
    truths: [["aside", "visibility", "visible"], ["aside", "role", "dialog"]],
  },
];

(async () => {
  const browser = await chromium.launch();
  const results = [];
  for (const shot of SHOTS) {
    const ctx = await browser.newContext({
      viewport: { width: shot.viewport[0], height: shot.viewport[1] },
    });
    const page = await ctx.newPage();
    console.log(`  capturing ${shot.name}...`);

    await page.goto(BASE + "/login/", { waitUntil: "networkidle" });
    await page.locator("input[type='email']").fill("demo@ledgersg.sg");
    await page.locator("input[type='password']").fill("demo1234pass");
    await page.getByRole("button", { name: /sign in/i }).click();
    await page.waitForURL(/dashboard/, { timeout: 30000 });

    await page.goto(BASE + shot.url, { waitUntil: "networkidle" });
    await page.waitForTimeout(1200);

    let truthsOk = true;

    if (shot.openNav) {
      const toggle = page.getByRole("button", { name: /open navigation/i });
      await toggle.click();
      await page.waitForTimeout(400);
    }

    if (shot.typeFilter) {
      // the P40 entry path: the type select drives the view
      await page
        .locator("#invoice-type-filter")
        .selectOption(shot.typeFilter);
      await page.waitForTimeout(1200);
    }

    if (shot.documentDetail) {
      // the deterministic route: the API-resolved document's detail page
      const docId = await resolveDocumentId(shot.documentDetail);
      await page.goto(BASE + `/invoices/${docId}`, { waitUntil: "networkidle" });
      await page.waitForTimeout(1500);
    }

    if (shot.voidDialog) {
      // open the void confirmation on the credit-note detail page
      await page.getByRole("button", { name: /^void$/i }).click();
      await page.waitForTimeout(600);
    }

    if (shot.trialBalanceTab) {
      await page.getByRole("tab", { name: /trial balance/i }).click();
      await page.waitForTimeout(1800);
    }
    if (shot.paymentsTab) {
      await page.getByRole("tab", { name: /payments/i }).click();
      await page.waitForTimeout(1500);
    }

    if (shot.prevDisabled !== undefined) {
      const prev = page.getByRole("button", { name: "Previous page" });
      const isDisabled = await prev.isDisabled();
      if (isDisabled !== shot.prevDisabled) {
        truthsOk = false;
        console.log(
          `    [truth-fail] previous disabled=${isDisabled} != ${shot.prevDisabled}`
        );
      }
    }

    for (const [sel, prop, expect] of shot.truths) {
      const el = page.locator(sel).first();
      if (prop === null && expect === null) {
        if ((await el.count()) === 0) {
          truthsOk = false;
          console.log(`    [truth-fail] ${sel}: no element`);
        }
      } else if (prop === null) {
        const text = (await el.textContent()) || "";
        if (!expect.test(text)) {
          truthsOk = false;
          console.log(`    [truth-fail] ${sel}: text=${JSON.stringify(text.slice(0, 60))} !~ ${expect}`);
        }
      } else if (prop === "role") {
        const role = await el.getAttribute("role");
        if (role !== expect) {
          truthsOk = false;
          console.log(`    [truth-fail] ${sel}: role=${role} != ${expect}`);
        }
      } else if (prop === "value") {
        const value = await el.inputValue();
        if (value !== expect) {
          truthsOk = false;
          console.log(`    [truth-fail] ${sel}: value=${value} != ${expect}`);
        }
      } else {
        const val = await el.evaluate((n, p) => getComputedStyle(n)[p], prop);
        if (val !== expect) {
          truthsOk = false;
          console.log(`    [truth-fail] ${sel}: ${prop}=${val} != ${expect}`);
        }
      }
    }

    const file = path.join(OUT, shot.name + ".png");
    await page.screenshot({ path: file, fullPage: false });
    const size = fs.statSync(file).size;
    const md5 = crypto
      .createHash("md5")
      .update(fs.readFileSync(file))
      .digest("hex")
      .slice(0, 12);
    results.push({ shot: shot.name, truthsOk, size, md5 });
    await ctx.close();
  }
  await browser.close();

  console.log("\n=== capture summary ===");
  let allOk = true;
  const seen = new Set();
  for (const r of results) {
    const ok = r.truthsOk && r.size > 10000 && !seen.has(r.md5);
    if (!ok) allOk = false;
    seen.add(r.md5);
    console.log(
      `${ok ? "OK  " : "FAIL"} ${r.shot} truths=${r.truthsOk} size=${r.size} md5=${r.md5}`
    );
  }
  console.log(allOk ? "\nALL CAPTURES OK" : "\nCAPTURE FAILURES PRESENT");
  process.exit(allOk ? 0 : 1);
})();
