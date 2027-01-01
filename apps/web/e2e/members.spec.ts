import { test, expect } from "@playwright/test";
import * as fs from "fs";
import { runEmail, runPassword, pickDemoOrg } from './creds';

/**
 * LEDGERSG MEMBERS-MANAGEMENT TESTS (P88)
 *
 * The P87 membership endpoints' first frontend consumer — this spec pins
 * the UI surface end-to-end on the live stack:
 *
 * - the roster renders (the demo user's own Owner row)
 * - the invite form's typed error path (user_not_found — zero writes)
 * - the full invite → pending row → withdraw round-trip (self-cleaning)
 * - the invited user's journey: the dashboard invitations card →
 *   accept → the org appears in the switcher → the read-only roster for
 *   a non-managing member (the can_manage_users gate, e2e-level)
 *
 * Repo e2e rule (the p10/bcrs doctrine): no financial rows are written;
 * the register + invite endpoints ARE the surfaces under test, and the
 * membership is revoked in cleanup so the substrate stays compact.
 */

const apiUrl = process.env.E2E_API_URL;
const backendLog = process.env.E2E_BACKEND_LOG ?? "/tmp/backend.log";

test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");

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

/** The demo user's default org id (public API, no SQL). */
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

/** P155 (the register's item 8): the emailed verification link's token,
 * read from the DELIVERED registration-verification email (the
 * console-backend log — the same channel + helper shape the P154
 * claim journey's email-invitations.spec uses). */
function verifyTokenFromLog(): string {
  const raw = fs.readFileSync(backendLog, "utf-8");
  const log = raw.replace(/=3D/g, "=").replace(/=\r?\n/g, "");
  const matches = [...log.matchAll(/verify-email\?token=([A-Za-z0-9_-]{20,})/g)];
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

test.describe("Members management (P88)", () => {
  test("the roster renders the demo owner row on the settings page", async ({ page }) => {
    await uiLogin(
      page,
      runEmail(),
      runPassword()
    );
    await openSettings(page);

    const table = page.getByRole("table", { name: /organisation members/i });
    await expect(table).toBeVisible();
    await expect(table.getByRole("columnheader", { name: "Email" })).toBeVisible();
    await expect(table.getByRole("columnheader", { name: "State" })).toBeVisible();
    const demoEmail = runEmail();
    await expect(table.getByText(demoEmail)).toBeVisible();
    await expect(table.getByText("Owner")).toBeVisible();
    await expect(table.getByText(/active/i).first()).toBeVisible();
  });

  test("inviting an unregistered email now SENDS the email-token invitation (the P89 dispatch — zero membership writes)", async ({ page }) => {
    await uiLogin(
      page,
      runEmail(),
      runPassword()
    );
    await openSettings(page);

    // the P88 typed user_not_found contract is RETIRED by the P89
    // dispatch: an unregistered email now SUCCEEDS — the Emailed row
    // renders (the token delivered by email, never returned to the
    // inviter). The full claim journey + the withdraw round-trip are
    // pinned by e2e/email-invitations.spec.ts.
    await page.getByLabel(/invitee email/i).fill("p89-members-ghost@example.com");
    const roleSelect = page.getByLabel(/role to assign/i);
    await roleSelect.selectOption({ label: "Viewer" });
    await page.getByRole("button", { name: /send invitation/i }).click();

    const table = page.getByRole("table", { name: /organisation members/i });
    await expect(table.getByText("p89-members-ghost@example.com")).toBeVisible({
      timeout: 20000,
    });
    await expect(table.getByText(/emailed/i).first()).toBeVisible();

    // self-clean: withdraw the emailed invitation (the substrate stays
    // compact — zero membership rows were ever written)
    await page.getByRole("button", { name: /^withdraw invitation$/i }).click();
    await expect(page.getByRole("dialog", { name: /withdraw invitation/i })).toBeVisible();
    await page
      .getByRole("dialog", { name: /withdraw invitation/i })
      .getByRole("button", { name: /^withdraw invitation$/i })
      .click();
    await expect(table.getByText("p89-members-ghost@example.com")).not.toBeVisible({
      timeout: 20000,
    });
  });

  test("the invite → pending row → withdraw round-trip (self-cleaning)", async ({ page }) => {
    // register a fresh user via the API (the register surface — the
    // p10 register-precedent: user rows only)
    const suffix = Date.now();
    const memberEmail = `p88-member-${suffix}@example.com`;
    const memberPassword = "E2eMember!2026x";
    const register = await page.request.post(`${apiUrl}/api/v1/auth/register/`, {
      data: {
        email: memberEmail,
        password: memberPassword,
        full_name: "P88 E2E Member",
      },
    });
    test.expect(register.ok()).toBeTruthy();

    // the UI journey as the owner
    await uiLogin(
      page,
      runEmail(),
      runPassword()
    );
    await openSettings(page);

    await page.getByLabel(/invitee email/i).fill(memberEmail);
    await page.getByLabel(/role to assign/i).selectOption({ label: "Owner" });
    await page.getByRole("button", { name: /send invitation/i }).click();

    // the pending row renders (the toast + the roster refetch)
    const table = page.getByRole("table", { name: /organisation members/i });
    await expect(table.getByText(memberEmail)).toBeVisible({ timeout: 20000 });
    await expect(table.getByText(/pending/i).first()).toBeVisible();

    // withdraw it — the row is gone (the membership deleted)
    await page
      .getByRole("row", { name: new RegExp(memberEmail.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i") })
      .getByRole("button", { name: /^withdraw$/i })
      .click();
    await expect(page.getByRole("dialog", { name: /remove member/i })).toBeVisible();
    await page.getByRole("button", { name: /^remove member$/i }).click();
    await expect(table.getByText(memberEmail)).not.toBeVisible({ timeout: 20000 });
  });

  test("the invited user's journey: the dashboard card → accept → the switcher lists the org → the viewer's roster is read-only", async ({ page }) => {
    const ownerToken = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, ownerToken);

    // register + invite a fresh member as the OWNER (via the API — the
    // surface is already pinned by the tests above)
    const suffix = Date.now();
    const memberEmail = `p88-invitee-${suffix}@example.com`;
    const memberPassword = "E2eInvitee!2026";
    const register = await page.request.post(`${apiUrl}/api/v1/auth/register/`, {
      data: {
        email: memberEmail,
        password: memberPassword,
        full_name: "P88 E2E Invitee",
      },
    });
    test.expect(register.ok()).toBeTruthy();

    // the Viewer system role (the roles list is the P88 seam — exercise it)
    const rolesResponse = await page.request.get(`${apiUrl}/api/v1/${orgId}/roles/`, {
      headers: { Authorization: `Bearer ${ownerToken}` },
    });
    test.expect(rolesResponse.ok()).toBeTruthy();
    const roles = (await rolesResponse.json()) as {
      results: Array<{ id: string; name: string; is_system: boolean }>;
    };
    const viewerRole = roles.results.find((r) => r.name === "Viewer" && r.is_system);
    test.expect(viewerRole).toBeTruthy();

    const invite = await page.request.post(`${apiUrl}/api/v1/${orgId}/members/`, {
      headers: { Authorization: `Bearer ${ownerToken}` },
      data: { email: memberEmail, role_id: viewerRole!.id },
    });
    test.expect(invite.ok()).toBeTruthy();

    // P155 (the register's item 8 — the P154 claim journey's re-pin
    // precedent): the accept write is gated on the verified email now,
    // so the journey walks the verify step first — the emailed
    // single-use link's one-click act via the API (the email delivery
    // surface is the claim journey's own pin, not this spec's).
    const verifyToken = verifyTokenFromLog();
    const verify = await page.request.post(
      `${apiUrl}/api/v1/auth/verify-email/confirm/`,
      { data: { token: verifyToken } }
    );
    test.expect(verify.ok()).toBeTruthy();

    // the invited member's browser: org-less dashboard → the card → accept
    await uiLogin(page, memberEmail, memberPassword);
    await expect(page.getByRole("heading", { name: /pending invitations/i })).toBeVisible({
      timeout: 20000,
    });
    await expect(page.getByText(/invited as/i)).toBeVisible();
    await page.getByRole("button", { name: /accept invitation/i }).click();

    // the accepted org appears in the switcher (the auth refresh)
    await expect(page.getByRole("button", { name: /switch organisation/i })).toContainText(
      /demo/i,
      { timeout: 20000 }
    );

    // the viewer's settings roster: read-only (no management controls)
    await page.goto("/settings");
    await expect(page.getByRole("heading", { name: /^members$/i })).toBeVisible({
      timeout: 20000,
    });
    const table = page.getByRole("table", { name: /organisation members/i });
    await expect(table).toBeVisible();
    await expect(table.getByText(memberEmail)).toBeVisible();
    await expect(page.getByRole("button", { name: /send invitation/i })).not.toBeVisible();
    await expect(page.getByRole("button", { name: /change role/i })).not.toBeVisible();
    await expect(page.getByRole("button", { name: /^remove$/i })).not.toBeVisible();
    await expect(page.getByRole("button", { name: /^withdraw$/i })).not.toBeVisible();

    // cleanup: revoke the membership via the API (the substrate stays compact)
    const roster = await page.request.get(`${apiUrl}/api/v1/${orgId}/members/`, {
      headers: { Authorization: `Bearer ${ownerToken}` },
    });
    const rosterBody = (await roster.json()) as {
      results: Array<{ id: string; user_email: string }>;
    };
    const membership = rosterBody.results.find((m) => m.user_email === memberEmail);
    if (membership) {
      const revoke = await page.request.delete(
        `${apiUrl}/api/v1/${orgId}/members/${membership.id}/`,
        { headers: { Authorization: `Bearer ${ownerToken}` } }
      );
      test.expect(revoke.status()).toBe(204);
    }
  });
});
