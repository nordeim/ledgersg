#!/usr/bin/env node
// P143 sprint surface capture — the forced-reset escalation copy on the
// login page (the P143 forced-reset e2e journey's refusal state — the
// P141's 1448 precedent: the demo user FLAGGED for the shot and restored
// after; the correct password + the flagged account renders the typed
// escalation copy, never the generic wrong-password mask).
// The flag is set + cleared through SQL on the dev DB (the operator
// recourse shape); no breach corpus is armed for this capture.
const { execSync } = require("child_process");
const { chromium } = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const path = require("path");
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const PSQL = "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql";
const NUM = 1480;
const SESSION = "296";

const sql = (stmt) =>
  execFileSyncSafe(stmt);

function execFileSyncSafe(stmt) {
  const { execSync } = require("child_process");
  return execSync(
    `${PSQL} -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tA -c ${JSON.stringify(stmt)}`,
    { env: { ...process.env, PGPASSWORD: "ledgersg_secret_to_change" }, encoding: "utf8" }
  );
}

(async () => {
  // flag the demo user (the P141 escalation's own state)
  sql("UPDATE core.app_user SET password_reset_required_at = now() WHERE email = 'demo@ledgersg.sg';");
  console.log("[capture] the demo user flagged (password_reset_required_at set)");
  try {
    const browser = await chromium.launch();
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto("http://localhost:3000/login", { waitUntil: "networkidle" });
    await page.getByLabel(/email/i).fill("demo@ledgersg.sg");
    await page.locator("input[type='password']").fill("demo1234pass");
    await page.getByRole("button", { name: /^sign in$/i }).click();
    // the escalation copy renders verbatim — the typed refusal's own
    // actionable notice (never masked as the generic wrong-password)
    const copy = page.getByText(/your email address appeared in a known data breach/i);
    await copy.waitFor({ state: "visible", timeout: 15000 });
    if (!(await page.getByRole("link", { name: /forgot password\?/i }).isVisible())) {
      throw new Error("DOM truth failed — the Forgot password link is missing beside the escalation copy");
    }
    // the URL stays on the login page (the refusal is terminal for the form)
    if (!/\/login/.test(page.url())) {
      throw new Error("DOM truth failed — the page navigated away from /login");
    }
    const file = path.join(OUT, `${NUM}_login_forced_reset_escalation_session${SESSION}.png`);
    await page.screenshot({ path: file, fullPage: false });
    console.log(`[capture] ${path.basename(file)} — the escalation copy rendered (the correct password, the flagged account)`);
    await browser.close();
  } finally {
    // the restore — the demo user un-flagged (the state the substrate expects)
    sql("UPDATE core.app_user SET password_reset_required_at = NULL, failed_login_attempts = 0, locked_until = NULL WHERE email = 'demo@ledgersg.sg';");
    console.log("[capture] the demo user restored (the flag cleared, the lockout counter reset)");
  }
  console.log("DONE — the sprint surface captured (state restored)");
})();
