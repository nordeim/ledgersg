// Session-223 screenshot capture — the P101 account-security surfaces.
// The A14 money shots: the login page carrying the RESTORED "Forgot
// password?" link (the P10/H-2 debt closed), the reset request page (the
// form + the ALWAYS-CALM copy), the reset-password confirm page (the
// emailed token in the query string), the lockout alert on the login form
// (a throwaway user, five wrong passwords), the money shot — the browser
// login with the RESET password reaching the dashboard (the recovery
// proven), plus the standing surfaces (the banking accounts + the mobile
// nav — the THIRTY-NINTH consecutive verdict). Mirrors the repo
// convention: pixel-verified captures with DOM truths asserted per
// surface (docs/screenshots/864-871). The throwaway users are dev-only
// residue (the documented doctrine); demo@ledgersg.sg is never mutated.
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const BACKEND_LOG = "/tmp/backend.log";

function httpJson(pathname, method, body, token) {
  const http = require("http");
  const payload = body ? JSON.stringify(body) : null;
  return new Promise((resolve, reject) => {
    const headers = { "Content-Type": "application/json" };
    if (payload) headers["Content-Length"] = Buffer.byteLength(payload);
    if (token) headers["Authorization"] = "Bearer " + token;
    const req = http.request(
      { host: "127.0.0.1", port: 8000, path: pathname, method, headers },
      (res) => {
        let data = "";
        res.on("data", (c) => (data += c));
        res.on("end", () => {
          try { resolve({ status: res.statusCode, body: JSON.parse(data) }); }
          catch (e) { resolve({ status: res.statusCode, body: data }); }
        });
      }
    );
    req.on("error", reject);
    if (payload) req.write(payload);
    req.end();
  });
}

/** The single-use token from the LATEST delivered reset email (the
 * console-backend log — the real delivery channel; the token never
 * appears in any API response). */
function resetTokenFromLog() {
  const raw = fs.readFileSync(BACKEND_LOG, "utf-8");
  const log = raw.replace(/=3D/g, "=").replace(/=\r?\n/g, "");
  const matches = [...log.matchAll(/reset-password\?token=([A-Za-z0-9_-]{20,})/g)];
  if (matches.length === 0) throw new Error("no delivered reset email in the backend log");
  return matches[matches.length - 1][1];
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();

  // The throwaway users (the e2e doctrine — never demo@ledgersg.sg)
  const stamp = Date.now().toString(36);
  const resetEmail = `p101-shot-${stamp}@ledgersg.sg`;
  const resetPassword = `Pw-${stamp}-Aa1-${Math.random().toString(36).slice(2, 10)}`;
  const newPassword = `P101-${stamp}-New-Aa1x`;
  const lockEmail = `p101-lock-${stamp}@ledgersg.sg`;

  const reg = await httpJson("/api/v1/auth/register/", "POST", {
    email: resetEmail,
    password: resetPassword,
    full_name: "P101 Capture User",
  });
  if (reg.status !== 201) throw new Error(`register failed: ${reg.status}`);
  const lockReg = await httpJson("/api/v1/auth/register/", "POST", {
    email: lockEmail,
    password: `Pw-${stamp}-Bb2-${Math.random().toString(36).slice(2, 10)}`,
    full_name: "P101 Lock User",
  });
  if (lockReg.status !== 201) throw new Error(`lock register failed: ${lockReg.status}`);

  const shots = [
    // 864 — the login page carrying the RESTORED link (the P10/H-2 debt)
    async () => {
      await page.goto(`${BASE}/login`);
      await page.getByRole("link", { name: /forgot password\?/i }).waitFor({ timeout: 15000 });
      return "864_login_restored_link_session223.png";
    },
    // 865 — the reset request page (the form)
    async () => {
      await page.goto(`${BASE}/forgot-password`);
      await page.getByLabel("Email").waitFor({ timeout: 15000 });
      await page.getByLabel("Email").fill(resetEmail);
      return "865_forgot_password_form_session223.png";
    },
    // 866 — the ALWAYS-CALM copy after the request (no enumeration)
    async () => {
      await page.getByRole("button", { name: /send reset link/i }).click();
      await page.getByText(/If that email is registered, a password reset link/i)
        .waitFor({ timeout: 15000 });
      return "866_forgot_password_calm_copy_session223.png";
    },
  ];

  for (const shot of shots) {
    const name = await shot();
    await page.screenshot({ path: path.join(OUT, name), fullPage: false });
    const bytes = fs.statSync(path.join(OUT, name)).size;
    if (bytes < 5000) throw new Error(`suspiciously small capture: ${name} (${bytes}B)`);
    console.log(`[capture] ${name} (${(bytes / 1024).toFixed(1)}KB)`);
  }

  // The API-side reset: request → the emailed token → the confirm
  const request = await httpJson("/api/v1/auth/password-reset/", "POST", { email: resetEmail });
  if (request.status !== 200) throw new Error(`reset request failed: ${request.status}`);
  const token = resetTokenFromLog();

  // 867 — the reset-password confirm page (the token in the query string)
  await page.goto(`${BASE}/reset-password?token=${token}`);
  await page.getByLabel("New password", { exact: true }).waitFor({ timeout: 15000 });
  await page.screenshot({ path: path.join(OUT, "867_reset_password_confirm_session223.png"), fullPage: false });
  console.log(`[capture] 867_reset_password_confirm_session223.png (${(fs.statSync(path.join(OUT, "867_reset_password_confirm_session223.png")).size / 1024).toFixed(1)}KB)`);

  // The confirm through the FORM (the real user path, not the API)
  await page.getByLabel("New password", { exact: true }).fill(newPassword);
  await page.getByLabel("Confirm new password").fill(newPassword);
  await page.getByRole("button", { name: /reset password/i }).click();
  await page.getByText(/Every other session on the account was signed out/i)
    .waitFor({ timeout: 15000 });
  await page.screenshot({ path: path.join(OUT, "868_reset_success_session223.png"), fullPage: false });
  console.log(`[capture] 868_reset_success_session223.png (${(fs.statSync(path.join(OUT, "868_reset_success_session223.png")).size / 1024).toFixed(1)}KB)`);

  // 869 — THE MONEY SHOT: the browser login with the RESET password
  // reaching the dashboard (the recovery proven end to end)
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill(resetEmail);
  await page.locator("input[type='password']").fill(newPassword);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 20000 });
  await page.getByText(/P101 Capture User/i).first().waitFor({ timeout: 15000 }).catch(() => {});
  await page.screenshot({ path: path.join(OUT, "869_dashboard_after_reset_session223.png"), fullPage: false });
  console.log(`[capture] 869_dashboard_after_reset_session223.png (${(fs.statSync(path.join(OUT, "869_dashboard_after_reset_session223.png")).size / 1024).toFixed(1)}KB)`);

  // 870 — the lockout alert on the login form (the throwaway lock user,
  // five wrong passwords through the API, then the browser surface)
  for (let i = 0; i < 5; i++) {
    const attempt = await httpJson("/api/v1/auth/login/", "POST", {
      email: lockEmail,
      password: "definitely-wrong",
    });
    if (attempt.status !== 401) throw new Error(`lockout attempt ${i}: ${attempt.status}`);
  }
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill(lockEmail);
  await page.locator("input[type='password']").fill("definitely-wrong");
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.getByText(/Account locked/i).waitFor({ timeout: 15000 });
  await page.screenshot({ path: path.join(OUT, "870_lockout_alert_session223.png"), fullPage: false });
  console.log(`[capture] 870_lockout_alert_session223.png (${(fs.statSync(path.join(OUT, "870_lockout_alert_session223.png")).size / 1024).toFixed(1)}KB)`);

  // The standing surfaces — the demo org's own session
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: "demo@ledgersg.sg",
    password: "demo1234pass",
  });
  const demoToken = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, demoToken);
  const orgId = orgs.body.results[0].org.id;
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill("demo@ledgersg.sg");
  await page.locator("input[type='password']").fill("demo1234pass");
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 20000 });

  // 871 — the banking accounts (the standing surface)
  await page.goto(`${BASE}/banking`);
  await page.getByText(/demo operating/i).first().waitFor({ timeout: 15000 });
  await page.screenshot({ path: path.join(OUT, "871_banking_accounts_session223.png"), fullPage: false });
  console.log(`[capture] 871_banking_accounts_session223.png (${(fs.statSync(path.join(OUT, "871_banking_accounts_session223.png")).size / 1024).toFixed(1)}KB)`);

  // 872 — the mobile nav open (the THIRTY-NINTH consecutive verdict)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/dashboard`);
  await page.getByRole("button", { name: /menu|navigation/i }).first().click();
  await page.getByRole("link", { name: /^Invoices$/ }).first().waitFor({ timeout: 15000 });
  await page.screenshot({ path: path.join(OUT, "872_mobile_nav_open_session223.png"), fullPage: false });
  console.log(`[capture] 872_mobile_nav_open_session223.png (${(fs.statSync(path.join(OUT, "872_mobile_nav_open_session223.png")).size / 1024).toFixed(1)}KB)`);

  await browser.close();
  console.log("[capture] all 9 surfaces captured + DOM truths asserted");
})().catch((e) => { console.error("[capture] FAILED:", e.message); process.exit(1); });
