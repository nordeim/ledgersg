// Session-242 screenshot capture — the P109 surfaces.
// The money shot: the reports page's F5 panel with the P109
// apportionment card (the residual pool, the WHOLE-percent recovery
// rate 61, the apportioned claim 5.49 feeding Box 7 — the standard
// method's stored workings, DOM truths asserted); plus the standing
// set on the demo org (the trial balance, the GST F5 computed, the
// invoices, the dashboard, the mobile nav — the FORTY-NINTH
// consecutive TailwindCSS-v4 verdict).
// Mirrors the repo convention: pixel-verified captures
// (docs/screenshots/1040-1045).
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

// the provisioning contract (scripts/provision_p109_screenshot.py stdout)
const OWNER_EMAIL = process.env.P109_OWNER_EMAIL;
const OWNER_PASSWORD = process.env.P109_OWNER_PASSWORD;
if (!OWNER_EMAIL || !OWNER_PASSWORD) {
  console.error(
    "[capture] missing P109_OWNER_EMAIL/P109_OWNER_PASSWORD — " +
      "run scripts/provision_p109_screenshot.py first"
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

  // ── the OWNER session (the P109 throwaway org) ────────────────────
  const page = await browser.newPage();
  await login(page, OWNER_EMAIL, OWNER_PASSWORD);

  // 1040 — the F5 panel with the apportionment card (THE money shot)
  await page.goto(`${BASE}/reports`);
  await page.getByRole("tab", { name: /gst f5/i }).click();
  // the quiet-month row (2026-11-01 → 2026-11-30) — its View Boxes button
  const row = page.locator("tbody tr", { hasText: "2026-11-01 → 2026-11-30" });
  await row
    .getByRole("button", { name: /view boxes/i })
    .click({ timeout: 20000 });

  // the DOM truths: the P109 card renders the stored workings
  const card = page.getByTestId("f5-apportionment-card");
  await card.waitFor({ timeout: 20000 });
  const cardText = await card.innerText();
  if (!/standard method/i.test(cardText)) {
    throw new Error("the card did not render the standard-method heading");
  }
  if (!/61%/.test(cardText)) {
    throw new Error(`the card did not render the recovery rate: ${cardText}`);
  }
  if (!/5\.49/.test(cardText)) {
    throw new Error(`the card did not render the apportioned claim: ${cardText}`);
  }
  if (!/Residual input tax/i.test(cardText) || !/9\.00/.test(cardText)) {
    throw new Error(`the card did not render the residual pool: ${cardText}`);
  }
  await shot(page, "1040_f5_apportionment_card_session242.png");

  // ── the standing set (the demo org — never mutated) ────────────────
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${BASE}/login`);
  await page.waitForTimeout(500);
  await login(page, "demo@ledgersg.sg", "demo1234pass");

  // 1041 — the trial balance (the standing GL-truth surface)
  await page.goto(`${BASE}/reports/trial-balance`);
  await page.getByText(/trial balance/i).first().waitFor({ timeout: 20000 }).catch(() => {});
  await page.waitForTimeout(1200);
  await shot(page, "1041_trial_balance_session242.png");

  // 1042 — the GST F5 computed (the standing statutory surface)
  await page.goto(`${BASE}/reports/gst-f5`);
  await page.getByText(/GST F5|Box/i).first().waitFor({ timeout: 20000 }).catch(() => {});
  await page.waitForTimeout(1200);
  await shot(page, "1042_gst_f5_computed_session242.png");

  // 1043 — the invoices list (the standing surface)
  await page.goto(`${BASE}/invoices`);
  await page.getByText(/INV-|draft|approved/i).first().waitFor({ timeout: 20000 }).catch(() => {});
  await shot(page, "1043_invoices_session242.png");

  // 1044 — the dashboard (the standing surface)
  await page.goto(`${BASE}/dashboard`);
  await page.getByText(/total outstanding|revenue|overdue/i).first()
    .waitFor({ timeout: 15000 }).catch(() => {});
  await shot(page, "1044_dashboard_session242.png");

  // 1045 — the mobile nav open (the FORTY-NINTH consecutive verdict)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/dashboard`);
  await page.getByRole("button", { name: /menu|navigation/i }).first().click();
  await page.getByRole("link", { name: /^Invoices$/ }).first().waitFor({ timeout: 15000 });
  await shot(page, "1045_mobile_nav_open_session242.png");

  await browser.close();
  console.log("[capture] all 6 surfaces captured + DOM truths asserted");
})().catch((e) => { console.error("[capture] FAILED:", e.message); process.exit(1); });
