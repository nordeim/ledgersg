// Session-237 screenshot capture — the P108 surfaces.
// The money shots: the reports page's F5 panel with the P108 statutory
// notes (the apportionment warning banner + the de-minimis note — the
// sprint's own surface, DOM truths asserted per chip) + the invoice
// detail's Tax Point line (the deposit-funded supply whose tax point
// moved back to the payment date — the IRAS earlier-of rule); plus the
// standing set on the demo org (the trial balance, the GST F5
// computed, the invoices, the dashboard, the banking accounts, the
// mobile nav — the FORTY-SIXTH consecutive TailwindCSS-v4 verdict).
// Mirrors the repo convention: pixel-verified captures
// (docs/screenshots/983-989).
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

// the provisioning contract (scripts/provision_p108_screenshot.py stdout)
const OWNER_EMAIL = process.env.P108_OWNER_EMAIL;
const OWNER_PASSWORD = process.env.P108_OWNER_PASSWORD;
const DEPOSIT_INVOICE_ID = process.env.P108_DEPOSIT_INVOICE_ID;
if (!OWNER_EMAIL || !OWNER_PASSWORD || !DEPOSIT_INVOICE_ID) {
  console.error(
    "[capture] missing P108_OWNER_EMAIL/P108_OWNER_PASSWORD/" +
      "P108_DEPOSIT_INVOICE_ID — run scripts/provision_p108_screenshot.py first"
  );
  process.exit(1);
}

function shot(page, name) {
  return page.screenshot({ path: path.join(OUT, name), fullPage: false }).then(() => {
    const bytes = fs.statSync(path.join(OUT, name)).size;
    if (bytes < 5000) throw new Error(`suspiciously small capture: ${name} (${bytes}B)`);
    console.log(`[capture] ${name} (${(bytes / 1024).toFixed(1)}KB)`);
  });
}

async function login(page, email, password) {
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill(email);
  await page.locator("input[type='password']").fill(password);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 20000 });
}

(async () => {
  const browser = await chromium.launch();

  // ── the OWNER session (the P108 throwaway org) ────────────────────
  const page = await browser.newPage();
  await login(page, OWNER_EMAIL, OWNER_PASSWORD);

  // 983 — the F5 panel with the statutory notes (THE money shot)
  await page.goto(`${BASE}/reports`);
  await page.getByRole("tab", { name: /gst f5/i }).click();
  // the quiet-month row (2026-11-01 → 2026-11-30) — its View Boxes button
  const row = page.locator("tbody tr", { hasText: "2026-11-01 → 2026-11-30" });
  await row
    .getByRole("button", { name: /view boxes/i })
    .click({ timeout: 20000 });

  // the DOM truths: the P108 chips render
  const warning = page.getByTestId("f5-warning-banner");
  await warning.first().waitFor({ timeout: 20000 });
  if (!/apportionment/i.test(await warning.first().innerText())) {
    throw new Error("the warning banner did not render the apportionment note");
  }
  const deMinimis = page.getByTestId("f5-de-minimis-note");
  await deMinimis.waitFor({ timeout: 20000 });
  if (!/under S\$5/i.test(await deMinimis.innerText())) {
    throw new Error("the de-minimis note did not render the S$5 threshold");
  }
  await shot(page, "983_f5_statutory_notes_session237.png");

  // 984 — the deposit-funded invoice's Tax Point line (A5's surface)
  await page.goto(`${BASE}/invoices/${DEPOSIT_INVOICE_ID}`);
  const taxPoint = page.getByTestId("invoice-tax-point");
  await taxPoint.waitFor({ timeout: 20000 });
  const tpText = await taxPoint.innerText();
  if (!/tax point/i.test(tpText) || !/28 Nov 2026/i.test(tpText)) {
    throw new Error(`the Tax Point line did not render the moved date: ${tpText}`);
  }
  await shot(page, "984_invoice_tax_point_session237.png");

  // ── the standing set (the demo org — never mutated) ────────────────
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${BASE}/login`);
  await page.waitForTimeout(500);
  await login(page, "demo@ledgersg.sg", "demo1234pass");

  // 985 — the trial balance (the standing GL-truth surface)
  await page.goto(`${BASE}/reports/trial-balance`);
  await page.getByText(/trial balance/i).first().waitFor({ timeout: 20000 }).catch(() => {});
  await page.waitForTimeout(1200);
  await shot(page, "985_trial_balance_session237.png");

  // 986 — the GST F5 computed (the standing statutory surface)
  await page.goto(`${BASE}/reports/gst-f5`);
  await page.getByText(/GST F5|Box/i).first().waitFor({ timeout: 20000 }).catch(() => {});
  await page.waitForTimeout(1200);
  await shot(page, "986_gst_f5_computed_session237.png");

  // 987 — the invoices list (the standing surface)
  await page.goto(`${BASE}/invoices`);
  await page.getByText(/INV-|draft|approved/i).first().waitFor({ timeout: 20000 }).catch(() => {});
  await shot(page, "987_invoices_session237.png");

  // 988 — the dashboard (the standing surface)
  await page.goto(`${BASE}/dashboard`);
  await page.getByText(/total outstanding|revenue|overdue/i).first()
    .waitFor({ timeout: 15000 }).catch(() => {});
  await shot(page, "988_dashboard_session237.png");

  // 989 — the mobile nav open (the FORTY-SIXTH consecutive verdict)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/dashboard`);
  await page.getByRole("button", { name: /menu|navigation/i }).first().click();
  await page.getByRole("link", { name: /^Invoices$/ }).first().waitFor({ timeout: 15000 });
  await shot(page, "989_mobile_nav_open_session237.png");

  await browser.close();
  console.log("[capture] all 7 surfaces captured + DOM truths asserted");
})().catch((e) => { console.error("[capture] FAILED:", e.message); process.exit(1); });
