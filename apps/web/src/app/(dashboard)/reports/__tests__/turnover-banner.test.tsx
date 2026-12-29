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
  // P326/Wave B: the filing dialog's own detail read — the default
  // shape keeps the pre-existing rows' cache quiet (the dialog is
  // closed there; the zero-basis lane mocks its own detail).
  useGSTReturn: vi.fn(() => ({ data: undefined, isLoading: false })),
  useReviewGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAmendGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  usePayGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useSettlementPosition: vi.fn(() => ({
    data: undefined,
    isLoading: false,
  })),
  useLinkCashEvidence: vi.fn(() => ({
    mutate: vi.fn(),
    isPending: false,
  })),
  useCreateGSTReturnPeriods: vi.fn(() => ({
    mutate: vi.fn(),
    isPending: false,
  })),
  useGSTDeadlines: vi.fn(),
  // P319/D: the four new flows' own hooks (the reports-client
  // imports them — the partial mock must carry them too)
  useRequestF7: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useExtendF7Deadline: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAddRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeleteRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeclareFinal: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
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

describe("P203 — the regime-aware banner (the ADR-P202 execution contract)", () => {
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

  it("NONE keeps the domestic monitor byte-identical + the additive key on the surface", async () => {
    // the additive-first doctrine: the regime key rides the banner's
    // data attribute; the copy stays today's domestic monitor
    mockTurnover({ registration_regime: "NONE" });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.getAttribute("data-regime")).toBe("NONE");
    expect(banner.textContent).toMatch(/GST registration threshold/i);
    expect(banner.textContent).toMatch(/capital-asset sales excluded/i);
  });

  it("RC renders the RC class monitor — the imported-services S$1M test (the e-Tax Guide §10.1.1)", async () => {
    mockTurnover({
      registration_regime: "RC",
      alert_level: "CRITICAL",
      retrospective_pct: "125.00",
      imported_services_cy: "1250000.00",
      imported_services_rolling_12m: "1250000.00",
      declared_forecast: null,
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.getAttribute("data-regime")).toBe("RC");
    expect(banner.textContent).toMatch(/GST reverse-charge threshold/i);
    expect(banner.textContent).toMatch(
      /compulsory reverse-charge registration reached/i
    );
    expect(banner.textContent).toMatch(/S\$1M imported-services threshold/i);
    expect(banner.textContent).toMatch(/125\.00%/);
    expect(banner.textContent).toMatch(/imported services and low-value goods/i);
    // the note names the org's OWN class (the honest boundary
    // collapses into the real surface — the ADR §2)
    const note = await screen.findByTestId("turnover-monitor-regime-note");
    expect(note.textContent).toMatch(/reverse-charge \(RC\) regime/i);
  });

  it("RC renders the declared-forecast WARNING copy (the §10.1.1(b) prospective basis)", async () => {
    mockTurnover({
      registration_regime: "RC",
      alert_level: "WARNING",
      retrospective_pct: "0.00",
      prospective_pct: "150.00",
      declared_forecast: {
        amount: "1500000.00",
        pct: "150.00",
        basis: "signed supplier contracts dated 2026-11-30",
        declared_at: "2026-12-01T10:00:00Z",
        effective_from: "2026-12-01",
        effective_to: "2027-11-30",
      },
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.textContent).toMatch(
      /compulsory reverse-charge registration expected/i
    );
    expect(banner.textContent).toMatch(/150\.00%/);
    expect(banner.textContent).toMatch(
      /signed supplier contracts dated 2026-11-30/i
    );
  });

  it("OVR renders the OVR class monitor — the conjunctive S$100K/S$1M test on the declared global figure", async () => {
    mockTurnover({
      registration_regime: "OVR",
      alert_level: "CRITICAL",
      threshold: "100000.0000",
      b2c_remote_lvg_12m: "120000.00",
      declared_global_turnover: "2000000.00",
      global_threshold: "1000000.0000",
      b2c_pct: "120.00",
      global_pct: "200.00",
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.getAttribute("data-regime")).toBe("OVR");
    expect(banner.textContent).toMatch(
      /Overseas vendor registration threshold/i
    );
    expect(banner.textContent).toMatch(/compulsory OVR registration reached/i);
    expect(banner.textContent).toMatch(/S\$100K B2C threshold/i);
    expect(banner.textContent).toMatch(/S\$1M global-turnover condition/i);
    expect(banner.textContent).toMatch(/declared global turnover/i);
    const note = await screen.findByTestId("turnover-monitor-regime-note");
    expect(note.textContent).toMatch(/overseas-vendor \(OVR\) regime/i);
  });

  it("OVR never invents the global figure — the undeclared slice crossing stays the approaching copy", async () => {
    mockTurnover({
      registration_regime: "OVR",
      alert_level: "WATCH",
      threshold: "100000.0000",
      b2c_remote_lvg_12m: "120000.00",
      declared_global_turnover: null,
      global_threshold: "1000000.0000",
      b2c_pct: "120.00",
      global_pct: "0.00",
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.textContent).toMatch(/approaching the thresholds/i);
    expect(banner.textContent).not.toMatch(/compulsory OVR registration reached/i);
    // the refusal-to-invent doctrine rides the copy: the global
    // figure is the operator's declaration
    expect(banner.textContent).toMatch(/rides your declaration/i);
  });
});
