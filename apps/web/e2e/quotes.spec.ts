import { test, expect } from "@playwright/test";
import { runEmail, runPassword, pickDemoOrg } from './creds';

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
    runEmail()
  );
  await page.locator("input[type='password']").fill(
    runPassword()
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
      email: runEmail(),
      password: runPassword(),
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
  const orgId = pickDemoOrg(orgs, token);
  test.expect(orgId).toBeTruthy();

  // P46/FE-P46-M1: the marker-reuse contract, keyed on fields the
  // documents list ACTUALLY returns. The P41 lookup keyed on
  // `reference` — a field the list rows NEVER carry (verified live: the
  // row keys are amount_due, amount_paid, contact_id, contact_name,
  // currency, document_number, document_type, due_date, id, issue_date,
  // related_document_id, status, status_display, total_incl) — so the
  // find never matched and EVERY run created a new quote + converted
  // invoice pair (the duplicates accumulated per e2e:full run — a green
  // gate over a broken state contract; the reuse is now provable by
  // scripts/p46-probe-marker-reuse.js). The fix: a DEDICATED MARKER
  // CONTACT (find-or-create via the contacts endpoint's documented
  // search) plus the documents list's OWN documented filters
  // (type + status + contact_id), with the row's related_document_id
  // (a field the list DOES return) identifying the CONVERTED marker —
  // an APPROVED quote for this contact that was NOT converted (a crash
  // between create and convert) must not satisfy the reuse lookup.
  // The reference stays on the payload (the provenance survives in
  // the detail view).
  const MARKER = "E2E-P41-CONVERTED";
  let markerContacts = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/invoicing/contacts/?search=${encodeURIComponent(MARKER)}`,
      { headers: auth }
    )
  ).json()) as { results: Array<{ id: string }> };
  if (markerContacts.results.length === 0) {
    const createdContact = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/invoicing/contacts/`,
      {
        headers: { ...auth, "Content-Type": "application/json" },
        data: { name: MARKER, is_customer: true },
      }
    );
    test.expect(createdContact.ok()).toBeTruthy();
    markerContacts = {
      results: [((await createdContact.json()) as { id: string })],
    };
  }
  const markerContactId = markerContacts.results[0].id;
  test.expect(markerContactId).toBeTruthy();

  const quotesList = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/?type=SALES_QUOTE&status=APPROVED&contact_id=${markerContactId}`,
      { headers: auth }
    )
  ).json()) as {
    results: Array<{
      id: string;
      document_number: string;
      related_document_id: string | null;
      status: string;
    }>;
  };
  // the CONVERTED marker: an APPROVED quote for the dedicated marker
  // contact whose related_document_id is set (the converted invoice)
  const existing = quotesList.results.find(
    (q) => q.related_document_id !== null
  );

  let quoteId = existing?.id;
  if (!quoteId) {
    // create a DRAFT quote, then convert it (the journey's own fixture)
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
          contact_id: markerContactId,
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

  // P46/FE-P46-M1: the marker contact's OWN substrate — the converted
  // invoice is born DRAFT; ensure it is APPROVED so the contact carries
  // an outstanding invoice (the P44 receive-dialog block at the end of
  // this journey needs an INV- row in the open-documents list; the
  // pre-P46 journey leaned on Demo Trading's demo invoices implicitly —
  // an invisible cross-journey substrate dependency the dedicated
  // marker contact surfaces). Runs on BOTH paths (idempotent,
  // self-healing: a prior run's crash could leave it DRAFT).
  const markerInvoices = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&contact_id=${markerContactId}`,
      { headers: auth }
    )
  ).json()) as {
    results: Array<{ id: string; status: string; amount_due: string }>;
  };
  for (const inv of markerInvoices.results) {
    if (inv.status === "DRAFT") {
      const approved = await page.request.post(
        `${apiUrl}/api/v1/${orgId}/invoicing/documents/${inv.id}/approve/`,
        { headers: { ...auth, "Content-Type": "application/json" }, data: {} }
      );
      test.expect(approved.ok()).toBeTruthy();
    }
  }
  // P51/E2E-P51-M3: the self-sufficiency completion — the DRAFT healing
  // above cannot recover the state a prior run (or an operator) leaves
  // by SETTLING the marker invoice: every marker row PAID, nothing
  // outstanding for the P44 receive-dialog block. Executed on the base
  // tree (the second consecutive test:e2e:full run): the banking
  // journey's first-outstanding-row picker clicked THIS journey's
  // SGT-dated converted marker invoice (it sorts first by -issue_date),
  // settled it through the P9/B-3b deep link, and the P44 block then
  // failed at its INV-row visibility gate — a single-run gate can never
  // see a cross-run settle (the P46 marker-reuse class). The banking
  // picker is now pinned to its own invoice; this journey stocks its
  // own outstanding row when nothing remains (the P46 precedent — the
  // journey never leans on a substrate state it cannot restore).
  const outstandingExists = markerInvoices.results.some(
    (inv) =>
      ["APPROVED", "SENT", "OVERDUE", "PARTIALLY_PAID"].includes(inv.status) &&
      parseFloat(inv.amount_due) > 0
  );
  if (!outstandingExists) {
    const accounts = (await (
      await page.request.get(
        `${apiUrl}/api/v1/${orgId}/accounts/?account_type=REVENUE`,
        { headers: auth }
      )
    ).json()) as { results: Array<{ id: string }> };
    const revenueId = accounts.results[0]?.id;
    const taxCodes = (await (
      await page.request.get(
        `${apiUrl}/api/v1/${orgId}/gst/tax-codes/?is_active=true`,
        { headers: auth }
      )
    ).json()) as { results: Array<{ id: string; code: string }> };
    const sr = taxCodes.results.find((t) => t.code === "SR");
    test.expect(revenueId && sr).toBeTruthy();
    const issueDate = new Date().toISOString().slice(0, 10);
    const created = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/`,
      {
        headers: { ...auth, "Content-Type": "application/json" },
        data: {
          document_type: "SALES_INVOICE",
          contact_id: markerContactId,
          issue_date: issueDate,
          due_date: issueDate,
          currency: "SGD",
          reference: "E2E-P51-MARKER-STOCK",
          lines: [
            {
              account_id: revenueId!,
              description: "e2e P51 marker outstanding stock",
              quantity: 1,
              unit_price: "10.00",
              tax_code_id: sr!.id,
            },
          ],
        },
      }
    );
    test.expect(created.ok()).toBeTruthy();
    const stocked = ((await created.json()) as { id: string }).id;
    const approved = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/${stocked}/approve/`,
      { headers: { ...auth, "Content-Type": "application/json" }, data: {} }
    );
    test.expect(approved.ok()).toBeTruthy();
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

  // P44/FE-P44-M1: the URL-prefill invisible-allocation guard — the SAME
  // quote id crafted into the banking deep link
  // (/banking/?receive=1&contact=…&document={quoteId}&amount=…) must not
  // seed an allocation that rides the submit invisibly. The live probe
  // (session 89) flipped the quote PAID through this exact URL on the
  // base tree: the open-documents list showed only invoices (the quote
  // invisible) while the prefilled allocation executed on submit. The
  // visible-list guard prunes what the list does not carry: the payment
  // records, the quote stays APPROVED, and the payment carries NO
  // allocations.
  const quoteDetail = (await (
    await page.request.get(`${apiUrl}/api/v1/${orgId}/invoicing/documents/${quoteId}/`, {
      headers: auth,
    })
  ).json()) as { contact: { id: string } };

  // Self-sufficient bank account (check-then-create, the P20/X-H1
  // precedent) — the journey must stay green when run alone on a fresh
  // substrate with no bank account yet.
  let bankAccounts = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/banking/bank-accounts/?is_active=true`,
      { headers: auth }
    )
  ).json()) as { results: Array<{ id: string; account_name: string }> };
  if (bankAccounts.results.length === 0) {
    const glBankAccounts = (await (
      await page.request.get(`${apiUrl}/api/v1/${orgId}/accounts/?is_bank=true`, {
        headers: auth,
      })
    ).json()) as { results: Array<{ id: string }> };
    test.expect(glBankAccounts.results[0]?.id).toBeTruthy();
    const created = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/banking/bank-accounts/`,
      {
        headers: { ...auth, "Content-Type": "application/json" },
        data: {
          account_name: "E2E-P44-BANK",
          bank_name: "E2E P44 Bank",
          account_number: "8884440",
          currency: "SGD",
          gl_account: glBankAccounts.results[0].id,
          paynow_type: null,
        },
      }
    );
    test.expect(created.ok()).toBeTruthy();
    bankAccounts = (await (
      await page.request.get(
        `${apiUrl}/api/v1/${orgId}/banking/bank-accounts/?is_active=true`,
        { headers: auth }
      )
    ).json()) as { results: Array<{ id: string; account_name: string }> };
  }

  await page.goto(
    `/banking/?receive=1&contact=${quoteDetail.contact.id}&document=${quoteId}&amount=10.90`
  );
  // P285/A5: the dialog carries the sr-only DialogTitle beside the
  // form's own visible h3 — pinned by the dialog's accessible name.
  const receiveDialog = page.getByRole("dialog", {
    name: /receive payment/i,
  });
  await expect(receiveDialog).toBeVisible({ timeout: 15000 });

  // the open-documents list carries ONLY invoices — the quote row is the
  // pre-fix invisibility itself (asserted so the guard's substrate is
  // proven in the browser)
  await expect(receiveDialog.getByText(/QT-\d+/)).toHaveCount(0);
  await expect(
    receiveDialog.getByText(/INV-\d+/).first()
  ).toBeVisible({ timeout: 15000 });

  await receiveDialog.getByLabel("Payment amount").fill("10.90");
  await receiveDialog.getByRole("combobox").first().click();
  await page.getByRole("option").first().click();
  await receiveDialog
    .getByRole("button", { name: /receive payment/i })
    .click();

  // the form closes — the payment recorded (no 400, no validation stall)
  await expect(receiveDialog).toBeHidden({ timeout: 20000 });

  // the money truth through the API: the quote stays APPROVED with
  // nothing paid against it…
  const quoteAfter = (await (
    await page.request.get(`${apiUrl}/api/v1/${orgId}/invoicing/documents/${quoteId}/`, {
      headers: auth,
    })
  ).json()) as { status: string; amount_paid: string };
  expect(quoteAfter.status).not.toBe("PAID");
  expect(parseFloat(quoteAfter.amount_paid)).toBe(0);

  // …and the newest payment carries NO allocations (the guard pruned the
  // invisible prefill before the submit — the payload truth)
  const newestPayment = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/banking/payments/?limit=1`,
      { headers: auth }
    )
  ).json()) as { results: Array<{ id: string }> };
  test.expect(newestPayment.results[0]?.id).toBeTruthy();
  const paymentDetail = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/banking/payments/${newestPayment.results[0].id}/`,
      { headers: auth }
    )
  ).json()) as { allocations: unknown[] };
  expect(paymentDetail.allocations).toEqual([]);
});
