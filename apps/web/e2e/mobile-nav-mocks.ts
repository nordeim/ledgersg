/**
 * P334/E1 — the no-backend auth surface shared by the mobile-nav specs.
 * Lifted verbatim from mobile-nav-ci.spec.ts (the P59 contract) so a
 * second spec can exercise the drawer's GEOMETRY without importing a
 * spec file (which would re-register its tests).
 */
import { expect, type Page } from "@playwright/test";

const MOCK_ACCESS = "ci-mock-access-token-p59";

const mockUser = {
  id: "00000000-0000-4000-8000-000000000001",
  email: "ci@ledgersg.example.sg",
  full_name: "CI Nav Contract",
  phone: "",
  created_at: "2026-11-30T00:00:00Z",
};

const mockOrg = {
  id: "00000000-0000-4000-8000-000000000002",
  name: "CI Nav Org",
  legal_name: "CI Nav Org Pte Ltd",
  uen: "202612345D",
  entity_type: "PRIVATE_LIMITED",
  gst_registered: true,
  gst_reg_number: "M9034567K",
  gst_reg_date: "2026-01-01",
  gst_scheme: "STANDARD",
  gst_filing_frequency: "QUARTERLY",
  peppol_participant_id: "",
  invoicenow_enabled: false,
  fy_start_month: 1,
  base_currency: "SGD",
  timezone: "Asia/Singapore",
  date_format: "DD/MM/YYYY",
  address_line_1: "",
  address_line_2: "",
  city: "",
  state: "",
  postal_code: "",
  country: "SG",
  phone: "",
  email: "",
  contact_email: "",
  contact_phone: "",
  website: "",
  logo_url: "",
  is_active: true,
};

/**
 * Install the no-backend auth surface: every /api/v1/ call is answered
 * with the faithful fixture. REGISTRATION ORDER MATTERS (the LIFO
 * contract): the catch-all goes FIRST so the SPECIFIC routes —
 * registered last — are consulted first; a catch-all registered after
 * the specific routes shadows them (the exact failure of this spec's
 * first run: the login POST hit the generic {results:[]} envelope and
 * the auth provider never received its tokens).
 */
export async function installMockBackend(page: Page) {
  // the catch-all (registered EARLIEST = consulted LAST): every other
  // org-scoped call gets the truthful-empty envelope (P24 shape)
  await page.route("**/api/v1/**", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ results: [], count: 0 }),
    });
  });

  // the specific fixtures (registered LAST = consulted FIRST)
  await page.route("**/api/v1/auth/login/", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      headers: {
        // the real backend sets these alongside the HttpOnly refresh
        // cookie (apps/core/views/_refresh_cookie.py); the JS-readable
        // session_hint marker is the cold-boot evidence the api-client
        // checks (hasSessionEvidence).
        "set-cookie":
          "session_hint=1; Path=/; SameSite=Lax; Max-Age=1209600",
      },
      body: JSON.stringify({
        user: mockUser,
        tokens: {
          access: MOCK_ACCESS,
          refresh: "ci-mock-refresh",
          access_expires: "2026-12-01T00:00:00Z",
        },
      }),
    });
  });

  // the dashboard metrics: the REAL object shape (verified live) — the
  // DashboardClient reads compliance_alerts.length and the display
  // strings; the generic {results:[]} envelope crashes it (found by the
  // spec's first run: "Cannot read properties of undefined"). The nav
  // spec does not assert dashboard DATA — but the page must not error
  // for the aside's contracts to be trustworthy.
  await page.route("**/reports/dashboard/metrics/", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        gst_payable: "0.0000",
        gst_payable_display: "SGD 0.00",
        outstanding_receivables: "SGD 0.00",
        outstanding_payables: "SGD 0.00",
        revenue_mtd: "SGD 0.00",
        revenue_ytd: "SGD 0.00",
        cash_on_hand: "SGD 0.00",
        gst_threshold_status: "SAFE",
        gst_threshold_utilization: 0,
        current_turnover: "SGD 0.00",
        gst_threshold_limit: "SGD 1,000,000.00",
        compliance_alerts: [],
        invoices_pending: 0,
        invoices_overdue: 0,
        invoices_peppol_pending: 0,
        current_gst_period: {
          start_date: "2026-10-01",
          end_date: "2026-12-31",
          filing_due_date: "2027-01-30",
          days_remaining: 61,
        },
        last_updated: "2026-11-30T00:00:00Z",
      }),
    });
  });

  await page.route("**/api/v1/auth/me/", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(mockUser),
    });
  });

  await page.route("**/api/v1/auth/organisations/", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        results: [{ id: "00000000-0000-4000-8000-000000000003", org: mockOrg }],
      }),
    });
  });
}

export async function loginViaMockedUi(page: Page) {
  await installMockBackend(page);
  await page.goto("/login");
  await page.locator("input[type='email']").fill("ci@ledgersg.example.sg");
  await page.locator("input[type='password']").fill("ci-mock-password");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });
}
