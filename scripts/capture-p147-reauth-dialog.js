#!/usr/bin/env node
// P147 session-304 sprint surface: the enroll re-auth dialog — the
// mfa-card's password field before the enrollment begins (the stolen-
// token arming closed). Login as the demo user, open /settings, capture
// the Two-factor card's re-auth state.
const path = require("path");
const { chromium } = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const FILE = path.join(OUT, "1544_mfa_reauth_dialog_session304.png");
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.on("pageerror", (e) => { console.error("[reauth-capture] page error:", e.message); });

  await page.goto(`${BASE}/login`);
  await page.getByLabel(/email/i).fill(EMAIL);
  await page.getByLabel(/password/i).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  await page.getByRole("link", { name: /^Settings$/ }).click();
  await page.waitForURL(/\/settings\/?$/, { timeout: 20000 });

  // the P147 re-auth field is on the Two-factor card (MFA is off for
  // the demo user — the off-state branch renders the password + the
  // guarded begin button)
  const field = page.locator("#mfa-enroll-password");
  await field.waitFor({ timeout: 20000 });
  const beginButton = page.getByRole("button", { name: /enable two-factor/i });
  const disabledBefore = await beginButton.isDisabled();
  await field.fill(PASSWORD);
  const disabledAfter = await beginButton.isDisabled();

  await page.screenshot({ path: FILE, fullPage: true });
  console.log(
    `[reauth-capture] ${path.basename(FILE)} — the button guard: ` +
      `${disabledBefore ? "disabled-before ✓" : "ENABLED-BEFORE ✗"} / ` +
      `${disabledAfter ? "still-disabled ✗" : "enabled-after-typing ✓"}`
  );
  await browser.close();
})().catch((e) => { console.error("[reauth-capture] FAILED:", e.message); process.exit(1); });
