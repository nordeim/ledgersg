import { test, expect } from "@playwright/test";

/**
 * LEDGERSG QUOTES TESTS (P8/Q-4)
 *
 * The quotes pages render real SALES_QUOTE documents and the convert flow
 * creates the linked invoice. Requires E2E_API_URL (npm run
 * test:e2e:full); skips green with a reason otherwise.
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");

async function loginViaUi(page: import("@playwright/test").Page) {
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

test("quotes page lists quotes with the New Quote + Convert affordances", async ({
  page,
}) => {
  await loginViaUi(page);

  await page.getByRole("link", { name: /^Quotes$/ }).click();
  await expect(page).toHaveURL(/\/quotes\/?$/, { timeout: 20000 });

  // The page shell is real (never the old static "Create Quote" dead button)
  await expect(page.getByRole("heading", { name: /^Quotes$/ })).toBeVisible();
  await expect(page.getByRole("link", { name: /new quote/i })).toBeVisible();
  // Truthful state: either quote rows or the explicit empty state
  const body = page.getByRole("main");
  const hasRows = await body
    .locator("table tbody tr")
    .first()
    .isVisible({ timeout: 15000 })
    .catch(() => false);
  if (!hasRows) {
    await expect(body.getByText(/no quotes yet/i)).toBeVisible();
  }
});

/**
 * P41/FE-P41-M2 — the converted-invoice link on the quote detail.
 *
 * The serializer has carried related_document for quotes since P40 (the
 * converted invoice); pre-P41 the quote DETAIL page rendered nothing about
 * where the quote went (the list shows only the CONVERTED badge — the
 * live probe on QT-00001 → INV-00031 found zero document links).
 *
 * Self-stocked through the public API (the P26 pagination-fodder
 * precedent): a converted quote is idempotently ensured (reused if the
 * marker quote already exists, created + converted otherwise). A converted
 * quote posts no journal lines (the invoice is DRAFT), matching the
 * fodder discipline.
 */
test("the quote detail links to the converted invoice (P41/FE-P41-M2)", async ({
  page,
}) => {
  // (1) Self-stock: a converted quote whose reference marks it ours.
  const loginResponse = await page.request.post(`${apiUrl}/api/v1/auth/login/`, {
    data: {
      email: process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg",
      password: process.env.E2E_DEMO_PASSWORD ?? "demo1234pass",
    },
  });
  test.expect(loginResponse.ok()).toBeTruthy();
  const token = ((await loginResponse.json()) as {
    tokens: { access: string };
  }).tokens.access;
  const auth = { Authorization: `Bearer ${token}` };

  const orgsResponse = await page.request.get(
    `${apiUrl}/api/v1/auth/organisations/`,
    { headers: auth }
  );
  test.expect(orgsResponse.ok()).toBeTruthy();
  const orgs = (await orgsResponse.json()) as {
    results: Array<{ org: { id: string } }>;
  };
  const orgId = orgs.results[0]?.org.id;
  test.expect(orgId).toBeTruthy();

  const quotesList = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/?type=SALES_QUOTE`,
      { headers: auth }
    )
  ).json()) as {
    results: Array<{
      id: string;
      document_number: string;
      reference: string | null;
      status: string;
    }>;
  };
  const MARKER = "E2E-P41-CONVERTED";
  const existing = quotesList.results.find((q) => q.reference === MARKER);

  let quoteId = existing?.id;
  if (!quoteId) {
    // create a DRAFT quote, then convert it (the journey's own fixture)
    const contacts = (await (
      await page.request.get(`${apiUrl}/api/v1/${orgId}/invoicing/contacts/?limit=1`, {
        headers: auth,
      })
    ).json()) as { results: Array<{ id: string }> };
    test.expect(contacts.results[0]?.id).toBeTruthy();

    const accounts = (await (
      await page.request.get(
        `${apiUrl}/api/v1/${orgId}/accounts/?account_type=REVENUE`,
        { headers: auth }
      )
    ).json()) as { results: Array<{ id: string }> };
    const revenueId = accounts.results[0]?.id;

    const taxCodes = (await (
      await page.request.get(`${apiUrl}/api/v1/${orgId}/gst/tax-codes/?is_active=true`, {
        headers: auth,
      })
    ).json()) as { results: Array<{ id: string; code: string }> };
    const sr = taxCodes.results.find((t) => t.code === "SR");
    test.expect(sr).toBeTruthy();

    const issueDate = new Date().toISOString().slice(0, 10);
    const createdQuote = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/`,
      {
        headers: { ...auth, "Content-Type": "application/json" },
        data: {
          document_type: "SALES_QUOTE",
          contact_id: contacts.results[0].id,
          issue_date: issueDate,
          due_date: issueDate,
          currency: "SGD",
          reference: MARKER,
          lines: [
            {
              account_id: revenueId,
              description: "e2e P41 converted-link journey",
              quantity: 1,
              unit_price: "10.00",
              tax_code_id: sr!.id,
            },
          ],
        },
      }
    );
    test.expect(createdQuote.ok()).toBeTruthy();
    quoteId = ((await createdQuote.json()) as { id: string }).id;

    const converted = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/invoicing/quotes/convert/`,
      {
        headers: { ...auth, "Content-Type": "application/json" },
        data: { quote_id: quoteId },
      }
    );
    test.expect(converted.ok()).toBeTruthy();
  }

  // (2) The browser journey: the quote detail carries the linked badge and
  // the link actually navigates to the converted invoice's detail page.
  await loginViaUi(page);
  await page.goto(`/quotes/${quoteId}`);
  const heading = page.getByRole("heading", { name: /^QT-\d+/, level: 1 });
  await expect(heading).toBeVisible({ timeout: 15000 });
  // the quote's own number (the h1 the journey lands on)
  const quoteNumber = ((await heading.innerText()).match(/QT-\d+/) || [""])[0];
  expect(quoteNumber).toMatch(/^QT-\d+$/);

  // P42/FE-P42-H1: the email Send button renders DISABLED on the quote —
  // the converted quote is APPROVED with a contact email, so the pre-P42
  // gate rendered it ENABLED while the P39 backend gate refuses every
  // SALES_QUOTE with a 400 (the live-probed QT-00004 chain: the enabled
  // button, the click's failure toast verbatim, the executed 400).
  await expect(page.getByRole("button", { name: "Send", exact: true })).toBeDisabled();

  const convertedLink = page.getByRole("link", {
    name: /converted invoice INV-\d+/i,
  });
  await expect(convertedLink).toBeVisible({ timeout: 15000 });

  await convertedLink.click();
  await expect(
    page.getByRole("heading", { name: /^INV-\d+$/, level: 1 })
  ).toBeVisible({ timeout: 15000 });

  // P43/FE-P43-M1: the wrong-route block — the SAME quote opened under the
  // /invoices/ route (a pasted id or a stale pre-P8 bookmark) must render
  // the document's own truth, not the route's claim: the pre-P43 page
  // rendered INVOICE framing with the Send button ENABLED (the live-probed
  // failure toast: "Cannot email document. Document type is 'SALES_QUOTE'…"),
  // Send via InvoiceNow visible, the Record Payment deep-link carrying the
  // QUOTE id (the P41 invisible-allocation chain), Convert absent, and the
  // converted badge absent. The response-derived branch self-corrects the
  // wrong route: QUOTATION framing, the Send button DISABLED, no Record
  // Payment, the converted badge rendering.
  await page.goto(`/invoices/${quoteId}`);
  await expect(
    page.getByRole("heading", { name: /^QT-\d+/, level: 1 })
  ).toBeVisible({ timeout: 15000 });
  const wrongRouteFrame = page.locator("h3").first();
  await expect(wrongRouteFrame).toHaveText("QUOTATION", { timeout: 15000 });
  await expect(
    page.getByRole("button", { name: "Send", exact: true })
  ).toBeDisabled();
  await expect(
    page.getByRole("link", { name: /Record Payment/i })
  ).toHaveCount(0);
  await expect(
    page.getByRole("link", { name: /converted invoice INV-\d+/i })
  ).toBeVisible({ timeout: 15000 });
});
