import { test, expect } from "@playwright/test";
import { runEmail, runPassword, pickDemoOrg } from './creds';
import * as fs from "fs";

/**
 * LEDGERSG EMAIL-TOKEN INVITATION TESTS (P89)
 *
 * The P87 invite model's registered boundary, closed: an UNREGISTERED
 * email invited to an organisation receives a single-use claim link by
 * email (the console backend in dev — the real delivery channel) instead
 * of the typed user_not_found rejection.
 *
 * - the invite-unregistered row: invite via the UI → the Emailed row
 *   renders → withdraw via the UI → gone (zero membership rows)
 * - the full claim journey: invite via the API → the token read from the
 *   delivered email (the dev-server log) → the link's register page →
 *   register → the claim fires → the switcher lists the org → the roster
 *   shows the new ACTIVE member (cleanup: revoke via the API)
 * - the revoked-token path: withdraw the invitation, then claim with the
 *   emailed token → the typed error surfaces on the register page
 *
 * Repo e2e rule (the p10/bcrs doctrine): no financial rows are written;
 * the register + invite + claim endpoints ARE the surfaces under test;
 * the membership is revoked in cleanup so the substrate stays compact.
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");

/** The console EmailBackend's delivery channel: the dev server's stdout
 * log (the canonical daemonize location — /tmp/backend.log). The token is
 * read from the REAL delivered email, never from any API response. */
const backendLog = process.env.E2E_BACKEND_LOG ?? "/tmp/backend.log";

interface LoginResponse {
  tokens: { access: string };
}

async function apiLoginToken(page: import("@playwright/test").Page): Promise<string> {
  const response = await page.request.post(`${apiUrl}/api/v1/auth/login/`, {
    data: {
      email: runEmail(),
      password: runPassword(),
    },
  });
  test.expect(response.ok()).toBeTruthy();
  const body = (await response.json()) as LoginResponse;
  return body.tokens.access;
}

async function defaultOrgId(page: import("@playwright/test").Page, token: string): Promise<string> {
  const response = await page.request.get(`${apiUrl}/api/v1/auth/organisations/`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  test.expect(response.ok()).toBeTruthy();
  const orgs = (await response.json()) as {
    results: Array<{ org: { id: string } }>;
  };
  test.expect(pickDemoOrg(orgs, token)).toBeTruthy();
  return pickDemoOrg(orgs, token);
}

async function viewerRoleId(page: import("@playwright/test").Page, token: string, orgId: string): Promise<string> {
  const response = await page.request.get(`${apiUrl}/api/v1/${orgId}/roles/`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  test.expect(response.ok()).toBeTruthy();
  const roles = (await response.json()) as {
    results: Array<{ id: string; name: string }>;
  };
  const viewer = roles.results.find((r) => r.name === "Viewer");
  test.expect(viewer).toBeTruthy();
  return viewer!.id;
}

/** The single-use claim token, read from the DELIVERED email (the dev
 * server's console-backend log — the real channel; the token never
 * appears in any API response). */
function tokenFromLog(email: string): string {
  const raw = fs.readFileSync(backendLog, "utf-8");
  // the console backend prints the email as QUOTED-PRINTABLE MIME: "=" is
  // encoded "=3D" and long lines carry soft breaks "=/n" - normalise both
  // so the claim link matches plainly (the token alphabet carries no "=",
  // so the normalisation cannot corrupt it)
  const log = raw.replace(/=3D/g, "=").replace(/=\r?\n/g, "");
  const escaped = email.replace(/[.*+?^${}()|[\]\\]/g, (m) => `\\${m}`);
  // the LATEST delivered invitation email for this address
  const matches = [
    ...log.matchAll(new RegExp(`register\\?email=${escaped}&token=([A-Za-z0-9_-]{20,})`, "g")),
  ];
  test.expect(matches.length, `no delivered invitation email for ${email} in ${backendLog}`).toBeGreaterThan(0);
  return matches[matches.length - 1][1];
}

/** P154 (audit 2's M-03): the emailed verification link's token, read
 * from the DELIVERED registration-verification email (the console-backend
 * log — the same channel the invitation token uses). */
function verifyTokenFromLog(): string {
  const raw = fs.readFileSync(backendLog, "utf-8");
  const log = raw.replace(/=3D/g, "=").replace(/=\r?\n/g, "");
  const matches = [
    ...log.matchAll(/verify-email\?token=([A-Za-z0-9_-]{20,})/g),
  ];
  test.expect(
    matches.length,
    `no delivered verification email in ${backendLog}`
  ).toBeGreaterThan(0);
  return matches[matches.length - 1][1];
}

async function uiLogin(page: import("@playwright/test").Page, email: string, password: string) {
  await page.goto("/login");
  await page.locator("input[type='email']").fill(email);
  await page.locator("input[type='password']").fill(password);
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });
}

async function openSettings(page: import("@playwright/test").Page) {
  await page.goto("/settings");
  await expect(page.getByRole("heading", { name: /settings/i })).toBeVisible({ timeout: 15000 });
  await expect(page.getByRole("heading", { name: /^members$/i })).toBeVisible({ timeout: 20000 });
}

test.describe("Email-token invitations (P89)", () => {
  test("the invite-unregistered row: Emailed state, withdraw, gone (zero memberships)", async ({ page }) => {
    await uiLogin(
      page,
      runEmail(),
      runPassword()
    );
    await openSettings(page);

    const suffix = Date.now();
    const email = `p89-ghost-${suffix}@example.com`;
    await page.getByLabel(/invitee email/i).fill(email);
    const roleSelect = page.getByLabel(/role to assign/i);
    await roleSelect.selectOption({ label: "Viewer" });
    await page.getByRole("button", { name: /send invitation/i }).click();

    // the Emailed row renders (the dispatch SUCCEEDED for the
    // unregistered email — the old user_not_found contract is retired).
    // Every assertion is scoped to THIS invitation's row: the table
    // renders one row per pending invitation, and any leftover Emailed
    // row (a failed earlier run) must not collide under strict mode
    // (the P74 run-stability doctrine).
    const table = page.getByRole("table", { name: /organisation members/i });
    await expect(table.getByText(email)).toBeVisible({ timeout: 20000 });
    const row = table.getByRole("row", {
      name: new RegExp(email.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i"),
    });
    await expect(row.getByText(/emailed/i)).toBeVisible();
    await expect(row.getByText(/no account yet/i)).toBeVisible();

    // withdraw it — the row is gone
    await row.getByRole("button", { name: /^withdraw invitation$/i }).click();
    await expect(page.getByRole("dialog", { name: /withdraw invitation/i })).toBeVisible();
    await page
      .getByRole("dialog", { name: /withdraw invitation/i })
      .getByRole("button", { name: /^withdraw invitation$/i })
      .click();
    await expect(table.getByText(email)).not.toBeVisible({ timeout: 20000 });
  });

  test("the full claim journey: invite by API → the emailed link → register → claim → the switcher lists the org", async ({ page }) => {
    const ownerToken = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, ownerToken);
    const roleId = await viewerRoleId(page, ownerToken, orgId);

    const suffix = Date.now();
    const inviteeEmail = `p89-claimer-${suffix}@example.com`;
    const inviteePassword = "E2eClaimer!2026x";

    // the invite via the API (the dispatch — the UI path is pinned above)
    const invite = await page.request.post(`${apiUrl}/api/v1/${orgId}/members/`, {
      headers: { Authorization: `Bearer ${ownerToken}` },
      data: { email: inviteeEmail, role_id: roleId },
    });
    test.expect(invite.ok()).toBeTruthy();
    const inviteBody = (await invite.json()) as { kind: string; expires_at: string };
    test.expect(inviteBody.kind).toBe("email_invitation");
    // the raw token is NEVER in the API response — it exists only in the
    // delivered email
    test.expect(JSON.stringify(inviteBody)).not.toContain("token");

    // the delivered link (the real channel — the dev server's log)
    const token = tokenFromLog(inviteeEmail);
    const link = `/register?email=${encodeURIComponent(inviteeEmail)}&token=${token}`;

    // the recipient's journey: the link → the prefilled register page
    await page.goto(link);
    await expect(page.getByLabel(/^email$/i)).toHaveValue(inviteeEmail, { timeout: 15000 });
    await expect(page.getByText(/accept the invitation/i)).toBeVisible();

    // register — P197 (the verified-email gates): the register mints NO
    // session and the login ceremony is verified-gated, so the page
    // answers the VERIFY panel (the invitation stays outstanding — the
    // copy names the re-open-the-link accept step; the P154 gate fires
    // from the ACCEPT panel now, never at register time)
    await page.getByLabel(/full name/i).fill("P89 E2E Claimer");
    await page.locator("input[id='password']").fill(inviteePassword);
    await page.getByLabel(/confirm password/i).fill(inviteePassword);
    await page.getByRole("button", { name: /create account/i }).click();

    const panel = page.getByTestId("verify-then-claim-panel");
    await expect(panel).toBeVisible({ timeout: 20000 });
    await expect(
      panel.getByText(/we sent a verification link to/i)
    ).toBeVisible();
    await expect(
      panel.getByText(/your invitation stays open — after signing in, re-open the invitation link/i)
    ).toBeVisible();

    // the verification journey: the registration minted the single-use
    // link (the console-backend log is the delivery channel) — confirm it
    // through the API (the emailed link's one-click act), then SIGN IN
    const verifyToken = verifyTokenFromLog();
    const confirm = await page.request.post(
      `${apiUrl}/api/v1/auth/verify-email/confirm/`,
      { data: { token: verifyToken } }
    );
    test.expect(confirm.ok()).toBeTruthy();
    await uiLogin(page, inviteeEmail, inviteePassword);

    // the post-verify journey's last step: the AUTHENTICATED member
    // re-opens the invitation link — the ACCEPT panel claims the
    // still-outstanding invitation
    await page.goto(link);
    const acceptPanel = page.getByTestId("accept-invitation-panel");
    await expect(acceptPanel).toBeVisible({ timeout: 20000 });
    await acceptPanel
      .getByRole("button", { name: /i've verified — accept the invitation/i })
      .click();

    // the claimed org appears in the switcher (the claim's org refresh)
    await expect(page.getByRole("button", { name: /switch organisation/i })).toContainText(
      /demo/i,
      { timeout: 20000 }
    );

    // the roster shows the new ACTIVE member
    await page.goto("/settings");
    await expect(page.getByRole("heading", { name: /^members$/i })).toBeVisible({ timeout: 20000 });
    const table = page.getByRole("table", { name: /organisation members/i });
    await expect(table.getByText(inviteeEmail)).toBeVisible({ timeout: 20000 });

    // cleanup: revoke the membership via the API (the substrate stays compact)
    const roster = await page.request.get(`${apiUrl}/api/v1/${orgId}/members/`, {
      headers: { Authorization: `Bearer ${ownerToken}` },
    });
    const rosterBody = (await roster.json()) as {
      results: Array<{ id: string; user_email: string }>;
    };
    const membership = rosterBody.results.find((m) => m.user_email === inviteeEmail);
    if (membership) {
      const revoke = await page.request.delete(
        `${apiUrl}/api/v1/${orgId}/members/${membership.id}/`,
        { headers: { Authorization: `Bearer ${ownerToken}` } }
      );
      test.expect(revoke.status()).toBe(204);
    }
  });

  test("the revoked-token path: withdraw then claim → the typed error surfaces on the register page", async ({ page }) => {
    const ownerToken = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, ownerToken);
    const roleId = await viewerRoleId(page, ownerToken, orgId);

    const suffix = Date.now();
    const email = `p89-revoked-${suffix}@example.com`;

    const invite = await page.request.post(`${apiUrl}/api/v1/${orgId}/members/`, {
      headers: { Authorization: `Bearer ${ownerToken}` },
      data: { email, role_id: roleId },
    });
    test.expect(invite.ok()).toBeTruthy();

    // withdraw it FIRST (the inviter changes their mind before the
    // recipient registers)
    const roster = await page.request.get(`${apiUrl}/api/v1/${orgId}/members/`, {
      headers: { Authorization: `Bearer ${ownerToken}` },
    });
    const rosterBody = (await roster.json()) as {
      pending_invitations: Array<{ id: string; email: string }>;
    };
    // keyed by THIS test's email — the first pending invitation in the
    // array is not necessarily this one (any leftover invitation from
    // an earlier run sorts anywhere; withdrawing the wrong row would
    // leave this test's own unrevoked and flip the claim green)
    const invitationId = rosterBody.pending_invitations.find(
      (i) => i.email === email
    )?.id;
    test.expect(invitationId).toBeTruthy();
    const withdraw = await page.request.delete(
      `${apiUrl}/api/v1/${orgId}/members/invitations/${invitationId}/`,
      { headers: { Authorization: `Bearer ${ownerToken}` } }
    );
    test.expect(withdraw.status()).toBe(204);

    // the recipient (already holding the emailed link) registers — P197:
    // the register mints NO session, so the page answers the VERIFY
    // panel; the claim (and its typed error) fires from the ACCEPT panel
    // after the verify + sign-in + re-open-the-link steps
    const token = tokenFromLog(email);
    await page.goto(`/register?email=${encodeURIComponent(email)}&token=${token}`);
    await expect(page.getByLabel(/^email$/i)).toHaveValue(email, { timeout: 15000 });
    await page.getByLabel(/full name/i).fill("P89 E2E Revoked");
    await page.locator("input[id='password']").fill("E2eRevoked!2026x");
    await page.getByLabel(/confirm password/i).fill("E2eRevoked!2026x");
    await page.getByRole("button", { name: /create account/i }).click();
    const verifyPanel = page.getByTestId("verify-then-claim-panel");
    await expect(verifyPanel).toBeVisible({ timeout: 20000 });

    // verify → sign in → re-open the link → the ACCEPT panel's claim
    // answers the typed withdrawn error
    const verifyToken = verifyTokenFromLog();
    const confirm = await page.request.post(
      `${apiUrl}/api/v1/auth/verify-email/confirm/`,
      { data: { token: verifyToken } }
    );
    test.expect(confirm.ok).toBeTruthy();
    await uiLogin(page, email, "E2eRevoked!2026x");
    await page.goto(`/register?email=${encodeURIComponent(email)}&token=${token}`);
    const acceptPanel = page.getByTestId("accept-invitation-panel");
    await expect(acceptPanel).toBeVisible({ timeout: 20000 });
    await acceptPanel
      .getByRole("button", { name: /i've verified — accept the invitation/i })
      .click();

    await expect(
      page.getByRole("alert").filter({ hasText: /withdrawn/i }).first()
    ).toBeVisible({ timeout: 20000 });
  });
});
