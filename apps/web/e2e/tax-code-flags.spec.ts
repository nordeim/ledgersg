import { test, expect } from "@playwright/test";
import { runEmail, runPassword, pickDemoOrg } from './creds';

/**
 * LEDGERSG TAX-CODE STATUTORY FLAGS (P347 — P346's API surface, consumed)
 *
 * The tax-code API has carried is_reverse_charge / is_residual_input_tax
 * since P346; the web type mirrors them and the invoice line row renders
 * the statutory hints (the P86 BCRS pattern). The spec drives the REAL
 * user path against the live stack: UI login → client-side navigation →
 * New Invoice → the line's tax select → the reverse-charge hint. No
 * submission is performed — playwright must not write financial rows.
 *
 * Opt-in: requires E2E_API_URL (live backend + Redis). Green by default:
 * without the backend these tests skip with a reason.
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");

interface LoginResponse {
  tokens: { access: string; refresh: string };
}

async function apiLoginToken(page: import("@playwright/test").Page): Promise<string> {
  const response = await page.request.post(`${apiUrl}/api/v1/auth/login/`, {
    data: { email: runEmail(), password: runPassword() },
  });
  test.expect(response.ok()).toBeTruthy();
  const body = (await response.json()) as LoginResponse;
  return body.tokens.access;
}

/** Ensure the default org has a revenue account (public API, no SQL). */
async function ensureRevenueAccount(page: import("@playwright/test").Page, token: string) {
  const auth = { Authorization: `Bearer ${token}` };
  const orgsResponse = await page.request.get(`${apiUrl}/api/v1/auth/organisations/`, {
    headers: auth,
  });
  test.expect(orgsResponse.ok()).toBeTruthy();
  const orgs = (await orgsResponse.json()) as {
    results: Array<{ org: { id: string } }>;
  };
  const orgId = pickDemoOrg(orgs, token);
  test.expect(orgId).toBeTruthy();

  const list = await page.request.get(
    `${apiUrl}/api/v1/${orgId}/accounts/?account_type=REVENUE`,
    { headers: auth }
  );
  test.expect(list.ok()).toBeTruthy();
  const listBody = (await list.json()) as { results: Array<{ id: string }> };

  if (listBody.results.length === 0) {
    const created = await page.request.post(`${apiUrl}/api/v1/${orgId}/accounts/`, {
      headers: auth,
      data: {
        code: "4900",
        name: "Test Revenue",
        account_type: "REVENUE",
        is_active: true,
      },
    });
    test.expect(created.ok()).toBeTruthy();
  }
}

/** Real UI login + client-side navigation to /invoices/new (the session
 * is memory-only — a page.goto would drop it). */
async function openNewInvoiceForm(page: import("@playwright/test").Page) {
  const token = await apiLoginToken(page);
  await ensureRevenueAccount(page, token);

  await page.goto("/login");
  await page.locator("input[type='email']").fill(runEmail());
  await page.locator("input[type='password']").fill(runPassword());
  await page.getByRole("button", { name: /sign in/i }).click();

  await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });

  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await expect(page).toHaveURL(/\/invoices\/?$/);
  await page
    .getByRole("main")
    .getByRole("link", { name: /new invoice/i })
    .first()
    .click();
  await expect(page).toHaveURL(/\/invoices\/new\/?$/);

  await expect(page.getByRole("heading", { name: /new invoice/i })).toBeVisible({
    timeout: 15000,
  });
  // the server-resolved tax rows must have arrived before the selects are
  // driven (the hint rides the resolved row, not the static fallback)
  await expect(page.getByRole("combobox", { name: "Line 1 tax code" })).toBeVisible({
    timeout: 15000,
  });
}

test.describe("Tax-code statutory flags (P347)", () => {
  test("shows the reverse-charge hint when an RC code is selected", async ({ page }) => {
    await openNewInvoiceForm(page);

    const taxSelect = page.getByRole("combobox", { name: "Line 1 tax code" });
    await taxSelect.click();
    await page.getByRole("option", { name: /^RS · / }).click();

    await expect(
      page.getByText("Reverse charge — the recipient self-assesses GST")
    ).toBeVisible();
    await expect(taxSelect).toHaveAttribute("aria-describedby", /line-1-rc-hint/);
  });

  test("clears the hint when a standard code is re-selected", async ({ page }) => {
    await openNewInvoiceForm(page);

    const taxSelect = page.getByRole("combobox", { name: "Line 1 tax code" });
    await taxSelect.click();
    await page.getByRole("option", { name: /^RS · / }).click();
    await expect(
      page.getByText("Reverse charge — the recipient self-assesses GST")
    ).toBeVisible();

    await taxSelect.click();
    await page.getByRole("option", { name: /^SR · / }).click();

    await expect(
      page.getByText("Reverse charge — the recipient self-assesses GST")
    ).toHaveCount(0);
  });
});
