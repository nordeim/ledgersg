import { test, expect } from "@playwright/test";

/**
 * LEDGERSG BCRS DEPOSIT TOGGLE TESTS (P86/F-12)
 *
 * The audit finding (report 2, F-12): is_bcrs_deposit is fully supported
 * API-side (the model, the serializers, the GST engine's statutory
 * exemption, the F5 exclusion, the quote conversion, the Peppol mapping)
 * but the invoice form had ZERO BCRS references — the flag was only
 * reachable by API clients. This spec pins the UI affordance end-to-end
 * on the live stack:
 *
 * - the toggle renders accessible (checkbox + label + the GST-exempt hint)
 * - checking it drives the engine's existing exemption in the live
 *   preview (the same memo the row always used — no engine change)
 * - the toggle is keyboard-operable (the accessible-contract gate)
 *
 * Opt-in: requires E2E_API_URL (live backend + Redis). Green by default:
 * without the backend these tests skip with a reason. NO submission is
 * performed — playwright must not write financial rows into the dev DB
 * (the invoices.spec.ts doctrine; the API-side round-trip is already
 * pinned by the backend suite's BCRS tests).
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");

async function openNewInvoiceForm(page: import("@playwright/test").Page) {
  // UI login (the real user path — in-memory session, client-side nav,
  // the invoices.spec.ts doctrine: the New Invoice link is scoped to the
  // main region because the shell header also carries one since P7/F-17)
  await page.goto("/login");
  await page.locator("input[type='email']").fill(
    process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg"
  );
  await page.locator("input[type='password']").fill(
    process.env.E2E_DEMO_PASSWORD ?? "demo1234pass"
  );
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
}

test.describe("Invoice form — BCRS deposit toggle (P86/F-12)", () => {
  test("renders the accessible BCRS toggle per line with the GST-exempt hint", async ({ page }) => {
    await openNewInvoiceForm(page);

    const toggle = page.getByRole("checkbox", { name: /BCRS deposit/i }).first();
    await expect(toggle).toBeVisible({ timeout: 30000 });
    await expect(toggle).not.toBeChecked();
    await expect(page.getByText("GST-exempt").first()).toBeVisible();
  });

  test("checking the toggle zeroes the GST slice in the live preview (the statutory exemption)", async ({ page }) => {
    await openNewInvoiceForm(page);

    await page.getByLabel("Line 1 description").first().fill("BCRS e2e deposit line");
    await page.getByLabel("Line 1 quantity").first().fill("1");
    await page.getByLabel("Line 1 unit price").first().fill("100");

    // SR 9% first: the normal preview computes the tax slice
    await expect(page.getByLabel("Line 1 total").first()).toHaveText("109.00", {
      timeout: 30000,
    });

    // the toggle: check it → the exemption removes the tax slice only
    await page.getByRole("checkbox", { name: /BCRS deposit/i }).first().check();
    await expect(page.getByLabel("Line 1 total").first()).toHaveText("100.00", {
      timeout: 30000,
    });
    await expect(page.getByRole("checkbox", { name: /BCRS deposit/i }).first()).toBeChecked();

    // unchecking restores the tax slice (the toggle is reversible)
    await page.getByRole("checkbox", { name: /BCRS deposit/i }).first().uncheck();
    await expect(page.getByLabel("Line 1 total").first()).toHaveText("109.00", {
      timeout: 30000,
    });
  });

  test("the toggle is keyboard-operable (space toggles the exemption)", async ({ page }) => {
    await openNewInvoiceForm(page);

    await page.getByLabel("Line 1 description").first().fill("Keyboard BCRS line");
    await page.getByLabel("Line 1 quantity").first().fill("1");
    await page.getByLabel("Line 1 unit price").first().fill("50");

    await expect(page.getByLabel("Line 1 total").first()).toHaveText("54.50", {
      timeout: 30000,
    });

    const toggle = page.getByRole("checkbox", { name: /BCRS deposit/i }).first();
    await toggle.focus();
    await page.keyboard.press("Space");
    await expect(page.getByLabel("Line 1 total").first()).toHaveText("50.00", {
      timeout: 30000,
    });
    await expect(toggle).toBeChecked();
  });
});
