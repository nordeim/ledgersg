import { test, expect } from "@playwright/test";
import { runEmail, runPassword, pickDemoOrg } from './creds';

/**
 * LEDGERSG F5 APPORTIONMENT TESTS (P109 — audits' M-02 + the M-03
 * TX-RE split)
 *
 * The partial-exemption apportionment's live proof (the per-run
 * stack, the P99/L-04 credential doctrine — the runner mints the
 * pair, the specs never fall back to the long-lived demo account):
 *
 * - the API round-trip: a standard-rated supply + an exempt supply +
 *   a residual (TX-RE) purchase in a QUIET month (the fiscal year's
 *   9th month — the substrate lands in month 1, the other specs'
 *   dated-today documents land in the current month, P108 owns
 *   months 10/11) → the computed F5 detail carries the stored
 *   apportionment workings: the residual pool, the WHOLE-percent
 *   recovery rate (1,000/1,650 → 60.6% → 61), the apportioned claim
 *   feeding Box 7 (9.00 × 61% = 5.49), and Box 7 == 5.49 (the
 *   residual never claims by code — the claim is the ratio's job)
 * - the reports page's web surface: the F5 panel renders the
 *   apportionment card with the rate and the stored workings
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");

interface LoginResponse {
  tokens: { access: string };
}

async function apiLoginToken(page: import("@playwright/test").Page): Promise<string> {
  const response = await page.request.post(`${apiUrl}/api/v1/auth/login/`, {
    data: { email: runEmail(), password: runPassword() },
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

async function loginViaUi(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.locator("input[type='email']").fill(runEmail());
  await page.locator("input[type='password']").fill(runPassword());
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });
}

interface F5ApportionmentDetail {
  status: string;
  apportionment: {
    residual_input_tax: string;
    taxable_supplies: string;
    total_supplies: string;
    recovery_rate: number | null;
    apportioned_input_tax: string;
    de_minimis_satisfied: boolean;
  };
  boxes: Record<string, string>;
}

test.describe("F5 apportionment (P109 — the standard method, the stored workings)", () => {
  test("the computed F5 detail carries the apportionment block feeding Box 7", async ({
    page,
  }) => {
    const token = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, token);
    const auth = { Authorization: `Bearer ${token}` };

    // the fiscal year's own year (the runner org is a calendar-year
    // seed; month 9 is the P109 quiet month — see the header doctrine)
    const fiscalYears = (await (
      await page.request.get(`${apiUrl}/api/v1/${orgId}/fiscal-years/`, { headers: auth })
    ).json()) as { results: Array<{ start_date: string }> };
    const fyStart = fiscalYears.results[0]?.start_date;
    test.expect(fyStart).toBeTruthy();
    const fyYear = fyStart!.slice(0, 4);
    const quietMonth = `${fyYear}-09`;
    const issueDate = `${quietMonth}-15`;

    // the substrate: accounts + the SR/ES/TX-RE tax codes (TX-RE ships
    // as a SYSTEM row — the org-creation seed stops at its 8 core
    // codes; the list includes system rows)
    const accounts = (await (
      await page.request.get(`${apiUrl}/api/v1/${orgId}/accounts/?is_active=true`, {
        headers: auth,
      })
    ).json()) as {
      results: Array<{ id: string; code: string; account_type: string }>;
    };
    const revenue = accounts.results.find(
      (a) => a.code === "4000" && a.account_type === "REVENUE"
    );
    const expense = accounts.results.find(
      (a) => a.code === "6100" && a.account_type.startsWith("EXPENSE")
    );
    const codes = (await (
      await page.request.get(`${apiUrl}/api/v1/${orgId}/gst/tax-codes/?is_active=true`, {
        headers: auth,
      })
    ).json()) as {
      results: Array<{ id: string; code: string; rate: string }>;
    };
    const sr = codes.results.find((c) => c.code === "SR" && c.rate === "0.0900");
    const es = codes.results.find((c) => c.code === "ES");
    const txre = codes.results.find((c) => c.code === "TX-RE" && c.rate === "0.0900");
    if (!revenue || !expense || !sr || !es || !txre) {
      throw new Error("CoA (4000/6100) or tax codes (SR/ES/TX-RE) missing — run the seed");
    }

    // self-contained contacts: a customer for the supplies, a supplier
    // for the residual purchase
    const makeContact = async (type: "CUSTOMER" | "SUPPLIER") => {
      const response = await page.request.post(
        `${apiUrl}/api/v1/${orgId}/invoicing/contacts/`,
        {
          headers: auth,
          data: {
            name: `E2E P109 ${type} ${Date.now()}`,
            contact_type: type,
            is_customer: type === "CUSTOMER",
            is_supplier: type === "SUPPLIER",
            email: `p109-${type.toLowerCase()}-${Date.now()}@example.com`,
            phone: "91234567",
            // P129: the address keeps the >S$1,000 standard-rated
            // fixture approvable under the full tax-invoice gate.
            address_line_1: "1 Raffles Place",
            city: "Singapore",
            payment_terms_days: 30,
          },
        }
      );
      test.expect(response.ok()).toBeTruthy();
      return (await response.json()) as { id: string };
    };

    const make = async (type: string, reference: string, lines: unknown[], contactId: string) => {
      const created = await page.request.post(
        `${apiUrl}/api/v1/${orgId}/invoicing/documents/`,
        {
          headers: auth,
          data: {
            document_type: type,
            contact_id: contactId,
            issue_date: issueDate,
            reference,
            lines,
          },
        }
      );
      test.expect(created.ok()).toBeTruthy();
      const body = (await created.json()) as { id: string };
      const approved = await page.request.post(
        `${apiUrl}/api/v1/${orgId}/invoicing/documents/${body.id}/approve/`,
        { headers: auth, data: {} }
      );
      test.expect(approved.ok()).toBeTruthy();
      return body.id;
    };

    // the standard-method fixture: SR 1,000 + 90 (taxable), ES 650
    // (exempt), TX-RE 100 + 9 (residual — Box 5 yes, Box 7 never by
    // code)
    const customer = await makeContact("CUSTOMER");
    await make("SALES_INVOICE", "E2E-P109-SR", [
      {
        account_id: revenue.id,
        description: "e2e P109 live gate — standard-rated supply",
        quantity: "1.0000",
        unit_price: "1000.0000",
        tax_code_id: sr.id,
      },
    ], customer.id);
    await make("SALES_INVOICE", "E2E-P109-ES", [
      {
        account_id: revenue.id,
        description: "e2e P109 live gate — exempt supply",
        quantity: "1.0000",
        unit_price: "650.0000",
        tax_code_id: es.id,
      },
    ], customer.id);

    const supplier = await makeContact("SUPPLIER");
    await make("PURCHASE_INVOICE", "E2E-P109-TXRE", [
      {
        account_id: expense.id,
        description: "e2e P109 live gate — residual (mixed-use) expense",
        quantity: "1.0000",
        unit_price: "100.0000",
        tax_code_id: txre.id,
      },
    ], supplier.id);

    // the return period for the quiet month (MONTHLY)
    const created = await page.request.post(`${apiUrl}/api/v1/${orgId}/gst/returns/`, {
      headers: auth,
      data: { filing_frequency: "MONTHLY", start_date: `${quietMonth}-01`, periods: 1 },
    });
    test.expect(created.ok()).toBeTruthy();
    const createdBody = (await created.json()) as {
      results?: Array<{ id: string; period_start: string; period_end: string }>;
    };
    const period = createdBody.results?.find((p) => p.period_start === `${quietMonth}-01`);
    test.expect(period).toBeTruthy();

    // compute — the detail surface carries the stored workings
    const computed = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/gst/returns/${period!.id}/?force=true`,
      { headers: auth, data: {} }
    );
    test.expect(computed.ok()).toBeTruthy();
    const detail = (await computed.json()) as F5ApportionmentDetail;

    // the residual pool and the standard method: taxable 1,000 /
    // total 1,650 → 60.6% → the WHOLE percent 61 (IRAS para 7.2);
    // the claim 9.00 × 61% = 5.49
    expect(detail.apportionment.residual_input_tax).toBe("9.00");
    expect(detail.apportionment.recovery_rate).toBe(61);
    expect(detail.apportionment.apportioned_input_tax).toBe("5.49");
    expect(detail.apportionment.taxable_supplies).toBe("1000.00");
    expect(detail.apportionment.total_supplies).toBe("1650.00");
    // the residual purchase BELONGS in Box 5 (the TX-E contrast)
    expect(detail.boxes.box5_total_taxable_purchases).toBe("100.00");
    // Box 7 = the apportioned claim ONLY (no claimable TX lines, the
    // residual never claims by code — the claim is the ratio's job)
    expect(detail.boxes.box7_input_tax_claimable).toBe("5.49");
    // exempt 650/1650 = 39% >> 5% → the reg-28 flag stays clear
    expect(detail.apportionment.de_minimis_satisfied).toBe(false);
  });

  test("the reports page renders the apportionment card on the F5 panel", async ({ page }) => {
    // find the return whose computed detail carries the block (test 1
    // provisioned the quiet-month period — a fresh runner org; re-runs
    // use force so the DRAFT-vs-COMPUTED shape never blocks)
    const token = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, token);
    const auth = { Authorization: `Bearer ${token}` };
    const returns = (await (
      await page.request.get(`${apiUrl}/api/v1/${orgId}/gst/returns/`, { headers: auth })
    ).json()) as { results: Array<{ id: string; period_start: string }> };
    const fiscalYears = (await (
      await page.request.get(`${apiUrl}/api/v1/${orgId}/fiscal-years/`, { headers: auth })
    ).json()) as { results: Array<{ start_date: string }> };
    const fyYear = fiscalYears.results[0]?.start_date.slice(0, 4);
    const period = returns.results.find((p) => p.period_start === `${fyYear}-09-01`);
    test.expect(period).toBeTruthy();
    const computed = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/gst/returns/${period!.id}/?force=true`,
      { headers: auth, data: {} }
    );
    test.expect(computed.ok()).toBeTruthy();

    // the web surface
    await loginViaUi(page);
    await page.goto(`/reports?org=${orgId}`);
    await page.getByRole("tab", { name: /gst f5/i }).click();
    const row = page
      .locator("tbody tr")
      .filter({ hasText: period!.period_start.slice(0, 7) });
    await row.first().getByRole("button", { name: /view boxes/i }).click();

    const card = page.getByTestId("f5-apportionment-card");
    await expect(card).toBeVisible({ timeout: 15000 });
    await expect(card).toContainText(/standard method/i);
    await expect(card).toContainText("61%");
    await expect(card).toContainText("5.49");
    await expect(card).toContainText(/Residual input tax/i);
  });
});
