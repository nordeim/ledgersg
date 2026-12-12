import { test, expect } from "@playwright/test";
import * as fs from "fs";
import { randomUUID } from "node:crypto";

/**
 * LEDGERSG ACCOUNT-SECURITY TESTS (P101/A14)
 *
 * The independent audit's A14 finding — no password-reset, no
 * email-verification, no account-lockout — remediated and proven LIVE:
 *
 * - the always-calm reset request (the login page's "Forgot password?"
 *   link → the request form → the calm copy, identical for a stranger)
 * - the full reset journey on a THROWAWAY registered user (never the
 *   per-run credentials — the suite's other specs keep their password):
 *   request via the API → the token read from the delivered email (the
 *   dev-server console log — the real channel) → the confirm → the
 *   browser login with the NEW password (the money shot) → the old
 *   password refused → the replayed token refused
 * - the verify-email journey: registration's email → the token from the
 *   log → the confirm → /me carries email_verified true
 * - the lockout journey: a fresh throwaway user, five wrong passwords →
 *   the account_locked alert on the login page
 *
 * Repo e2e rule (the p10/bcrs doctrine): no financial rows are written;
 * the auth endpoints ARE the surfaces under test; the throwaway users
 * remain as documented dev-only residue (the per-run-user doctrine).
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");

/** The console EmailBackend's delivery channel: the dev server's stdout
 * log (the canonical daemonize location — /tmp/backend.log). The tokens
 * are read from the REAL delivered emails, never from any API response. */
const backendLog = process.env.E2E_BACKEND_LOG ?? "/tmp/backend.log";

const NEW_PASSWORD = `P101-${randomUUID().slice(0, 12)}x`;

/** Normalise the console backend's quoted-printable MIME ("=" is encoded
 * "=3D"; long lines carry soft breaks "=\n") — the token alphabet carries
 * no "=", so the normalisation cannot corrupt it. */
function readBackendLog(): string {
  const raw = fs.readFileSync(backendLog, "utf-8");
  return raw.replace(/=3D/g, "=").replace(/=\r?\n/g, "");
}

/** The single-use token from the LATEST delivered email of the given
 * link shape for the address. */
function tokenFromLog(linkShape: string): string {
  const log = readBackendLog();
  const shape = linkShape.replace(/[?]/g, (m) => `\\${m}`);
  const matches = [
    ...log.matchAll(new RegExp(`${shape}\\?token=([A-Za-z0-9_-]{20,})`, "g")),
  ];
  test.expect(
    matches.length,
    `no delivered ${linkShape} email in ${backendLog}`
  ).toBeGreaterThan(0);
  return matches[matches.length - 1][1];
}

async function registerThrowaway(
  opts: { verify?: boolean } = {}
): Promise<{ email: string; password: string }> {
  const email = `p101-${randomUUID().slice(0, 8)}@ledgersg.sg`;
  const password = `Pw-${randomUUID()}${randomUUID()}`.slice(0, 36);
  const response = await fetch(`${apiUrl}/api/v1/auth/register/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      email,
      password,
      full_name: "P101 E2E Throwaway",
    }),
  });
  test.expect(response.ok).toBeTruthy();
  // P197 (the verified-email gates): the login ceremony is verified-gated
  // — the throwaway confirms the emailed link right after the register
  // (the single-use token from the real delivery channel), so the
  // journeys' logins answer the password verdict, never the gate.
  if (opts.verify !== false) {
    const token = tokenFromLog("verify-email");
    const confirm = await fetch(`${apiUrl}/api/v1/auth/verify-email/confirm/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token }),
    });
    test.expect(confirm.ok).toBeTruthy();
  }
  return { email, password };
}

test.describe("Account security (P101/A14)", () => {
  test("the login page carries the restored Forgot password? link", async ({ page }) => {
    await page.goto("/login");
    const link = page.getByRole("link", { name: /forgot password\?/i });
    await expect(link).toBeVisible();
    // trailingSlash: true (next.config) — the rendered href is canonical
    await expect(link).toHaveAttribute("href", "/forgot-password/");
  });

  test("the request page renders the email form and the always-calm copy", async ({ page }) => {
    await page.goto("/forgot-password");
    // the form's own affordances (the card description is a paragraph, not
    // a heading role — the labelled field + the CTA are the form's truth)
    await expect(page.getByLabel("Email")).toBeVisible();
    await expect(
      page.getByRole("button", { name: /send reset link/i })
    ).toBeVisible();
    await page.getByLabel("Email").fill("stranger-not-registered@ledgersg.sg");
    await page.getByRole("button", { name: /send reset link/i }).click();
    // the calm copy — identical for an unregistered address (no enumeration)
    await expect(
      page.getByText(/If that email is registered, a password reset link/i)
    ).toBeVisible({ timeout: 15000 });
  });

  test("the full reset journey: email token → new password → the browser login", async ({ page }) => {
    const { email } = await registerThrowaway();
    const oldPasswordResponse = await page.request.post(`${apiUrl}/api/v1/auth/login/`, {
      data: { email, password: "definitely-not-the-right-one" },
    });
    test.expect(oldPasswordResponse.status()).toBe(401);

    // the request → the delivered email → the raw token (log-only channel)
    const request = await page.request.post(`${apiUrl}/api/v1/auth/password-reset/`, {
      data: { email },
    });
    test.expect(request.ok()).toBeTruthy();
    const token = tokenFromLog("reset-password");

    // the confirm → the password is changed
    const confirm = await page.request.post(
      `${apiUrl}/api/v1/auth/password-reset/confirm/`,
      { data: { token, new_password: NEW_PASSWORD } }
    );
    test.expect(confirm.ok()).toBeTruthy();

    // the money shot: the browser login with the NEW password
    await page.goto("/login");
    await page.locator("input[type='email']").fill(email);
    await page.locator("input[type='password']").fill(NEW_PASSWORD);
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });

    // the old password is refused (the login form surfaces the error)
    await page.goto("/login");
    await page.locator("input[type='email']").fill(email);
    await page.locator("input[type='password']").fill("definitely-not-the-right-one");
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(
      page.locator("[role='alert'], .text-alert, [data-testid='login-error']").first()
    ).toBeVisible({ timeout: 15000 });
  });

  test("a replayed reset token is refused (single-use)", async ({ page }) => {
    const { email } = await registerThrowaway();
    await page.request.post(`${apiUrl}/api/v1/auth/password-reset/`, {
      data: { email },
    });
    const token = tokenFromLog("reset-password");
    const first = await page.request.post(
      `${apiUrl}/api/v1/auth/password-reset/confirm/`,
      { data: { token, new_password: NEW_PASSWORD } }
    );
    test.expect(first.ok()).toBeTruthy();
    const replay = await page.request.post(
      `${apiUrl}/api/v1/auth/password-reset/confirm/`,
      { data: { token, new_password: `Other-${randomUUID().slice(0, 10)}` } }
    );
    test.expect(replay.status()).toBe(400);
    const body = (await replay.json()) as { error: { code: string } };
    test.expect(body.error.code).toBe("token_used");
  });

  test("a fresh request supersedes the previous token (one live per user)", async ({ page }) => {
    const { email } = await registerThrowaway();
    await page.request.post(`${apiUrl}/api/v1/auth/password-reset/`, {
      data: { email },
    });
    const firstToken = tokenFromLog("reset-password");
    await page.request.post(`${apiUrl}/api/v1/auth/password-reset/`, {
      data: { email },
    });
    const secondToken = tokenFromLog("reset-password");
    test.expect(firstToken).not.toBe(secondToken);
    const stale = await page.request.post(
      `${apiUrl}/api/v1/auth/password-reset/confirm/`,
      { data: { token: firstToken, new_password: NEW_PASSWORD } }
    );
    test.expect(stale.status()).toBe(400);
    const live = await page.request.post(
      `${apiUrl}/api/v1/auth/password-reset/confirm/`,
      { data: { token: secondToken, new_password: NEW_PASSWORD } }
    );
    test.expect(live.ok()).toBeTruthy();
  });

  test("the verify-email journey: the registration email → the confirm → the flag", async ({ page }) => {
    // P197: this journey owns the UNVERIFIED register→verify→login
    // doctrine — the throwaway opts OUT of the helper's auto-verify (the
    // register-time single-use token is the journey's own subject; the
    // other journeys' throwaways pre-verify because the login ceremony
    // is verified-gated now).
    const { email, password } = await registerThrowaway({ verify: false });
    const token = tokenFromLog("verify-email");

    const confirm = await page.request.post(
      `${apiUrl}/api/v1/auth/verify-email/confirm/`,
      { data: { token } }
    );
    test.expect(confirm.ok()).toBeTruthy();

    // the soft-flag contract surfaces on the user object
    const login = await page.request.post(`${apiUrl}/api/v1/auth/login/`, {
      data: { email, password },
    });
    test.expect(login.ok()).toBeTruthy();
    const body = (await login.json()) as { user: { email_verified: boolean } };
    test.expect(body.user.email_verified).toBe(true);
  });

  test("the lockout journey: five wrong passwords lock the account", async ({ page }) => {
    const { email } = await registerThrowaway();

    for (let i = 0; i < 5; i++) {
      const attempt = await page.request.post(`${apiUrl}/api/v1/auth/login/`, {
        data: { email, password: "definitely-wrong" },
      });
      test.expect(attempt.status()).toBe(401);
    }

    // the locked error surfaces on the LOGIN FORM (the browser surface)
    await page.goto("/login");
    await page.locator("input[type='email']").fill(email);
    await page.locator("input[type='password']").fill("definitely-wrong");
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page.getByText(/Account locked/i)).toBeVisible({ timeout: 15000 });
  });
});
