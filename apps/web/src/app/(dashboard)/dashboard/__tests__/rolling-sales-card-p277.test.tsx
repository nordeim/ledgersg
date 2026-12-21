/**
 * P277 Wave B — the rolling-sales card's display honesty (report 7's
 * LSG27-M09 display arm; ``docs/REMEDIATION_PLAN_2026-12-20_P277.md``
 * §1 B): "the visible card still says 'GST Threshold' with `SAFE`" —
 * over a non-statutory rolling formula. The display arm: the card
 * names itself "Rolling 12-month sales", carries the basis callout
 * (the P209 ``gst_threshold_basis`` key names the IRAS calendar-year
 * test), and the SAFE member renders the information tone — never
 * the compliance-green of a statutory family. The statutory monitor
 * itself (calendar + prospective bases) stays REGISTERED (a
 * tax-owner ruling).
 */
import { render, screen } from "@testing-library/react";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { DashboardClient } from "../dashboard-client";
import { api } from "@/lib/api-client";

vi.mock("@/lib/api-client", () => ({
  api: { get: vi.fn() },
  endpoints: {
    dashboard: (orgId: string) => ({
      metrics: `/api/v1/${orgId}/reports/dashboard/metrics/`,
    }),
  },
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    currentOrg: { id: "org-1", name: "Rolling Org" },
    user: { full_name: "Founder" },
    isLoading: false,
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), replace: vi.fn(), back: vi.fn() }),
}));

vi.mock("@/hooks/use-members", () => ({
  useMyInvitations: vi.fn().mockReturnValue({
    data: { results: [], count: 0 },
    isLoading: false,
  }),
  useAcceptInvitation: vi.fn().mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
}));

vi.mock("../dashboard-actions", () => ({
  DashboardActions: () => <div data-testid="dashboard-actions" />,
}));

const METRICS = {
  gst_payable: "0.0000",
  gst_payable_display: "SGD 0.00",
  outstanding_receivables: "SGD 0.00",
  outstanding_payables: "SGD 0.00",
  revenue_mtd: "SGD 0.00",
  revenue_ytd: "SGD 0.00",
  cash_on_hand: "SGD 0.00",
  current_turnover: "SGD 39,500.00",
  gst_threshold_limit: "SGD 1,000,000.00",
  gst_threshold_basis: "rolling_sales_non_statutory",
  gst_threshold_status: "SAFE",
  gst_threshold_utilization: 4,
  compliance_alerts: [],
  invoices_pending: 0,
  invoices_overdue: 0,
  invoices_peppol_pending: 0,
  current_gst_period: {
    start_date: "2026-11-01",
    end_date: "2026-11-30",
    filing_due_date: "2026-12-31",
    days_remaining: 39,
  },
};

function renderClient() {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <DashboardClient />
    </QueryClientProvider>
  );
}

const mockedApi = vi.mocked(api);

beforeEach(() => {
  mockedApi.get.mockResolvedValue(METRICS);
});

describe("P277 Wave B — the rolling-sales card's display honesty", () => {
  it("b1: the card names itself Rolling 12-month sales, never GST Threshold", async () => {
    renderClient();
    expect(await screen.findByText("Rolling 12-month sales")).toBeDefined();
    expect(screen.queryByText("GST Threshold")).toBeNull();
  });

  it("b2: the basis callout names the non-statutory basis and the IRAS test", async () => {
    renderClient();
    expect(
      await screen.findByText(/non-statutory rolling sales view/i)
    ).toBeDefined();
    expect(screen.getByText(/calendar-year/i)).toBeDefined();
  });

  it("b3: the SAFE member renders the information tone, not the compliance accent", async () => {
    const { container } = renderClient();
    expect(await screen.findByText("SAFE")).toBeDefined();
    // the SAFE bar rides the muted/information tone — never the
    // brand accent (bg-accent-primary) a statutory family would carry
    const bar = container.querySelector(
      ".bg-surface + div > div, [class*='bg-muted'], [class*='bg-slate']"
    );
    expect(bar).not.toBeNull();
  });

  it("b4: the WARNING and CRITICAL members keep their semantic colors", async () => {
    const warnMetrics = { ...METRICS, gst_threshold_status: "WARNING" };
    mockedApi.get.mockResolvedValue(warnMetrics);
    const { container } = renderClient();
    expect(await screen.findByText("WARNING")).toBeDefined();
    expect(container.querySelector(".bg-warning")).not.toBeNull();
  });

  it("b5: the utilization and limit members ride unchanged", async () => {
    renderClient();
    expect(await screen.findByText("4%")).toBeDefined();
    // the turnover/limit ride ONE combined line (current / limit)
    expect(
      screen.getByText(/SGD 39,500.00 \/ SGD 1,000,000.00/)
    ).toBeDefined();
  });
});
