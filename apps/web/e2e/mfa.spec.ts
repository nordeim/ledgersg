import { test, expect } from "@playwright/test";
import { runEmail, runPassword } from "./creds";
import { currentCode, nextStepCode, stepAfterNextCode } from "./totp";

/**
 * P140 — the MFA e2e journey (the register's row 1: the TOTP
 * second-factor walk through the REAL UI — the passkey spec's TOTP
 * sibling; the FIRST factor, landed P136, never had one).
 *
 * One serial journey on the per-run user (the passkey spec's own
 * structure), driving the real lifecycle end-to-end against the real
 * backend verifier:
 *
 * 1. the password login (the per-run user) → the dashboard;
 * 2. the settings page's Two-factor card — "Enable two-factor" → the
 *    enrollment step renders (the QR + the base32 secret shown ONCE);
 * 3. the secret is read from the UI and the CURRENT timestep's code
 *    (computed by e2e/totp.ts — pinned to pyotp's own arithmetic)
 *    confirms the activation;
 * 4. the recovery-code reveal (8 single-use codes, shown ONCE) — the
 *    FIRST code is stashed for the fallback leg;
 * 5. the logout;
 * 6. the password login now answers the typed ``mfa_required`` — the
 *    login page branches into the "Two-factor code" step;
 * 7. THE RECOVERY-CODE FALLBACK leg (the P140 enablement): the stashed
 *    128-bit recovery code (32 hex chars, P145) delivered through the code field → the
 *    backend consumes the single-use row → the dashboard;
 * 8. the logout → the password login → the code step again → the
 *    NEXT timestep's TOTP code (the anti-replay-safe counter — the
 *    P136 suite's own deterministic trick) → the dashboard;
 * 9. THE TEARDOWN (the substrate doctrine): "Disable two-factor" with
 *    the password re-auth through the card's own flow, then the plain
 *    single-factor login re-verified — the per-run pair ends MFA-free
 *    (no LATER spec's password login hits the second-factor gate).
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(
  !apiUrl,
  "requires E2E_API_URL (live backend) — run via npm run test:e2e:full"
);

test.describe.configure({ mode: "serial" });

test.describe("The MFA/TOTP journey (P140 — the register's row 1)", () => {
  test("the full TOTP second-factor walk through the real UI", async ({ page }) => {
    test.setTimeout(150_000);

    // 1. the password login (the per-run pair)
    await page.goto("/login?redirect=%2Fdashboard");
    await page.locator("input[type='email']").fill(runEmail());
    await page.locator("input[type='password']").fill(runPassword());
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 30_000 });

    // 2. the settings page's Two-factor card — the enrollment
    await page.getByRole("link", { name: /^Settings$/ }).click();
    await expect(page).toHaveURL(/\/settings\/?$/);
    const card = page.getByRole("heading", {
      name: /^two-factor authentication$/i,
    });
    await expect(card).toBeVisible({ timeout: 30_000 });
    await expect(page.getByText(/two-factor authentication is off/i)).toBeVisible();

    // P147 (F-02): the enroll re-auth — the password rides the begin
    await page.locator("#mfa-enroll-password").fill(runPassword());
    await page.getByRole("button", { name: /enable two-factor/i }).click();
    const secretInput = page.locator("#mfa-secret");
    await expect(secretInput).toBeVisible({ timeout: 30_000 });
    const secret = await secretInput.inputValue();
    expect(secret).toMatch(/^[A-Z2-7]{16,}$/);

    // 3. the CURRENT timestep's code confirms the activation (the
    // pyotp-pinned arithmetic — the code the backend's own verifier
    // computes)
    await page.locator("#mfa-code").fill(currentCode(secret));
    await page.getByRole("button", { name: /confirm activation/i }).click();

    // 4. the recovery-code reveal — 8 single-use codes shown ONCE;
    // the FIRST is stashed for the fallback leg
    const reveal = page.locator('[aria-label="the recovery-code reveal"]');
    await expect(reveal).toBeVisible({ timeout: 30_000 });
    const codes = await reveal.locator("p.font-mono").allTextContents();
    expect(codes).toHaveLength(8);
    const recoveryCode = codes[0]!;
    expect(recoveryCode).toMatch(/^[0-9a-f]{32}$/); // P145 (audit 2 M-01): the 128-bit single-use shape (32 hex chars)
    await page.getByRole("button", { name: /i have saved my codes/i }).click();
    await expect(
      page.getByText(/two-factor authentication is on/i)
    ).toBeVisible({ timeout: 30_000 });

    // 5. the logout
    await page.getByRole("button", { name: /log\s?out/i }).click();
    await expect(page).toHaveURL(/\/login/, { timeout: 15_000 });

    // 6. the password login now answers the typed mfa_required — the
    // login page branches into the "Two-factor code" step
    await page.goto("/login?redirect=%2Fdashboard");
    await page.locator("input[type='email']").fill(runEmail());
    await page.locator("input[type='password']").fill(runPassword());
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page.locator("#totp_code")).toBeVisible({ timeout: 30_000 });
    await expect(
      page.getByText(/enter your authenticator's current code/i)
    ).toBeVisible();

    // 7. THE RECOVERY-CODE FALLBACK leg (the P140 enablement): the
    // stashed single-use code delivered through the code field — the
    // backend consumes the row and mints the session
    await page.locator("#totp_code").fill(recoveryCode);
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 30_000 });

    // 8. the logout → the code step again → the NEXT timestep's TOTP
    // code (the anti-replay-safe counter: strictly greater than the
    // confirm's, accepted by the ±1 skew window — no clock-wait)
    await page.getByRole("button", { name: /log\s?out/i }).click();
    await expect(page).toHaveURL(/\/login/, { timeout: 15_000 });
    await page.goto("/login?redirect=%2Fdashboard");
    await page.locator("input[type='email']").fill(runEmail());
    await page.locator("input[type='password']").fill(runPassword());
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page.locator("#totp_code")).toBeVisible({ timeout: 30_000 });
    await page.locator("#totp_code").fill(nextStepCode(secret));
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 30_000 });

    // 9. THE TEARDOWN (the substrate doctrine): the password re-auth'd
    // disable through the card's own flow, then the plain login
    // re-verified — the per-run pair ends MFA-free
    await page.getByRole("link", { name: /^Settings$/ }).click();
    await expect(page).toHaveURL(/\/settings\/?$/);
    await page.getByRole("button", { name: /disable two-factor/i }).click();
    await page.locator("#mfa-password").fill(runPassword());
    await page.getByRole("button", { name: /confirm disable/i }).click();
    // P190 (AUD-08): the disable seam is step-up-gated — the window-less
    // call answers the typed 403 and the card renders the shared
    // StepUpPrompt; the ceremony (a fresh code) opens the window and the
    // card re-fires the same {password} mutation itself
    // the login at leg 8 consumed the next step's counter — the
    // ceremony needs a strictly-later timestep (the anti-replay rule)
    await page.locator("[data-testid='step-up-code']").fill(await stepAfterNextCode(secret));
    await page.getByTestId("step-up-verify").click();
    // the off state re-renders — asserted on its own affordance (the
    // off-state paragraph AND the disabledMessage both render, so the
    // text locator would double-match under strict mode)
    await expect(
      page.getByRole("button", { name: /enable two-factor/i })
    ).toBeVisible({ timeout: 30_000 });

    await page.getByRole("button", { name: /log\s?out/i }).click();
    await expect(page).toHaveURL(/\/login/, { timeout: 15_000 });
    await page.goto("/login?redirect=%2Fdashboard");
    await page.locator("input[type='email']").fill(runEmail());
    await page.locator("input[type='password']").fill(runPassword());
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 30_000 });
    // the code step never fires — the substrate is single-factor again
    await expect(page.locator("#totp_code")).toHaveCount(0);
  });
});
