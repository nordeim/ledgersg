/**
 * P155 (audit 2's M-07): the GST-registration turnover monitor's
 * banner — the non-registered org's compulsory-registration surface on
 * the GST F5 tab. Renders ONLY for a monitored org at WATCH and above;
 * a quiet NONE and the registered org's answered question stay quiet.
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
    rolling_12m_taxable: "1200000.00",
    prospective_annualized: "800000.00",
    prospective_basis: "trailing 90-day taxable turnover annualised × 4",
    threshold: "1000000.0000",
    retrospective_pct: "120.00",
    prospective_pct: "80.00",
    alert_level: "CRITICAL",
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

describe("P155 — the turnover monitor banner (audit 2's M-07)", () => {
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

  it("renders the compulsory-registration copy at CRITICAL for a monitored org", async () => {
    mockTurnover({ alert_level: "CRITICAL", retrospective_pct: "120.00" });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.textContent).toMatch(/compulsory registration reached/i);
    // the pct + the IRAS 30-day duty ride the banner
    expect(banner.textContent).toMatch(/120\.00%/);
    expect(banner.textContent).toMatch(/within 30 days/i);
  });

  it("renders the projected copy at WARNING (the run-rate basis, disclosed)", async () => {
    mockTurnover({
      alert_level: "WARNING",
      retrospective_pct: "25.00",
      prospective_pct: "100.00",
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.textContent).toMatch(/compulsory registration projected/i);
    expect(banner.textContent).toMatch(/100\.00%/);
    expect(banner.textContent).toMatch(/run rate/i);
  });

  it("renders the approaching copy at WATCH (the 80% notify band)", async () => {
    mockTurnover({
      alert_level: "WATCH",
      retrospective_pct: "81.00",
      prospective_pct: "60.00",
    });
    renderPage();
    await openF5Tab();

    const banner = await screen.findByTestId("turnover-monitor-banner");
    expect(banner.textContent).toMatch(/approaching the threshold/i);
    expect(banner.textContent).toMatch(/81\.00%/);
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
});
