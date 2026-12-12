/**
 * P155 (audit 2's M-07): the GST-registration turnover monitor's
 * banner — the non-registered org's compulsory-registration surface on
 * the GST F5 tab. Renders ONLY for a monitored org at WATCH and above;
 * a quiet NONE and the registered org's answered question stay quiet.
 *
 * P182 (audit 2's H-02, ADR-P182): the STATUTORY premise — CRITICAL
 * rides the completed calendar year (the strict > S$1M test, the
 * 30-January application deadline, the overdue state); WARNING rides
 * the operator's DECLARED evidenced forecast (never the run rate);
 * WATCH rides the informational run-rate notify band. The premise rows
 * flipped in-step; the deadline/forecast/overdue rows are the P182
 * additions.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, cleanup } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "../reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";

vi.mock("@/providers/auth-provider", () => ({
  useAuth: vi.fn(),
}));

vi.mock("@/hooks/use-reports", () => ({
  useFinancialReport: vi.fn(),
  useAgedReport: vi.fn(),
  useGSTReturns: vi.fn(),
  useGenerateGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useFileGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useGSTReturn: vi.fn(),
  useReviewGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAmendGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  usePayGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useCreateGSTReturnPeriods: vi.fn(() => ({
    mutate: vi.fn(),
    isPending: false,
  })),
  useGSTDeadlines: vi.fn(),
  useTurnoverStatus: vi.fn(),
}));

/* eslint-disable @typescript-eslint/no-explicit-any -- test mocks */
function mockQuery(overrides: Record<string, unknown>): any {
  return {
    data: undefined,
    isLoading: false,
    isError: false,
    error: null,
    ...overrides,
  };
}

function renderPage() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <ReportsClient />
    </QueryClientProvider>
  );
}

const ORG = { id: "org-1", name: "Monitor Org", gst_registered: false };

function turnoverStatus(overrides: Record<string, unknown>) {
  return {
    as_of: "2026-12-09",
    statutory_basis:
      "the completed calendar year 2025 (1 Jan - 31 Dec), capital-asset sales excluded, the strict > S$1M IRAS retrospective test; the application window closes 30 January",
    basis_year: 2025,
    statutory_cy_taxable: "1200000.00",
    capital_assets_excluded: "0.00",
    rolling_12m_taxable: "1200000.00",
    rolling_pct: "120.00",
    prospective_annualized: "800000.00",
    prospective_basis:
      "trailing 90-day taxable turnover annualised × 4 — the disclosed run-rate, INFORMATIONAL ONLY since P182",
    threshold: "1000000.0000",
    retrospective_pct: "120.00",
    prospective_pct: "0.00",
    forecast: null,
    alert_level: "CRITICAL",
    application_deadline: "2026-01-30",
    overdue: true,
    monitored: true,
    latest_snapshot: null,
    ...overrides,
  };
}

function mockTurnover(overrides: Record<string, unknown>) {
  vi.mocked(reportHooks.useTurnoverStatus).mockReturnValue(
    mockQuery({ data: turnoverStatus(overrides) })
  );
}

async function openF5Tab() {
  const user = userEvent.setup();
  await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
}

describe("P182 — the turnover monitor banner (audit 2's H-02, the statutory basis)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: ORG,
      isLoading: false,
      hasPermission: (permission: string) => permission === "can_file_gst",
    } as unknown as ReturnType<typeof authModule.useAuth>);
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
  });

  afterEach(() => cleanup());

  it("renders the statutory CRITICAL copy: the calendar year, the 30-January deadline, the overdue state", async () => {
    mockTurnover({
      alert_level: "CRITICAL",
      retrospective_pct: "120.00",
      application_deadline: "2026-01-30",
      overdue: true,
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.textContent).toMatch(/compulsory registration reached/i);
    // the calendar-year basis + the statutory pct ride the headline
    expect(banner.textContent).toMatch(/120\.00%/);
    expect(banner.textContent).toMatch(/2025 calendar year/i);
    expect(banner.textContent).toMatch(/capital-asset sales excluded/i);
    // the application deadline + the closed window
    expect(banner.textContent).toMatch(/by 2026-01-30/i);
    expect(banner.textContent).toMatch(/window has closed/i);
    expect(banner.textContent).toMatch(/overdue/i);
  });

  it("renders the open-window CRITICAL copy (not overdue)", async () => {
    mockTurnover({
      alert_level: "CRITICAL",
      retrospective_pct: "105.00",
      application_deadline: "2027-01-30",
      overdue: false,
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.textContent).toMatch(/by 2027-01-30/i);
    expect(banner.textContent).not.toMatch(/overdue/i);
  });

  it("renders the declared-forecast WARNING copy (the evidence basis, never the run rate)", async () => {
    mockTurnover({
      alert_level: "WARNING",
      retrospective_pct: "0.00",
      prospective_pct: "150.00",
      forecast: {
        amount: "1500000.00",
        pct: "150.00",
        basis: "signed contracts dated 2025-11-30 (copy on file)",
        declared_at: "2025-12-01T10:00:00Z",
        effective_from: "2026-01-01",
        effective_to: "2026-12-31",
      },
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.textContent).toMatch(/compulsory registration expected/i);
    expect(banner.textContent).toMatch(/150\.00%/);
    expect(banner.textContent).toMatch(/declared 12-month forecast/i);
    // the operator's own evidence basis rides the copy
    expect(banner.textContent).toMatch(/signed contracts dated 2025-11-30/i);
    expect(banner.textContent).toMatch(/within 30 days/i);
  });

  it("renders the approaching copy at WATCH (the run-rate notify band, the disclosed basis)", async () => {
    mockTurnover({
      alert_level: "WATCH",
      rolling_pct: "81.00",
      retrospective_pct: "0.00",
      prospective_pct: "0.00",
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.textContent).toMatch(/approaching the threshold/i);
    expect(banner.textContent).toMatch(/81\.00%/);
    expect(banner.textContent).toMatch(/trailing 12 months/i);
  });

  it("stays quiet at NONE (no banner)", async () => {
    mockTurnover({ alert_level: "NONE", retrospective_pct: "10.00" });
    renderPage();
    await openF5Tab();

    expect(screen.queryByTestId("turnover-monitor-banner")).toBeNull();
  });

  it("stays quiet for the GST-registered org (the answered question)", async () => {
    mockTurnover({ alert_level: "CRITICAL", monitored: false });
    renderPage();
    await openF5Tab();

    expect(screen.queryByTestId("turnover-monitor-banner")).toBeNull();
  });

  it("P199: discloses the monitor's target class — the RC/OVR regimes assess separately", async () => {
    // P199 (the forward register's regime row, ADR-P182's own
    // out-of-scope note made user-visible): the banner names the
    // boundary — the monitor assesses the DOMESTIC unregistered
    // business; the reverse-charge and overseas-vendor registration
    // regimes are assessed separately. Copy-only, inside the banner.
    mockTurnover({ alert_level: "CRITICAL", overdue: false });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    const note = await screen.findByTestId("turnover-monitor-regime-note");
    expect(banner).toContainElement(note);
    expect(note.textContent).toMatch(/domestic unregistered business/i);
    expect(note.textContent).toMatch(/reverse-charge/i);
    expect(note.textContent).toMatch(/overseas vendor/i);
    expect(note.textContent).toMatch(/assessed separately/i);
  });
});
