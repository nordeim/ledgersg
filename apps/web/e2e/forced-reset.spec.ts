import { test, expect } from "@playwright/test";
import * as fs from "fs";
import { randomUUID } from "node:crypto";
import { forcedResetEmail, forcedResetPassword } from "./creds";

/**
 * P143 — the forced-reset e2e journey (the P141-registered shape at
 * last executed: a DEDICATED pair + a corpus-minted email + the
 * corpus-equipped backend).
 *
 * The P141 register named the blocker that kept this journey out of
 * three sprints: "the shared-pair corpus would flag the demo pair
 * and every later spec's login would refuse; the dedicated-pair +
 * pre-boot corpus shape is a runner-level change". The P143 runner
 * legs deliver exactly that shape: the e2e-full-runner mints a
 * SECOND per-run pair whose email is the corpus's single sha256
 * line, restarts the backend with BREACH_EMAIL_CORPUS_FILE pointed
 * at it, and restores the plain backend at teardown. The main pair,
 * the demo pair, and every throwaway stay OUTSIDE the corpus — their
 * logins are unaffected (the dedicated-pair doctrine).
 *
 * The journey, per the P141 semantics:
 *
 * 1. the FIRST login COMPLETES (the fresh-hit user's first login
 *    completes — the alert trio fires MID-login: the breach-alert
 *    email + the BREACH_ALERT audit row + the once-stamp + the
 *    forced-reset demand; the dashboard URL lands, the P101
 *    org-less-throwaway precedent);
 * 2. the logout;
 * 3. the SECOND login is REFUSED with the typed
 *    password_reset_required — the escalation copy renders verbatim
 *    ("appeared in a known data breach… a password reset is
 *    required"), never masked as the generic wrong-password, routing
 *    to the Forgot password link;
 * 4. the CURE — the forgot-password request (the always-calm copy)
 *    → the reset email's token read from the canonical backend log
 *    (the console EmailBackend channel) → the confirm POST with the
 *    new password → the new-password login COMPLETES (the flag
 *    cleared — the P141 semantics proven end-to-end through the
 *    real corpus screen, not a mocked typed refusal).
 */

const apiUrl = process.env.E2E_API_URL;
const armedEmail = process.env.E2E_FORCED_RESET_EMAIL;
const armedPassword = process.env.E2E_FORCED_RESET_PASSWORD;

test.skip(
  !apiUrl || !armedEmail || !armedPassword,
  "requires E2E_FORCED_RESET_* (the runner's dedicated corpus pair) — run via npm run test:e2e:full"
);

/** The console EmailBackend's delivery channel: the dev server's stdout
 * log (the canonical daemonize location — /tmp/backend.log). The tokens
 * are read from the REAL delivered emails, never from any API response. */
const backendLog = process.env.E2E_BACKEND_LOG ?? "/tmp/backend.log";

const NEW_PASSWORD = `P143-${randomUUID().slice(0, 12)}x`;

/** Normalise the console backend's quoted-printable MIME ("=" is encoded
 * "=3D"; long lines carry soft breaks "=\n") — the token alphabet carries
 * no "=", so the normalisation cannot corrupt it. The P101 convention. */
function readBackendLog(): string {
  const raw = fs.readFileSync(backendLog, "utf-8");
  return raw.replace(/=3D/g, "=").replace(/=\r?\n/g, "");
}

/** The single-use token from the LATEST delivered email of the given
 * link shape (the P101 tokenFromLog convention). */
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

test.describe("The forced-reset journey (P143 — the corpus-equipped stack)", () => {
  test("the corpus-hit first login completes, the second is refused, the reset cures", async ({ page }) => {
    test.setTimeout(120_000);

    // the creds seam narrows the pair for the journey body (the skip
    // above already proved the env is armed — the seam's own throw is
    // unreachable here)
    const email = forcedResetEmail();
    const password = forcedResetPassword();

    // 1. the FIRST login COMPLETES — the P141 doctrine: a fresh-hit
    // user's FIRST login completes (the trio fires MID-login, the
    // demand stamps, the NEXT login is refused). The dashboard URL
    // asserts — the org-less throwaway precedent (the P101 money-shot
    // assertion shape).
    await page.goto("/login");
    await page.locator("input[type='email']").fill(email);
    await page.locator("input[type='password']").fill(password);
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 30_000 });

    // 2. the logout (the session from the first login)
    await page.getByRole("button", { name: /log\s?out/i }).click();
    await expect(page).toHaveURL(/\/login/, { timeout: 15_000 });

    // 3. the SECOND login is REFUSED — the typed escalation copy
    // renders verbatim (never the generic wrong-password mask), and
    // the Forgot password link — the escalation's own route — is on
    // the page beside it.
    await page.locator("input[type='email']").fill(email);
    await page.locator("input[type='password']").fill(password);
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/login/, { timeout: 15_000 });
    await expect(
      page.getByText(/your email address appeared in a known data breach/i)
    ).toBeVisible({ timeout: 15_000 });
    await expect(
      page.getByRole("link", { name: /forgot password\?/i })
    ).toBeVisible();

    // 4. THE CURE — the forgot-password flow clears the demand. The
    // request is made through the real API (the always-calm request —
    // the UI surface of the request is the P101 spec's own cover),
    // the token comes from the delivered email (the log channel), and
    // the confirm POST clears the flag; the NEW-password browser login
    // then completes — the P141 semantics' money shot.
    const request = await page.request.post(`${apiUrl}/api/v1/auth/password-reset/`, {
      data: { email },
    });
    test.expect(request.ok()).toBeTruthy();
    const token = tokenFromLog("reset-password");
    const confirm = await page.request.post(
      `${apiUrl}/api/v1/auth/password-reset/confirm/`,
      { data: { token, new_password: NEW_PASSWORD } }
    );
    test.expect(confirm.ok()).toBeTruthy();

    // the new-password login completes — the flag cleared end-to-end
    await page.goto("/login");
    await page.locator("input[type='email']").fill(email);
    await page.locator("input[type='password']").fill(NEW_PASSWORD);
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 30_000 });

    // the OLD password no longer signs in (the reset was real — the
    // changed credential, not a bypassed flag)
    await page.getByRole("button", { name: /log\s?out/i }).click();
    await expect(page).toHaveURL(/\/login/, { timeout: 15_000 });
    await page.locator("input[type='email']").fill(email);
    await page.locator("input[type='password']").fill(password);
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(
      page.locator("[role='alert'], .text-alert, [data-testid='login-error']").first()
    ).toBeVisible({ timeout: 15_000 });
  });
});
