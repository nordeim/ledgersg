#!/usr/bin/env node
// P153 session-316 sprint surface: the F7 proposal dialog — the
// assistance view (the source FILED figures against the live subledger
// compute, per box, with the deltas). A DRAFT F7 is minted through the
// API first (POST request-f7 on a FILED return of the demo book — the
// P153 routing fix makes it a real HTTP call), then the dialog opens.
const path = require("path");
const { chromium } = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";
const API = "http://127.0.0.1:8000";
const OUT = path.join(
  __dirname,
  "..",
  "docs",
  "screenshots",
  "1640_f7_proposal_dialog_session316.png"
);
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

  await page.goto(`${BASE}/login`);
  await page.getByLabel(/email/i).fill(EMAIL);
  await page.getByLabel(/password/i).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  // mint a DRAFT F7 through the API (the P153 routing fix in action):
  // login → the org list → a FILED return → POST request-f7
  const loginRes = await page.request.post(`${API}/api/v1/auth/login/`, {
    data: { email: EMAIL, password: PASSWORD },
  });
  const { tokens, user } = await loginRes.json();
  const auth = { Authorization: `Bearer ${tokens.access}` };
  const orgsRes = await page.request.get(`${API}/api/v1/organisations/`, {
    headers: auth,
  });
  const orgs = await orgsRes.json();
  const orgId = orgs.results[0].id;
  const listRes = await page.request.get(
    `${API}/api/v1/${orgId}/gst/returns/?year=2026`,
    { headers: auth }
  );
  const list = await listRes.json();
  const filed = (list.results ?? []).find(
    (r) => r.status === "FILED" && r.return_type === "F5"
  );
  if (!filed) {
    console.error("[f7-capture] no FILED F5 return in the demo book");
    process.exit(1);
  }
  const f7Res = await page.request.post(
    `${API}/api/v1/${orgId}/gst/returns/${filed.id}/request-f7/`,
    { headers: auth, data: { reason: "the sprint surface capture" } }
  );
  if (f7Res.status() !== 200 && f7Res.status() !== 201) {
    console.error(`[f7-capture] request-f7 failed: ${f7Res.status()}`);
    process.exit(1);
  }
  console.log(`[f7-capture] the DRAFT F7 minted (the FILED period ${filed.period_start})`);

  // the reports page → the GST F5 tab → the F7 DRAFT row's dialog
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /GST F5/i }).click();
  await page.waitForTimeout(2000);

  const row = page
    .getByRole("row")
    .filter({ has: page.getByRole("button", { name: "Proposed figures" }) })
    .first();
  await row.waitFor({ state: "visible", timeout: 20000 });
  await row
    .getByRole("button", { name: "Proposed figures" })
    .first()
    .click();

  const dialog = page.getByTestId("f7-proposal-dialog");
  await dialog.waitFor({ state: "visible", timeout: 10000 });
  await page.waitForTimeout(800); // the proposal rows settle

  await page.screenshot({ path: OUT, fullPage: false });
  console.log(
    `[f7-capture] ${path.basename(OUT)} — the F7 proposal dialog captured`
  );
  await browser.close();
})().catch((e) => {
  console.error("[f7-capture] FAILED:", e.message);
  process.exit(1);
});
