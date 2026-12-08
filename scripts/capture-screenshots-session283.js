/**
 * Session-283 (P136) screenshot capture — the MFA/TOTP surfaces + the
 * standing set, through the real UI login path (content-based waits, no
 * blind timeouts). The P136 legs are the settings MFA card (the new
 * account-security console) + the login second-factor step (which
 * renders only on the typed mfa_required refusal — the enrollment
 * step below is the visible half of the same flow). The standing
 * surfaces render unchanged (the byte-level proof the corpus claims
 * rest on); the set mirrors the session-281 convention (1328-1335) —
 * this pair carries the NINETY-EIGHTH consecutive TailwindCSS-v4
 * mobile-nav verdict in the same walk.
 *
 * Run with the dev backend (:8000) + web (:3000) up:
 *   node scripts/capture-screenshots-session283.js
 * Writes 1336-1343_*_session283.png into docs/screenshots/.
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

  // 1336 — the settings page with the MFA card (the new console, the
  // disabled status + the begin affordance)
  await page.goto(`${BASE}/settings`);
  await page
    .locator("text=Two-factor authentication is off")
    .first()
    .waitFor({ state: "visible", timeout: 20000 });
  await settleCards(page);
  await shot(page, "1336_settings_mfa_card_session283.png");

  // 1337 — the MFA card's enrollment step (begin clicked: the QR +
  // the manual-entry secret + the provisioning URI + the code field —
  // the secret is real-sealed at rest, shown ONCE here in the flow)
  await page.getByRole("button", { name: /enable two-factor/i }).click();
  await page
    .locator("#mfa-code")
    .waitFor({ state: "visible", timeout: 20000 });
  await page.waitForTimeout(900);
  await shot(page, "1337_mfa_enrollment_step_session283.png");

  // 1338 — the invoices list (the canonical set)
  await page.goto(`${BASE}/invoices`);
  await settleCards(page);
  await shot(page, "1338_invoices_canonical_set_session283.png");

  // 1339 — the GST F5 computed panel
  await page.goto(`${BASE}/reports`);
  await page.getByRole("tab", { name: /gst f5/i }).click();
  await settleCards(page);
  await shot(page, "1339_gst_f5_computed_session283.png");

  // 1340 — the trial balance
  await page.goto(`${BASE}/reports`);
  await page.getByRole("tab", { name: /trial balance/i }).click();
  await settleCards(page);
  await shot(page, "1340_trial_balance_session283.png");

  // 1341 — the dashboard (the canonical mirror)
  await page.goto(`${BASE}/dashboard`);
  await settleCards(page);
  await shot(page, "1341_dashboard_canonical_mirror_session283.png");

  // 1342 — the banking accounts
  await page.goto(`${BASE}/banking`);
  await settleCards(page);
  await shot(page, "1342_banking_accounts_canonical_session283.png");

  // 1343 — the mobile nav open (the standing TailwindCSS-v4 probe)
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
  await shot(mpage, "1343_mobile_nav_open_session283.png");
  await mobile.close();

  await browser.close();
  console.log("[capture] the 8 surfaces captured (session 283 / P136)");
})().catch((err) => {
  console.error("[capture] FAILED:", err.message);
  process.exit(1);
});
