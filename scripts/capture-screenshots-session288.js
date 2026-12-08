/**
 * Session-288 (P139) screenshot capture — the passkey surfaces + the
 * standing set, through the REAL UI login path (content-based waits).
 * The sprint's own legs: the settings page's Security-keys-&-passkeys
 * card with a REAL registered passkey (the CDP virtual authenticator
 * answers the browser ceremony — the same posture the e2e spec uses),
 * and the login page's passkey step rendered by a REAL typed
 * webauthn_required refusal.
 *
 * The substrate doctrine (cleaner than the session-286 MFA pin): the
 * script mints a FRESH per-run pair (the e2e runner's own shape —
 * scripts/bootstrap_demo_substrate_session40.sh under it) — the
 * passkey lives on the disposable user, the shared demo substrate is
 * never MFA-pinned, and no restore dance is needed (the passkey is
 * REMOVED before the mobile shot so the plain login works for the
 * standing mobile-nav surface).
 *
 * Run with the dev backend (:8000) + web (:3000) up:
 *   node scripts/capture-screenshots-session288.js
 * Writes 1352-1359_*_session288.png into docs/screenshots/.
 */
const { chromium } = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const { execFileSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const { randomUUID } = require("crypto");

const BASE = "http://localhost:3000";
const API = "http://127.0.0.1:8000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

// ── the per-run pair (the runner's own shape) ──────────────────────
const stamp = new Date().toISOString().replace(/[-:TZ.]/g, "").slice(0, 14);
const EMAIL = `e2e-${stamp}-${randomUUID().slice(0, 8)}@ledgersg.sg`;
const PASSWORD = `Pw-${randomUUID()}${randomUUID()}`.slice(0, 36);
const UEN = `${randomUUID().replace(/\D/g, "").slice(0, 9)}${"ABCDEFGHJKLMNPQRSTUVWXYZ"[Math.floor(Math.random() * 24)]}`;

function shot(page, name) {
  return page.screenshot({ path: path.join(OUT, name), fullPage: false }).then(() => {
    const bytes = fs.statSync(path.join(OUT, name)).size;
    if (bytes < 5000) throw new Error(`suspiciously small capture: ${name} (${bytes}B)`);
    console.log(`[capture] ${name} (${(bytes / 1024).toFixed(1)}KB)`);
  });
}

async function settleCards(page) {
  await page.locator("main").first().waitFor({ state: "visible", timeout: 20000 });
  await page.waitForTimeout(700);
}

async function plainLogin(page) {
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill(EMAIL);
  await page.locator("input[type='password']").fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });
}

async function main() {
  // ── the substrate bootstrap under the fresh pair (idempotent)
  execFileSync(
    "bash",
    [path.join(__dirname, "bootstrap_demo_substrate_session40.sh")],
    {
      env: {
        ...process.env,
        E2E_DEMO_EMAIL: EMAIL,
        E2E_DEMO_PASSWORD: PASSWORD,
        E2E_DEMO_UEN: UEN,
      },
      stdio: ["ignore", "pipe", "pipe"],
    }
  );
  console.log(`[capture] the per-run substrate is up (${EMAIL})`);

  const browser = await chromium.launch();
  try {
    // ── the desktop context + the CDP virtual authenticator (the
    // sprint's own ceremony carrier)
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage();
    const cdp = await ctx.newCDPSession(page);
    await cdp.send("WebAuthn.enable");
    await cdp.send("WebAuthn.addVirtualAuthenticator", {
      options: {
        protocol: "ctap2",
        transport: "internal",
        hasResidentKey: true,
        hasUserVerification: true,
        isUserVerified: true,
        automaticPresenceSimulation: true,
      },
    });

    await plainLogin(page);

    // 1352 — the settings page's Security-keys-&-passkeys card with a
    // REAL registered passkey: the Add button runs the browser
    // ceremony (the virtual authenticator answers), the row lands
    await page.goto(`${BASE}/settings`);
    await page
      .getByRole("heading", { name: /security keys & passkeys/i })
      .waitFor({ state: "visible", timeout: 20000 });
    await page.getByTestId("passkey-empty").waitFor({ state: "visible", timeout: 20000 });
    await page.getByTestId("passkey-add").click();
    await page.getByTestId("passkey-row").waitFor({ state: "visible", timeout: 30000 });
    await page.waitForTimeout(800);
    await page
      .locator("text=Security keys & passkeys")
      .first()
      .scrollIntoViewIfNeeded();
    await page.waitForTimeout(400);
    await shot(page, "1352_settings_passkey_card_session288.png");

    // 1354 — the invoices list (the canonical set)
    await page.goto(`${BASE}/invoices`);
    await settleCards(page);
    await shot(page, "1354_invoices_canonical_set_session288.png");

    // 1355 — the GST F5 computed panel
    await page.goto(`${BASE}/reports`);
    await page.getByRole("tab", { name: /gst f5/i }).click();
    await settleCards(page);
    await shot(page, "1355_gst_f5_computed_session288.png");

    // 1356 — the trial balance
    await page.getByRole("tab", { name: /trial balance/i }).click();
    await settleCards(page);
    await shot(page, "1356_trial_balance_session288.png");

    // 1357 — the dashboard (the canonical mirror)
    await page.goto(`${BASE}/dashboard`);
    await settleCards(page);
    await shot(page, "1357_dashboard_canonical_mirror_session288.png");

    // 1358 — the banking accounts
    await page.goto(`${BASE}/banking`);
    await settleCards(page);
    await shot(page, "1358_banking_accounts_canonical_session288.png");

    // 1353 — the login page's passkey step rendered by the REAL typed
    // webauthn_required refusal: the logout leaves the passkey on, the
    // password submit answers the typed 401
    await page.getByRole("button", { name: /log\s?out/i }).click();
    await page.waitForURL(/\/login/, { timeout: 15000 });
    // normalize the login URL with an EXPLICIT redirect param — the
    // e2e spec's own lesson (the passkey finish honors it): the
    // post-ceremony landing is deterministically /settings, where the
    // removal UI the next leg drives lives (a logout fired from
    // /banking can otherwise leave ?redirect=/banking in the URL)
    await page.goto(`${BASE}/login?redirect=%2Fsettings`);
    await page.locator("input[type='email']").fill(EMAIL);
    await page.locator("input[type='password']").fill(PASSWORD);
    await page.getByRole("button", { name: /sign in/i }).click();
    await page.getByTestId("passkey-step").waitFor({ state: "visible", timeout: 30000 });
    await page.waitForTimeout(500);
    await shot(page, "1353_login_passkey_step_session288.png");

    // the header doctrine's own second half: the passkey is REMOVED
    // before the mobile shot so the plain login works for the standing
    // mobile-nav surface — the ceremony completes on the desktop
    // authenticator (the redirect param honors /settings), then the
    // password re-auth'd removal runs through the REAL UI flow
    await page.getByTestId("passkey-use").click();
    await page.waitForURL(/\/settings/, { timeout: 30000 });
    await page.getByTestId("passkey-row").waitFor({ state: "visible", timeout: 20000 });
    await page.getByTestId("passkey-row").getByRole("button", { name: "Remove" }).click();
    await page.locator("#passkey-password").fill(PASSWORD);
    await page.getByTestId("passkey-remove-confirm").click();
    await page.getByTestId("passkey-empty").waitFor({ state: "visible", timeout: 30000 });
    console.log("[capture] the per-run passkey removed (the plain login is unlocked)");
    await ctx.close();

    // ── the mobile surfaces: the passkey has been removed — the plain
    // password login lands, then the standing mobile-nav shot (the
    // session-235/237 posture, on the per-run pair)
    const mobile = await browser.newContext({
      viewport: { width: 390, height: 844 },
      isMobile: true,
      hasTouch: true,
    });
    const mpage = await mobile.newPage();
    await mpage.goto(`${BASE}/login`);
    await mpage.locator("input[type='email']").fill(EMAIL);
    await mpage.locator("input[type='password']").fill(PASSWORD);
    await mpage.getByRole("button", { name: /sign in/i }).click();
    await mpage.waitForURL(/\/dashboard/, { timeout: 30000 });
    await mpage.getByRole("button", { name: "Open navigation" }).click();
    await mpage.locator("aside").first().waitFor({ state: "visible", timeout: 20000 });
    await mpage.waitForTimeout(500);
    await shot(mpage, "1359_mobile_nav_open_session288.png");
    await mobile.close();
  } finally {
    await browser.close();
  }
  console.log("[capture] the 8 surfaces captured (session 288 / P139)");
}

main().catch((err) => {
  console.error("[capture] FAILED:", err.message);
  process.exit(1);
});
