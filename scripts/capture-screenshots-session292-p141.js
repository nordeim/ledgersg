#!/usr/bin/env node
// P141 sprint surface capture — the login page's breach-alert
// forced-reset notice (the typed password_reset_required refusal's
// rendering on the REAL dev stack). The demo user is flagged for the
// shot and un-flagged after (the substrate doctrine — the demo pair
// ends the session un-flagged; the flag is the escalation under
// test, not a state to leave behind).
const SESSION = "292";
const NUM = 1448;
const { chromium } = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const path = require("path");
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const { execFileSync } = require("child_process");

const PSQL = "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql";
const FLAG = (on) =>
  execFileSync(PSQL, [
    "-h", "127.0.0.1", "-U", "ledgersg", "-d", "ledgersg_dev", "-tAc",
    on
      ? "UPDATE core.app_user SET password_reset_required_at = now() WHERE email='demo@ledgersg.sg';"
      : "UPDATE core.app_user SET password_reset_required_at = NULL WHERE email='demo@ledgersg.sg';",
  ], { env: { ...process.env, PGPASSWORD: "ledgersg_secret_to_change" } });

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  try {
    FLAG(true);
    await page.goto("http://localhost:3000/login", { waitUntil: "networkidle" });
    await page.getByLabel(/email/i).fill("demo@ledgersg.sg");
    await page.getByLabel(/password/i).fill("demo1234pass");
    await page.getByRole("button", { name: /sign in/i }).click();
    // the escalation notice renders (the typed refusal — never the
    // generic wrong-password). The page carries a second (empty)
    // alert container — scope to the one WITH the escalation copy.
    const notice = page.locator('[role="alert"]').filter({
      hasText: /data breach/i,
    });
    await notice.waitFor({ state: "visible", timeout: 15000 });
    const text = (await notice.textContent()) || "";
    if (!/data breach/i.test(text) || !/password reset is required/i.test(text)) {
      throw new Error(`DOM truth failed — the escalation copy is missing: ${text.slice(0, 120)}`);
    }
    const file = path.join(OUT, `${NUM}_login_forced_reset_notice_session${SESSION}.png`);
    await page.screenshot({ path: file, fullPage: false });
    console.log(`[capture] ${path.basename(file)} — the escalation notice rendered`);
  } finally {
    FLAG(false); // the substrate doctrine: the demo pair ends un-flagged
    await browser.close();
  }
  console.log("DONE — the sprint surface captured, the demo pair restored");
})();
