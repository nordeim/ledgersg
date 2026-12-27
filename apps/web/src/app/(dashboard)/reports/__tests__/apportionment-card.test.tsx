/**
 * P156 (audit 1's M-09): the completed standard method's apportionment
 * card surfaces — the regulation-33 split row (Box 3 keeps every exempt
 * supply; the reg-33 value rides the numerator when the Regulation 35
 * Test passes, IRAS guide para 7.1(d)(i)), the declared reg 29(3)
 * incidental row (the denominator deduction, the formula's N2/N3),
 * the Regulation 35 verdict chip, and para 8.2's PROVISIONAL label.
 * The plain-ES period renders the P109 shape unchanged (the quiet
 * surfaces), and the Apr-Jun quarter — the first return after the tax
 * year — carries the longer-period-adjustment hint (para 8.10).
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

const ORG = { id: "org-1", name: "PE Org", gst_registered: true };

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
    // the P156 completed-basis keys
    numerator_used: "110000.00",
    denominator_used: "113000.00",
    exempt_reg33_supplies: "10000.00",
    exempt_non_reg33_supplies: "3000.00",
    exempt_incidental_supplies: "0.00",
    reg35_test_satisfied: true,
    provisional: true,
    reg34_caveat: "The regulation-33 numerator applies only to ...",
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

describe("P156 — the completed apportionment card (audit 1's M-09)", () => {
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

  it("renders the reg-33 row, the Reg-35 chip, and the provisional note at a satisfied fixture", async () => {
    const card = await openTheCard();
    const reg33Row = within(card).getByTestId("f5-apportionment-reg33-row");
    expect(reg33Row.textContent).toMatch(/regulation 33 exempt supplies/i);
    expect(reg33Row.textContent).toMatch(/10000\.00/);

    const chip = within(card).getByTestId("f5-apportionment-reg35-chip");
    expect(chip.textContent).toMatch(/regulation 35 test satisfied/i);
    expect(chip.textContent).toMatch(/numerator/i);

    // para 8.2's label rides every card render
    const note = within(card).getByTestId("f5-apportionment-provisional-note");
    expect(note.textContent).toMatch(/provisional/i);
    expect(note.textContent).toMatch(/longer-period adjustment/i);
  });

  it("renders the declared incidental row (the reg 29(3) deduction)", async () => {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          apportionment: apportionment({
            exempt_reg33_supplies: "0.00",
            reg35_test_satisfied: false,
            exempt_incidental_supplies: "5000.00",
            total_supplies: "95000.00",
            recovery_rate: 84,
          }),
        }),
      })
    );
    const card = await openTheCard();

    const incidental = within(card).getByTestId(
      "f5-apportionment-incidental-row"
    );
    expect(incidental.textContent).toMatch(/incidental exempt/i);
    expect(incidental.textContent).toMatch(/5000\.00/);
    // the failed branch stays quiet — no Reg-35 chip
    expect(
      within(card).queryByTestId("f5-apportionment-reg35-chip")
    ).toBeNull();
    // no reg-33 supplies — no reg-33 row
    expect(
      within(card).queryByTestId("f5-apportionment-reg33-row")
    ).toBeNull();
  });

  it("keeps the plain-ES period at the quiet P109 shape (no rows, no chip)", async () => {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          apportionment: apportionment({
            exempt_reg33_supplies: "0.00",
            exempt_incidental_supplies: "0.00",
            reg35_test_satisfied: false,
            reg34_caveat: undefined,
          }),
        }),
      })
    );
    const card = await openTheCard();

    expect(
      within(card).queryByTestId("f5-apportionment-reg33-row")
    ).toBeNull();
    expect(
      within(card).queryByTestId("f5-apportionment-reg35-chip")
    ).toBeNull();
    expect(
      within(card).queryByTestId("f5-apportionment-incidental-row")
    ).toBeNull();
    // the provisional note still rides (para 8.2 is unconditional)
    expect(
      within(card).getByTestId("f5-apportionment-provisional-note")
    ).toBeTruthy();
  });

  it("carries the LPA hint on the Apr-Jun quarter (the first return after the tax year)", async () => {
    const card = await openTheCard();

    const hint = within(card).getByTestId("f5-apportionment-lpa-hint");
    expect(hint.textContent).toMatch(/longer-period adjustment proposal/i);
    expect(hint.textContent).toMatch(/lpa-proposal/i);
  });

  it("keeps the LPA hint off a mid-year quarter", async () => {
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({
        data: { results: [gstRow({ period_start: "2026-07-01" })], count: 1 },
      })
    );
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          period_start: "2026-07-01",
          period_end: "2026-09-30",
        }),
      })
    );
    const card = await openTheCard();

    expect(within(card).queryByTestId("f5-apportionment-lpa-hint")).toBeNull();
  });
});
