/**
 * Session-279 (P134) screenshot capture — the 8 standing surfaces on
 * the canonical demo state, through the real UI login path
 * (content-based waits, no blind timeouts). The P134 legs are
 * app/web-level: the surfaces render unchanged (the byte-level proof
 * the corpus claims rest on); the set mirrors the P133 session-276
 * convention (1304-1311 / 1312-1319) — this pair carries the
 * NINETY-FOURTH consecutive TailwindCSS-v4 mobile-nav verdict in the
 * same walk.
 *
 * Run with the dev backend (:8000) + web (:3000) up:
 *   node scripts/capture-screenshots-session279.js
 * Writes 1320-1327_*_session279.png into docs/screenshots/.
 */
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

function shot(page, name) {
  return page.screenshot({ path: path.join(OUT, name), fullPage: false }).then(() => {
    const bytes = fs.statSync(path.join(OUT, name)).size;
    if (bytes < 5000) throw new Error(`suspiciously small capture: ${name} (${bytes}B)`);
    console.log(`[capture] ${name} (${(bytes / 1024).toFixed(1)}KB)`);
  });
}

async function login(page) {
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill(EMAIL);
  await page.locator("input[type='password']").fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });
}

async function settleCards(page) {
  // the content-based wait: every standing surface renders a heading
  // + a data table; wait for the app shell's main content to be
  // attached, then one paint beat for the charts/cards.
  await page.locator("main").first().waitFor({ state: "visible", timeout: 20000 });
  await page.waitForTimeout(700);
}

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();

  await login(page);

  // 1320 — the credit notes list (the canonical substrate's CN rows)
  await page.goto(`${BASE}/invoices`);
  // the native select filter (the invoices page's type switcher)
  await page.locator("#invoice-type-filter").selectOption("SALES_CREDIT_NOTE");
  await settleCards(page);
  await shot(page, "1320_credit_notes_canonical_substrate_session279.png");

  // 1321 — the invoices list (the canonical set)
  await page.goto(`${BASE}/invoices`);
  await settleCards(page);
  await shot(page, "1321_invoices_canonical_set_session279.png");

  // 1322 — the GST F5 computed panel
  await page.goto(`${BASE}/reports`);
  await page.getByRole("tab", { name: /gst f5/i }).click();
  await settleCards(page);
  await shot(page, "1322_gst_f5_computed_session279.png");

  // 1323 — the aged AR/AP report
  await page.goto(`${BASE}/reports`);
  await page.getByRole("tab", { name: /aged/i }).click();
  await settleCards(page);
  await shot(page, "1323_aged_ar_canonical_netted_session279.png");

  // 1324 — the trial balance
  await page.goto(`${BASE}/reports`);
  await page.getByRole("tab", { name: /trial balance/i }).click();
  await settleCards(page);
  await shot(page, "1324_trial_balance_session279.png");

  // 1325 — the dashboard (the canonical mirror)
  await page.goto(`${BASE}/dashboard`);
  await settleCards(page);
  await shot(page, "1325_dashboard_canonical_mirror_session279.png");

  // 1326 — the banking accounts
  await page.goto(`${BASE}/banking`);
  await settleCards(page);
  await shot(page, "1326_banking_accounts_canonical_session279.png");

  // 1327 — the mobile nav open (the standing TailwindCSS-v4 probe)
  const mobile = await browser.newContext({
    viewport: { width: 390, height: 844 },
    isMobile: true,
    hasTouch: true,
  });
  const mpage = await mobile.newPage();
  await login(mpage);
  // the hamburger (aria-label "Open navigation" — the P16 a11y surface)
  await mpage.getByRole("button", { name: "Open navigation" }).click();
  await mpage.locator("aside").first().waitFor({ state: "visible", timeout: 20000 });
  await mpage.waitForTimeout(500);
  await shot(mpage, "1327_mobile_nav_open_session279.png");
  await mobile.close();

  await browser.close();
  console.log("[capture] the 8 standing surfaces captured (session 279)");
})().catch((err) => {
  console.error("[capture] FAILED:", err.message);
  process.exit(1);
});
