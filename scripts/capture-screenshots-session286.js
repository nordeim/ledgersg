/**
 * Session-286 (P137/P138) screenshot capture — the step-up surfaces +
 * the standing set, through the real UI login path (content-based
 * waits). The sprint's own legs: the step-up prompt rendered by a REAL
 * typed-403 refusal (the demo user is MFA-enabled first through the
 * real API enrollment ceremony — the P136 flow — then the audit-log
 * export click answers the typed 403 and the prompt renders), the
 * settings page (the new Export CSV affordance on the audit trail
 * card), and the standing surfaces. The demo substrate is RESTORED at
 * the end (the MFA deactivation — the password re-auth) so the e2e
 * suite's plain login keeps working; the restore runs on every exit
 * path (the ceremony and the capture live inside one try/finally).
 *
 * Run with the dev backend (:8000) + web (:3000) up:
 *   node scripts/capture-screenshots-session286.js
 * Writes 1344-1351_*_session286.png into docs/screenshots/.
 */
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const API = "http://127.0.0.1:8000";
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

/** The RFC-6238 arithmetic (the 6-digit, 30-second step, sha1) at an
 * arbitrary counter — the same pyotp does server-side; the codes are
 * real, derived from the secret the API shows exactly once. */
function totpAt(base32Secret, counter) {
  const crypto = require("crypto");
  const alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  let bits = "";
  for (const c of base32Secret.replace(/=+$/, "")) {
    const idx = alpha.indexOf(c);
    if (idx < 0) continue;
    bits += idx.toString(2).padStart(5, "0");
  }
  const key = Buffer.from((bits.match(/.{8}/g) || []).map((b) => parseInt(b, 2)));
  const buf = Buffer.alloc(8);
  buf.writeUInt32BE(Math.floor(counter / 2 ** 32), 0);
  buf.writeUInt32BE(counter % 2 ** 32, 4);
  const hmac = crypto.createHmac("sha1", key).update(buf).digest();
  const offset = hmac[hmac.length - 1] & 0x0f;
  const bin =
    ((hmac[offset] & 0x7f) << 24) |
    (hmac[offset + 1] << 16) |
    (hmac[offset + 2] << 8) |
    hmac[offset + 3];
  return String(bin % 1_000_000).padStart(6, "0");
}

function totpNow(base32Secret) {
  return totpAt(base32Secret, Math.floor(Date.now() / 1000 / 30));
}

/** A code from the NEXT timestep, plus the ms until that boundary: the
 * anti-replay doctrine (a code the confirm ceremony just consumed is
 * spent — the login needs a fresh step's code; fill AFTER the boundary
 * so the code is current when submitted). */
function totpNextStep(base32Secret) {
  const msToBoundary = 30000 - (Date.now() % 30000);
  const nextCounter = Math.floor(Date.now() / 1000 / 30) + 1;
  return { code: totpAt(base32Secret, nextCounter), msToBoundary };
}

async function apiLogin() {
  const resp = await fetch(`${API}/api/v1/auth/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: EMAIL, password: PASSWORD }),
  });
  const body = await resp.json();
  if (!body.tokens) throw new Error(`api login failed: ${JSON.stringify(body).slice(0, 200)}`);
  return body.tokens.access;
}

/** The second-factor UI login: the plain submit reveals the code step
 * (the typed mfa_required branch), then the next-step code rides the
 * resubmit (the anti-replay-aware timing). */
async function mfaLogin(page) {
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill(EMAIL);
  await page.locator("input[type='password']").fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.locator("#totp_code").waitFor({ state: "visible", timeout: 20000 });
  const next = totpNextStep(globalThis.__ceremonySecret);
  await page.waitForTimeout(next.msToBoundary + 400);
  await page.locator("#totp_code").fill(totpNow(globalThis.__ceremonySecret));
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });
}

async function settleCards(page) {
  await page.locator("main").first().waitFor({ state: "visible", timeout: 20000 });
  await page.waitForTimeout(700);
}

async function main() {
  const browser = await chromium.launch();
  try {
    // ── the P136 ceremony: enable MFA on the demo user (the real API
    // path) — the secret is kept in scope for the whole capture run.
    const token = await apiLogin();
    const auth = {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    };
    const begin = await fetch(`${API}/api/v1/auth/mfa/`, { method: "POST", headers: auth });
    const beginBody = await begin.json();
    if (beginBody?.error?.code === "mfa_already_enabled") {
      throw new Error(
        "the demo user is already MFA-enabled — deactivate first (the script owns the whole ceremony)"
      );
    }
    const secret = beginBody.secret;
    globalThis.__ceremonySecret = secret;
    const confirm = await fetch(`${API}/api/v1/auth/mfa/confirm/`, {
      method: "POST",
      headers: auth,
      body: JSON.stringify({ code: totpNow(secret) }),
    });
    const confirmBody = await confirm.json();
    if (!confirmBody.recovery_codes) {
      throw new Error(
        `the enrollment confirm failed: ${JSON.stringify(confirmBody).slice(0, 200)}`
      );
    }
    console.log(
      "[capture] the demo user is MFA-enabled (the ceremony ran; substrate restored at the end)"
    );

    // ── the desktop surfaces
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage();
    await mfaLogin(page);

    // 1344 — the settings page (the audit trail card's new Export CSV
    // affordance + the standing MFA card in its ENABLED state)
    await page.goto(`${BASE}/settings`);
    await page.locator("text=Audit trail").first().waitFor({ state: "visible", timeout: 20000 });
    await settleCards(page);
    await shot(page, "1344_settings_export_affordance_session286.png");

    // 1345 — the step-up prompt rendered by the REAL typed-403
    // refusal: the export click on an MFA-enabled actor without a
    // fresh window
    await page.getByRole("button", { name: /export csv/i }).click();
    await page
      .locator('[data-testid="step-up-prompt"]')
      .first()
      .waitFor({ state: "visible", timeout: 20000 });
    await page.waitForTimeout(500);
    await shot(page, "1345_step_up_prompt_session286.png");

    // 1346 — the invoices list (the canonical set)
    await page.goto(`${BASE}/invoices`);
    await settleCards(page);
    await shot(page, "1346_invoices_canonical_set_session286.png");

    // 1347 — the GST F5 computed panel
    await page.goto(`${BASE}/reports`);
    await page.getByRole("tab", { name: /gst f5/i }).click();
    await settleCards(page);
    await shot(page, "1347_gst_f5_computed_session286.png");

    // 1348 — the trial balance
    await page.getByRole("tab", { name: /trial balance/i }).click();
    await settleCards(page);
    await shot(page, "1348_trial_balance_session286.png");

    // 1349 — the dashboard (the canonical mirror)
    await page.goto(`${BASE}/dashboard`);
    await settleCards(page);
    await shot(page, "1349_dashboard_canonical_mirror_session286.png");

    // 1350 — the banking accounts
    await page.goto(`${BASE}/banking`);
    await settleCards(page);
    await shot(page, "1350_banking_accounts_canonical_session286.png");
    await ctx.close();

    // 1351 — the mobile nav open (the standing TailwindCSS-v4 probe):
    // a fresh mobile context walks the same second-factor login
    const mobile = await browser.newContext({
      viewport: { width: 390, height: 844 },
      isMobile: true,
      hasTouch: true,
    });
    const mpage = await mobile.newPage();
    await mfaLogin(mpage);
    await mpage.getByRole("button", { name: "Open navigation" }).click();
    await mpage.locator("aside").first().waitFor({ state: "visible", timeout: 20000 });
    await mpage.waitForTimeout(500);
    await shot(mpage, "1351_mobile_nav_open_session286.png");
    await mobile.close();
  } finally {
    // ── the substrate restore: MFA OFF again (the password re-auth —
    // the standing demo login for the e2e suite stays plain)
    try {
      // the restore login carries the second factor (the ceremony's
      // device is still live at this point — the deactivation below is
      // what retires it; the current-step code is fresh by now)
      const code = globalThis.__ceremonySecret ? totpNow(globalThis.__ceremonySecret) : null;
      const restoreToken = await (async () => {
        const resp = await fetch(`${API}/api/v1/auth/login/`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email: EMAIL, password: PASSWORD, ...(code ? { totp_code: code } : {}) }),
        });
        const body = await resp.json();
        return body.tokens ? body.tokens.access : null;
      })();
      if (restoreToken) {
        const deactivate = await fetch(`${API}/api/v1/auth/mfa/deactivate/`, {
          method: "POST",
          headers: {
            Authorization: `Bearer ${restoreToken}`,
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ password: PASSWORD }),
        });
        const deactBody = await deactivate.json().catch(() => null);
        console.log(
          "[capture] the demo substrate restored (MFA deactivated):",
          deactBody?.message ?? deactBody?.error?.code ?? "?"
        );
      } else {
        console.log(
          "[capture] WARNING: the restore login failed — the demo user may still be MFA-enabled (deactivate manually)"
        );
      }
    } catch (err) {
      console.error("[capture] the restore failed:", err.message);
    }
    await browser.close();
  }
  console.log("[capture] the 8 surfaces captured (session 286 / P137+P138)");
}

main().catch((err) => {
  console.error("[capture] FAILED:", err.message);
  process.exit(1);
});
