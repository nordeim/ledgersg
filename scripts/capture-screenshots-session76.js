// Session-76 screenshot capture — the P39 remediated surfaces.
// Mirrors the repo convention: pixel-verified captures with DOM truths
// asserted per surface (docs/screenshots/264-271_*_session76.png).
// P39 headline: the emailed-PDF credit-note gates — the workflow-layer
// unblocking + the email presentation truth. The feature surface is the
// credit-note detail page (its plain "Send" email affordance is now
// honest — the backend no longer refuses what the UI advertises); the
// second feature is the email-bearing invoice detail (the byte-stable
// invoice path); the standing set follows (the invoices list, the banking
// payments, the reports trial-balance, the dashboard, the mobile drawer
// closed/open).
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
          try { resolve(JSON.parse(body).tokens.access); } catch (e) { reject(e); }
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
              try { resolve({ token, orgId: JSON.parse(body).results[0].id }); } catch (e) { reject(e); }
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
  // 264 — the invoices list page 1: the standing documents surface.
  {
    name: "264_invoices_page1_session76",
    url: "/invoices/",
    viewport: [1280, 800],
    truths: [
      ["nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–20 of \d+ rows/],
      ["table", null, null],
    ],
    prevDisabled: true,
  },
  // 265 — the P39 FEATURE surface: the credit-note detail page. The
  // plain "Send" (email) button renders enabled for APPROVED credit
  // notes with a contact email — post-P39 the backend sends what the
  // UI advertises (the live-probed toast path).
  {
    name: "265_credit_note_detail_session76",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: "SALES_CREDIT_NOTE",
    truths: [
      ["main", null, /CN-\d+/],
      ["main", null, /credit note/i],
      ["button:has-text('Send')", null, /^Send\s*$/],
    ],
  },
  // 266 — the second P39 feature: the email-bearing invoice detail page
  // (the byte-stable invoice path — subject, body, response copy).
  {
    name: "266_invoice_detail_session76",
    url: "/invoices/",
    viewport: [1280, 800],
    documentDetail: "SALES_INVOICE",
    truths: [
      ["main", null, /INV-\d+/],
      ["button:has-text('Send')", null, /^Send\s*$/],
    ],
  },
  // 267 — the banking payments tab (the standing payment surface).
  {
    name: "267_banking_payments_session76",
    url: "/banking/",
    viewport: [1280, 800],
    paymentsTab: true,
    truths: [
      ["[data-testid='payments-list'] nav[aria-label='Pagination'] p[aria-live='polite']", null, /Showing 1–\d+ of \d+ rows/],
      ["[data-testid='payments-list']", null, null],
    ],
  },
  // 268 — the reports trial-balance tab (the totals consumer).
  {
    name: "268_reports_trial_balance_session76",
    url: "/reports/",
    viewport: [1280, 800],
    trialBalanceTab: true,
    truths: [
      ["[role='tablist'] [role='tab']", null, /trial balance/i],
      ["table", null, null],
    ],
  },
  // 269 — the dashboard (the standard post-closure regression).
  {
    name: "269_dashboard_session76",
    url: "/dashboard/",
    viewport: [1280, 800],
    truths: [["h1", null, /command center/i]],
  },
  // 270 — mobile regression: the dashboard with the nav closed.
  {
    name: "270_mobile_dashboard_closed_session76",
    url: "/dashboard/",
    viewport: [375, 812],
    truths: [["aside", "visibility", "hidden"]],
  },
  // 271 — mobile regression: the nav open as the modal overlay.
  {
    name: "271_mobile_nav_open_session76",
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

    if (shot.documentDetail) {
      // the deterministic route: the API-resolved document's detail page
      const docId = await resolveDocumentId(shot.documentDetail);
      await page.goto(BASE + `/invoices/${docId}`, { waitUntil: "networkidle" });
      await page.waitForTimeout(1500);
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
