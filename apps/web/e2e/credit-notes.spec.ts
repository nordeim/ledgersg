import { test, expect } from "@playwright/test";
import { runEmail, runPassword, pickDemoOrg } from './creds';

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
    runEmail()
  );
  await page.locator("input[type='password']").fill(
    runPassword()
  );
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });
}

/**
 * P47/FE-P47-M3: the journey's own non-void credit-note row.
 *
 * The P40 journeys' row lookup assumed page 1 of the credit-notes list
 * carries a non-void row; 31 accumulated VOID credit notes (one per
 * e2e:full run — the P45 journey's own cap-hygiene voids) filled page 1
 * and the lookup found nothing — a substrate-coupled fragility,
 * live-proven on this tree. The self-sufficient form: find-or-create a
 * DRAFT credit note through the API (DRAFT is non-void, journal-safe,
 * nets nothing in the aged/dashboard arithmetic), then SEARCH its
 * number in the UI list — the search narrows to exactly our row, robust
 * against any accumulation (no page-1 dependency). Created once,
 * reused across runs (the find returns the standing DRAFT row).
 */
async function resolveJourneyCreditNote(page: import("@playwright/test").Page) {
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

  const orgs = (await (
    await page.request.get(`${apiUrl}/api/v1/auth/organisations/`, {
      headers: auth,
    })
  ).json()) as { results: Array<{ org: { id: string } }> };
  const orgId = pickDemoOrg(orgs, token);
  test.expect(orgId).toBeTruthy();

  // the find: a standing DRAFT credit note carrying its original (the
  // list's own documented filters — fields the rows DO return)
  const drafts = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&status=DRAFT`,
      { headers: auth }
    )
  ).json()) as {
    results: Array<{
      id: string;
      document_number: string;
      related_document_id: string | null;
    }>;
  };
  const existing = drafts.results.find((d) => d.related_document_id !== null);
  if (existing) {
    return { documentNumber: existing.document_number, auth, orgId };
  }

  // the create: a DRAFT CN correcting Demo Trading's first APPROVED
  // invoice (the same-contact rule; the demo substrate's own contact —
  // never the P45 marker contact, whose remaining-creditable arithmetic
  // the P45/P46 journeys pin at the full 1,090.00)
  const demoContacts = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/invoicing/contacts/?search=${encodeURIComponent("Demo Trading")}`,
      { headers: auth }
    )
  ).json()) as { results: Array<{ id: string }> };
  const demoContactId = demoContacts.results[0]?.id;
  test.expect(demoContactId).toBeTruthy();

  const demoInvoices = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&status=APPROVED&contact_id=${demoContactId}`,
      { headers: auth }
    )
  ).json()) as { results: Array<{ id: string }> };
  const originalId = demoInvoices.results[0]?.id;
  test.expect(originalId).toBeTruthy();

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
  test.expect(sr).toBeTruthy();

  const issueDate = new Date().toISOString().slice(0, 10);
  const created = await page.request.post(
    `${apiUrl}/api/v1/${orgId}/invoicing/documents/`,
    {
      headers: { ...auth, "Content-Type": "application/json" },
      data: {
        document_type: "SALES_CREDIT_NOTE",
        contact_id: demoContactId,
        issue_date: issueDate,
        due_date: issueDate,
        currency: "SGD",
        reference: "E2E-P40-JOURNEY-ROW",
        related_document_id: originalId,
        lines: [
          {
            account_id: revenueId,
            description: "e2e P40 journey row (a non-void CN for the list)",
            quantity: 1,
            unit_price: "10.00",
            tax_code_id: sr!.id,
          },
        ],
      },
    }
  );
  test.expect(created.ok()).toBeTruthy();
  const documentNumber = ((await created.json()) as {
    document_number: string;
  }).document_number;
  // P100/A18: a DRAFT credit note carries its non-legal reference
  // (DRAFT-<hex12>) — the legal CN- number is allocated at approval.
  test.expect(documentNumber).toMatch(/^DRAFT-[0-9a-f]{12}$/);
  return { documentNumber, auth, orgId };
}

test.describe("Credit notes journey (P40 — the entry path + the reference + the payment-state truth)", () => {
  test("the type filter surfaces credit notes and the detail page carries the truth", async ({ page }) => {
    // P47/FE-P47-M3: the journey's own non-void row (find-or-create a
    // DRAFT CN through the API; the UI lookup SEARCHES its number — no
    // page-1 dependency on the accumulated VOID rows)
    const { documentNumber } = await resolveJourneyCreditNote(page);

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
    // journey's own credit-note row surfaces (the entry path that never
    // existed). P45 alignment: the P45 creation journey's cap-hygiene void
    // legitimately introduces VOID credit-note rows to the list — this
    // journey opens a NON-VOID credit note (the DRAFT row it resolved,
    // pinned by its own document number through the list's search),
    // never a voided one (whose payment state never renders).
    // The status badge lives in its own cell outside the row link, so
    // the void filter applies at the ROW level.
    await typeFilter.selectOption("SALES_CREDIT_NOTE");
    await expect(
      page.getByRole("heading", { name: /^Credit notes$/, level: 1 })
    ).toBeVisible();
    // the search narrows the list to exactly the journey's row (the
    // P26 server-side search on document number — robust against any
    // VOID-row accumulation past the first page)
    await page
      .getByRole("textbox", { name: /search credit notes/i })
      .fill(documentNumber);
    const cnRow = page
      .locator("tr", { hasNotText: /void/i })
      .getByRole("link", { name: new RegExp(documentNumber, "i") });
    await expect(cnRow).toBeVisible({ timeout: 15000 });
    // the row link carries the reference + the type chip — pin just the
    // reference (P100/A18: the DRAFT CN carries DRAFT-<hex12>)
    const cnNumber = ((await cnRow.innerText()).match(/DRAFT-[0-9a-f]{12}/) || [""])[0];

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
    // P47/FE-P47-M3: the same self-sufficient row resolution (the
    // shared DRAFT credit note — non-void, searchable by its number)
    const { documentNumber } = await resolveJourneyCreditNote(page);

    await uiLogin(page);

    await page.getByRole("link", { name: /^Invoices$/ }).click();
    const typeFilter = page.getByLabel(/filter by document type/i);
    await expect(typeFilter).toBeVisible({ timeout: 15000 });
    await typeFilter.selectOption("SALES_CREDIT_NOTE");
    // the search narrows to the journey's own row (no page-1 dependency
    // on the accumulated VOID credit notes)
    await page
      .getByRole("textbox", { name: /search credit notes/i })
      .fill(documentNumber);
    const cnRow = page
      .locator("tr", { hasNotText: /void/i })
      .getByRole("link", { name: new RegExp(documentNumber, "i") });
    await expect(cnRow).toBeVisible({ timeout: 15000 });
    await cnRow.click();

    // wait for the detail page before the toolbar interaction (the
    // client-side navigation needs its data before the button exists)
    const heading = page.getByRole("heading", {
      name: /^DRAFT-[0-9a-f]{12}/,
      level: 1,
    });
    await expect(heading).toBeVisible({ timeout: 15000 });
    // capture the reference BEFORE the dialog opens — Radix marks the page
    // aria-hidden while the dialog is mounted, hiding the h1 from role
    // queries (innerTex would block forever behind the overlay)
    const cnNumber =
      ((await heading.innerText()).match(/DRAFT-[0-9a-f]{12}/) || [""])[0];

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

/**
 * P46/FE-P46-M1: the shared marker bootstrap — find-or-create the
 * DEDICATED MARKER CONTACT (the contacts endpoint's documented search,
 * the p10 helper's own convention), then find-or-create the marker
 * invoice (an APPROVED 1,090.00 SALES_INVOICE). Returns the API context
 * + the marker invoice's id. Idempotent (check-then-create on both
 * layers) and REUSABLE across runs — the contract the P45 lookup broke
 * (it keyed on `reference`, a field the documents-list rows NEVER
 * return, so every run minted a new invoice; 11 duplicates accumulated
 * before the fix — the reuse provable by
 * scripts/p46-probe-marker-reuse.js).
 */
async function resolveMarkerOriginal(page: import("@playwright/test").Page) {
  // (1) Self-stock (the P41/P44 self-sufficiency convention): an
  // APPROVED invoice with the P45 marker — created once, reused across
  // runs (the journey's own credit notes are voided at the end, so the
  // cumulative-cap arithmetic stays stable).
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

  const orgs = (await (
    await page.request.get(`${apiUrl}/api/v1/auth/organisations/`, {
      headers: auth,
    })
  ).json()) as { results: Array<{ org: { id: string } }> };
  const orgId = pickDemoOrg(orgs, token);
  test.expect(orgId).toBeTruthy();

  // P46/FE-P46-M1: the marker-reuse contract, keyed on fields the
  // documents list ACTUALLY returns. The P45 lookup keyed on
  // `reference` — a field the list rows NEVER carry (verified live:
  // the row keys are amount_due, amount_paid, contact_id,
  // contact_name, currency, document_number, document_type, due_date,
  // id, issue_date, related_document_id, status, status_display,
  // total_incl) — so the find never matched and EVERY run created a
  // new APPROVED 1,090.00 invoice (11 duplicates accumulated before
  // the fix — a green gate over a broken state contract; the reuse is
  // now provable by scripts/p46-probe-marker-reuse.js). The fix: a
  // DEDICATED MARKER CONTACT (find-or-create via the contacts
  // endpoint's documented search — the p10 helper's own convention)
  // plus the documents list's OWN documented filters
  // (type + status + contact_id). The reference stays on the payload
  // (the provenance survives in the detail view).
  const MARKER = "E2E-P45-ORIGINAL";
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
        // P129: the address keeps the >S$1,000 original approvable
        // under the full tax-invoice gate.
        data: {
          name: MARKER,
          is_customer: true,
          address_line_1: "1 Raffles Place",
          city: "Singapore",
        },
      }
    );
    test.expect(createdContact.ok()).toBeTruthy();
    markerContacts = {
      results: [((await createdContact.json()) as { id: string })],
    };
  }
  const markerContactId = markerContacts.results[0].id;
  test.expect(markerContactId).toBeTruthy();

  const invoicesList = (await (
    await page.request.get(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/?type=SALES_INVOICE&status=APPROVED&contact_id=${markerContactId}`,
      { headers: auth }
    )
  ).json()) as {
    results: Array<{ id: string; status: string }>;
  };
  // the FIRST APPROVED invoice for the dedicated marker contact IS the
  // marker (deterministic — the contact exists only for this journey)
  let originalId = invoicesList.results[0]?.id;

  if (!originalId) {
    const accounts = (await (
      await page.request.get(
        `${apiUrl}/api/v1/${orgId}/accounts/?account_type=REVENUE`,
        { headers: auth }
      )
    ).json()) as { results: Array<{ id: string }> };
    const revenueId = accounts.results[0]?.id;
    test.expect(revenueId).toBeTruthy();

    const taxCodes = (await (
      await page.request.get(
        `${apiUrl}/api/v1/${orgId}/gst/tax-codes/?is_active=true`,
        { headers: auth }
      )
    ).json()) as { results: Array<{ id: string; code: string }> };
    const sr = taxCodes.results.find((t) => t.code === "SR");
    test.expect(sr).toBeTruthy();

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
          reference: MARKER,
          lines: [
            {
              account_id: revenueId,
              description: "e2e P45 original invoice",
              quantity: 1,
              unit_price: "1000.00",
              tax_code_id: sr!.id,
            },
          ],
        },
      }
    );
    test.expect(created.ok()).toBeTruthy();
    originalId = ((await created.json()) as { id: string }).id;

    // The CTA gates on issued statuses — approve the fresh invoice (the
    // substrate's own fiscal window covers the demo dates).
    const approved = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/${originalId}/approve/`,
      { headers: { ...auth, "Content-Type": "application/json" } }
    );
    test.expect(approved.ok()).toBeTruthy();
  }
  return { originalId: originalId!, auth, orgId: orgId! };
}

test.describe("Credit note creation (P45 — the follow-through of the void dialog's own instruction)", () => {
  test("the issue-credit-note CTA creates a credit note against the invoice", async ({ page }) => {
    // (1) Self-stock (the P41/P44 self-sufficiency convention): an
    // APPROVED invoice with the P45 marker — created once, reused across
    // runs (the journey's own credit notes are voided at the end, so the
    // cumulative-cap arithmetic stays stable).
    const { originalId, auth, orgId } = await resolveMarkerOriginal(page);

    // (2) The browser journey: the invoice detail carries the CTA.
    await uiLogin(page);
    await page.goto(`/invoices/${originalId}`);
    const invHeading = page.getByRole("heading", { name: /^INV-\d+/, level: 1 });
    await expect(invHeading).toBeVisible({ timeout: 15000 });
    const originalNumber = (
      (await invHeading.innerText()).match(/INV-\d+/) || [""]
    )[0];

    // P45/FE-P45-M1: the void dialog's own instruction finally has its
    // follow-through — the CTA on an issued invoice.
    const cta = page.getByRole("link", { name: /issue credit note/i });
    await expect(cta).toBeVisible();
    await cta.click();
    await expect(page).toHaveURL(
      new RegExp(`/invoices/${originalId}/credit-note/?$`)
    );

    // The form renders the original's context + the remaining creditable.
    await expect(
      page.getByRole("heading", { name: /^New Credit Note$/ })
    ).toBeVisible({ timeout: 15000 });
    await expect(
      page.getByText(`Credit note against ${originalNumber}`)
    ).toBeVisible();
    await expect(page.getByText(/Remaining creditable/i)).toBeVisible();
    // the locked contact is displayed as context — never a picker
    await expect(
      page.getByText(/Customer \(locked\)/i)
    ).toBeVisible();

    // Fill the line like a user: description + account + price.
    await page
      .getByLabel(/line 1 description/i)
      .fill("e2e P45 correction — returned goods");
    await page.getByRole("combobox", { name: /line 1 account/i }).click();
    await page.getByRole("option").first().click();
    await page.getByLabel(/line 1 unit price/i).fill("10");

    // The sidebar's live total reflects the entry (the useWatch fix —
    // 10.00 + 9% SR GST = 10.90).
    await expect(page.getByText("10.90").first()).toBeVisible({
      timeout: 10000,
    });

    await page.getByRole("button", { name: /issue credit note/i }).click();

    // The created credit note's detail page: the P40 credit framing
    // (P100/A18: the DRAFT CN carries its DRAFT-<hex12> reference).
    const cnHeading = page.getByRole("heading", {
      name: /^DRAFT-[0-9a-f]{12}/,
      level: 1,
    });
    await expect(cnHeading).toBeVisible({ timeout: 15000 });
    const cnNumber =
      ((await cnHeading.innerText()).match(/DRAFT-[0-9a-f]{12}/) || [""])[0];
    await expect(page.getByText("Amount Applied")).toBeVisible();
    await expect(
      page.getByRole("link", {
        name: new RegExp(`original invoice ${originalNumber}`, "i"),
      })
    ).toBeVisible();

    // (3) The money truth through the API: the CN exists, DRAFT, corrects
    // the original, same contact, the entered total.
    const cnDetail = (await (
      await page.request.get(
        `${apiUrl}/api/v1/${orgId}/invoicing/documents/?type=SALES_CREDIT_NOTE&related_document_id=${originalId}`,
        { headers: auth }
      )
    ).json()) as {
      results: Array<{
        id: string;
        document_number: string;
        status: string;
        total_incl: string;
        contact_id: string;
      }>;
    };
    // P45/BE-P45-M1: the new related_document_id filter surfaces the CN
    // created through the UI (the already-credited query, live).
    const createdCn = cnDetail.results.find(
      (d) => d.document_number === cnNumber
    );
    test.expect(createdCn).toBeTruthy();
    test.expect(createdCn!.status).toBe("DRAFT");
    test.expect(createdCn!.total_incl).toBe("10.9000");

    const originalDetail = (await (
      await page.request.get(
        `${apiUrl}/api/v1/${orgId}/invoicing/documents/${originalId}/`,
        { headers: auth }
      )
    ).json()) as { contact: { id: string } };
    test.expect(createdCn!.contact_id).toBe(originalDetail.contact.id);

    // (4) The cap-stability hygiene (the P11 void path — a DRAFT simply
    // retires; voided CNs are excluded from the backend's cumulative
    // cap, so the marker invoice stays reusable across runs).
    const voided = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/invoicing/documents/${createdCn!.id}/void/`,
      {
        headers: { ...auth, "Content-Type": "application/json" },
        data: { reason: "E2E-P45 cap hygiene — voided after the journey's assertions" },
      }
    );
    test.expect(voided.ok()).toBeTruthy();
  });

  // P46/FE-P46-M2: the credit-line pre-copy — the OPT-IN copy button (the
  // P45 register's own "suggested next"). Reuses the SAME marker bootstrap
  // (self-sufficient). No submit — this block adds NO substrate (the submit
  // path is the P45 test's; the serial file order runs the P45 test first,
  // so its cap-hygiene void has restored the marker's remaining creditable
  // to the full total — the same boundary a fresh marker would give).
  test("the copy-lines button pre-fills the form from the original (P46/FE-P46-M2)", async ({ page }) => {
    const { originalId } = await resolveMarkerOriginal(page);

    await uiLogin(page);
    await page.goto(`/invoices/${originalId}`);
    const cta = page.getByRole("link", { name: /issue credit note/i });
    await expect(cta).toBeVisible();
    await cta.click();
    await expect(page).toHaveURL(
      new RegExp(`/invoices/${originalId}/credit-note/?$`)
    );
    await expect(
      page.getByRole("heading", { name: /^New Credit Note$/ })
    ).toBeVisible({ timeout: 15000 });

    // the opt-in copy button is visible (the original carries a line)
    const copyButton = page.getByRole("button", {
      name: /copy lines from INV-\d+/i,
    });
    await expect(copyButton).toBeVisible();

    // the form starts EMPTY (the P45 safe-start design carried)
    await expect(page.getByLabel(/line 1 description/i)).toHaveValue("");

    await copyButton.click();

    // the original's line landed in the editor (the description verbatim;
    // the price at the row's display scale — the MoneyInput's thousands
    // separator + 4 decimals)
    await expect(page.getByLabel(/line 1 description/i)).toHaveValue(
      "e2e P45 original invoice"
    );
    await expect(page.getByLabel(/line 1 unit price/i)).toHaveValue("1,000.0000");

    // the sidebar total = the original's total (1000.00 + 9% GST =
    // 1090.00, the toFixed(2) display — no thousands separator)
    await expect(page.getByText("1090.00").first()).toBeVisible({
      timeout: 10000,
    });

    // the equality boundary: the copied total EQUALS the remaining
    // creditable — the pre-flight warning must NOT fire (the ≤ contract,
    // the live twin of the P45 spec's control (vii))
    await expect(
      page.getByText(/exceeds the remaining creditable/i)
    ).toHaveCount(0);

    // the button disables after the copy (never clobbers user edits)
    await expect(copyButton).toBeDisabled();
  });
});
