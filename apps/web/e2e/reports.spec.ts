import { test, expect } from "@playwright/test";
import { runEmail, runPassword } from "./creds";

/**
 * LEDGERSG REPORTS TESTS (P8/R-7)
 *
 * The reports page renders real statements from the live backend — the
 * pre-P8 page was a static card grid with dead Generate buttons. Requires
 * E2E_API_URL (npm run test:e2e:full); skips green with a reason
 * otherwise.
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(!apiUrl, "requires E2E_API_URL (live backend) — run via npm run test:e2e:full");

async function apiLoginToken(page: import("@playwright/test").Page): Promise<string> {
  const response = await page.request.post(`${apiUrl}/api/v1/auth/login/`, {
    data: { email: runEmail(), password: runPassword() },
  });
  const body = (await response.json()) as { tokens?: { access?: string } };
  return body.tokens?.access ?? "";
}

async function defaultOrgId(
  page: import("@playwright/test").Page,
  token: string
): Promise<string> {
  const response = await page.request.get(`${apiUrl}/api/v1/auth/organisations/`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const body = (await response.json()) as {
    results?: Array<{ org?: { id?: string } }>;
  };
  return body.results?.[0]?.org?.id ?? "";
}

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

test("reports page renders the real statement tabs (never the dead Generate shell)", async ({
  page,
}) => {
  await loginViaUi(page);

  await page.getByRole("link", { name: /^Reports$/ }).click();
  await expect(page).toHaveURL(/\/reports\/?$/, { timeout: 20000 });

  // The P8 tab set — the pre-P8 shell had none of these
  await expect(page.getByRole("tab", { name: /trial balance/i })).toBeVisible();
  await expect(page.getByRole("tab", { name: /profit & loss/i })).toBeVisible();
  await expect(page.getByRole("tab", { name: /balance sheet/i })).toBeVisible();
  await expect(page.getByRole("tab", { name: /gst f5/i })).toBeVisible();
  await expect(page.getByRole("tab", { name: /aged/i })).toBeVisible();

  // A truthful trial-balance state: either rows (table cells) or the
  // explicit empty state — never the dead "Generate" buttons. Playwright's
  // isVisible() does not wait, so race the two settled states explicitly.
  const body = page.getByRole("main");
  await expect
    .poll(
      async () =>
        (await body.locator("table tbody tr").count()) > 0 ||
        (await body.getByText(/no journal activity/i).count()) > 0,
      { timeout: 20000 }
    )
    .toBe(true);
  await expect(
    page.getByRole("button", { name: /^generate$/i })
  ).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: /^generate$/i })
  ).toHaveCount(0);
});

/**
 * P150 / Leg B — the payment panel's e2e: the settlement evidence
 * lands on the FILED statutory record through the real UI (the P149
 * API's own web surface). The fixture: a throwaway period (older
 * than the book's newest — never the list's newest row) filed via
 * the API (the gate-journey the f5 spec's own), then the dialog.
 */
test("the filed return's payment evidence records through the reports UI (P150/Leg B)", async ({
  page,
}) => {
  const token = await apiLoginToken(page);
  expect(token).toBeTruthy();
  const orgId = await defaultOrgId(page, token);
  expect(orgId).toBeTruthy();
  const auth = { Authorization: `Bearer ${token}` };

  // the throwaway FILED fixture — the UI's GST tab filters by the
  // as-at year, so the fixture rides a free month of THAT year (the
  // first month the book has no return period for). P341 (the
  // 2027-01-01 rollover class): the year is the RUN year in Singapore
  // time — a literal 2026 left every run after New Year 2027 refused —
  // and the candidate months are the ENDED months of that year (a
  // still-open or future month is correctly refused at file time; the
  // literal 02-06 list only worked from July onward).
  const nowInSg = new Date(
    new Date().toLocaleString("en-US", { timeZone: "Asia/Singapore" })
  );
  const year = String(nowInSg.getFullYear());
  const endedMonths = Array.from({ length: nowInSg.getMonth() }, (_, i) =>
    String(i + 1).padStart(2, "0")
  );
  const list = await page.request.get(
    `${apiUrl}/api/v1/${orgId}/gst/returns/?year=${year}`,
    { headers: auth }
  );
  const listBody = (await list.json()) as {
    results?: Array<{ period_end?: string }>;
  };
  const taken = new Set(
    (listBody.results ?? []).map((r) => (r.period_end ?? "").slice(5, 7))
  );
  const month = endedMonths.find((m) => !taken.has(m));
  test.skip(
    !month,
    "P341: no ENDED month of the run year is free yet (a January run, or a book whose ended months all carry returns) — the filing premise needs a closed period"
  );
  const create = await page.request.post(
    `${apiUrl}/api/v1/${orgId}/gst/returns/`,
    {
      headers: auth,
      data: {
        filing_frequency: "MONTHLY",
        start_date: `${year}-${month}-01`,
        periods: 1,
      },
    }
  );
  expect(create.ok()).toBeTruthy();
  const created = (await create.json()) as {
    results?: Array<{ id: string; period_end: string }>;
  };
  const period = created.results?.[0];
  expect(period?.id).toBeTruthy();
  const returnId = period!.id;

  // the compute: the detail URL's own POST (the ?force recompute seam
  // — there is no /generate/ route; the UI's useGenerateGSTReturn posts
  // to the detail with ?force=true)
  const generate = await page.request.post(
    `${apiUrl}/api/v1/${orgId}/gst/returns/${returnId}/?force=true`,
    { headers: auth, data: {} }
  );
  expect(generate.ok()).toBeTruthy();

  // the step-up gate: the run owner is MFA-less but grandfathered (the
  // P150 enrolment window) — the review/file transitions pass silently
  // P319/A: the review seam CARRIES the figures — the reviewer
  // certifies the same tender under the review transaction, so the
  // filing's boxes are the confirming tender (the pre-P319 shape —
  // a plain review + divergent file-time boxes — is the new typed
  // refusal lane)
  const review = await page.request.post(
    `${apiUrl}/api/v1/${orgId}/gst/returns/${returnId}/review/`,
    {
      headers: auth,
      data: {
        boxes: {
          box1_std_rated_supplies: "10000.00",
          box6_output_tax: "900.00",
        },
        override_reason: "E2E P150: the payment-panel fixture figures",
      },
    }
  );
  expect(review.ok()).toBeTruthy();
  // the filing carries the boxes (the P319 review-certified figures) —
  // a non-zero net GST so the dialog's amount default is valid (the
  // positive-amount gate; an all-zero period has nothing to pay)
  const filed = await page.request.post(
    `${apiUrl}/api/v1/${orgId}/gst/returns/${returnId}/file/`,
    {
      headers: auth,
      data: {
        filing_reference: "E2E-P150-PAY",
        // the VALUE boxes only (box4/8/18/20 are server-derived from
        // these — the filer never overrides the derived set)
        boxes: {
          box1_std_rated_supplies: "10000.00",
          box6_output_tax: "900.00",
        },
        override_reason: "E2E P150: the payment-panel fixture figures",
      },
    }
  );
  expect(filed.ok()).toBeTruthy();

  // the UI journey
  await loginViaUi(page);
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await expect(page).toHaveURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /gst f5/i }).click();

  // the FILED throwaway row offers Record payment (unpaid)
  const row = page.locator("tr", { hasText: "FILED" }).filter({
    has: page.locator("td", { hasText: period!.period_end }),
  });
  await expect(row).toBeVisible({ timeout: 20000 });
  await expect(row.getByRole("button", { name: /record payment/i })).toBeVisible();

  // the dialog: the defaults carry the net GST; the reference is the
  // mandatory evidence
  await row.getByRole("button", { name: /record payment/i }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toBeVisible();
  const amount = dialog.locator("#payment-amount");
  await expect(amount).not.toHaveValue("");
  await dialog.locator("#payment-reference").fill("GIRO-E2E-P150");
  await dialog.getByRole("button", { name: /record payment/i }).click();

  // the settlement: the Paid badge replaces the Record-payment button
  await expect(row.getByText("Paid")).toBeVisible({ timeout: 20000 });
  await expect(
    row.getByRole("button", { name: /record payment/i })
  ).toHaveCount(0);
});
