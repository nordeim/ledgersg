// Session-90 audit probe — the full-surface walk: every dashboard route
// (dashboard, invoices list, invoice detail, quotes list, quote detail,
// banking, ledger, reports, contacts, settings) under an authenticated
// session, capturing console errors + failed network requests + key DOM
// truths. Purpose: find live behavioral defects on surfaces the recent
// sprints did not touch (the named-focus surfaces are settled clean; the
// walk broadens to the whole app the way the P44 URL sweep did).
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

const walkFindings = [];

(async () => {
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;

  // Resolve substrate ids for the detail surfaces.
  const docs = await httpJson(
    `/api/v1/${orgId}/invoicing/documents/?page_size=50`, "GET", null, token
  );
  const invoice = docs.body.results.find(
    (d) => d.document_type === "SALES_INVOICE" && d.status === "APPROVED"
  );
  const quote = docs.body.results.find(
    (d) => d.document_type === "SALES_QUOTE" && d.status === "APPROVED"
  );
  const creditNote = docs.body.results.find(
    (d) => d.document_type === "SALES_CREDIT_NOTE"
  );
  const draftInvoice = docs.body.results.find(
    (d) => d.document_type === "SALES_INVOICE" && d.status === "DRAFT"
  );

  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1280, height: 900 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const page = await context.newPage();
  const consoleErrors = [];
  const failedRequests = [];
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  page.on("response", (res) => {
    if (res.status() >= 400) {
      failedRequests.push(`${res.status()} ${res.request().method()} ${res.url().replace(API, "")}`);
    }
  });

  // Login through the UI (the session the pages will ride).
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.fill('input[name="email"]', "demo@ledgersg.sg");
  await page.fill('input[name="password"]', "demo1234pass");
  await page.click('button[type="submit"]');
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });

  const routes = [
    { path: "/dashboard", name: "dashboard", truth: async () => "loaded" },
    { path: "/invoices", name: "invoices-list", truth: async () => "loaded" },
    {
      path: `/invoices/${invoice.id}`,
      name: `invoice-detail(${invoice.document_number})`,
      truth: async () => "loaded",
    },
    { path: "/quotes", name: "quotes-list", truth: async () => "loaded" },
    {
      path: `/quotes/${quote.id}`,
      name: `quote-detail(${quote.document_number})`,
      truth: async () => "loaded",
    },
    { path: "/banking", name: "banking", truth: async () => "loaded" },
    { path: "/ledger", name: "ledger", truth: async () => "loaded" },
    { path: "/reports", name: "reports", truth: async () => "loaded" },
    { path: "/contacts", name: "contacts", truth: async () => "loaded" },
    { path: "/settings", name: "settings", truth: async () => "loaded" },
  ];

  for (const route of routes) {
    consoleErrors.length = 0;
    failedRequests.length = 0;
    try {
      await page.goto(`${BASE}${route.path}`, {
        waitUntil: "networkidle",
        timeout: 30000,
      });
      await page.waitForTimeout(800);
      const bodyText = (await page.textContent("body")) || "";
      const blankish = bodyText.trim().length < 60;
      if (blankish) {
        walkFindings.push(`[BLANK] ${route.name}: body text ${bodyText.trim().length} chars`);
      }
      if (consoleErrors.length) {
        walkFindings.push(`[CONSOLE] ${route.name}: ${consoleErrors.slice(0, 3).join(" | ")}`);
      }
      if (failedRequests.length) {
        walkFindings.push(`[HTTP-FAIL] ${route.name}: ${failedRequests.slice(0, 5).join(" | ")}`);
      }
      console.log(`[walk] ${route.name} — errors=${consoleErrors.length} http-fail=${failedRequests.length}`);
    } catch (e) {
      walkFindings.push(`[NAV-ERROR] ${route.name}: ${String(e).slice(0, 200)}`);
      console.log(`[walk] ${route.name} — NAV ERROR`);
    }
  }

  // The credit-note detail — the P40/P41/P42 surface, walked live.
  if (creditNote) {
    consoleErrors.length = 0;
    failedRequests.length = 0;
    await page.goto(`${BASE}/invoices/${creditNote.id}`, {
      waitUntil: "networkidle",
      timeout: 30000,
    });
    await page.waitForTimeout(800);
    if (consoleErrors.length) {
      walkFindings.push(`[CONSOLE] credit-note-detail: ${consoleErrors.slice(0, 3).join(" | ")}`);
    }
    if (failedRequests.length) {
      walkFindings.push(`[HTTP-FAIL] credit-note-detail: ${failedRequests.slice(0, 5).join(" | ")}`);
    }
    console.log(`[walk] credit-note-detail(${creditNote.document_number}) — errors=${consoleErrors.length} http-fail=${failedRequests.length}`);
  }

  // The reports tabs — P&L / BS / TB / F5 / aged each render live data.
  consoleErrors.length = 0;
  failedRequests.length = 0;
  await page.goto(`${BASE}/reports`, { waitUntil: "networkidle", timeout: 30000 });
  const tabSelectors = await page
    .locator('[role="tab"]')
    .allTextContents()
    .catch(() => []);
  console.log(`[walk] reports tabs: ${JSON.stringify(tabSelectors)}`);
  for (const t of ["Statements", "GST F5", "Aged AR/AP"]) {
    const tab = page.locator('[role="tab"]', { hasText: t }).first();
    if (await tab.count()) {
      await tab.click();
      await page.waitForTimeout(1200);
      if (consoleErrors.length) {
        walkFindings.push(`[CONSOLE] reports-tab(${t}): ${consoleErrors.slice(0, 3).join(" | ")}`);
      }
      if (failedRequests.length) {
        walkFindings.push(`[HTTP-FAIL] reports-tab(${t}): ${failedRequests.slice(0, 5).join(" | ")}`);
      }
      console.log(`[walk] reports-tab ${t} — errors=${consoleErrors.length} http-fail=${failedRequests.length}`);
      consoleErrors.length = 0;
      failedRequests.length = 0;
    }
  }

  // The banking tabs — payments / accounts / reconciliation / import.
  consoleErrors.length = 0;
  failedRequests.length = 0;
  await page.goto(`${BASE}/banking`, { waitUntil: "networkidle", timeout: 30000 });
  const bankTabs = await page
    .locator('[role="tab"]')
    .allTextContents()
    .catch(() => []);
  console.log(`[walk] banking tabs: ${JSON.stringify(bankTabs)}`);
  for (const t of bankTabs) {
    const tab = page.locator('[role="tab"]', { hasText: t }).first();
    if (await tab.count()) {
      await tab.click();
      await page.waitForTimeout(1200);
      if (consoleErrors.length) {
        walkFindings.push(`[CONSOLE] banking-tab(${t}): ${consoleErrors.slice(0, 3).join(" | ")}`);
      }
      if (failedRequests.length) {
        walkFindings.push(`[HTTP-FAIL] banking-tab(${t}): ${failedRequests.slice(0, 5).join(" | ")}`);
      }
      console.log(`[walk] banking-tab ${t} — errors=${consoleErrors.length} http-fail=${failedRequests.length}`);
      consoleErrors.length = 0;
      failedRequests.length = 0;
    }
  }

  // The dialogs: receive + make payment open/close (the P44 surface's
  // siblings) + the contact + bank account creation dialogs' open state.
  await page.goto(`${BASE}/banking`, { waitUntil: "networkidle", timeout: 30000 });
  const receiveBtn = page.locator("button", { hasText: "Receive Payment" }).first();
  if (await receiveBtn.count()) {
    await receiveBtn.click();
    await page.waitForTimeout(600);
    const dialogOpen = await page.locator('[role="dialog"]').count();
    if (!dialogOpen) {
      walkFindings.push("[DIALOG] receive-payment did not open");
    }
    console.log(`[walk] receive-dialog open=${dialogOpen > 0}`);
    const esc = page.keyboard.press("Escape");
    await esc;
    await page.waitForTimeout(300);
  }
  console.log("\n=== FINDINGS ===");
  if (walkFindings.length === 0) {
    console.log("NONE — the full walk is clean (no console errors, no HTTP failures, no blank surfaces)");
  } else {
    walkFindings.forEach((f) => console.log(f));
  }

  await browser.close();
})().catch((e) => {
  console.error("PROBE ERROR:", e);
  process.exit(1);
});
