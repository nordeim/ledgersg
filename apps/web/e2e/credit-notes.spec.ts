import { test, expect } from "@playwright/test";

/**
 * LEDGERSG CREDIT-NOTES JOURNEY TESTS (P40)
 *
 * The end-to-end proof of the P40 sprint's three High findings in one
 * browser journey: the credit-note ENTRY PATH (the invoices page's type
 * filter — pre-P40 NO UI navigation reached a credit note: the list
 * hardcoded type=SALES_INVOICE and the detail page was a phantom
 * surface reachable only by pasting its URL), the ORIGINAL-INVOICE
 * REFERENCE (the detail serializer omitted related_document — the
 * reference the customer-facing PDF has carried since P37 was
 * invisible on the operator surface), and the PAYMENT-STATE SEMANTICS
 * (the detail page rendered "Amount Paid / Amount Due" with the due
 * value in alert red — presenting the credit as a customer debt).
 *
 * Backend-gated (the E2E_API_URL convention): the demo substrate
 * bootstrap (scripts/bootstrap_demo_substrate_session40.sh, step 4b)
 * provides the fixture — an APPROVED CN-00001 whose related_document
 * points at a real INV- number. No financial writes.
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");

async function uiLogin(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.locator("input[type='email']").fill(
    process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg"
  );
  await page.locator("input[type='password']").fill(
    process.env.E2E_DEMO_PASSWORD ?? "demo1234pass"
  );
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });
}

test.describe("Credit notes journey (P40 — the entry path + the reference + the payment-state truth)", () => {
  test("the type filter surfaces credit notes and the detail page carries the truth", async ({ page }) => {
    await uiLogin(page);

    // (1) The entry path: the invoices page carries the type filter,
    // defaulting to Invoices (byte-identical to the pre-P40 view).
    await page.getByRole("link", { name: /^Invoices$/ }).click();
    const typeFilter = page.getByLabel(/filter by document type/i);
    await expect(typeFilter).toBeVisible({ timeout: 15000 });
    await expect(
      page.getByRole("heading", { name: /^Invoices$/, level: 1 })
    ).toBeVisible();
    await expect(typeFilter).toHaveValue("SALES_INVOICE");

    // (2) The default view stays the invoice-only lockout (P9/C-2) —
    // no CN- row before the filter changes.
    await expect(page.getByRole("cell", { name: /CN-\d+/ })).toHaveCount(0);

    // (3) Selecting Credit notes re-queries: the heading follows and the
    // demo credit note row surfaces (the entry path that never existed).
    await typeFilter.selectOption("SALES_CREDIT_NOTE");
    await expect(
      page.getByRole("heading", { name: /^Credit notes$/, level: 1 })
    ).toBeVisible();
    const cnRow = page.getByRole("link", { name: /CN-\d+/ }).first();
    await expect(cnRow).toBeVisible({ timeout: 15000 });
    // the row link carries the number + the type chip — pin just the number
    const cnNumber = ((await cnRow.innerText()).match(/CN-\d+/) || [""])[0];

    // (4) The detail page: the payment-state semantics (Applied /
    // Unapplied — never the invoice's Amount Due) and the original-
    // invoice reference block (the P37 PDF pattern, on the web).
    await cnRow.click();
    await expect(
      page.getByRole("heading", { name: new RegExp(`^${cnNumber}$`), level: 1 })
    ).toBeVisible({ timeout: 15000 });

    await expect(page.getByText("Amount Applied")).toBeVisible();
    await expect(page.getByText("Amount Unapplied")).toBeVisible();
    await expect(page.getByText("Amount Due")).toHaveCount(0);
    await expect(page.getByText("Amount Paid")).toHaveCount(0);

    // (4b) P41/FE-P41-H1: Record Payment is an invoice workflow — the
    // receive-payment form's allocation list shows only invoices, so a CN
    // prefill rode the submit as an INVISIBLE allocation. The affordance
    // must not render on a credit note.
    await expect(
      page.getByRole("link", { name: /record payment/i })
    ).toHaveCount(0);

    const originalLink = page.getByRole("link", {
      name: /original invoice INV-\d+/i,
    });
    await expect(originalLink).toBeVisible();
    await expect(originalLink).toHaveAttribute(
      "href",
      /\/invoices\/[0-9a-f-]{36}\/?$/
    );

    // (5) The reference actually navigates to the original invoice.
    await originalLink.click();
    await expect(
      page.getByRole("heading", { name: /^INV-\d+$/, level: 1 })
    ).toBeVisible({ timeout: 15000 });
    // the original invoice keeps its own payment-state vocabulary
    await expect(page.getByText("Amount Due")).toBeVisible();
  });

  test("the credit-note void dialog names the credit note (the noun truth)", async ({ page }) => {
    await uiLogin(page);

    await page.getByRole("link", { name: /^Invoices$/ }).click();
    const typeFilter = page.getByLabel(/filter by document type/i);
    await expect(typeFilter).toBeVisible({ timeout: 15000 });
    await typeFilter.selectOption("SALES_CREDIT_NOTE");
    const cnRow = page.getByRole("link", { name: /CN-\d+/ }).first();
    await expect(cnRow).toBeVisible({ timeout: 15000 });
    await cnRow.click();

    // wait for the detail page before the toolbar interaction (the
    // client-side navigation needs its data before the button exists)
    const heading = page.getByRole("heading", { name: /^CN-\d+/, level: 1 });
    await expect(heading).toBeVisible({ timeout: 15000 });
    // capture the number BEFORE the dialog opens — Radix marks the page
    // aria-hidden while the dialog is mounted, hiding the h1 from role
    // queries (innerTex would block forever behind the overlay)
    const cnNumber = ((await heading.innerText()).match(/CN-\d+/) || [""])[0];

    await page.getByRole("button", { name: /^void$/i }).click();
    await expect(
      page.getByText(`Void credit note ${cnNumber}?`)
    ).toBeVisible();
    // the invoice-specific clause does not render on the credit-note branch
    await expect(
      page.getByText(/paid invoices require a credit note instead/i)
    ).toHaveCount(0);
    await page.getByRole("button", { name: /cancel/i }).click();
  });
});
