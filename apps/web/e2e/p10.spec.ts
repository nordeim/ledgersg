import { test, expect } from "@playwright/test";
import * as fs from "node:fs";
import { runEmail, runPassword, pickDemoOrg } from './creds';

/**
 * P10 REMEDIATION SPECS (session 20)
 *
 * Live coverage for the P10 surfaces:
 *  - the registration page renders (ungated) and self-registers (gated)
 *  - the full self-serve loop: register → org-less → create org →
 *    dashboard (H-2 + the P9 org-creation page, finally reachable)
 *  - the contacts page renders real rows (M-5)
 *  - the New Invoice form picks an existing customer with ZERO
 *    createContact requests — the H-1 regression at the wire level
 *
 * Repo e2e rule: no financial rows are written into the dev DB; the
 * register flow writes a user + organisation only (that endpoint IS the
 * surface under test), and the picker test stops at selection.
 */

const apiUrl = process.env.E2E_API_URL;

/** P197 (the verified-email gates): the console EmailBackend's delivery
 * channel — the canonical daemonize location /tmp/backend.log. The
 * single-use token is read from the REAL delivered email (the
 * password-reset spec's own tokenFromLog seam), never from an API
 * response. */
const backendLog = process.env.E2E_BACKEND_LOG ?? "/tmp/backend.log";

/** Normalise the console backend's quoted-printable MIME ("=" is encoded
 * "=3D"; long lines carry soft breaks "=\n") — the token alphabet carries
 * no "=", so the normalisation cannot corrupt it. */
function readBackendLog(): string {
  const raw = fs.readFileSync(backendLog, "utf-8");
  return raw.replace(/=3D/g, "=").replace(/=\r?\n/g, "");
}

/** The single-use token from the LATEST delivered verify-email link. */
function verifyTokenFromLog(): string {
  const log = readBackendLog();
  const matches = [...log.matchAll(/verify-email\?token=([A-Za-z0-9_-]{20,})/g)];
  expect(matches.length > 0, `no delivered verify-email email in ${backendLog}`).toBeTruthy();
  return matches[matches.length - 1][1];
}

interface LoginResponse {
  /** P194 (audit 2's H-05): the browser-shaped envelope — the refresh
   * secret never renders in a body without the X-LedgerSG-API-Client
   * header (this helper reads only the access token; the cookie is the
   * browser's refresh channel). */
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
  // P21/BE-M6: the unified list envelope ({results, count}).
  const orgs = (await response.json()) as {
    results: Array<{ org: { id: string } }>;
  };
  test.expect(pickDemoOrg(orgs, token)).toBeTruthy();
  return pickDemoOrg(orgs, token);
}

/** Idempotent: ensure a known customer row exists for the picker test. */
async function ensurePickedCustomer(page: import("@playwright/test").Page, token: string, orgId: string) {
  const auth = { Authorization: `Bearer ${token}` };
  const list = await page.request.get(`${apiUrl}/api/v1/${orgId}/invoicing/contacts/`, {
    headers: auth,
  });
  test.expect(list.ok()).toBeTruthy();
  const body = (await list.json()) as { results: Array<{ name: string; is_customer: boolean }> };
  if (!body.results.some((c) => c.name === "E2E Picked Customer" && c.is_customer)) {
    const created = await page.request.post(`${apiUrl}/api/v1/${orgId}/invoicing/contacts/`, {
      headers: { ...auth, "Content-Type": "application/json" },
      data: { name: "E2E Picked Customer", is_customer: true },
    });
    test.expect(created.ok()).toBeTruthy();
  }
}

/** Real UI login (the in-memory session convention — see invoices.spec.ts). */
async function loginViaUi(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.locator("input[type='email']").fill(
    runEmail()
  );
  await page.locator("input[type='password']").fill(
    runPassword()
  );
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });
}

test.describe("Registration page (P10/H-2)", () => {
  test("the login page carries the self-serve registration link", async ({ page }) => {
    await page.goto("/login");

    const link = page.getByRole("link", { name: /create account/i });
    await expect(link).toBeVisible();
    await expect(link).toHaveAttribute("href", /^\/register\/?$/);
  });

  test("the registration page renders the self-serve form", async ({ page }) => {
    await page.goto("/register");

    await expect(page.getByLabel(/full name/i)).toBeVisible();
    await expect(page.getByLabel(/^email/i)).toBeVisible();
    // The backend floor (AUTH_PASSWORD_VALIDATORS min_length 12) is
    // mirrored in the markup so the form fails fast.
    await expect(page.getByLabel(/^password/i)).toHaveAttribute("minlength", "12");
    await expect(page.getByLabel(/confirm password/i)).toBeVisible();
    await expect(page.getByRole("button", { name: /create account/i })).toBeVisible();
    await expect(page.getByRole("link", { name: /sign in/i })).toHaveAttribute(
      "href",
      /^\/login\/?$/
    );
  });
});

// ---------------------------------------------------------------------------
// Live-gated blocks below: a real backend on E2E_API_URL
// (npm run test:e2e:full). Green by default: without the backend these skip
// with a reason.
// ---------------------------------------------------------------------------

test.describe("Self-serve loop (P10/H-2 + P9 org-creation, live)", () => {
  test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");
  test("register → verify → sign in → org-less → create organisation → dashboard", async ({ page }) => {
    test.setTimeout(90_000);
    const stamp = Date.now();

    await page.goto("/register");
    await page.getByLabel(/full name/i).fill("E2E P10 Register");
    // P76/E2E-P76-M1: the mint carries the PROBE CONVENTION DOMAIN
    // (@ledgersg.example.sg), so the run's scratch universe (user, org,
    // COA, sequences) is collected by `make substrate-reset`'s GC step
    // by construction. Pre-P76 this minted e2e-p10-<stamp>@ledgersg.sg —
    // the DEMO user's domain, invisible to the GC's two signatures
    // (the convention suffix + the rls_smoke legacy pair), so every
    // e2e:full run left a permanent ~125-row org in the dev DB while
    // the reset printed "probe set 0/0" (verified live: FOUR E2E P10
    // orgs stood at the P76 session start). The register endpoint has
    // no domain restriction (EmailField + uniqueness only) — the
    // journey is unchanged; only the mint's address moves.
    const mintEmail = `e2e-p10-${stamp}@ledgersg.example.sg`;
    await page.getByLabel(/^email/i).fill(mintEmail);
    await page.getByLabel(/^password/i).fill("p10-e2e-password");
    await page.getByLabel(/confirm password/i).fill("p10-e2e-password");
    await page.getByRole("button", { name: /create account/i }).click();

    // P197 (the verified-email gates): the register answers the calm
    // 201 with NO session and NO auto-login (the register→login chain
    // is retired — the ceremony is register → the emailed link → sign
    // in). The page owns the verify-then-sign-in state.
    const panel = page.getByTestId("verify-then-claim-panel");
    await expect(panel).toBeVisible({ timeout: 20_000 });
    const signInLink = page.getByRole("link", { name: /already verified\? sign in/i });
    await expect(signInLink).toBeVisible();

    // the emailed link's confirm — the single-use token from the real
    // delivery channel (the password-reset spec's own seam).
    const token = verifyTokenFromLog();
    const confirm = await fetch(`${apiUrl}/api/v1/auth/verify-email/confirm/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token }),
    });
    test.expect(confirm.ok).toBeTruthy();

    // the sign-in half of the ceremony — the fresh verified account has
    // no organisation; the dashboard's org-less state links the
    // org-creation page (the P9/P10 self-serve loop's UI path).
    await signInLink.click();
    await expect(page).toHaveURL(/\/login/, { timeout: 20_000 });
    await page.locator("input[type='email']").fill(mintEmail);
    await page.locator("input[type='password']").fill("p10-e2e-password");
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 20_000 });
    await page
      .getByRole("link", { name: /create organisation/i })
      .click();
    await expect(page).toHaveURL(/\/settings\/organisations\/new/, {
      timeout: 20_000,
    });

    // The org-creation page completes the loop (unique UEN per run — the
    // org-create endpoint now 400s on taken UENs instead of 500ing).
    // P14/M-1 (F-B d): the UEN must match a real ACRA format — the M-1
    // gate now rejects the old pseudo-UEN (E2EP10...). Business form:
    // 8 digits + check letter.
    await page.getByLabel(/organisation name/i).fill(`E2E P10 Org ${stamp}`);
    const uenDigits = String(stamp).replace(/\D/g, "").padStart(8, "7").slice(-8);
    await page.getByLabel(/uen/i).fill(`${uenDigits}X`);
    await page.getByRole("button", { name: /create organisation/i }).click();

    await expect(page).toHaveURL(/\/dashboard/, { timeout: 30_000 });
  });
});

test.describe("Contacts page (P10/M-5, live)", () => {
  test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");
  test("renders real contact rows or the truthful empty state", async ({ page }) => {
    await loginViaUi(page);

    await page.getByRole("link", { name: /^Contacts$/ }).click();
    await expect(page).toHaveURL(/\/contacts\/?$/);
    await expect(
      page.getByRole("main").getByRole("heading", { name: /^contacts$/i })
    ).toBeVisible();

    // Real rows, never a mock. The DB cycles seed different contacts
    // (P11's demo activity seeds "Demo Trading Pte Ltd"; earlier cycles
    // seeded "Bootstrap Customer" / the picker spec's customer) — any row
    // carrying an Edit action proves the page renders live data; a DB
    // without contacts shows the truthful empty state.
    const rows = page.getByTestId("contacts-list");
    const emptyState = page.getByText(/no contacts yet/i);
    await expect
      .poll(async () => (await rows.locator("button").count()) > 0 || (await emptyState.isVisible()), {
        timeout: 20_000,
      })
      .toBeTruthy();
  });
});

test.describe("New Invoice customer picker (P10/H-1, live)", () => {
  test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");
  test("picking an existing customer issues no createContact request", async ({ page }) => {
    const token = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, token);
    await ensurePickedCustomer(page, token, orgId);

    // Wire-level witness: every POST against the contacts collection made
    // by the page during this test. The pre-P10 form created a contact on
    // EVERY submission (duplicating customers); picking must reuse.
    const contactsPosts: string[] = [];
    page.on("request", (request) => {
      if (request.method() === "POST" && request.url().includes("/invoicing/contacts/")) {
        contactsPosts.push(request.url());
      }
    });

    await loginViaUi(page);
    await page.getByRole("link", { name: /^Invoices$/ }).click();
    await expect(page).toHaveURL(/\/invoices\/?$/);
    // The list header always carries the CTA; the empty state adds a
    // second one inside main (strict mode) — take the first.
    await page.getByRole("main").getByRole("link", { name: /new invoice/i }).first().click();
    await expect(page).toHaveURL(/\/invoices\/new\/?$/);
    await expect(page.getByRole("heading", { name: /new invoice/i })).toBeVisible({
      timeout: 15_000,
    });

    // P21/FE-L2: the picker's accessible name is now the visible "Customer"
    // label (aria-labelledby outranks the built-in aria-label).
    const picker = page.getByRole("combobox", { name: "Customer" });
    await picker.click();
    await picker.fill("E2E Picked");
    await page.getByRole("option", { name: /E2E Picked Customer/i }).first().click();

    // The picked row replaces the search input; the helper text names the
    // reuse contract.
    await expect(page.getByText("E2E Picked Customer").first()).toBeVisible();
    await expect(contactsPosts).toEqual([]);
  });
});
