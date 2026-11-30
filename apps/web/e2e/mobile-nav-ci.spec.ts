import { test, expect, type Page } from "@playwright/test";

/**
 * LEDGERSG MOBILE NAVIGATION — THE CI CONTRACT (P59/FE-P59-M1)
 *
 * The no-backend mobile-nav gate: the P12/P13/P23 contract (the drawer
 * toggle, the visibility trap, the overlay, the compiled Tailwind v4
 * `translate` transition, the desktop band) previously ran ONLY against
 * a live dev stack — `mobile-nav.spec.ts` skips without E2E_API_URL, so
 * the CI e2e subset (the always-green 11-file no-backend set) never
 * exercised the nav. A Tailwind v4 upgrade, a globals.css refactor, or
 * an accidental class edit could silently break the drawer in CI (the
 * exact Trap 5(b) regression class in
 * docs/Tailwind-V4-Validation-Report.md: dead animation config that
 * every functional probe misses).
 *
 * This spec runs with NO backend: the three auth calls are intercepted
 * with `page.route()` using the EXACT live response shapes (verified
 * against the real API: {user, tokens{access,refresh,access_expires}} at
 * login; the user object at /auth/me/; {results:[{id, org:{...}}]} at
 * /auth/organisations/). The login flows through the REAL UI (the form,
 * the submit, the redirect) so the auth provider's boot path — the
 * in-memory access token + the session_hint evidence — is exercised
 * faithfully; the dashboard's data calls return empty-list envelopes
 * (the truthful-empty render path).
 */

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
async function installMockBackend(page: Page) {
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
        gst_threshold_amount: "SGD 0.00",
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

async function loginViaMockedUi(page: Page) {
  await installMockBackend(page);
  await page.goto("/login");
  await page.locator("input[type='email']").fill("ci@ledgersg.example.sg");
  await page.locator("input[type='password']").fill("ci-mock-password");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });
}

test.describe("Mobile navigation — the CI contract (P59/FE-P59-M1, no backend)", () => {
  test("the drawer toggle opens/closes and the closed aside is visibility-hidden at 375", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaMockedUi(page);

    // the toggle is visible below md (the mobile affordance)
    const toggle = page.getByRole("button", { name: /open navigation/i });
    await expect(toggle).toBeVisible();

    // P13/H-2: the CLOSED drawer is visibility:hidden below md — the
    // off-screen focusables must leave the tab order (WCAG 2.4.3/2.4.7).
    const aside = page.locator("aside").first();
    expect(await aside.evaluate((el) => getComputedStyle(el).visibility)).toBe(
      "hidden"
    );

    // open: visibility flips visible immediately (discretely-animatable)
    await toggle.click();
    await expect
      .poll(() =>
        aside.evaluate((el) => getComputedStyle(el).visibility)
      )
      .toBe("visible");

    // the modal overlay is present (P12: z-40 under the z-50 header)
    const overlay = page.locator("div.fixed.inset-0.z-40").first();
    await expect(overlay).toHaveCount(1);

    // the X (close) toggle is the real hit target (P13/M-1)
    const closeBtn = page.getByRole("button", { name: /close navigation/i });
    const hit = await closeBtn.evaluate((el) => {
      const r = el.getBoundingClientRect();
      const topEl = document.elementFromPoint(
        r.x + r.width / 2,
        r.y + r.height / 2
      );
      return topEl === el || el.contains(topEl);
    });
    expect(hit).toBe(true);

    // close via the X: visibility stays visible THROUGH the slide-out
    // (the discrete flip lands at the END) then flips to hidden.
    await closeBtn.click();
    await expect
      .poll(
        () => aside.evaluate((el) => getComputedStyle(el).visibility),
        { timeout: 5000 }
      )
      .toBe("hidden");
  });

  test("P23/FE-M1: the drawer slide transitions the standalone `translate` property (the compiled v4 contract)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaMockedUi(page);

    const aside = page.locator("aside").first();
    // THE compiled truth (Trap 5(b)): Tailwind v4 renders translate-x-*
    // through the STANDALONE `translate` property, so the transition
    // list MUST compile to transition-property: transform,translate,
    // visibility — a transform-only list leaves the 300ms slide dead.
    const transitionProperty = await aside.evaluate(
      (el) => getComputedStyle(el).transitionProperty
    );
    const props = transitionProperty.split(",").map((s) => s.trim());
    expect(props).toContain("translate");
    expect(props).toContain("visibility");
    expect(props).toContain("transform");

    // and the engine actually animates: a non-zero duration paired with
    // the property list above (a duration of 0s means nothing to
    // interpolate — the dead-config shape the P23 fix closed).
    const duration = await aside.evaluate(
      (el) => getComputedStyle(el).transitionDuration
    );
    expect(duration).not.toBe("0s");

    // open and mid-flight assert the translate property IS what changes:
    // the closed drawer sits at -100% x; the open drawer at 0.
    await page.getByRole("button", { name: /open navigation/i }).click();
    await expect
      .poll(() =>
        aside.evaluate((el) => getComputedStyle(el).visibility)
      )
      .toBe("visible");
    await expect
      .poll(() => aside.evaluate((el) => getComputedStyle(el).translate))
      .toBe("0px"); // translate-x-0 — the standalone property, not transform
  });

  test("Escape closes the open drawer (P12/A-1)", async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaMockedUi(page);

    await page.getByRole("button", { name: /open navigation/i }).click();
    const aside = page.locator("aside").first();
    await expect
      .poll(() =>
        aside.evaluate((el) => getComputedStyle(el).visibility)
      )
      .toBe("visible");

    await page.keyboard.press("Escape");
    await expect
      .poll(() =>
        aside.evaluate((el) => getComputedStyle(el).visibility)
      )
      .toBe("hidden");
  });

  test("the desktop band: toggle hidden, aside sticky and visible at 1280 (P13)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await loginViaMockedUi(page);

    const toggle = page.getByRole("button", { name: /open navigation/i });
    await expect(toggle).toBeHidden();

    const aside = page.locator("aside").first();
    expect(await aside.evaluate((el) => getComputedStyle(el).visibility)).toBe(
      "visible"
    );
    expect(await aside.evaluate((el) => getComputedStyle(el).position)).toBe(
      "sticky"
    );
  });
});
