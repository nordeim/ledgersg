import { test, expect } from "@playwright/test";
import { runEmail, runPassword } from "./creds";

/**
 * P139/H-02 — the passkey journey (audit 2's H-02 third leg: the
 * browser-credential surface).
 *
 * The CDP **virtual authenticator** carries the whole e2e posture
 * (WebAuthn.addVirtualAuthenticator — the de-risked probe): the REAL
 * browser ceremony against the REAL backend verifier. The journey, on
 * ONE page (the authenticator's credential must live across the phases):
 *
 * 1. the password login (the per-run user);
 * 2. the settings page's passkey card — "Add passkey" runs
 *    navigator.credentials.create (the virtual authenticator answers) →
 *    the finish POST verifies the attestation → the row lands;
 * 3. the logout;
 * 4. the password login now answers the typed ``webauthn_required`` —
 *    the passkey step renders;
 * 5. "Use your passkey" runs the assertion ceremony (begin → the
 *    browser's answer → the finish mints the JWT pair) → the dashboard.
 *
 * The per-run user carries the credential — the pair (and its
 * passkeys) are dev-only residue, torn down with the run's substrate
 * doctrine; no shared demo user is ever MFA-pinned (the P123 lesson).
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(
  !apiUrl,
  "requires E2E_API_URL (live backend) — run via npm run test:e2e:full"
);

test.describe.configure({ mode: "serial" });

test.describe("The passkey journey (P139/H-02, the third leg)", () => {
  test("the full passkey ceremony against the real verifier", async ({ page }) => {
    test.setTimeout(120_000);

    // the CDP virtual authenticator (the probe-verified options —
    // ctap2/internal/resident-key/UV, presence simulated)
    const cdp = await page.context().newCDPSession(page);
    await cdp.send("WebAuthn.enable");
    await cdp.send("WebAuthn.addVirtualAuthenticator", {
      options: {
        protocol: "ctap2",
        transport: "internal",
        hasResidentKey: true,
        hasUserVerification: true,
        isUserVerified: true,
        automaticPresenceSimulation: true,
      },
    });

    // 1. the password login
    await page.goto("/login");
    await page.locator("input[type='email']").fill(runEmail());
    await page.locator("input[type='password']").fill(runPassword());
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 30_000 });

    // 2. the settings page's passkey card — the add ceremony
    await page.getByRole("link", { name: /^Settings$/ }).click();
    await expect(page).toHaveURL(/\/settings\/?$/);
    const card = page.getByRole("heading", {
      name: /security keys & passkeys/i,
    });
    await expect(card).toBeVisible({ timeout: 30_000 });
    await expect(page.getByTestId("passkey-empty")).toBeVisible();

    // P147 (F-02): the register re-auth — the password rides the begin
    await page.locator("#passkey-add-password").fill(runPassword());
    await page.getByTestId("passkey-add").click();
    // the virtual authenticator answers navigator.credentials.create;
    // the finish POST verifies the attestation — and P229 (V10): the
    // register finish IS an arm event (the logout-everywhere family).
    // The finish POST succeeds, the acting session's tokens die with
    // it, and the app bounces to /login (the honest posture) — the
    // bounce IS the proof the revocation landed; the row itself is
    // asserted after the re-login (the ceremony's own proof: the
    // password login now demands the passkey).
    await expect(page).toHaveURL(/\/login/, { timeout: 30_000 });

    // 3. the re-login (the register left the passkey on the user —
    // the explicit logout step is moot: the arm already did it).
    // The redirect param carries the settings target (the mfa.spec
    // goto idiom) — the honored-redirect landing of the original
    // step 5.
    // 4. the password login now answers the typed webauthn_required —
    // the passkey step renders (the browser's Web Authentication API is
    // present under the virtual authenticator)
    await page.goto("/login?redirect=%2Fsettings");
    await page.locator("input[type='email']").fill(runEmail());
    await page.locator("input[type='password']").fill(runPassword());
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page.getByTestId("passkey-step")).toBeVisible({
      timeout: 30_000,
    });
    await expect(
      page.getByText(/this account signs in with a passkey/i)
    ).toBeVisible();

    // 5. the assertion ceremony → the authenticated surface. The
    // passkey login honors the same-app redirect param exactly as the
    // plain login does (the P16/FE-M1 doctrine) — the logout-from-
    // settings journey carries ?redirect=/settings/, so the session
    // lands BACK on the settings page (the authenticated surface).
    await page.getByTestId("passkey-use").click();
    await expect(page).not.toHaveURL(/\/login/, { timeout: 30_000 });
    await expect(page).toHaveURL(/\/settings\/?$/, { timeout: 30_000 });
    // the authenticated shell rendered (the session is real)
    await expect(
      page.getByRole("heading", { name: /security keys & passkeys/i })
    ).toBeVisible({ timeout: 30_000 });

    // 6. THE TEARDOWN (the P139 doctrine): the per-run credentials are
    // shared across the whole e2e run — every LATER spec's password
    // login must stay single-factor. The passkey is removed through the
    // card's own password-re-auth'd flow (the backend's removal
    // contract), and the plain password login is then re-verified (the
    // substrate-restore doctrine the P138 screenshot script used).
    await page.getByTestId("passkey-row").getByRole("button", { name: /remove/i }).click();
    await page.locator("#passkey-password").fill(runPassword());
    await page.getByTestId("passkey-remove-confirm").click();
    // P194 (audit 2's M-08): the removal is step-up-gated — the typed
    // 403 renders the shared prompt (the passkey is this run user's
    // only factor, so the ceremony is the passkey's own assertion);
    // the SAME CDP virtual authenticator answers it, the window stamps,
    // and the verified re-fire completes the removal (the TOTP disarm's
    // parity — a stolen token strips nothing). P229 (V10): the removal
    // is an arm event TOO — the verified re-fire completes, the session
    // dies with it, and the app bounces to /login. The proof surface
    // (the card) is asserted after the re-login.
    await expect(page.getByTestId("step-up-prompt")).toBeVisible({
      timeout: 15_000,
    });
    await page.getByTestId("step-up-passkey-verify").click();
    await expect(page).toHaveURL(/\/login/, { timeout: 30_000 });

    // the plain login works again (the passkey step never fires — the
    // substrate is single-factor again for the later specs). The
    // re-login lands on the settings page — the card is the proof
    // surface: the row is GONE (passkey-empty).
    await page.goto("/login?redirect=%2Fsettings");
    await page.locator("input[type='email']").fill(runEmail());
    await page.locator("input[type='password']").fill(runPassword());
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).not.toHaveURL(/\/login/, { timeout: 30_000 });
    await expect(page).toHaveURL(/\/settings\/?$/, { timeout: 30_000 });
    await expect(
      page.getByRole("heading", { name: /security keys & passkeys/i })
    ).toBeVisible({ timeout: 30_000 });
    await expect(page.getByTestId("passkey-empty")).toBeVisible({
      timeout: 30_000,
    });
  });
});
