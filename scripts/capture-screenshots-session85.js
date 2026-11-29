// Session-85 screenshot capture — the P42 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/288-295_*_session85.png).
// P42 headline: the send-affordance truth — the email Send button's type
// + status gates (the P39 backend contract: {SALES_INVOICE,
// SALES_CREDIT_NOTE} AND {APPROVED, PARTIALLY_PAID, PAID} — the pre-P42
// gate rendered the button ENABLED on every APPROVED quote, the exact
// status every converted quote carries, and on the SENT/OVERDUE
// statuses, while the backend refused every one with a 400), the
// success toast's type-true copy (the response's own message — the
// invoice costume retired), and the quote variant's "Quote To" label
// (the customer-facing PDF's own noun). The standing set follows (the
// invoice + credit-note detail controls carrying their ENABLED Send
// buttons — the P39 channel, the invoices list, the credit-notes list,
// the banking payments, the mobile nav open). The session-82
// duplicate-pixels lesson applied: each capture is a distinct page.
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
                const ids = {
                  // the APPROVED quote (the H1 surface — the converted
                  // quotes carry APPROVED, the exact status the pre-P42
                  // gate enabled)
                  quote: docs.find(
                    (d) => d.document_type === "SALES_QUOTE" && d.status === "APPROVED"
                  ).id,
                  // the APPROVED invoice (the control surface — its Send
                  // button stays enabled)
                  invoice: docs.find(
                    (d) => d.document_type === "SALES_INVOICE" && d.status === "APPROVED"
                  ).id,
                  // the APPROVED credit note (the P39 channel control)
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
  // 288 — the P42 FEATURE surface: the APPROVED quote detail carrying
  // the DISABLED Send button (the backend refuses every quote) + the
  // "Quote To" label (the PDF's own noun) — with the kept affordances
  // (Void/PDF/Print) and the absent ones (Send via InvoiceNow, Record
  // Payment, Convert).
  {
    name: "288_quote_detail_send_disabled_session85",
    url: "/quotes/",
    viewport: [1280, 800],
    documentDetail: { kind: "quote", route: "/quotes/" },
    buttonStates: [{ name: "Send", exact: true, disabled: true }],
    truths: [
      ["main", null, /QT-\d+/],
      ["text=Quote To", null, null],
    ],
    absentByRole: [
      ["button", { name: /send via invoicenow/i }],
      ["link", { name: /record payment/i }],
      ["button", { name: /convert to invoice/i }],
    ],
    present: [["button", { name: "Void" }], ["button", { name: "PDF" }], ["button", { name: "Print" }]],
  },
  // 289 — the P42 CONTROL surface: the APPROVED invoice detail with its
  // ENABLED Send button (the invoice email path stays intact) + the
  // "Bill To" label.
  {
    name: "289_invoice_detail_send_enabled_session85",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: { kind: "invoice", route: "/invoices/" },
    buttonStates: [{ name: "Send", exact: true, disabled: false }],
    truths: [
      ["main", null, /INV-\d+/],
      ["text=Bill To", null, null],
    ],
  },
  // 290 — the P42 CONTROL surface: the APPROVED credit-note detail with
  // its ENABLED Send button (the P39 credit-note email channel) + the
  // Original badge + the Applied/Unapplied vocabulary.
  {
    name: "290_credit_note_detail_send_enabled_session85",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: { kind: "creditNote", route: "/invoices/" },
    buttonStates: [{ name: "Send", exact: true, disabled: false }],
    truths: [
      ["main", null, /CN-\d+/],
      ["a[aria-label^='Original invoice INV-']", null, null],
      ["text=Amount Applied", null, null],
    ],
  },
  // 291 — the invoices list page 1 (the standing documents surface).
  {
    name: "291_invoices_page1_session85",
    url: "/invoices/",
    viewport: [1280, 800],
    truths: [
      ["nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–20 of \d+ rows/],
      ["#invoice-type-filter", "value", "SALES_INVOICE"],
      ["table", null, null],
    ],
    prevDisabled: true,
  },
  // 292 — the credit-notes list view (the P40 entry path, standing).
  {
    name: "292_credit_notes_list_session85",
    url: "/invoices/",
    viewport: [1280, 800],
    typeFilter: "SALES_CREDIT_NOTE",
    truths: [
      ["h1", null, /^Credit notes$/],
      ["#invoice-type-filter", "value", "SALES_CREDIT_NOTE"],
      ["main", null, /CN-\d+/],
    ],
  },
  // 293 — the banking payments tab (the standing payment surface).
  {
    name: "293_banking_payments_session85",
    url: "/banking/",
    viewport: [1280, 800],
    paymentsTab: true,
    truths: [
      ["[data-testid='payments-list'] nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–\d+ of \d+ rows/],
      ["[data-testid='payments-list']", null, null],
    ],
  },
  // 294 — the dashboard (the standing set's economic surface).
  {
    name: "294_dashboard_session85",
    url: "/dashboard/",
    viewport: [1280, 800],
    truths: [["h1", null, /command center/i]],
  },
  // 295 — mobile regression: the nav open as the modal overlay.
  {
    name: "295_mobile_nav_open_session85",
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

    // the P42 button-state gates (the Send button's disabled/enabled
    // truth — the affordance matches the backend contract)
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

    // the P42 absence gates (the affordances that must not render)
    for (const [role, opts] of shot.absentByRole ?? []) {
      if ((await page.getByRole(role, opts).count()) !== 0) {
        truthsOk = false;
        console.log(`    [truth-fail] role=${role} ${JSON.stringify(opts)}: expected ABSENT`);
      }
    }
    // the P42 presence gates (the kept affordances)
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
