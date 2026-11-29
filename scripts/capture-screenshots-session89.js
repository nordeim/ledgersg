// Session-89 screenshot capture — the P44 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/304-311_*_session89.png).
// P44 headline: the visible-list-is-the-allocator truth — the banking
// receive-payment form's URL ?document= prefill no longer seeds an
// INVISIBLE allocation that rides the submit (the live-probed chain
// flipped an APPROVED quote PAID through a crafted deep link on the
// base tree); the AllocationSection guard prunes allocations its own
// visible open-documents list does not carry. The captures: the crafted
// deep link's dialog (the visible invoice-only list — the quote never
// renders), the quote detail post-probe (APPROVED — the money truth),
// the invoice detail with its Record Payment CTA (the VALID producer —
// the deep-link UX unchanged), the credit-note detail (the standing
// control), the invoices list, the banking payments, the dashboard, the
// mobile nav open.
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
                  // an APPROVED quote with a contact carrying outstanding
                  // invoices (the feature surface's victim document)
                  quote: docs.find(
                    (d) => d.document_type === "SALES_QUOTE" && d.status === "APPROVED"
                  ),
                  // an APPROVED invoice with a Record Payment CTA (the
                  // valid-producer control)
                  invoice: docs.find(
                    (d) => d.document_type === "SALES_INVOICE" && d.status === "APPROVED"
                  ),
                  // the APPROVED credit note (the standing control)
                  creditNote: docs.find(
                    (d) => d.document_type === "SALES_CREDIT_NOTE" && d.status === "APPROVED"
                  ),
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
  // 304 — the P44 FEATURE surface: the crafted banking deep link
  // (/banking/?receive=1&contact=…&document={quoteId}&amount=10.90 — the
  // live probe's exact URL) — the receive-payment dialog opens with the
  // contact prefilled and the open-documents list showing ONLY invoices:
  // no QT row ever renders (the pre-fix invisibility — the quote
  // allocation is pruned by the guard instead of riding the submit).
  {
    name: "304_banking_url_prefill_guarded_session89",
    url: "/dashboard/",
    viewport: [1280, 800],
    craftedDeepLink: { quote: true },
    truths: [
      ["[role='dialog']", null, /Receive Payment/],
    ],
    dialogTexts: [
      [/INV-\d+/, true],
      [/QT-\d+/, false],
    ],
    amountFilled: "10.90",
  },
  // 305 — the P44 money-truth surface: the quote detail POST-probe —
  // the quote stays APPROVED with amount_paid 0.0000 (the pre-fix
  // executed chain flipped it PAID through the invisible allocation).
  {
    name: "305_quote_detail_untouched_session89",
    url: "/dashboard/",
    viewport: [1280, 800],
    documentDetail: { kind: "quote", route: "/quotes/" },
    buttonStates: [{ name: "Send", exact: true, disabled: true }],
    truths: [
      ["main", null, /QT-\d+/],
      ["h3", null, /QUOTATION/],
    ],
  },
  // 306 — the P44 CONTROL surface: the APPROVED invoice detail with
  // its Record Payment CTA (the VALID deep-link producer — the
  // P9/B-3b positive UX the guard preserves) and its ENABLED Send.
  {
    name: "306_invoice_detail_record_payment_session89",
    url: "/dashboard/",
    viewport: [1280, 800],
    documentDetail: { kind: "invoice", route: "/invoices/" },
    buttonStates: [{ name: "Send", exact: true, disabled: false }],
    present: [["link", { name: /record payment/i }]],
    truths: [
      ["main", null, /INV-\d+/],
      ["h3", null, /INVOICE/],
    ],
  },
  // 307 — the standing CONTROL surface: the APPROVED credit-note detail
  // with its ENABLED Send button (the P39 channel) + the Original badge
  // + the Applied/Unapplied vocabulary (the P40 contracts).
  {
    name: "307_credit_note_detail_session89",
    url: "/dashboard/",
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
  // 308 — the invoices list page 1 (the standing documents surface).
  {
    name: "308_invoices_page1_session89",
    url: "/invoices/",
    viewport: [1280, 800],
    truths: [
      ["nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–20 of \d+ rows/],
      ["#invoice-type-filter", "value", "SALES_INVOICE"],
      ["table", null, null],
    ],
    prevDisabled: true,
  },
  // 309 — the banking payments tab (the standing payment surface — now
  // carrying the guard's own designed outcome: the unallocated payment).
  {
    name: "309_banking_payments_session89",
    url: "/banking/",
    viewport: [1280, 800],
    paymentsTab: true,
    truths: [
      ["[data-testid='payments-list'] nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–\d+ of \d+ rows/],
      ["[data-testid='payments-list']", null, null],
    ],
  },
  // 310 — the dashboard (the standing surface).
  {
    name: "310_dashboard_session89",
    url: "/dashboard/",
    viewport: [1280, 800],
    truths: [["main", null, /Command Center/]],
  },
  // 311 — mobile regression: the nav open as the modal overlay.
  {
    name: "311_mobile_nav_open_session89",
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
      const docId = ids[shot.documentDetail.kind].id;
      await page.goto(
        BASE + `${shot.documentDetail.route}${docId}`,
        { waitUntil: "networkidle" }
      );
      await page.waitForTimeout(1500);
    }

    // the P44 feature surface: the crafted deep link (the live probe's
    // exact URL shape) — the dialog opens prefilled from the URL
    if (shot.craftedDeepLink) {
      const quote = ids.quote;
      const crafted = `/banking/?receive=1&contact=${quote.contact_id}&document=${quote.id}&amount=10.90`;
      await page.goto(BASE + crafted, { waitUntil: "networkidle" });
      await page.waitForTimeout(1800);
      // the payment Amount field is filled to complete the feature
      // surface's form state (the prefill only seeds contact +
      // allocation — the amount is the user's own entry)
      await page
        .getByRole("dialog")
        .getByLabel("Payment amount")
        .fill("10.90")
        .catch(() => {});
      await page.waitForTimeout(400);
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

    // the presence gates (the kept affordances)
    for (const [sel, opts] of shot.present ?? []) {
      const el = page.getByRole(sel, opts);
      if ((await el.count()) === 0) {
        truthsOk = false;
        console.log(`    [truth-fail] ${sel} ${JSON.stringify(opts)}: expected PRESENT`);
      }
    }

    // the P44 dialog-text gates: the visible invoice rows present, the
    // quote row absent (the pre-fix invisibility, asserted in-browser)
    for (const [pattern, expected] of shot.dialogTexts ?? []) {
      const dialog = page.getByRole("dialog");
      const count = await dialog.getByText(pattern).count();
      if (expected && count === 0) {
        truthsOk = false;
        console.log(`    [truth-fail] dialog text ${pattern}: expected PRESENT`);
      }
      if (!expected && count !== 0) {
        truthsOk = false;
        console.log(`    [truth-fail] dialog text ${pattern}: expected ABSENT (count=${count})`);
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
