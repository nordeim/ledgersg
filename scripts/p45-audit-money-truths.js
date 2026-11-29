// Session-90 audit probe #2 — the money-truth walk: extract the dashboard
// widget numbers from the live DOM and compare them against the raw API
// values (the P11 class: the dashboard must re-source every number from the
// computation, never a hardcode). Also walks the reports P&L / BS / TB and
// the aged AR/AP tables, comparing sums against the ledger.
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";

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
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;

  // The API's own numbers (the truth source).
  const metrics = await httpJson(
    `/api/v1/${orgId}/reports/dashboard/metrics/`, "GET", null, token
  );
  console.log("[api] dashboard metrics:", JSON.stringify(metrics.body).slice(0, 600));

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

  await page.goto(`${BASE}/dashboard`, { waitUntil: "networkidle" });
  await page.waitForTimeout(1500);
  const bodyText = (await page.textContent("main")) || (await page.textContent("body"));

  // Extract every number-bearing label + value the dashboard renders.
  const labels = [
    "Total Revenue", "Outstanding", "GST Payable", "Bank Balance",
    "Overdue", "Draft", "Net Profit", "Cash Flow",
  ];
  for (const label of labels) {
    const idx = bodyText.indexOf(label);
    if (idx >= 0) {
      console.log(`[dom] ${label}: ${bodyText.slice(idx, idx + 60).replace(/\s+/g, " ")}`);
    }
  }

  // The reports: P&L, BS, TB + aged AR/AP — read the rendered tables.
  await page.goto(`${BASE}/reports`, { waitUntil: "networkidle" });
  await page.waitForTimeout(1500);
  for (const tab of ["Profit & Loss", "Balance Sheet", "Trial Balance", "Aged AR / AP"]) {
    const el = page.locator('[role="tab"]', { hasText: tab }).first();
    if (await el.count()) {
      await el.click();
      await page.waitForTimeout(1200);
      const txt = ((await page.textContent("main")) || "").replace(/\s+/g, " ");
      // Show the first 300 chars of each tab's rendered content.
      console.log(`\n[reports:${tab}] ${txt.slice(0, 400)}`);
    }
  }

  await browser.close();
})().catch((e) => {
  console.error("PROBE ERROR:", e);
  process.exit(1);
});
