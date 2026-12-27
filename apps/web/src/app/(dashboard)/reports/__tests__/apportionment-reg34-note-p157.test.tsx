/**
 * P157 (the P156 register's #2) — the LIVE reg-34 note on the F5
 * apportionment card: renders ONLY for the classified org (the
 * gst_org_classification policy key — DISCLOSURE-ONLY: the computed
 * figures never move; the reviewed box-override path stays the
 * remedy); the standard org's card renders the P156 shape unchanged
 * (the quiet surfaces).
 */
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, cleanup, within } from "@testing-library/react";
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

const ORG = { id: "org-1", name: "Reg34 Org", gst_registered: true };

function gstRow(overrides: Record<string, unknown> = {}) {
  return {
    id: "ret-1",
    return_type: "F5",
    period_start: "2026-04-01",
    period_end: "2026-06-30",
    filing_due_date: "2026-07-31",
    status: "COMPUTED",
    box4_total_supplies: "113000.0000",
    net_gst: "0.0000",
    paid_at: null,
    ...overrides,
  };
}

function apportionment(overrides: Record<string, unknown> = {}) {
  return {
    residual_input_tax: "450.00",
    taxable_supplies: "100000.00",
    total_supplies: "113000.00",
    recovery_rate: 97,
    apportioned_input_tax: "436.50",
    de_minimis_satisfied: false,
    legacy_fallback_rows: 0,
    numerator_used: "110000.00",
    denominator_used: "113000.00",
    exempt_reg33_supplies: "10000.00",
    exempt_non_reg33_supplies: "3000.00",
    exempt_incidental_supplies: "0.00",
    reg35_test_satisfied: true,
    provisional: true,
    reg34_caveat: "…",
    org_classification: "standard",
    ...overrides,
  };
}

function detailData(overrides: Record<string, unknown> = {}) {
  return {
    id: "ret-1",
    return_type: "F5",
    status: "COMPUTED",
    period_start: "2026-04-01",
    period_end: "2026-06-30",
    boxes: {},
    filing_amounts: {},
    apportionment: apportionment(),
    legacy_fallback_rows: 0,
    warnings: [],
    computed_at: "2026-07-01T00:00:00Z",
    filed_at: null,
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

async function openTheCard() {
  renderPage();
  const user = userEvent.setup();
  await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
  await user.click(await screen.findByRole("button", { name: /view boxes/i }));
  return screen.findByTestId("f5-apportionment-card");
}

describe("P157 — the live reg-34 classification note", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: ORG,
      isLoading: false,
      hasPermission: () => true,
    } as unknown as ReturnType<typeof authModule.useAuth>);
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [gstRow()], count: 1 } })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.mocked(reportHooks.useTurnoverStatus).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({ data: detailData() })
    );
  });

  afterEach(() => cleanup());

  it("renders the note row for the classified org with the box-override remedy", async () => {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          apportionment: apportionment({
            org_classification: "regulation_34_business",
          }),
        }),
      })
    );
    const card = await openTheCard();
    const note = within(card).getByTestId("f5-apportionment-reg34-note");
    expect(note.textContent).toMatch(/regulation 34 business/i);
    expect(note.textContent).toMatch(/box-override path/i);
    // the P156 surfaces stay (the additive contract)
    expect(
      within(card).getByTestId("f5-apportionment-provisional-note")
    ).toBeInTheDocument();
    expect(within(card).getByTestId("f5-apportionment-reg33-row")).toBeInTheDocument();
  });

  it("stays quiet for the standard org — the P156 shape unchanged", async () => {
    const card = await openTheCard();
    expect(
      within(card).queryByTestId("f5-apportionment-reg34-note")
    ).toBeNull();
    expect(
      within(card).getByTestId("f5-apportionment-provisional-note")
    ).toBeInTheDocument();
  });
});
