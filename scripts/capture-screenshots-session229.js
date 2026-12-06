// Session-229 screenshot capture — the P104 surfaces.
// The A money shots: the Settings members card's Locked badge + the Unlock
// confirm dialog (the P101 lockout's operator recourse — the roster now
// carries the lock state and the can_manage_users actor can clear it);
// the C money shot: the verify-email landing's failed state with the NEW
// re-send form (the false profile affordance retired — the always-calm
// re-send lives on the page the dead link lands on); plus the standing
// set (the dashboard, the banking accounts, the mobile nav — the
// FORTY-SECOND consecutive TailwindCSS-v4 verdict). Mirrors the repo
// convention: pixel-verified captures with DOM truths asserted per
// surface (docs/screenshots/885-890).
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

// the provisioning contract (scripts/provision_p104_screenshot.py stdout)
const OWNER_EMAIL = process.env.P104_OWNER_EMAIL;
const OWNER_PASSWORD = process.env.P104_OWNER_PASSWORD;
if (!OWNER_EMAIL || !OWNER_PASSWORD) {
  console.error(
    "[capture] missing P104_OWNER_EMAIL/P104_OWNER_PASSWORD — run " +
      "scripts/provision_p104_screenshot.py first"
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

  // ── the OWNER session (the P104 throwaway org) ────────────────────
  const page = await browser.newPage();
  await login(page, OWNER_EMAIL, OWNER_PASSWORD);

  // 885 — the Settings members card: the Locked badge + the Unlock button
  await page.goto(`${BASE}/settings`);
  await page.getByText("Members").first().waitFor({ timeout: 20000 });
  const lockedBadge = page.locator("[data-testid^='locked-badge-']").first();
  await lockedBadge.waitFor({ timeout: 20000 });
  if (!/locked/i.test(await lockedBadge.innerText())) {
    throw new Error("the Locked badge did not render its text");
  }
  const unlockButton = page.locator("[data-testid^='unlock-button-']").first();
  await unlockButton.waitFor({ timeout: 20000 });
  await shot(page, "885_members_locked_badge_session229.png");

  // 886 — the Unlock confirm dialog (the honest credential-stuffing copy)
  await unlockButton.click();
  const dialog = page.getByRole("dialog");
  await dialog.waitFor({ timeout: 20000 });
  await dialog.getByText(/credential-stuffing/i).waitFor({ timeout: 20000 });
  if (!(await dialog.getByTestId("confirm-unlock").isEnabled())) {
    throw new Error("the confirm-unlock button is not enabled in the dialog");
  }
  await shot(page, "886_unlock_confirm_dialog_session229.png");
  // leave the dialog open-closed state clean for the throwaway org (the
  // unlock itself would clear the lock the badge needs — cancel instead)
  await dialog.getByRole("button", { name: /cancel/i }).click();
  await dialog.waitFor({ state: "detached", timeout: 10000 }).catch(() => {});

  // ── the C money shot (the verify-email re-send form — no session) ──
  const anon = await browser.newPage();
  // a dead token lands the page in the failed state the form lives on
  await anon.goto(`${BASE}/verify-email?token=dead-token-for-capture-012345`);
  await anon.getByRole("alert").waitFor({ timeout: 20000 });
  await anon.getByLabel(/need a fresh link/i).waitFor({ timeout: 20000 });
  // the false affordance is RETIRED (the DOM truth this capture exists for)
  if (await anon.getByText(/request one from your profile/i).count()) {
    throw new Error("the false profile affordance still renders");
  }
  // submit the re-send — the always-calm 200 copy renders verbatim
  await anon.getByLabel(/need a fresh link/i).fill(OWNER_EMAIL);
  await anon.getByRole("button", { name: /re-send verification link/i }).click();
  await anon.getByTestId("resend-sent").waitFor({ timeout: 20000 });
  const calm = await anon.getByTestId("resend-sent").innerText();
  if (!/registered and unverified/i.test(calm)) {
    throw new Error(`the calm copy did not render verbatim: ${calm}`);
  }
  await shot(anon, "887_verify_email_resend_session229.png");
  await anon.close();

  // ── the standing set (the demo org — never mutated) ────────────────
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${BASE}/login`);
  await page.waitForTimeout(500);
  await login(page, "demo@ledgersg.sg", "demo1234pass");

  // 888 — the dashboard (the standing surface)
  await page.getByText(/total outstanding|revenue|overdue/i).first()
    .waitFor({ timeout: 15000 }).catch(() => {});
  await shot(page, "888_dashboard_session229.png");

  // 889 — the banking accounts (the standing surface)
  await page.goto(`${BASE}/banking`);
  await page.getByText(/demo operating/i).first().waitFor({ timeout: 15000 });
  await shot(page, "889_banking_accounts_session229.png");

  // 890 — the mobile nav open (the FORTY-SECOND consecutive verdict)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/dashboard`);
  await page.getByRole("button", { name: /menu|navigation/i }).first().click();
  await page.getByRole("link", { name: /^Invoices$/ }).first().waitFor({ timeout: 15000 });
  await shot(page, "890_mobile_nav_open_session229.png");

  await browser.close();
  console.log("[capture] all 6 surfaces captured + DOM truths asserted");
})().catch((e) => { console.error("[capture] FAILED:", e.message); process.exit(1); });
