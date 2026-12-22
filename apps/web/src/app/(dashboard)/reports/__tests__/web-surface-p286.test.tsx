/**
 * P286 Wave E — the web surface's three registered arms
 * (docs/REMEDIATION_PLAN_2026-12-22_P286.md §1 Wave E).
 *
 * E1 (report 5's L-03): the dashboard's GST Payable card shows the
 * CURRENT period's Box 8 — correct, but the UNFILED liability was
 * invisible (the audit's exhibit: 0.00 on the card while a computed
 * overdue return carried 117.00). The card now renders the unfiled
 * sibling line when it is non-zero.
 *
 * E2 (the P285/B2 counters reach the operator): the coverage totals
 * carry late_submitted/timing_unknown since P285 — backend-only.
 * The dialog now surfaces the disclosure (a muted line under the
 * badge grid: an evidenced submission is a submission; the lateness
 * is the disclosure, never a hidden bucket).
 *
 * E3 (report 3's M02): the settlement dialog's pre-filing refusal is
 * typed and correct but reads as a dead end — the copy now points at
 * the file action (the GST F5 tab's File F5 flow) as the next step.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { DashboardClient } from "../../dashboard/dashboard-client";
import { CoverageDialog } from "../coverage-dialog";
import { SettlementDialog } from "../settlement-dialog";
import * as apiClient from "@/lib/api-client";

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
    currentOrg: { id: "org-1", name: "P286 Org" },
    user: { full_name: "Founder" },
    isLoading: false,
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), replace: vi.fn(), back: vi.fn() }),
}));

vi.mock("../../dashboard/dashboard-actions", () => ({
  DashboardActions: () => <div data-testid="dashboard-actions" />,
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

// the coverage dialog's data hooks (the coverage-dialog.test.tsx mock
// pattern — the E2 arm feeds a position whose totals carry the P285/B2
// disclosure counters)
const { __useCoveragePosition } = vi.hoisted(() => ({
  __useCoveragePosition: vi.fn(),
}));
vi.mock("@/hooks/use-organisation", () => ({
  useCoveragePosition: __useCoveragePosition,
  useDeclareCoverageDocument: vi.fn().mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
  useSubmitCoverageEvidence: vi.fn().mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
}));

// the dialog primitives (the coverage-dialog.test.tsx mock pattern —
// Radix portals stay out of the jsdom path; the E2/E3 arms render the
// dialog bodies directly)
vi.mock("@/components/ui/dialog", () => ({
  Dialog: ({ children, open }: { children: React.ReactNode; open: boolean }) =>
    open ? <div data-testid="dialog-open">{children}</div> : null,
  DialogContent: ({ children }: { children: React.ReactNode }) => (
    <div>{children}</div>
  ),
  DialogHeader: ({ children }: { children: React.ReactNode }) => (
    <div>{children}</div>
  ),
  DialogTitle: ({ children }: { children: React.ReactNode }) => (
    <h2>{children}</h2>
  ),
  DialogDescription: ({ children }: { children: React.ReactNode }) => (
    <p>{children}</p>
  ),
}));

const BASE_METRICS = {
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
    start_date: "2026-11-01",
    end_date: "2026-11-30",
    filing_due_date: "2026-12-31",
    days_remaining: 9,
  },
  last_updated: "2026-12-22T00:00:00Z",
  dashboard_state: "ok",
  turnover_basis: "rolling-12-month sales trend",
};

function renderDashboard(metrics: Record<string, unknown>) {
  vi.mocked(apiClient.api.get).mockResolvedValue(metrics as never);
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <DashboardClient />
    </QueryClientProvider>,
  );
}

describe("P286/E1 — the dashboard's unfiled GST liability line", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders the unfiled sibling line when a computed return owes", async () => {
    renderDashboard({
      ...BASE_METRICS,
      unfiled_gst_liability: "167.0000",
      unfiled_gst_liability_display: "SGD 167.00",
    });
    const line = await screen.findByText(/unfiled/i);
    expect(line).toBeDefined();
    expect(await screen.findByText("SGD 167.00")).toBeDefined();
  });

  it("hides the line when nothing is unfiled (no noise over zero)", () => {
    renderDashboard({
      ...BASE_METRICS,
      unfiled_gst_liability: "0.0000",
      unfiled_gst_liability_display: "SGD 0.00",
    });
    expect(screen.queryByText(/unfiled/i)).toBeNull();
  });
});

describe("P287/C1 — the unfiled line's prior-period basis copy", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("names the PRIOR-period basis (the F7/current-period exclusions at the operator's eyes)", async () => {
    // the backend contract (P287/B2+B3): the sum bounds to F5/F8
    // returns whose period ENDED before the current prescribed
    // period began — the copy must say "prior" so the basis is
    // honest without the operator reading the plan
    renderDashboard({
      ...BASE_METRICS,
      unfiled_gst_liability: "117.0000",
      unfiled_gst_liability_display: "SGD 117.00",
    });
    const line = await screen.findByText(/unfiled prior returns owed/i);
    expect(line).toBeDefined();
    expect(await screen.findByText("SGD 117.00")).toBeDefined();
  });
});

describe("P286/E2 — the coverage dialog's late/timing disclosure", () => {
  it("surfaces the late_submitted and timing_unknown counters", () => {
    __useCoveragePosition.mockReturnValue({
      data: {
        return: {
          id: "ret-1",
          status: "COMPUTED",
          period_start: "2026-01-01",
          period_end: "2026-03-31",
          filing_due_date: "2026-04-30",
        },
        totals: {
          submitted: 3,
          declared: 0,
          pending: 1,
          overdue: 1,
          excluded: 1,
          never_submitted: 2,
          review_required: 0,
          late_submitted: 2,
          timing_unknown: 1,
        },
        activation: {
          ap_configured: true,
          c5_activation_verified: false,
          note: "p286",
        },
        rows: [],
      },
      isLoading: false,
    });
    render(
      <CoverageDialog
        orgId="org-1"
        returnId="ret-1"
        open
        onClose={() => {}}
      />,
    );
    // the disclosure line renders the counters' own vocabulary
    expect(screen.getByText(/late/i)).toBeDefined();
    expect(screen.getByText(/timing unknown/i)).toBeDefined();
  });
});

describe("P286/E3 — the settlement refusal points at the file action", () => {
  it("links the pre-filing copy to the GST F5 file flow", () => {
    render(
      <SettlementDialog
        open
        onOpenChange={() => {}}
        position={null}
        allocations={[]}
        payments={[]}
        isLinkPending={false}
        linkErrorCode={null}
        onLinkCash={() => {}}
      />,
    );
    // the refusal names the next step and links the file flow
    const link = screen.getByRole("link", { name: /file/i });
    expect(link.getAttribute("href")).toBe("/reports");
    expect(screen.getByText(/file the return/i)).toBeDefined();
  });
});
