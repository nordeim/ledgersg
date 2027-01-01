import { test, expect } from "@playwright/test";
import { runEmail, runPassword, pickDemoOrg } from './creds';

/**
 * LEDGERSG BANKING TESTS (P9/B-1..B-6)
 *
 * The complete payment workflow through the real UI: create a bank
 * account (the B-4 dialog), settle an invoice (Record Payment deep link +
 * contact picker + allocation, B-3/B-3b), import a statement (real
 * multipart, B-1), see the match suggestion render (B-2), and reconcile
 * (B-6's surface). Requires E2E_API_URL (npm run test:e2e:full); skips
 * green with a reason otherwise.
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(
  !apiUrl,
  "requires E2E_API_URL (live backend) — run via npm run test:e2e:full"
);

// The three tests are a WORKFLOW CHAIN sharing live data (test 2 needs
// test 1's bank account; test 3 needs test 2's payment) — the config's
// fullyParallel would race them against each other.
test.describe.configure({ mode: "serial" });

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

/**
 * P11 re-run truth: this spec settles its invoice, so the fixture it relied
 * on ("the bootstrap-approved one") is consumed by the previous run. It now
 * creates its own outstanding invoice via the API — unique reference per
 * run, DRAFT → APPROVED (journal posted), so every re-run has a row to
 * settle regardless of what earlier runs consumed.
 *
 * P51/E2E-P51-M3: the helper now RETURNS its own invoice (id + number) —
 * the settle test's row picker historically clicked the FIRST
 * /Approved|Sent|…/ row of the invoices list, and on the SECOND suite run
 * against the same substrate that row is NOT this helper's invoice: the
 * quotes journey's converted marker invoice carries the SGT-stamped
 * issue_date (the convert flow stamps timezone.localdate() — one day ahead
 * of the UTC-stamped helper invoice in the 16:00-24:00 UTC window), so it
 * sorts FIRST by -issue_date and the settle test paid IT (executed:
 * RCP-00006 settled INV-00022, breaking the quotes journey's own P44
 * receive-dialog block on the same run — the P46 marker-reuse class, the
 * run-stability variant: a single-run gate can never see it).
 */
async function ensureOutstandingInvoice(
  page: import("@playwright/test").Page
): Promise<{ id: string; documentNumber: string }> {
  const login = await page.request.post(`${apiUrl}/api/v1/auth/login/`, {
    data: {
      email: runEmail(),
      password: runPassword(),
    },
  });
  test.expect(login.ok()).toBeTruthy();
  const token = ((await login.json()) as { tokens: { access: string } }).tokens
    .access;
  const auth = { Authorization: `Bearer ${token}` };

  // P21/BE-M6: the unified list envelope ({results, count}).
  const orgs = (await (
    await page.request.get(`${apiUrl}/api/v1/auth/organisations/`, {
      headers: auth,
    })
  ).json()) as { results: Array<{ org: { id: string } }> };
  const orgId = pickDemoOrg(orgs, token);

  // P20/X-H1: this helper must be SELF-SUFFICIENT for the contact too —
  // it runs in the SECOND spec file (alphabetical order), and on a fresh
  // DB nothing before it creates a contact (p10's picker helper runs
  // 7th). The old `contacts.results[0]?.id` assert made the first full
  // run against a fresh database fail exactly here (red run 1, green run
  // 2 — the flake-by-ordering the cross-cutting audit diagnosed).
  // Idempotent + run-unique, exactly like the invoice below.
  let contactId = undefined as string | undefined;
  const contacts = (await (
    await page.request.get(`${apiUrl}/api/v1/${orgId}/invoicing/contacts/`, {
      headers: auth,
    })
  ).json()) as { results: Array<{ id: string; name: string }> };
  contactId = contacts.results[0]?.id;
  if (!contactId) {
    const suffix = Date.now().toString(36);
    const created = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/invoicing/contacts/`,
      {
        headers: { ...auth, "Content-Type": "application/json" },
        data: {
          name: `E2E Banking Customer ${suffix}`,
          contact_type: "CUSTOMER",
          email: `e2e-banking-${suffix}@example.com`,
        },
      }
    );
    test.expect(created.ok()).toBeTruthy();
    contactId = ((await created.json()) as { id: string }).id;
  }

  const accounts = (await (
    await page.request.get(`${apiUrl}/api/v1/${orgId}/accounts/?is_active=true`, {
      headers: auth,
    })
  ).json()) as { results: Array<{ id: string; code: string; account_type: string }> };
  const revenue = accounts.results.find(
    (a) => a.code === "4100" && a.account_type === "REVENUE"
  );
  const codes = (await (
    await page.request.get(`${apiUrl}/api/v1/${orgId}/gst/tax-codes/?is_active=true`, {
      headers: auth,
    })
  ).json()) as { results: Array<{ id: string; code: string; rate: string }> };
  const sr = codes.results.find((c) => c.code === "SR" && c.rate === "0.0900");
  if (!revenue || !sr) {
    throw new Error("revenue account 4100 or SR tax code missing — run the seed");
  }

  const created = await page.request.post(
    `${apiUrl}/api/v1/${orgId}/invoicing/documents/`,
    {
      headers: auth,
      data: {
        document_type: "SALES_INVOICE",
        contact_id: contactId,
        issue_date: new Date().toISOString().slice(0, 10),
        reference: `E2E-PAY-${Date.now()}`,
        lines: [
          {
            account_id: revenue.id,
            description: "E2E payment-settlement invoice",
            quantity: "1.0000",
            unit_price: "80.0000",
            tax_code_id: sr.id,
          },
        ],
      },
    }
  );
  test.expect(created.ok()).toBeTruthy();
  const doc = (await created.json()) as { id: string };
  const approved = await page.request.post(
    `${apiUrl}/api/v1/${orgId}/invoicing/documents/${doc.id}/approve/`,
    { headers: auth, data: {} }
  );
  test.expect(approved.ok()).toBeTruthy();
  // P51/E2E-P51-M3: the caller pins its row to THIS invoice (never the
  // list's first outstanding row — see the helper's docstring).
  const approvedDoc = (await approved.json()) as {
    id: string;
    document_number: string;
  };
  return { id: approvedDoc.id, documentNumber: approvedDoc.document_number };
}

test("bank account dialog creates a real account (P9/B-4)", async ({ page }) => {
  await loginViaUi(page);

  await page.getByRole("link", { name: /^Banking$/ }).click();
  await expect(page).toHaveURL(/\/banking\/?$/, { timeout: 20000 });

  // The dead buttons are live: the dialog opens from either branch
  // (empty state or populated header).
  await page
    .getByRole("button", { name: /add bank account|add account/i })
    .first()
    .click();

  // Unique per run — the workflow is re-runnable against a live DB (the
  // duplicate account_number would 400 on a second pass).
  const runId = Date.now().toString(36);
  const dialog = page.getByRole("dialog");
  await dialog.getByLabel(/account name/i).fill(`E2E Operating ${runId}`);
  await dialog.getByLabel(/bank name/i).fill("Development Bank");
  await dialog.getByLabel(/account number/i).fill(`8888-${runId}`);
  // GL account: the seeded 1100 bank-type series (filterable since P9/C-4)
  await dialog.getByLabel(/gl account/i).selectOption({ index: 1 });
  await dialog.getByRole("button", { name: /add account/i }).click();

  // The account appears in the list and the dialog closed.
  await expect(page.getByText(`E2E Operating ${runId}`)).toBeVisible({
    timeout: 15000,
  });
  await expect(page.getByRole("dialog")).toBeHidden();
});

test("record payment settles an invoice end to end (P9/B-3, B-3b)", async ({ page }) => {
  const own = await ensureOutstandingInvoice(page);
  await loginViaUi(page);

  // Find this run's OWN invoice (the P51/M3 run-stability fix — the
  // pre-P51 picker took the FIRST /Approved|…/ row of the list, which on
  // a second run against the same substrate is the quotes journey's
  // SGT-dated converted marker invoice, not this run's own). Pin the row
  // through the list's own server-side search (the P40 credit-notes
  // journey's precedent — robust against whatever else accumulated on
  // page 1).
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await expect(page).toHaveURL(/\/invoices\/?$/, { timeout: 20000 });
  await page
    .getByRole("textbox", { name: /search invoices/i })
    .fill(own.documentNumber);
  const outstandingRow = page.locator("tr", {
    hasText: own.documentNumber,
  });
  await expect(outstandingRow.first()).toBeVisible({ timeout: 15000 });
  await outstandingRow.getByRole("link").first().click();
  await expect(page).toHaveURL(new RegExp(`/invoices/${own.id}`, "i"), {
    timeout: 20000,
  });

  // The P9/B-3b action: Record Payment deep-links into Banking prefilled
  // (?receive=1&contact=…&document=…&amount=…).
  await page.getByRole("button", { name: /record payment/i }).click();
  await expect(page).toHaveURL(/\/banking\/?\?receive=1/, { timeout: 20000 });

  // P285/A5: the dialog now carries the sr-only DialogTitle beside the
  // form's own visible h3 — two headings match the name, so the dialog
  // is pinned by its ACCESSIBLE NAME instead (the stronger a11y form:
  // the sr-only title is exactly what names it).
  await expect(
    page.getByRole("dialog", { name: /receive payment/i })
  ).toBeVisible({ timeout: 15000 });

  // The allocation row carries the outstanding amount — read it.
  const allocationInput = page
    .getByRole("spinbutton", { name: /allocation for/i })
    .first();
  await expect(allocationInput).toHaveValue(/\d+/);
  const due = await allocationInput.inputValue();

  // Bank account: the one the previous test created.
  await page.getByRole("combobox", { name: /bank account/i }).click();
  await page.getByRole("option", { name: /e2e operating/i }).first().click();

  await page.getByLabel("Payment amount").fill(due);
  // Scoped to the overlay — the payments tab behind it carries a
  // "Receive Payment" button of its own (strict mode).
  // P19/FE-H1: the hand-rolled fixed-position overlay is a Radix Dialog
  // now — scope to the dialog role.
  const receiveOverlay = page.getByRole("dialog");
  await receiveOverlay
    .getByRole("button", { name: /receive payment/i })
    .click();

  // The form closes; the invoice settles (full allocation → Paid).
  await expect(receiveOverlay).toBeHidden({ timeout: 20000 });

  await page.getByRole("link", { name: /^Invoices$/ }).click();
  // P51/M3: assert THIS run's own invoice settled (the pre-P51 assertion
  // accepted any Paid row — the wrong-invoice settle passed silently).
  await page
    .getByRole("textbox", { name: /search invoices/i })
    .fill(own.documentNumber);
  const settledRow = page.locator("tr", {
    hasText: own.documentNumber,
  });
  await expect(settledRow.first()).toHaveText(/Paid|Partially Paid/, {
    timeout: 20000,
  });
});

test("statement import sends real multipart and matches reconcile (P9/B-1, B-2, B-6)", async ({
  page,
}) => {
  await loginViaUi(page);

  await page.getByRole("link", { name: /^Banking$/ }).click();

  // Read the payment amount from the Payments tab — any settled payment
  // works (the previous test guarantees at least one): the statement row
  // must carry the same amount for the reconcile suggestion to fire. The
  // old filter hardcoded "Marina" — a P9-era fixture name that silently
  // depended on the dev-DB bootstrap's customer naming.
  await page.getByRole("tab", { name: /payments/i }).click();
  const paymentCard = page.getByTestId("payment-card").first();
  await expect(paymentCard).toBeVisible({ timeout: 15000 });
  const amountText =
    (await paymentCard.getByText("+SGD").first().textContent()) ?? "";
  const amount = amountText.replace(/[^\d.]/g, "");
  expect(amount).toMatch(/\d+/);
  const runId = Date.now().toString(36);

  await page.getByRole("tab", { name: /transactions/i }).click();
  // P74/E2E-P74-M1: scope the click to the SECTION HEADER CTA — the
  // page carries a SECOND "Import Statement" button inside the
  // transactions empty-state card (transaction-list.tsx renders its own
  // whenever data.count === 0), so the bare role locator resolves to 2
  // elements on a zero-transactions substrate and fails strict mode
  // before any assertion (the P51 run-stability class: every prior live
  // run sat on an already-populated list and never saw the empty state).
  // The header CTA renders on EVERY substrate state — pin the scope
  // (never .first(): that would silently click the empty-state button
  // on a populated list).
  await page
    .getByRole("heading", { name: "Bank Transactions" })
    .locator("..")
    .getByRole("button", { name: /import statement/i })
    .click();

  // The import form overlay (scoped — the transaction filters carry a
  // bank-account combobox of their own).
  const overlay = page
    .getByRole("dialog")
    .filter({ hasText: "Import Bank Statement" });
  await overlay.getByRole("combobox", { name: /bank account/i }).click();
  await page.getByRole("option", { name: /e2e operating/i }).first().click();

  // Real file upload — the multipart path (pre-P9 the import could never
  // succeed: JSON.stringify(FormData) sent "{}" with a JSON content-type).
  // Run-unique description/reference: re-runs accumulate rows against the
  // live dev DB and must resolve only their own.
  const statementDate = new Date().toISOString().slice(0, 10);
  await overlay.locator("#csv-file").setInputFiles({
    name: "statement.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(
      "transaction_date,amount,description,reference\n" +
        // P341: the statement date is the run date — a 2026 literal falls
        // outside the demo book's current fiscal year after New Year 2027.
        `${statementDate},${amount},Payment received - E2E Statement ${runId},E2E-REF-${runId}\n`,
      "utf8"
    ),
  });
  await overlay.getByRole("button", { name: /^import$/i }).click();

  // The import succeeded — the form closed and the transaction lists.
  await expect(overlay).toBeHidden({ timeout: 20000 });
  const transactionRow = page.getByTestId("transaction-row").filter({
    hasText: `E2E Statement ${runId}`,
  });
  await expect(transactionRow.first()).toBeVisible({ timeout: 20000 });

  // Reconcile: the match suggestion must RENDER (pre-P9 the envelope
  // mismatch always showed "No matching payments found").
  // P19/FE-H2: the row expander is a real button now (was a clickable
  // div) — keyboard- and pointer-operable alike.
  await transactionRow.first().getByRole("button").first().click();
  // P19/FE-H2: the header button's accessible name now includes the
  // "Unreconciled" badge — the ACTION button is matched by exact name.
  await transactionRow
    .first()
    .getByRole("button", { name: "Reconcile", exact: true })
    .click();

  // The payment number is sequence-prefixed (RCP-00001) — the match row
  // is the only overlay button carrying it.
  const matchRow = page
    .getByRole("dialog")
    .getByRole("button", { name: /rcp-\d|rec-\d/i })
    .first();
  await expect(matchRow).toBeVisible({ timeout: 15000 });
  await matchRow.click();

  await page
    .getByRole("dialog")
    .getByRole("button", { name: /^reconcile$/i })
    .click();

  // The overlay closes and the transaction shows reconciled (the badge
  // AND the "Reconciled: <timestamp>" line both carry the word — .first()
  // is the badge).
  await expect(
    page.getByRole("dialog").filter({ hasText: "Suggested Matches" })
  ).toBeHidden({ timeout: 20000 });
  await expect(
    transactionRow.first().getByText("Unreconciled")
  ).toBeHidden({ timeout: 20000 });
  await expect(
    transactionRow.first().getByText("Reconciled").first()
  ).toBeVisible({ timeout: 20000 });
});
