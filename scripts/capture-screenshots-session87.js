// Session-87 screenshot capture — the P43 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/296-303_*_session87.png).
// P43 headline: the route-is-not-the-type truth — the document detail's
// quote branch now derives from the RESPONSE's own document_type (the
// P40 isCreditNote pattern), so the wrong route self-corrects: a quote
// opened under /invoices/{id} (a pasted id or a stale pre-P8 bookmark)
// renders QUOTATION framing with the Send button DISABLED (the P39
// backend contract refuses every quote), no Send-via-InvoiceNow (the
// P38 gate), no Record Payment deep-link (the P41 invisible-allocation
// chain's producer), "Quote To", and the converted-invoice badge —
// where the pre-P43 page rendered INVOICE framing with every gate
// re-opened (live-probed at three layers, incl. the executed money
// chain that flipped the quote PAID). The mirror direction: an invoice
// opened under /quotes/{id} renders INVOICE framing with no Convert
// button (the guaranteed-400 retired). The standing set follows (the
// invoice + credit-note detail controls at their right routes, the
// invoices + quotes lists, the banking payments, the mobile nav open).
// The session-82 duplicate-pixels lesson applied: each capture is a
// distinct page/document.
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

// Document ids, resolved through the API once (the deterministic route).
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
                const approvedInvoices = docs.filter(
                  (d) => d.document_type === "SALES_INVOICE" && d.status === "APPROVED"
                );
                const ids = {
                  // the APPROVED quote (the feature surface — the wrong
                  // route's victim document: APPROVED with a contact
                  // email, the exact status every CONVERTED quote carries)
                  quote: docs.find(
                    (d) => d.document_type === "SALES_QUOTE" && d.status === "APPROVED"
                  ).id,
                  // two DISTINCT APPROVED invoices — the wrong-route
                  // mirror (feature) and the right-route control (the
                  // duplicate-pixels lesson: different documents)
                  invoiceMirror: approvedInvoices[0].id,
                  invoiceControl: approvedInvoices[1].id,
                  // the APPROVED credit note (the standing control)
                  creditNote: docs.find(
                    (d) => d.document_type === "SALES_CREDIT_NOTE" && d.status === "APPROVED"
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
  // 296 — the P43 FEATURE surface (forward): the APPROVED quote opened
  // under the WRONG route (/invoices/{quoteId}) — the self-corrected
  // page renders the document's own truth: QUOTATION framing, the
  // DISABLED Send button (the P42 gate keyed on the document), no
  // Send-via-InvoiceNow (the P38 gate), no Record Payment (the P41
  // chain's producer closed), "Quote To" (the P42 costume), and the
  // converted-invoice badge (the P41 badge keyed on the document).
  {
    name: "296_quote_wrong_route_selfcorrected_session87",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: { kind: "quote", route: "/invoices/" },
    buttonStates: [{ name: "Send", exact: true, disabled: true }],
    truths: [
      ["main", null, /QT-\d+/],
      ["h3", null, /QUOTATION/],
      ["text=Quote To", null, null],
      ["a[aria-label^='Converted invoice INV-']", null, null],
    ],
    absentByRole: [
      ["button", { name: /send via invoicenow/i }],
      ["link", { name: /record payment/i }],
    ],
    present: [["button", { name: "Void" }], ["button", { name: "PDF" }]],
  },
  // 297 — the P43 FEATURE surface (mirror): the APPROVED invoice opened
  // under the WRONG route (/quotes/{invoiceId}) — the self-corrected page
  // renders INVOICE framing with its own gates: no Convert-to-Invoice
  // button (the pre-P43 route rendered QUOTATION + a Convert button
  // whose click was a guaranteed 400), the Send button ENABLED (the
  // response truth: this is an emailable APPROVED invoice).
  {
    name: "297_invoice_wrong_route_selfcorrected_session87",
    url: "/quotes/",
    viewport: [1280, 800],
    documentDetail: { kind: "invoiceMirror", route: "/quotes/" },
    buttonStates: [{ name: "Send", exact: true, disabled: false }],
    truths: [
      ["main", null, /INV-\d+/],
      ["h3", null, /INVOICE/],
    ],
    absentByRole: [["button", { name: /convert to invoice/i }]],
  },
  // 298 — the P43 CONTROL surface: the APPROVED invoice at its RIGHT
  // route with its ENABLED Send button (the invoice email path intact)
  // + the "Bill To" label — a DIFFERENT invoice than 297 (the
  // duplicate-pixels lesson).
  {
    name: "298_invoice_detail_send_enabled_session87",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: { kind: "invoiceControl", route: "/invoices/" },
    buttonStates: [{ name: "Send", exact: true, disabled: false }],
    truths: [
      ["main", null, /INV-\d+/],
      ["h3", null, /INVOICE/],
      ["text=Bill To", null, null],
    ],
  },
  // 299 — the standing CONTROL surface: the APPROVED credit-note detail
  // with its ENABLED Send button (the P39 channel) + the Original badge
  // + the Applied/Unapplied vocabulary (the P40 contracts — the
  // response-derived sibling branch that started this pattern).
  {
    name: "299_credit_note_detail_session87",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: { kind: "creditNote", route: "/invoices/" },
    buttonStates: [{ name: "Send", exact: true, disabled: false }],
    truths: [
      ["main", null, /CN-\d+/],
      ["h3", null, /CREDIT NOTE/],
      ["a[aria-label^='Original invoice INV-']", null, null],
      ["text=Amount Applied", null, null],
    ],
  },
  // 300 — the invoices list page 1 (the standing documents surface).
  {
    name: "300_invoices_page1_session87",
    url: "/invoices/",
    viewport: [1280, 800],
    truths: [
      ["nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–20 of \d+ rows/],
      ["#invoice-type-filter", "value", "SALES_INVOICE"],
      ["table", null, null],
    ],
    prevDisabled: true,
  },
  // 301 — the quotes list (the standing set's quote entry surface).
  {
    name: "301_quotes_list_session87",
    url: "/quotes/",
    viewport: [1280, 800],
    truths: [["main", null, /QT-\d+/]],
  },
  // 302 — the banking payments tab (the standing payment surface).
  {
    name: "302_banking_payments_session87",
    url: "/banking/",
    viewport: [1280, 800],
    paymentsTab: true,
    truths: [
      ["[data-testid='payments-list'] nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–\d+ of \d+ rows/],
      ["[data-testid='payments-list']", null, null],
    ],
  },
  // 303 — mobile regression: the nav open as the modal overlay.
  {
    name: "303_mobile_nav_open_session87",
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

    // the button-state gates (the affordance matches the contract)
    for (const st of shot.buttonStates ?? []) {
      const btn = page.getByRole("button", {
        name: st.name,
        exact: st.exact ?? false,
      });
      if ((await btn.count()) === 0) {
        truthsOk = false;
        console.log(`    [truth-fail] button ${st.name}: no element`);
        continue;
      }
      const isDisabled = await btn.first().isDisabled();
      if (isDisabled !== st.disabled) {
        truthsOk = false;
        console.log(
          `    [truth-fail] button ${st.name}: disabled=${isDisabled} != ${st.disabled}`
        );
      }
    }

    // the absence gates (the affordances that must not render)
    for (const [role, opts] of shot.absentByRole ?? []) {
      if ((await page.getByRole(role, opts).count()) !== 0) {
        truthsOk = false;
        console.log(`    [truth-fail] role=${role} ${JSON.stringify(opts)}: expected ABSENT`);
      }
    }
    // the presence gates (the kept affordances)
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
        const vis = await el.evaluate((node, p) =>
          p === "visibility"
            ? getComputedStyle(node).visibility
            : getComputedStyle(node)[p]
        , prop);
        if (vis !== expect) {
          truthsOk = false;
          console.log(`    [truth-fail] ${sel}: ${prop}=${vis} != ${expect}`);
        }
      }
    }

    const file = path.join(OUT, `${shot.name}.png`);
    await page.screenshot({ path: file, fullPage: false });
    const md5 = crypto.createHash("md5").update(fs.readFileSync(file)).digest("hex");
    results.push({ name: shot.name, truthsOk, md5 });
    console.log(
      `    ${truthsOk ? "truths OK" : "TRUTHS FAILED"} — md5 ${md5.slice(0, 10)}`
    );
    await ctx.close();
  }
  await browser.close();

  const allOk = results.every((r) => r.truthsOk);
  const unique = new Set(results.map((r) => r.md5)).size === results.length;
  console.log(
    `\n${results.length} captures — truths ${allOk ? "all OK" : "FAILURES"} — md5 ${unique ? "all unique" : "DUPLICATES"}`
  );
  process.exit(allOk && unique ? 0 : 1);
})();
