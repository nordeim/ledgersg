// Session-82 screenshot capture — the P41 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/280-287_*_session82.png).
// P41 headline: the workflow-affordance truth — the Record Payment gate
// (the CTA rendered on credit notes while the receive-payment form is an
// invoice workflow whose allocation list shows only invoices — the CN
// prefill rode the submit as an INVISIBLE allocation), the quote detail's
// converted-invoice link (the P40 register's own deferred candidate — the
// forward reference to the invoice the quote became), and the quote
// variant's noun costumes (Loading quote… / …its quotes.). The standing
// set follows (the invoices list default view, the credit-notes list, the
// credit-note detail, the byte-stable invoice detail WITH its Record
// Payment link, the banking payments, the mobile nav open).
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

// Document ids + the demo fixture ids, resolved through the API once (the
// deterministic route — the newest-first list ordering may push the demo
// pair past page 1).
function resolveIds() {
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
            resolve(JSON.parse(body).tokens.access);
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
                const docs = JSON.parse(body).results;
                const ids = {
                  // the APPROVED credit note (the H1 surface)
                  creditNote: docs.find(
                    (d) => d.document_type === "SALES_CREDIT_NOTE" && d.status === "APPROVED"
                  ).id,
                  // the converted quote (the M2 surface) — APPROVED with a
                  // reference, i.e. related_document set
                  quote: docs.find(
                    (d) => d.document_type === "SALES_QUOTE" && d.status === "APPROVED"
                  ).id,
                  // an outstanding invoice (the H1 control surface — the
                  // Record Payment link lives here)
                  outstandingInvoice: docs.find(
                    (d) =>
                      d.document_type === "SALES_INVOICE" &&
                      ["SENT", "APPROVED", "OVERDUE", "PARTIALLY_PAID"].includes(d.status)
                  ).id,
                };
                resolve(ids);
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
  // 280 — the P41 FEATURE surface: the quote detail page carrying the
  // linked converted-invoice badge ("Invoice INV-…", aria-label
  // "Converted invoice INV-…").
  {
    name: "280_quote_detail_converted_link_session82",
    url: "/quotes/",
    viewport: [1280, 800],
    documentDetail: { kind: "quote", route: "/quotes/" },
    truths: [
      ["main", null, /QT-\d+/],
      ["a[aria-label^='Converted invoice INV-']", null, /^Invoice INV-\d+$/],
    ],
  },
  // 281 — the P41 FEATURE surface: the credit-note detail toolbar WITHOUT
  // the Record Payment affordance (an invoice-only workflow) — Send, PDF
  // and Void remain, the money-direction CTA is gone.
  {
    name: "281_credit_note_detail_no_record_payment_session82",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: { kind: "creditNote", route: "/invoices/" },
    truths: [
      ["main", null, /CN-\d+/],
      ["a[aria-label^='Original invoice INV-']", null, null],
    ],
    absentByRole: [["link", { name: /record payment/i }]],
    present: [["button", { name: /^Send$/ }], ["button", { name: /^PDF$/ }]],
  },
  // 282 — the invoices list page 1 (the standing documents surface).
  {
    name: "282_invoices_page1_session82",
    url: "/invoices/",
    viewport: [1280, 800],
    truths: [
      ["nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–20 of \d+ rows/],
      ["#invoice-type-filter", "value", "SALES_INVOICE"],
      ["table", null, null],
    ],
    prevDisabled: true,
  },
  // 283 — the credit-notes list view (the P40 entry path, standing).
  {
    name: "283_credit_notes_list_session82",
    url: "/invoices/",
    viewport: [1280, 800],
    typeFilter: "SALES_CREDIT_NOTE",
    truths: [
      ["h1", null, /^Credit notes$/],
      ["#invoice-type-filter", "value", "SALES_CREDIT_NOTE"],
      ["main", null, /CN-\d+/],
    ],
  },
  // 284 — the dashboard (the standard post-closure regression; the
  // standing set's economic surface).
  {
    name: "284_dashboard_session82",
    url: "/dashboard/",
    viewport: [1280, 800],
    truths: [["h1", null, /command center/i]],
  },
  // 285 — the byte-stable invoice detail WITH its Record Payment link
  // (the P9/B-3b contract on the outstanding invoice — the P41 gate keeps
  // the invoice path intact).
  {
    name: "285_invoice_detail_record_payment_session82",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: { kind: "outstandingInvoice", route: "/invoices/" },
    present: [["link", { name: /record payment/i }]],
    truths: [
      ["main", null, /INV-\d+/],
    ],
  },
  // 286 — the banking payments tab (the standing payment surface).
  {
    name: "286_banking_payments_session82",
    url: "/banking/",
    viewport: [1280, 800],
    paymentsTab: true,
    truths: [
      ["[data-testid='payments-list'] nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–\d+ of \d+ rows/],
      ["[data-testid='payments-list']", null, null],
    ],
  },
  // 287 — mobile regression: the nav open as the modal overlay.
  {
    name: "287_mobile_nav_open_session82",
    url: "/dashboard/",
    viewport: [375, 812],
    openNav: true,
    truths: [["aside", "visibility", "visible"], ["aside", "role", "dialog"]],
  },
];

(async () => {
  const browser = await chromium.launch();
  const ids = await resolveIds();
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
      await page
        .locator("#invoice-type-filter")
        .selectOption(shot.typeFilter);
      await page.waitForTimeout(1200);
    }

    if (shot.documentDetail) {
      const docId = ids[shot.documentDetail.kind];
      await page.goto(
        BASE + `${shot.documentDetail.route}${docId}`,
        { waitUntil: "networkidle" }
      );
      await page.waitForTimeout(1500);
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

    // the P41 absence gates (the Record Payment affordance must NOT be
    // on the credit-note toolbar) — role-based: the Link's accessible
    // name is the button text it wraps
    for (const [role, opts] of shot.absentByRole ?? []) {
      if ((await page.getByRole(role, opts).count()) !== 0) {
        truthsOk = false;
        console.log(`    [truth-fail] role=${role} ${JSON.stringify(opts)}: expected ABSENT`);
      }
    }
    // the P41 presence gates (the invoice-workflow affordances remain)
    for (const [sel, opts] of shot.present ?? []) {
      const el = page.getByRole(sel, opts);
      if ((await el.count()) === 0) {
        truthsOk = false;
        console.log(`    [truth-fail] ${sel} ${JSON.stringify(opts)}: expected PRESENT`);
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
