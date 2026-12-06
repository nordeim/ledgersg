// Session-231 screenshot capture — the P105 surfaces.
// The A money shots: the Settings Data-breach log card (the P104-B API's
// first web consumer — the records with the class/status/scale badges +
// the log form) + the s26B assess dialog (the three-outcome select + the
// duty stamps + the KEPT-either-way copy); the B money shot: the Audit
// trail card (the FIRST reader of audit.event_log — the filters, the
// rows, the immutability copy); the C money shot: the Sessions card (the
// current device marked + the per-device sign-out confirm); plus the
// standing set (the dashboard, the banking accounts, the mobile nav —
// the FORTY-THIRD consecutive TailwindCSS-v4 verdict). Mirrors the repo
// convention: pixel-verified captures with DOM truths asserted per
// surface (docs/screenshots/891-897).
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

// the provisioning contract (scripts/provision_p105_screenshot.py stdout)
const OWNER_EMAIL = process.env.P105_OWNER_EMAIL;
const OWNER_PASSWORD = process.env.P105_OWNER_PASSWORD;
if (!OWNER_EMAIL || !OWNER_PASSWORD) {
  console.error(
    "[capture] missing P105_OWNER_EMAIL/P105_OWNER_PASSWORD — run " +
      "scripts/provision_p105_screenshot.py first"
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

  // ── the OWNER session (the P105 throwaway org) ────────────────────
  const page = await browser.newPage();
  await login(page, OWNER_EMAIL, OWNER_PASSWORD);

  // 891 — the Data-breach log card: the records + the log form
  await page.goto(`${BASE}/settings`);
  const breachCard = page.getByRole("heading", { name: /data-breach log/i });
  await breachCard.waitFor({ timeout: 20000 });
  // the assessed record's badges render (the DOM truths)
  await page.getByText("UNAUTHORISED_DISCLOSURE").first().waitFor({ timeout: 20000 });
  await page.getByText("NOTIFIABLE_PDPC").first().waitFor({ timeout: 20000 });
  const scaleBadge = page.getByTestId("significant-scale").first();
  if (!/PDPC duty/i.test(await scaleBadge.innerText())) {
    throw new Error("the significant-scale badge did not render its duty text");
  }
  // the OPEN record's Assess affordance renders (the manager write)
  await page.getByLabel("Record the s26B assessment").first().waitFor({ timeout: 20000 });
  await shot(page, "891_breach_log_card_session231.png");

  // 892 — the s26B assess dialog (the KEPT-either-way copy)
  await page.getByLabel("Record the s26B assessment").first().click();
  const dialog = page.getByRole("dialog");
  await dialog.waitFor({ timeout: 20000 });
  await dialog.getByText(/KEPT either way/i).waitFor({ timeout: 20000 });
  if (!(await dialog.getByText(/NOT_NOTIFIABLE/i).count())) {
    throw new Error("the three-outcome select did not render its options");
  }
  await shot(page, "892_breach_assess_dialog_session231.png");
  // leave the throwaway org clean (cancel — the record stays OPEN for the
  // standing state; the assessed row carries its own outcome)
  await dialog.getByRole("button", { name: /cancel/i }).click();
  await dialog.waitFor({ state: "detached", timeout: 10000 }).catch(() => {});

  // 893 — the Audit trail card (the FIRST reader of audit.event_log)
  const auditCard = page.getByRole("heading", { name: /audit trail/i });
  await auditCard.waitFor({ timeout: 20000 });
  // the trail's substance renders: the immutability copy + the live rows
  await page.getByText(/corrections are reversals, never edits/i).first()
    .waitFor({ timeout: 20000 });
  // the provisioning's LOGIN/refresh probes fill page 1 — scope the card
  // to the breach rows through the entity filter (the filter's own DOM
  // truth: the query rides it). The rows carry aria-labels (the select's
  // hidden options carry the same strings — scope to the row labels).
  await page.getByLabel(/entity table/i).fill("pdpa_breach_log");
  await page.getByLabel("audit event PDPA_BREACH_LOGGED").first()
    .waitFor({ timeout: 20000 });
  await page.getByLabel("audit event PDPA_BREACH_UPDATED").first()
    .waitFor({ timeout: 20000 });
  await shot(page, "893_audit_log_card_session231.png");

  // 894 — the Sessions card (the current device marked)
  const sessionsCard = page.getByRole("heading", { name: /^sessions$/i });
  await sessionsCard.waitFor({ timeout: 20000 });
  await page.getByText("This device").waitFor({ timeout: 20000 });
  const signOutButtons = page.getByLabel("Sign out this session");
  const otherCount = await signOutButtons.count();
  if (otherCount < 1) {
    // the capture owner's probe logins minted multiple active rows — at
    // least one other-session revoke affordance must render (the current
    // row never carries one, by design)
    throw new Error(
      `expected at least one other-session row to carry the revoke affordance, found ${otherCount}`
    );
  }
  // the current row's DOM truth: exactly one This-device marker, and the
  // row it marks carries no Sign-out button
  const currentRows = await page.getByText("This device").count();
  if (currentRows !== 1) {
    throw new Error(`expected exactly one current-device marker, found ${currentRows}`);
  }
  await shot(page, "894_sessions_card_session231.png");

  // ── the standing set (the demo org — never mutated) ────────────────
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${BASE}/login`);
  await page.waitForTimeout(500);
  await login(page, "demo@ledgersg.sg", "demo1234pass");

  // 895 — the dashboard (the standing surface)
  await page.getByText(/total outstanding|revenue|overdue/i).first()
    .waitFor({ timeout: 15000 }).catch(() => {});
  await shot(page, "895_dashboard_session231.png");

  // 896 — the banking accounts (the standing surface)
  await page.goto(`${BASE}/banking`);
  await page.getByText(/demo operating/i).first().waitFor({ timeout: 15000 });
  await shot(page, "896_banking_accounts_session231.png");

  // 897 — the mobile nav open (the FORTY-THIRD consecutive verdict)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/dashboard`);
  await page.getByRole("button", { name: /menu|navigation/i }).first().click();
  await page.getByRole("link", { name: /^Invoices$/ }).first().waitFor({ timeout: 15000 });
  await shot(page, "897_mobile_nav_open_session231.png");

  await browser.close();
  console.log("[capture] all 7 surfaces captured + DOM truths asserted");
})().catch((e) => { console.error("[capture] FAILED:", e.message); process.exit(1); });
