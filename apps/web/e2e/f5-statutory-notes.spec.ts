import { test, expect } from "@playwright/test";
import { runEmail, runPassword, pickDemoOrg } from './creds';

/**
 * LEDGERSG F5 STATUTORY-NOTES TESTS (P108 — audits' M-04/M-03/R2-H-01c)
 *
 * The F5 read surface's live proof (the per-run stack, the P99/L-04
 * credential doctrine — the runner mints the pair, the specs never
 * fall back to the long-lived demo account):
 *
 * - the API round-trip: an exempt supply + a reverse-charge purchase
 *   in a QUIET month (the fiscal year's 11th month — the substrate
 *   lands in month 1, the other specs' dated-today documents land in
 *   the current month; month 11 carries ONLY this spec's pair) → the
 *   computed F5 detail carries the apportionment warning (box3 > 0
 *   AND box14 > 0 — the partially-exempt population) AND the
 *   de-minimis flag (the RC self-charge nets to zero: box6 == box7 →
 *   net GST 0 < S$5)
 * - the review gate (R2-H-01c): a filing with box overrides from
 *   COMPUTED is a typed 400 naming the review route; after POST
 *   /review/ it files
 * - the reports page's web surface: the F5 panel renders the warning
 *   banner + the de-minimis note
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

interface F5Detail {
  status: string;
  net_gst_de_minimis: boolean;
  warnings: string[];
  boxes: Record<string, string>;
}

// P342: the aged-book premise, shared by both tests — the latest
// fiscal year whose November has ENDED (a book seeded in its first
// year has none, so both rows skip honestly instead of the second
// failing on the first's absent provisioning).
async function endedNovemberYear(
  page: import("@playwright/test").Page,
  orgId: string,
  auth: { Authorization: string },
): Promise<string | undefined> {
  const fiscalYears = (await (
    await page.request.get(`${apiUrl}/api/v1/${orgId}/fiscal-years/`, { headers: auth })
  ).json()) as { results: Array<{ start_date: string }> };
  return fiscalYears.results
    .map((fy) => fy.start_date.slice(0, 4))
    .filter((y) => new Date(`${y}-11-15`) < new Date())
    .sort()
    .reverse()[0];
}

test.describe("F5 statutory notes (P108 — the apportionment warning + de-minimis)", () => {
  test("the computed F5 detail carries the warning + the de-minimis flag, and the review gate bites", async ({
    page,
  }) => {
    const token = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, token);
    const auth = { Authorization: `Bearer ${token}` };

    // the fiscal year's own year (the runner org is a calendar-year
    // seed; month 11 is the quiet month — see the header doctrine).
    // P341 (the 2027-01-01 rollover class): the FIRST fiscal year of a
    // freshly seeded world starts in the run year, so its October and
    // November are still open and the gate filing is correctly refused
    // ("period still open") — pick the latest fiscal year whose quiet
    // month has already ended, and skip honestly when none has.
    const fyYear = await endedNovemberYear(page, orgId, auth);
    test.skip(
      !fyYear,
      "P341: no fiscal year of this book has an ENDED November yet (a freshly seeded world in its first year) — the quiet-month premise needs an aged book"
    );
    const quietMonth = `${fyYear}-11`;
    const issueDate = `${quietMonth}-15`;

    // the substrate: accounts + the ES/RS tax codes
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
    const es = codes.results.find((c) => c.code === "ES");
    const rs = codes.results.find((c) => c.code === "RS" && c.rate === "0.0900");
    if (!revenue || !expense || !es || !rs) {
      throw new Error("CoA (4000/6100) or tax codes (ES/RS) missing — run the seed");
    }

    // self-contained contacts: a customer for the exempt supply, a
    // supplier for the reverse-charge purchase
    const makeContact = async (type: "CUSTOMER" | "SUPPLIER") => {
      const response = await page.request.post(
        `${apiUrl}/api/v1/${orgId}/invoicing/contacts/`,
        {
          headers: auth,
          data: {
            name: `E2E P108 ${type} ${Date.now()}`,
            contact_type: type,
            is_customer: type === "CUSTOMER",
            is_supplier: type === "SUPPLIER",
            email: `p108-${type.toLowerCase()}-${Date.now()}@example.com`,
            phone: "91234567",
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

    // the exempt supply (ES — Box 3)
    const customer = await makeContact("CUSTOMER");
    await make("SALES_INVOICE", "E2E-P108-ES", [
      {
        account_id: revenue.id,
        description: "e2e P108 live gate — exempt supply",
        quantity: "1.0000",
        unit_price: "100.0000",
        tax_code_id: es.id,
      },
    ], customer.id);

    // the reverse-charge purchase (RS — Box 14 + the self-charge pair)
    const supplier = await makeContact("SUPPLIER");
    await make("PURCHASE_INVOICE", "E2E-P108-RS", [
      {
        account_id: expense.id,
        description: "e2e P108 live gate — reverse-charged service",
        quantity: "1.0000",
        unit_price: "50.0000",
        tax_code_id: rs.id,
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

    // the review-gate probe's THROWAWAY period (the month BEFORE the
    // quiet month — a FILED return must never become the list's newest
    // row: the p11 helper force-computes results[0] and the P14/C-2
    // immutability guard refuses a FILED return; the quiet month stays
    // COMPUTED so the shared-org ordering contract holds)
    const gateMonth = `${fyYear}-10`;
    const gateCreated = await page.request.post(`${apiUrl}/api/v1/${orgId}/gst/returns/`, {
      headers: auth,
      data: { filing_frequency: "MONTHLY", start_date: `${gateMonth}-01`, periods: 1 },
    });
    test.expect(gateCreated.ok()).toBeTruthy();
    const gateBody = (await gateCreated.json()) as {
      results?: Array<{ id: string; period_start: string }>;
    };
    const gatePeriod = gateBody.results?.find((p) => p.period_start === `${gateMonth}-01`);
    test.expect(gatePeriod).toBeTruthy();

    // the gate period computes too (DRAFT is not fileable — the review
    // transition itself requires COMPUTED)
    const gateComputed = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/gst/returns/${gatePeriod!.id}/?force=true`,
      { headers: auth, data: {} }
    );
    test.expect(gateComputed.ok()).toBeTruthy();

    // compute — the detail surface carries the flags
    const computed = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/gst/returns/${period!.id}/?force=true`,
      { headers: auth, data: {} }
    );
    test.expect(computed.ok()).toBeTruthy();
    const detail = (await computed.json()) as F5Detail;

    // the RC self-charge nets to zero (box6 == box7) → net GST 0 < S$5
    expect(detail.net_gst_de_minimis).toBe(true);
    // exempt + reverse charge in the same period → the mixing warning
    expect(detail.warnings.join(" ")).toMatch(/apportionment/i);

    // the review gate (R2-H-01c): a filing with box overrides from
    // COMPUTED is a typed 400 naming the review route (the throwaway
    // gate period — the quiet month's own return stays COMPUTED)
    const refused = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/gst/returns/${gatePeriod!.id}/file/`,
      {
        headers: auth,
        data: {
          filing_reference: "E2E-P108-GATE",
          boxes: { box11_bad_debt_relief: "10.00" },
          override_reason: "E2E P108: the review-gate probe reason",
        },
      }
    );
    test.expect(refused.status()).toBe(400);
    const refusal = (await refused.json()) as { message?: string };
    expect((refusal.message ?? JSON.stringify(refusal)).toLowerCase()).toContain("review");

    // after the review transition, the same filing succeeds (on the
    // throwaway period — FILED, older than the quiet month, never the
    // list's newest row). P319/A: the review seam now CARRIES the
    // figures — the reviewer certifies the same box11 tender under
    // the review transaction, so the filing's boxes are the
    // confirming tender (a plain review + divergent file-time boxes
    // is the new typed refusal lane — the first probe above).
    const reviewed = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/gst/returns/${gatePeriod!.id}/review/`,
      {
        headers: auth,
        data: {
          boxes: { box11_bad_debt_relief: "10.00" },
          override_reason: "E2E P108: the review-gate probe reason",
        },
      }
    );
    test.expect(reviewed.ok()).toBeTruthy();
    const filed = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/gst/returns/${gatePeriod!.id}/file/`,
      {
        headers: auth,
        data: {
          filing_reference: "E2E-P108-GATE",
          boxes: { box11_bad_debt_relief: "10.00" },
          override_reason: "E2E P108: the review-gate probe reason",
        },
      }
    );
    test.expect(filed.ok()).toBeTruthy();
  });

  test("the reports page renders the warning banner + the de-minimis note on the F5 panel", async ({
    page,
  }) => {
    // find the return whose computed detail carries the flags (test 1
    // provisioned the quiet-month period — a fresh runner org; re-runs
    // mint a new pair so this walk never sees foreign residue)
    const token = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, token);
    const auth = { Authorization: `Bearer ${token}` };

    // P342: the provisioning rides test 1's quiet month — on a
    // first-year book test 1 skips and nothing is provisioned, so this
    // walk skips with the same premise instead of failing on a null
    // target.
    const fyYear = await endedNovemberYear(page, orgId, auth);
    test.skip(
      !fyYear,
      "P342: test 1's quiet-month provisioning never ran (no fiscal year with an ENDED November — a freshly seeded world in its first year)"
    );

    const returns = (await (
      await page.request.get(`${apiUrl}/api/v1/${orgId}/gst/returns/`, { headers: auth })
    ).json()) as { results: Array<{ id: string; status: string; period_start: string; period_end: string }> };
    let target: { id: string; period_start: string; period_end: string } | null = null;
    for (const row of returns.results.slice(0, 12)) {
      const detailResp = await page.request.get(
        `${apiUrl}/api/v1/${orgId}/gst/returns/${row.id}/`,
        { headers: auth }
      );
      if (!detailResp.ok()) continue;
      const detail = (await detailResp.json()) as F5Detail;
      if (detail.net_gst_de_minimis && detail.warnings.length > 0) {
        target = row;
        break;
      }
    }
    test.expect(target).toBeTruthy();

    await loginViaUi(page);
    await page.getByRole("link", { name: /^Reports$/ }).click();
    await expect(page).toHaveURL(/\/reports\/?$/, { timeout: 20000 });

    await page.getByRole("tab", { name: /gst f5/i }).click();
    // the row for the target period — its own View Boxes button
    const row = page.locator("tbody tr", {
      hasText: `${target!.period_start} → ${target!.period_end}`,
    });
    await row
      .getByRole("button", { name: /view boxes/i })
      .click({ timeout: 20000 });

    // the statutory notes render (the filer's warning surface)
    await expect(page.getByTestId("f5-de-minimis-note")).toBeVisible({ timeout: 20000 });
    await expect(page.getByTestId("f5-warning-banner")).toBeVisible({ timeout: 20000 });
  });
});
