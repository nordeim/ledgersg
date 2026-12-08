/**
 * Session-290 (P140) screenshot capture — the MFA/TOTP surfaces + the
 * standing set, through the REAL UI login path (content-based waits).
 * The sprint's own legs: the settings page's Two-factor card in the
 * ENABLED state (the enrollment + confirm walked through the REAL UI —
 * the secret read from the card, the code computed by the same
 * RFC-6238 arithmetic the e2e spec rides), and the login page's
 * totp-code step rendered by a REAL typed mfa_required refusal.
 *
 * The substrate doctrine (the session-288 pattern): the script mints a
 * FRESH per-run pair (the e2e runner's own shape — the bootstrap
 * script under it) — the confirmed device lives on the disposable user,
 * and the DISABLE teardown runs before the mobile shot so the plain
 * login works for the standing mobile-nav surface (the pair ends
 * MFA-free — no later probe hits the second-factor gate).
 *
 * Run with the dev backend (:8000) + web (:3000) up:
 *   node scripts/capture-screenshots-session290.js
 * Writes 1360-1367_*_session290.png into docs/screenshots/.
 */
const { chromium } = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const { execFileSync } = require("child_process");
const { createHmac, randomUUID } = require("crypto");
const fs = require("fs");
const path = require("path");

const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

// ── the per-run pair (the runner's own shape) ──────────────────────
const stamp = new Date().toISOString().replace(/[-:TZ.]/g, "").slice(0, 14);
const EMAIL = `e2e-${stamp}-${randomUUID().slice(0, 8)}@ledgersg.sg`;
const PASSWORD = `Pw-${randomUUID()}${randomUUID()}`.slice(0, 36);
const UEN = `${randomUUID().replace(/\D/g, "").slice(0, 9)}${"ABCDEFGHJKLMNPQRSTUVWXYZ"[Math.floor(Math.random() * 24)]}`;

// ── the RFC-6238 arithmetic (e2e/totp.ts inlined for the .js runner —
//    the vitest suite pins the module's own arithmetic to pyotp) ─────
const BASE32_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";

function base32Decode(input) {
  const clean = input.replace(/=+$/, "").toUpperCase();
  let bits = 0;
  let value = 0;
  const out = [];
  for (const char of clean) {
    const index = BASE32_ALPHABET.indexOf(char);
    if (index === -1) throw new Error(`invalid base32 character: ${char}`);
    value = (value << 5) | index;
    bits += 5;
    if (bits >= 8) {
      out.push((value >>> (bits - 8)) & 0xff);
      bits -= 8;
    }
  }
  return Buffer.from(out);
}

function totpAt(secret, counter) {
  const message = Buffer.alloc(8);
  message.writeBigUInt64BE(BigInt(counter));
  const digest = createHmac("sha1", base32Decode(secret)).update(message).digest();
  const offset = digest[digest.length - 1] & 0x0f;
  const binary =
    ((digest[offset] & 0x7f) << 24) |
    (digest[offset + 1] << 16) |
    (digest[offset + 2] << 8) |
    digest[offset + 3];
  return (binary % 1_000_000).toString().padStart(6, "0");
}

const currentCode = (secret) => totpAt(secret, Math.floor(Date.now() / 30000));
const nextStepCode = (secret) => totpAt(secret, Math.floor(Date.now() / 30000) + 1);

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
  await page.goto(`${BASE}/login?redirect=%2Fdashboard`);
  await page.locator("input[type='email']").fill(EMAIL);
  await page.locator("input[type='password']").fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });
}

async function main() {
  // ── the substrate bootstrap under the fresh pair (idempotent)
  execFileSync(
    "bash",
    [path.join(__dirname, "bootstrap_demo_substrate_session40.sh"), "http://127.0.0.1:8000"],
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
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage();

    await plainLogin(page);

    // the enrollment + the confirm through the REAL UI (the mfa spec's
    // own walk): "Enable two-factor" → the secret from the card → the
    // CURRENT timestep's code → "Confirm activation" → the reveal →
    // "I have saved my codes" → the ENABLED card
    await page.goto(`${BASE}/settings`);
    await page
      .getByRole("heading", { name: /^two-factor authentication$/i })
      .waitFor({ state: "visible", timeout: 20000 });
    await page.getByRole("button", { name: /enable two-factor/i }).click();
    const secretInput = page.locator("#mfa-secret");
    await secretInput.waitFor({ state: "visible", timeout: 30000 });
    const secret = await secretInput.inputValue();
    await page.locator("#mfa-code").fill(currentCode(secret));
    await page.getByRole("button", { name: /confirm activation/i }).click();
    const reveal = page.locator('[aria-label="the recovery-code reveal"]');
    await reveal.waitFor({ state: "visible", timeout: 30000 });
    await page.getByRole("button", { name: /i have saved my codes/i }).click();
    await page.getByText(/two-factor authentication is on/i).waitFor({
      state: "visible",
      timeout: 20000,
    });

    // 1360 — the settings page's Two-factor card in the ENABLED state
    await page.waitForTimeout(600);
    await page
      .locator("text=Two-factor authentication")
      .first()
      .scrollIntoViewIfNeeded();
    await page.waitForTimeout(400);
    await shot(page, "1360_settings_mfa_card_enabled_session290.png");

    // the canonical standing set (the session-288 order)
    await page.goto(`${BASE}/invoices`);
    await settleCards(page);
    await shot(page, "1362_invoices_canonical_set_session290.png");

    await page.goto(`${BASE}/reports`);
    await page.getByRole("tab", { name: /gst f5/i }).click();
    await settleCards(page);
    await shot(page, "1363_gst_f5_computed_session290.png");

    await page.getByRole("tab", { name: /trial balance/i }).click();
    await settleCards(page);
    await shot(page, "1364_trial_balance_session290.png");

    await page.goto(`${BASE}/dashboard`);
    await settleCards(page);
    await shot(page, "1365_dashboard_canonical_mirror_session290.png");

    await page.goto(`${BASE}/banking`);
    await settleCards(page);
    await shot(page, "1366_banking_accounts_canonical_session290.png");

    // 1361 — the login page's totp-code step rendered by the REAL typed
    // mfa_required refusal: the logout leaves the device confirmed, the
    // password submit answers the typed 401
    await page.getByRole("button", { name: /log\s?out/i }).click();
    await page.waitForURL(/\/login/, { timeout: 15000 });
    await page.goto(`${BASE}/login?redirect=%2Fdashboard`);
    await page.locator("input[type='email']").fill(EMAIL);
    await page.locator("input[type='password']").fill(PASSWORD);
    await page.getByRole("button", { name: /sign in/i }).click();
    await page.locator("#totp_code").waitFor({ state: "visible", timeout: 30000 });
    await page.waitForTimeout(500);
    await shot(page, "1361_login_totp_step_session290.png");

    // the header doctrine's own second half: the totp step completes
    // (the anti-replay-safe NEXT-step code — the mfa spec's own trick),
    // then the password re-auth'd disable runs through the REAL UI
    // flow, so the mobile leg's plain login works
    await page.locator("#totp_code").fill(nextStepCode(secret));
    await page.getByRole("button", { name: /sign in/i }).click();
    await page.waitForURL(/\/dashboard/, { timeout: 30000 });
    await page.goto(`${BASE}/settings`);
    await page
      .getByRole("heading", { name: /^two-factor authentication$/i })
      .waitFor({ state: "visible", timeout: 20000 });
    await page.getByRole("button", { name: /disable two-factor/i }).click();
    await page.locator("#mfa-password").fill(PASSWORD);
    await page.getByRole("button", { name: /confirm disable/i }).click();
    await page
      .getByRole("button", { name: /enable two-factor/i })
      .waitFor({ state: "visible", timeout: 30000 });
    console.log("[capture] the per-run device disabled (the plain login is unlocked)");
    await ctx.close();

    // ── the mobile surfaces: the device is gone — the plain password
    // login lands, then the standing mobile-nav shot
    const mobile = await browser.newContext({
      viewport: { width: 390, height: 844 },
      isMobile: true,
      hasTouch: true,
    });
    const mpage = await mobile.newPage();
    await mpage.goto(`${BASE}/login?redirect=%2Fdashboard`);
    await mpage.locator("input[type='email']").fill(EMAIL);
    await mpage.locator("input[type='password']").fill(PASSWORD);
    await mpage.getByRole("button", { name: /sign in/i }).click();
    await mpage.waitForURL(/\/dashboard/, { timeout: 30000 });
    await mpage.getByRole("button", { name: "Open navigation" }).click();
    await mpage.locator("aside").first().waitFor({ state: "visible", timeout: 20000 });
    await mpage.waitForTimeout(500);
    await shot(mpage, "1367_mobile_nav_open_session290.png");
    await mobile.close();
  } finally {
    await browser.close();
  }
  console.log("[capture] the 8 surfaces captured (session 290 / P140)");
}

main().catch((err) => {
  console.error(`[capture] FAILED: ${err.message}`);
  process.exit(1);
});
