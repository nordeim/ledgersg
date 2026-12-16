import { test, expect } from "@playwright/test";
import { runEmail, runPassword } from "./creds";

/**
 * P143 — the passkey PASSWORDLESS e2e journey (the register's head:
 * the P142 surface's runner-level completion).
 *
 * The CDP **virtual authenticator** (the passkey.spec.ts options
 * verbatim) carries the whole journey against the REAL backend
 * verifier. The register's head, proven through the real UI: the
 * email identifies, the passkey's possession proof authenticates,
 * and the PASSWORD IS NEVER INVOLVED — the password field is never
 * touched on the passwordless leg.
 *
 * The journey, on ONE page (the authenticator's credential must live
 * across the phases):
 *
 * 1. the password login (the per-run user);
 * 2. the settings page's passkey card — "Add passkey" runs
 *    navigator.credentials.create → the finish POST verifies the
 *    attestation → the row lands;
 * 3. the logout;
 * 4. THE PASSWORDLESS CEREMONY — the login page with ONLY the email
 *    filled: the "Use a passkey instead" alternate submit (the
 *    passwordless-use testid) POSTs the email-only begin → the
 *    browser's assertion against the allow-list → the finish mints
 *    the JWT pair → the authenticated dashboard;
 * 5. the teardown (the P139 doctrine verbatim): the passkey removed
 *    through the card's own password-re-auth'd flow + the plain
 *    password login re-verified — every LATER spec's login stays
 *    single-factor.
 *
 * The per-run user carries the credential — dev-only residue, torn
 * down with the run's substrate doctrine; no shared demo user is ever
 * MFA-pinned (the P123 lesson).
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(
  !apiUrl,
  "requires E2E_API_URL (live backend) — run via npm run test:e2e:full"
);

test.describe.configure({ mode: "serial" });

test.describe("The passwordless journey (P143 — the register's head)", () => {
  test("the full passwordless ceremony against the real verifier", async ({ page }) => {
    test.setTimeout(120_000);

    // the CDP virtual authenticator (the passkey.spec.ts options —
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
    // asserted after the re-login (the passwordless ceremony's own
    // proof: the possession factor authenticates without the
    // password).
    await expect(page).toHaveURL(/\/login/, { timeout: 30_000 });

    // 3. THE PASSWORDLESS CEREMONY (the register's head — the re-login
    // IS the ceremony; the explicit logout step is moot: the arm
    // already did it). ONLY the email is filled; the password field
    // is NEVER touched: the possession proof is the only factor. The
    // alternate submit runs the email-only begin → the browser's
    // assertion (the allow-list the begin carried) → the finish's JWT
    // pair → the authenticated surface. The passwordless login honors
    // the same-app redirect param exactly as the plain login and the
    // passkey login do (the P16/FE-M1 doctrine — the passkey spec's
    // own step-5 precedent): the redirect param below carries
    // ?redirect=/settings/, so the session lands BACK on the settings
    // page (the authenticated surface).
    await page.goto("/login?redirect=%2Fsettings");
    await page.locator("input[type='email']").fill(runEmail());
    // the password field stays EMPTY — the journey's own invariant
    await expect(page.locator("input[type='password']")).toHaveValue("");
    await page.getByTestId("passwordless-use").click();
    await expect(page).not.toHaveURL(/\/login/, { timeout: 30_000 });
    await expect(page).toHaveURL(/\/settings\/?$/, { timeout: 30_000 });
    // the authenticated shell rendered (the session is real) — the
    // settings page's own passkey card is the proof surface
    await expect(
      page.getByRole("heading", { name: /security keys & passkeys/i })
    ).toBeVisible({ timeout: 30_000 });

    // 5. THE TEARDOWN (the P139 doctrine): the per-run credentials are
    // shared across the whole e2e run — every LATER spec's password
    // login must stay single-factor. The passkey is removed through
    // the card's own password-re-auth'd flow, and the plain password
    // login is then re-verified (the substrate-restore doctrine). The
    // passwordless landing IS the settings page (the honored
    // redirect) — the card is already on screen.
    await expect(page.getByTestId("passkey-row")).toBeVisible({
      timeout: 30_000,
    });
    await page.getByTestId("passkey-row").getByRole("button", { name: /remove/i }).click();
    await page.locator("#passkey-password").fill(runPassword());
    await page.getByTestId("passkey-remove-confirm").click();
    // P194 (audit 2's M-08): the removal is step-up-gated — the typed
    // 403 renders the shared prompt (the passkey is this run user's
    // only factor, so the ceremony is the passkey's own assertion);
    // the SAME CDP virtual authenticator answers it, the window stamps,
    // and the verified re-fire completes the removal (the passkey.spec
    // teardown's own shape — every LATER spec's password login must
    // stay single-factor). P229 (V10): the removal is an arm event
    // TOO — the verified re-fire completes, the session dies with it,
    // and the app bounces to /login. The proof surface (the card) is
    // asserted after the re-login.
    await expect(page.getByTestId("step-up-prompt")).toBeVisible({
      timeout: 15_000,
    });
    await page.getByTestId("step-up-passkey-verify").click();
    await expect(page).toHaveURL(/\/login/, { timeout: 30_000 });

    // the plain login works again (the passwordless step never fires —
    // the substrate is single-factor again for the later specs). The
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
