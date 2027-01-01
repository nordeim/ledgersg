import { test, expect } from "@playwright/test";
import { runEmail, runPassword, pickDemoOrg } from './creds';

/**
 * LEDGERSG BREACH-CLOCK TESTS (P107 — audit 1's M-07)
 *
 * The PDPA s26D notification clock's live proof (the per-run stack, the
 * P99/L-04 credential doctrine — the runner mints the pair, the specs
 * never fall back to the long-lived demo account):
 *
 * - the API round-trip: log a suspected breach → assess NOTIFIABLE_PDPC
 *   → the list surface carries the stamp pair + the derived
 *   clock_status (DUE_IN_N_DAYS — the honest API-visible window; the
 *   OVERDUE class is unit-pinned at the service/serializer layer)
 * - the honest boundary: a NOT_NOTIFIABLE assessment stamps neither —
 *   clock_status stays NOT_RUNNING (no statutory window runs)
 * - the DPO console's web surface: the settings breach card renders
 *   the running clock chip (the day count) on the assessed row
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

interface BreachRow {
  id: string;
  assessment_outcome: string | null;
  assessed_notifiable_at: string | null;
  pdpc_due_at: string | null;
  clock_status: string;
  status: string;
}

test.describe("Breach notification clock (P107 — the s26D window)", () => {
  test("the notifiable assessment starts the clock on the list surface", async ({ page }) => {
    const token = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, token);
    const auth = { Authorization: `Bearer ${token}` };

    // log a suspected breach (the throwaway record doctrine — the
    // per-run org's own log; the record is KEPT either way, so the
    // run leaves one honest trail row, the same doctrine the P104
    // substrate rows follow)
    const discoveredAt = new Date(Date.now() - 60 * 60 * 1000).toISOString();
    const logResponse = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/pdpa/breach-log/`,
      {
        headers: auth,
        data: {
          discovered_at: discoveredAt,
          breach_class: "UNAUTHORISED_DISCLOSURE",
          affected_count: 3,
          description: "E2E breach-clock probe: misdirected envelope.",
          containment_action: "E2E: recalled, destruction confirmed.",
        },
      }
    );
    test.expect(logResponse.ok()).toBeTruthy();
    const logged = (await logResponse.json()) as BreachRow;

    // the OPEN record carries no clock (no assessment yet)
    expect(logged.clock_status).toBe("NOT_RUNNING");
    expect(logged.assessed_notifiable_at).toBeNull();
    expect(logged.pdpc_due_at).toBeNull();

    // assess NOTIFIABLE_PDPC — the s26B decision starts the statutory
    // window (the first notifiable assessment stamps the pair)
    const assessResponse = await page.request.patch(
      `${apiUrl}/api/v1/${orgId}/pdpa/breach-log/${logged.id}/`,
      {
        headers: auth,
        data: { assessment_outcome: "NOTIFIABLE_PDPC" },
      }
    );
    test.expect(assessResponse.ok()).toBeTruthy();
    const assessed = (await assessResponse.json()) as BreachRow;

    expect(assessed.assessment_outcome).toBe("NOTIFIABLE_PDPC");
    expect(assessed.assessed_notifiable_at).toBeTruthy();
    expect(assessed.pdpc_due_at).toBeTruthy();
    // the honest API-visible window: the deadline is the END of the
    // 3rd calendar day (SGT) — the running clock carries the day count
    expect(assessed.clock_status).toMatch(/^DUE_IN_[123]_DAYS$/);

    // the list surface carries the same derived clock
    const listResponse = await page.request.get(
      `${apiUrl}/api/v1/${orgId}/pdpa/breach-log/`,
      { headers: auth }
    );
    test.expect(listResponse.ok()).toBeTruthy();
    const list = (await listResponse.json()) as { results: BreachRow[] };
    const row = list.results.find((entry) => entry.id === logged.id);
    test.expect(row).toBeTruthy();
    expect(row!.clock_status).toMatch(/^DUE_IN_[123]_DAYS$/);
    expect(row!.pdpc_due_at).toBeTruthy();
  });

  test("the not-notifiable assessment stamps neither (no window runs)", async ({ page }) => {
    const token = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, token);
    const auth = { Authorization: `Bearer ${token}` };

    const logResponse = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/pdpa/breach-log/`,
      {
        headers: auth,
        data: {
          discovered_at: new Date(Date.now() - 30 * 60 * 1000).toISOString(),
          breach_class: "LOSS",
          affected_count: 2,
          description: "E2E breach-clock probe: not-notifiable conclusion.",
        },
      }
    );
    test.expect(logResponse.ok()).toBeTruthy();
    const logged = (await logResponse.json()) as BreachRow;

    const assessResponse = await page.request.patch(
      `${apiUrl}/api/v1/${orgId}/pdpa/breach-log/${logged.id}/`,
      {
        headers: auth,
        data: { assessment_outcome: "NOT_NOTIFIABLE" },
      }
    );
    test.expect(assessResponse.ok()).toBeTruthy();
    const assessed = (await assessResponse.json()) as BreachRow;

    // the honest boundary: a NOT_NOTIFIABLE conclusion runs no clock —
    // the record is KEPT (s26's own record-keeping duty), the stamps
    // stay NULL
    expect(assessed.assessed_notifiable_at).toBeNull();
    expect(assessed.pdpc_due_at).toBeNull();
    expect(assessed.clock_status).toBe("NOT_RUNNING");
  });

  test("the settings breach card renders the running clock chip", async ({ page }) => {
    // the API seeds one notifiable breach, then the UI walk asserts the
    // chip (the DPO's warning surface — the web card's live proof)
    const token = await apiLoginToken(page);
    const orgId = await defaultOrgId(page, token);
    const auth = { Authorization: `Bearer ${token}` };

    const logResponse = await page.request.post(
      `${apiUrl}/api/v1/${orgId}/pdpa/breach-log/`,
      {
        headers: auth,
        data: {
          discovered_at: new Date().toISOString(),
          breach_class: "ALTERATION",
          affected_count: 5,
          description: "E2E breach-clock probe: the chip walk.",
        },
      }
    );
    test.expect(logResponse.ok()).toBeTruthy();
    const logged = (await logResponse.json()) as BreachRow;
    const assessResponse = await page.request.patch(
      `${apiUrl}/api/v1/${orgId}/pdpa/breach-log/${logged.id}/`,
      {
        headers: auth,
        data: { assessment_outcome: "NOTIFIABLE_PDPC_INDIVIDUALS" },
      }
    );
    test.expect(assessResponse.ok()).toBeTruthy();

    // the UI walk: login → settings → the breach card's running chip
    await page.goto("/login");
    await page.locator("input[type='email']").fill(runEmail());
    await page.locator("input[type='password']").fill(runPassword());
    await page.getByRole("button", { name: /sign in/i }).click();
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });

    await page.getByRole("link", { name: /^Settings$/ }).click();
    await expect(page).toHaveURL(/\/settings\/?$/);

    // the breach card's clock chip on the assessed rows: the running
    // window (the day count renders) — NOT the overdue/notified class.
    // The records are KEPT (s26's own duty), so every assessed
    // notifiable row from this run carries a running chip — .first()
    // scopes the strict-mode locator.
    const chip = page.getByTestId("breach-clock-running").first();
    await expect(chip).toBeVisible({ timeout: 30000 });
    await expect(chip).toHaveText(/PDPC notification due in [123] days?/i);
  });
});
