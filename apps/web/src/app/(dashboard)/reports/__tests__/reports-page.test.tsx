/**
 * P8/R-7: the reports page renders real data — trial balance rows, P&L
 * lines, GST F5 lifecycle actions and the aged buckets. The pre-P8 page
 * was a static card grid with dead Generate buttons (zero data wiring).
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, cleanup, within, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "../reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";
import { ApiError } from "@/lib/api-client";

vi.mock("@/providers/auth-provider", () => ({
  useAuth: vi.fn(),
}));

const reviewMutateMock = vi.fn();
const amendMutateMock = vi.fn();
const createPeriodsMutateMock = vi.fn();
// P173: the pay mutation's own mock — the step-up wiring rows need
// the onError/onSuccess callbacks to actually fire.
const payMutateMock = vi.fn();
// P175: the file mutation's own mock — the filing step-up wiring rows
// drive its callbacks (the P173 pay-block's own shape).
const fileMutateMock = vi.fn();

vi.mock("@/hooks/use-organisation", () => ({
  // P250: the coverage hooks' honest default (the empty position —
  // the dialog's own module owns the full-envelope rows)
  useCoveragePosition: vi.fn(() => ({
    data: {
      return: {
        id: "ret-1",
        period_start: "2026-01-01",
        period_end: "2026-03-31",
        filing_due_date: "2026-04-30",
      },
      totals: {
        submitted: 0,
        pending: 0,
        overdue: 0,
        excluded: 0,
        never_submitted: 0,
      },
      activation: {
        ap_configured: false,
        c5_activation_verified: false,
        note: "is_configured reports the access-point presence only; C5/IRAS activation and SG Peppol Directory onboarding are the organisation's own setup and are not verified here.",
      },
      rows: [],
    },
    isLoading: false,
  })),
  useDeclareCoverageDocument: vi.fn(() => ({
    mutateAsync: vi.fn(),
    isPending: false,
  })),
}));

vi.mock("@/hooks/use-reports", () => ({
  useFinancialReport: vi.fn(),
  useAgedReport: vi.fn(),
  useGSTReturns: vi.fn(),
  useGenerateGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useFileGSTReturn: vi.fn(() => ({ mutate: fileMutateMock, isPending: false })),
  // P326/Wave B: the filing dialog's own detail read — the default
  // shape keeps the pre-existing rows' cache quiet (the dialog is
  // closed there; the zero-basis lane mocks its own detail).
  useGSTReturn: vi.fn(() => ({ data: undefined, isLoading: false })),
  useReviewGSTReturn: vi.fn(() => ({ mutate: reviewMutateMock, isPending: false })),
  useAmendGSTReturn: vi.fn(() => ({ mutate: amendMutateMock, isPending: false })),
  // P150/Leg B: the payment mutation (the dialog's own); P173: the
  // shared mock (the step-up wiring rows drive its callbacks)
  usePayGSTReturn: vi.fn(() => ({ mutate: payMutateMock, isPending: false })),
  useSettlementPosition: vi.fn(() => ({
    data: undefined,
    isLoading: false,
  })),
  useLinkCashEvidence: vi.fn(() => ({
    mutate: vi.fn(),
    isPending: false,
  })),
  useCreateGSTReturnPeriods: vi.fn(() => ({
    mutate: createPeriodsMutateMock,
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
  useTurnoverStatus: vi.fn(() => ({ data: undefined, isLoading: false }))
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

const ORG = { id: "org-1", name: "Reports Org", gst_registered: true };

describe("ReportsClient (P8/R-7 — real data)", () => {
  beforeEach(() => {
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.clearAllMocks();
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: ORG,
      isLoading: false,
      // P11/L-1: the F5 actions gate on can_file_gst — the filer view.
      hasPermission: (permission: string) => permission === "can_file_gst",
    } as unknown as ReturnType<typeof authModule.useAuth>);
  });

  afterEach(() => cleanup());

  it("renders the trial balance rows and the balanced badge", async () => {
    vi.mocked(reportHooks.useFinancialReport).mockImplementation(
      ((_orgId: string, type: string) => {
        if (type === "trial_balance") {
          return mockQuery({
            data: {
              report_type: "trial_balance",
              data: {
                lines: [
                  {
                    account_id: "a1",
                    account_code: "1010",
                    account_name: "Cash",
                    account_type: "ASSET_CURRENT",
                    total_debits: "139.0000",
                    total_credits: "0.0000",
                    balance: "139.0000",
                  },
                ],
                totals: {
                  total_debits: "139.0000",
                  total_credits: "139.0000",
                  balanced: true,
                },
              },
            },
          });
        }
        return mockQuery({ data: undefined });
      }) as unknown as typeof reportHooks.useFinancialReport
    );
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(
      mockQuery({ data: { type: "receivables", as_at: "2024-03-31", results: [], totals: {} } })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );

    renderPage();

    expect(await screen.findByText("Cash")).toBeInTheDocument();
    expect(screen.getByText("Balanced")).toBeInTheDocument();
    expect(screen.getAllByText("139.00").length).toBeGreaterThanOrEqual(2);  // row + totals
  });

  it("renders the P&L per-account lines and net profit", async () => {
    vi.mocked(reportHooks.useFinancialReport).mockImplementation(
      ((_orgId: string, type: string) => {
        if (type === "profit_loss") {
          return mockQuery({
            data: {
              report_type: "profit_loss",
              data: {
                sections: {
                  revenue: [
                    { account_code: "4000", account_name: "Sales", amount: "109.0000" },
                  ],
                  expenses: [
                    { account_code: "6100", account_name: "Rent", amount: "30.0000" },
                  ],
                },
                revenue_total: "109.0000",
                expense_total: "30.0000",
                net_profit: "79.0000",
              },
            },
          });
        }
        return mockQuery({ data: undefined });
      }) as unknown as typeof reportHooks.useFinancialReport
    );
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /profit & loss/i }));

    expect(await screen.findByText("Sales")).toBeInTheDocument();
    expect(screen.getByText("Rent")).toBeInTheDocument();
    expect(screen.getByText("79.00")).toBeInTheDocument();
  });

  it("renders the GST F5 list with compute + file actions", async () => {
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({
        data: {
          results: [
            {
              id: "r1",
              return_type: "F5",
              period_start: "2024-01-01",
              period_end: "2024-03-31",
              filing_due_date: "2024-04-30",
              status: "DRAFT",
              days_until_due: 10,
              net_gst: "123.4500",
            },
          ],
          count: 1,
        },
      })
    );

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));

    expect(await screen.findByText(/2024-01-01/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /compute/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /^file$/i })).toBeInTheDocument();
  });

  it("shows the no-org state, never a fake failure", () => {
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: null,
      isLoading: false,
    } as unknown as ReturnType<typeof authModule.useAuth>);

    renderPage();
    expect(screen.getByText(/no organisation selected/i)).toBeInTheDocument();
    expect(screen.queryByText(/failed to load/i)).not.toBeInTheDocument();
  });

  it("renders the aged buckets per contact", async () => {
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.mocked(reportHooks.useAgedReport).mockImplementation(
      ((_orgId: string, type: string) =>
        mockQuery({
          data: {
            type,
            as_at: "2024-03-31",
            results:
              type === "receivables"
                ? [
                    {
                      contact_id: "c1",
                      contact_name: "Acme Pte Ltd",
                      document_count: 2,
                      outstanding_total: "218.0000",
                      current: "109.0000",
                      d1_30: "109.0000",
                      d31_60: "0.0000",
                      d61_90: "0.0000",
                      d90_plus: "0.0000",
                    },
                  ]
                : [],
            totals: {
              outstanding_total: "218.0000",
              document_count: 2,
              current: "109.0000",
              d1_30: "109.0000",
              d31_60: "0.0000",
              d61_90: "0.0000",
              d90_plus: "0.0000",
            },
          },
        })) as unknown as typeof reportHooks.useAgedReport
    );

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /aged/i }));

    expect(await screen.findByText("Acme Pte Ltd")).toBeInTheDocument();
    expect(screen.getAllByText("109.00").length).toBeGreaterThanOrEqual(2);
  });
});

describe("ReportsClient GST F5 — the whole truth (P10/H-3)", () => {
  const computedRow = {
    id: "r-computed",
    return_type: "F5",
    period_start: "2024-01-01",
    period_end: "2024-01-31",
    filing_due_date: "2024-02-29",
    status: "COMPUTED",
    days_until_due: 12,
    net_gst: "90.0000",
  };
  const filedRow = {
    ...computedRow,
    id: "r-filed",
    status: "FILED",
  };

  function mockGst(rows: unknown[]) {
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: rows, count: rows.length } })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [computedRow], count: 1 } })
    );
  }

  it("renders the next filing deadline banner from the deadlines endpoint", async () => {
    mockGst([]);
    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));

    expect(await screen.findByText(/next filing due/i)).toBeInTheDocument();
    expect(screen.getByText(/2024-02-29/)).toBeInTheDocument();
  });

  it("shows the computed F5 boxes before File (no more blind filing)", async () => {
    mockGst([computedRow]);
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: {
          id: "r-computed",
          return_type: "F5",
          period_start: "2024-01-01",
          period_end: "2024-01-31",
          filing_due_date: "2024-02-29",
          status: "COMPUTED",
          notes: "",
          // P11/H-2: the REAL GSTReturnDetailSerializer boxes shape —
          // box1_std_rated_supplies etc. (the old box1… keys never matched
          // the payload, so every box rendered "—").
          boxes: {
            box1_std_rated_supplies: "1000.0000",
            box2_zero_rated_supplies: "0.0000",
            box3_exempt_supplies: "0.0000",
            box4_total_supplies: "1000.0000",
            box5_total_taxable_purchases: "0.0000",
            box6_output_tax: "90.0000",
            box7_input_tax_claimable: "0.0000",
            box8_net_gst: "90.0000",
            box9_imports_under_schemes: "0.0000",
            box10_tourist_refund: "0.0000",
            box11_bad_debt_relief: "0.0000",
            box12_pre_reg_input_tax: "0.0000",
            box13_total_revenue: "1000.0000",
            box14_reverse_charge_supplies: "0.0000",
            box15_electronic_marketplace: "0.0000",
          },
          // P146/F-05: the whole-dollar FILING presentation — the
          // filer-facing table renders THIS (cents dropped toward zero)
          filing_amounts: {
            box1_std_rated_supplies: "1000",
            box2_zero_rated_supplies: "0",
            box3_exempt_supplies: "0",
            box4_total_supplies: "1000",
            box5_total_taxable_purchases: "0",
            box6_output_tax: "90.00",
            box7_input_tax_claimable: "0.00",
            box8_net_gst: "90.00",
            box9_imports_under_schemes: "0",
            box10_tourist_refund: "0",
            box11_bad_debt_relief: "0",
            box12_pre_reg_input_tax: "0",
            box13_total_revenue: "1000",
            box14_reverse_charge_supplies: "0",
            box15_electronic_marketplace: "0",
          },
          net_gst_de_minimis: false,
          warnings: [],
          computed_at: "2026-11-22T00:00:00Z",
          filed_at: null,
        },
      })
    );

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    // The IRAS box values render — the user can inspect before filing.
    // (P146/F-05: the filer-facing table renders the whole-dollar FILING
    // presentation — Box 4 (1+2+3) and Box 13 both carry 1000, the tax
    // boxes keep their exact 2dp figures.)
    expect(await screen.findByText(/^Box 1 —/)).toBeInTheDocument();
    expect(screen.getAllByText("1000").length).toBeGreaterThanOrEqual(3);
    expect(screen.getAllByText("90.00").length).toBeGreaterThanOrEqual(2);
    expect(
      await screen.findByText(/whole dollars — the iras filing presentation/i)
    ).toBeInTheDocument();
  });

  it("renders the full 21-box F5 form — the LVG/imports half (P99/A11)", async () => {
    mockGst([computedRow]);
    // P99/A11: the detail payload after the Boxes 16-21 extension — the
    // six new keys render beside the fifteen; the derived pair (18/20)
    // and the manual boxes (16/17/19/21) carry their own values.
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: {
          id: "r-computed",
          return_type: "F5",
          period_start: "2024-01-01",
          period_end: "2024-01-31",
          filing_due_date: "2024-02-29",
          status: "COMPUTED",
          notes: "",
          boxes: {
            box1_std_rated_supplies: "1000.0000",
            box2_zero_rated_supplies: "0.0000",
            box3_exempt_supplies: "0.0000",
            box4_total_supplies: "1000.0000",
            box5_total_taxable_purchases: "0.0000",
            box6_output_tax: "90.0000",
            box7_input_tax_claimable: "0.0000",
            box8_net_gst: "90.0000",
            box9_imports_under_schemes: "0.0000",
            box10_tourist_refund: "0.0000",
            box11_bad_debt_relief: "0.0000",
            box12_pre_reg_input_tax: "0.0000",
            box13_total_revenue: "1000.0000",
            box14_reverse_charge_supplies: "0.0000",
            box15_electronic_marketplace: "0.0000",
            box16_lvg_marketplace: "1200.0000",
            box17_lvg_own_supply: "0.0000",
            box18_net_gst_copy: "90.0000",
            box19_deferred_import_gst: "40.0000",
            box20_total_tax: "130.0000",
            box21_imports_under_scheme: "0.0000",
          },
          net_gst_de_minimis: false,
          warnings: [],
          computed_at: "2026-12-06T00:00:00Z",
          filed_at: null,
        },
      })
    );

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    // The LVG/imports half renders with its own labels and values.
    expect(await screen.findByText(/Box 16 — LVG supplied for third parties/)).toBeInTheDocument();
    expect(screen.getByText(/Box 17 — Own imported LVG supplies/)).toBeInTheDocument();
    expect(screen.getByText(/Box 18 — Net GST per Box 8/)).toBeInTheDocument();
    expect(screen.getByText(/Box 19 — Deferred import GST payable/)).toBeInTheDocument();
    expect(screen.getByText(/Box 20 — Total tax to be paid\/claimed/)).toBeInTheDocument();
    expect(screen.getByText(/Box 21 — Value of goods imported under the scheme/)).toBeInTheDocument();
    expect(screen.getByText("1200.0000")).toBeInTheDocument();
    expect(screen.getByText("130.0000")).toBeInTheDocument();
  });

  it("offers Review on a COMPUTED return (the previously-unrouted edge)", async () => {
    mockGst([computedRow]);
    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));

    expect(await screen.findByRole("button", { name: /review/i })).toBeInTheDocument();
  });

  it("offers Amend with a required reason on a FILED return", async () => {
    mockGst([filedRow]);
    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));

    await userEvent.click(await screen.findByRole("button", { name: /amend/i }));

    // The reason dialog gates the amendment (the backend requires it).
    const reason = await screen.findByLabelText(/reason/i);
    await userEvent.type(reason, "Box 1 included an exempt supply");
    await userEvent.click(screen.getByRole("button", { name: /submit amendment/i }));

    expect(amendMutateMock).toHaveBeenCalledWith(
      { returnId: "r-filed", reason: "Box 1 included an exempt supply" },
      expect.anything()
    );
  });

  it("creates return periods from the UI (the empty state's dead text replaced)", async () => {
    mockGst([]);
    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));

    expect(
      await screen.findByText(/no gst return periods/i)
    ).toBeInTheDocument();
    await userEvent.click(
      screen.getByRole("button", { name: /create return periods/i })
    );

    const start = await screen.findByLabelText(/period start/i);
    await userEvent.type(start, "2024-01-01");
    await userEvent.click(screen.getByRole("button", { name: /create periods/i }));

    expect(
      screen.queryByText(/periods are created from the api/i)
    ).toBeNull();
  });
});

// ---------------------------------------------------------------------------
// P108/D+E — the F5 read surface's statutory notes
// ---------------------------------------------------------------------------

describe("ReportsClient F5 — the de-minimis note + the apportionment warning (P108)", () => {
  const computedRow = {
    id: "r-computed",
    return_type: "F5",
    period_start: "2024-01-01",
    period_end: "2024-01-31",
    filing_due_date: "2024-02-29",
    status: "COMPUTED",
    days_until_due: 12,
    net_gst: "4.0000",
  };

  function mockGstP108(rows: unknown[]) {
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: rows, count: rows.length } })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [computedRow], count: 1 } })
    );
  }

  function mockDetailP108(extra: { net_gst_de_minimis: boolean; warnings: string[] }) {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: {
          id: "r-computed",
          return_type: "F5",
          period_start: "2024-01-01",
          period_end: "2024-01-31",
          filing_due_date: "2024-02-29",
          status: "COMPUTED",
          notes: "",
          boxes: {
            box1_std_rated_supplies: "100.0000",
            box8_net_gst: "4.0000",
          },
          ...extra,
          computed_at: "2026-12-06T00:00:00Z",
          filed_at: null,
        },
      })
    );
  }

  it("renders the de-minimis note when net GST is under S$5 (IRAS: not collected/refunded)", async () => {
    mockGstP108([computedRow]);
    mockDetailP108({ net_gst_de_minimis: true, warnings: [] });

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    const note = await screen.findByTestId("f5-de-minimis-note");
    expect(note).toBeInTheDocument();
    expect(note).toHaveTextContent(/under S\$5/i);
    expect(note).toHaveTextContent(/not carried forward/i);
  });

  it("stays quiet above the S$5 boundary", async () => {
    mockGstP108([computedRow]);
    mockDetailP108({ net_gst_de_minimis: false, warnings: [] });

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    await screen.findByTestId("f5-boxes-panel");
    expect(screen.queryByTestId("f5-de-minimis-note")).toBeNull();
  });

  it("renders the apportionment warning when exempt supplies mix with reverse charge", async () => {
    mockGstP108([computedRow]);
    mockDetailP108({
      net_gst_de_minimis: false,
      warnings: [
        "Exempt supplies and reverse charge are both present this period — Box 7 requires input-tax apportionment for partially-exempt businesses, which the platform does not model.",
      ],
    });

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    const banner = await screen.findByTestId("f5-warning-banner");
    expect(banner).toBeInTheDocument();
    expect(banner).toHaveTextContent(/apportionment/i);
    expect(banner).toHaveTextContent(/partially-exempt/i);
  });

  it("stays quiet without the mixing condition", async () => {
    mockGstP108([computedRow]);
    mockDetailP108({ net_gst_de_minimis: false, warnings: [] });

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    await screen.findByTestId("f5-boxes-panel");
    expect(screen.queryByTestId("f5-warning-banner")).toBeNull();
  });
});

// ---------------------------------------------------------------------------
// P124 — the FX-fallback count note (audit 2's H-02 "count + surface":
// the count landed backend-side in P120; this is the surface half)
// ---------------------------------------------------------------------------

describe("ReportsClient F5 — the FX-fallback count note (P124)", () => {
  const computedRow = {
    id: "r-computed",
    return_type: "F5",
    period_start: "2024-01-01",
    period_end: "2024-01-31",
    filing_due_date: "2024-02-29",
    status: "COMPUTED",
    days_until_due: 12,
    net_gst: "90.0000",
  };

  function mockGstP124(rows: unknown[]) {
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: rows, count: rows.length } })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [computedRow], count: 1 } })
    );
  }

  function mockDetailP124(legacyFallbackRows: number) {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: {
          id: "r-computed",
          return_type: "F5",
          period_start: "2024-01-01",
          period_end: "2024-01-31",
          filing_due_date: "2024-02-29",
          status: "COMPUTED",
          notes: "",
          boxes: {
            box1_std_rated_supplies: "1000.0000",
            box8_net_gst: "90.0000",
          },
          net_gst_de_minimis: false,
          warnings: [],
          // P124: the P120 FX-fallback disclosure's count (the
          // serializer always sends it — gst/serializers.py:450).
          legacy_fallback_rows: legacyFallbackRows,
          computed_at: "2026-12-07T00:00:00Z",
          filed_at: null,
        },
      })
    );
  }

  it("renders the fallback note with the row count when legacy rows fell back", async () => {
    mockGstP124([computedRow]);
    mockDetailP124(3);

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    const note = await screen.findByTestId("f5-fallback-note");
    expect(note).toBeInTheDocument();
    // the count is surfaced — the filer knows how many rows fell back
    expect(note).toHaveTextContent(/3 document line/i);
    // the consequence (audit 2's H-02: the fallback may misstate the
    // SGD statutory boxes) + the action (re-stamp, then recompute)
    expect(note).toHaveTextContent(/transaction-currency/i);
    expect(note).toHaveTextContent(/misstat/i);
    expect(note).toHaveTextContent(/recompute/i);
  });

  it("stays quiet when every row carried a stamped SGD base amount", async () => {
    mockGstP124([computedRow]);
    mockDetailP124(0);

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    await screen.findByTestId("f5-boxes-panel");
    expect(screen.queryByTestId("f5-fallback-note")).toBeNull();
  });
});

describe("ReportsClient F5 — the Box-13 reconciliation note (P183)", () => {
  const computedRow = {
    id: "r-computed",
    return_type: "F5",
    period_start: "2024-01-01",
    period_end: "2024-01-31",
    filing_due_date: "2024-02-29",
    status: "COMPUTED",
    days_until_due: 12,
    net_gst: "90.0000",
  };

  function mockGstP183(rows: unknown[]) {
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: rows, count: rows.length } })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [computedRow], count: 1 } })
    );
  }

  function mockDetailP183(
    glVariance: string,
    box13: string,
    documentBasis: string
  ) {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: {
          id: "r-computed",
          return_type: "F5",
          period_start: "2024-01-01",
          period_end: "2024-01-31",
          filing_due_date: "2024-02-29",
          status: "COMPUTED",
          notes: "",
          boxes: {
            box13_total_revenue: box13,
            box1_std_rated_supplies: "1000.0000",
            box8_net_gst: "90.0000",
          },
          net_gst_de_minimis: false,
          warnings: [],
          legacy_fallback_rows: 0,
          // P183 (ADR-P183): the Box-13 reconciliation disclosure — the
          // serializer always sends both keys ("0.00" variance is the
          // normal tied case).
          box13_document_basis: documentBasis,
          box13_gl_variance: glVariance,
          computed_at: "2026-12-11T00:00:00Z",
          filed_at: null,
        },
      })
    );
  }

  it("renders the variance note when the P&L basis diverges from the document basis", async () => {
    mockGstP183([computedRow]);
    // the P&L basis 1250.00 vs the document-sum 1000.00 — the journal-only
    // accrual (250.00) is the divergence class
    mockDetailP183("250.00", "1250.00", "1000.00");

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    const note = await screen.findByTestId("f5-box13-variance-note");
    expect(note).toBeInTheDocument();
    // both figures surface — the filer sees the reconciliation pair
    expect(note).toHaveTextContent(/1250\.00/);
    expect(note).toHaveTextContent(/1000\.00/);
    expect(note).toHaveTextContent(/250\.00/);
    // the divergence class + the attestation remedy
    expect(note).toHaveTextContent(/P&L basis/i);
    expect(note).toHaveTextContent(/journal-only revenue/i);
    expect(note).toHaveTextContent(/REVIEWED/i);
  });

  it("stays quiet when the two bases tie (variance 0)", async () => {
    mockGstP183([computedRow]);
    mockDetailP183("0.00", "1000.00", "1000.00");

    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );

    await screen.findByTestId("f5-boxes-panel");
    expect(screen.queryByTestId("f5-box13-variance-note")).toBeNull();
  });
});

describe("ReportsClient F5 — the partial-exemption apportionment card (P109)", () => {
  const computedRow = {
    id: "r-computed",
    return_type: "F5",
    period_start: "2024-01-01",
    period_end: "2024-01-31",
    filing_due_date: "2024-02-29",
    status: "COMPUTED",
    days_until_due: 12,
    net_gst: "66.5100",
  };

  function mockGstP109(rows: unknown[]) {
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: rows, count: rows.length } })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [computedRow], count: 1 } })
    );
  }

  function mockDetailP109(
    apportionment: Record<string, unknown> & { residual_input_tax: string }
  ) {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: {
          id: "r-computed",
          return_type: "F5",
          period_start: "2024-01-01",
          period_end: "2024-01-31",
          filing_due_date: "2024-02-29",
          status: "COMPUTED",
          notes: "",
          boxes: {
            box1_std_rated_supplies: "1000.0000",
            box7_input_tax_claimable: "23.4900",
            box8_net_gst: "66.5100",
          },
          net_gst_de_minimis: false,
          warnings: [],
          apportionment,
          computed_at: "2026-12-07T00:00:00Z",
          filed_at: null,
        },
      })
    );
  }

  const STANDARD_METHOD_FIXTURE = {
    residual_input_tax: "9.00",
    taxable_supplies: "1000.00",
    total_supplies: "1650.00",
    recovery_rate: 61,
    apportioned_input_tax: "5.49",
    de_minimis_satisfied: false,
  };

  async function openBoxesPanel() {
    renderPage();
    await userEvent.click(screen.getByRole("tab", { name: /gst f5/i }));
    await userEvent.click(
      (await screen.findAllByRole("button", { name: /view boxes/i }))[0]
    );
  }

  it("renders the card with the stored workings when residual input tax exists", async () => {
    mockGstP109([computedRow]);
    mockDetailP109(STANDARD_METHOD_FIXTURE);

    await openBoxesPanel();

    const card = await screen.findByTestId("f5-apportionment-card");
    expect(card).toBeInTheDocument();
    expect(card).toHaveTextContent(/standard method/i);
    expect(card).toHaveTextContent("61%");
    expect(card).toHaveTextContent("5.49");
    expect(card).toHaveTextContent(/1,?000\.00 \/ 1,?650\.00/);
    expect(card).toHaveTextContent(/Residual input tax/i);
    expect(card).toHaveTextContent("9.00");
  });

  it("stays quiet when the residual pool is zero", async () => {
    mockGstP109([computedRow]);
    mockDetailP109({
      ...STANDARD_METHOD_FIXTURE,
      residual_input_tax: "0.00",
      recovery_rate: null,
      apportioned_input_tax: "0.00",
    });

    await openBoxesPanel();

    await screen.findByTestId("f5-boxes-panel");
    expect(screen.queryByTestId("f5-apportionment-card")).toBeNull();
  });

  it("renders the reg-28 de-minimis note when the flag is set", async () => {
    mockGstP109([computedRow]);
    mockDetailP109({ ...STANDARD_METHOD_FIXTURE, de_minimis_satisfied: true });

    await openBoxesPanel();

    const note = await screen.findByTestId("f5-apportionment-de-minimis");
    expect(note).toBeInTheDocument();
    expect(note).toHaveTextContent(/de minimis/i);
    expect(note).toHaveTextContent(/box override/i);
  });

  it("renders the em dash when no attribution basis exists (rate NULL)", async () => {
    mockGstP109([computedRow]);
    mockDetailP109({
      ...STANDARD_METHOD_FIXTURE,
      recovery_rate: null,
      apportioned_input_tax: "0.00",
    });

    await openBoxesPanel();

    const card = await screen.findByTestId("f5-apportionment-card");
    // the em dash renders where the rate would be (no attribution
    // basis) and no percent sign appears anywhere in the card
    expect(card).toHaveTextContent("—");
    expect(card).not.toHaveTextContent("%");
  });
});

describe("ReportsClient pay flow — the step-up prompt wiring (P173)", () => {
  /** P173 (the sid-seam repair's web half): the pay flow's typed 403
   * renders the StepUpPrompt (the refusal IS the disclosure) and the
   * verified retry re-fires the same mutation with the captured
   * payload — the filing flow's own pattern, carried to the payment
   * seam the backend repair reopened (before: only a generic error
   * toast). */

  const filedRow = {
    id: "r-pay-p173",
    return_type: "F5",
    period_start: "2026-01-01",
    period_end: "2026-01-31",
    filing_due_date: "2026-02-28",
    status: "FILED",
    days_until_due: 0,
    net_gst: "900.0000",
  };

  const typed403 = new ApiError(
    403,
    "This action needs a fresh two-factor code — verify with an authenticator code.",
    undefined,
    "mfa_step_up_required",
    { ttl_seconds: 300, scope: "gst_payment", factor: "totp" }
  );

  function mockPaySubstrate() {
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [filedRow], count: 1 } })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
  }

  async function openDialogAndSubmit() {
    const user = userEvent.setup();
    renderPage();
    await user.click(screen.getByRole("tab", { name: /gst f5/i }));
    await user.click(
      await screen.findByRole("button", { name: /record payment/i })
    );
    // the dialog's Reference field (the amount + date carry defaults)
    await user.type(screen.getByLabelText(/reference/i), "GIRO-P173");
    const dialog = screen.getByRole("dialog");
    const submit = within(dialog).getByRole("button", {
      name: /record payment/i,
    });
    await user.click(submit);
    return user;
  }

  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: ORG,
      isLoading: false,
      hasPermission: (permission: string) => permission === "can_file_gst",
    } as unknown as ReturnType<typeof authModule.useAuth>);
  });

  afterEach(() => cleanup());

  it("the typed 403 refusal renders the step-up prompt with the gst_payment scope copy", async () => {
    mockPaySubstrate();
    payMutateMock.mockImplementation(
      (_payload: unknown, opts: { onError?: (e: Error) => void }) =>
        opts.onError?.(typed403)
    );

    await openDialogAndSubmit();

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
    expect(
      screen.getByText(/gst payment action needs a fresh/i)
    ).toBeInTheDocument();
  });

  it("the verified retry re-fires the same pay mutation with the captured payload", async () => {
    mockPaySubstrate();
    let call = 0;
    const seenPayloads: unknown[] = [];
    payMutateMock.mockImplementation(
      (payload: unknown, opts: { onError?: (e: Error) => void }) => {
        seenPayloads.push(payload);
        call += 1;
        if (call === 1) {
          opts.onError?.(typed403);
        }
      }
    );

    const user = await openDialogAndSubmit();

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });

    await user.type(screen.getByTestId("step-up-code"), "123456");
    const apiMod = await import("@/lib/api-client");
    const postSpy = vi.spyOn(apiMod.api, "post").mockResolvedValueOnce({});
    try {
      await user.click(screen.getByTestId("step-up-verify"));
      await waitFor(() => {
        expect(payMutateMock).toHaveBeenCalledTimes(2);
      });
      expect(seenPayloads[1]).toEqual(seenPayloads[0]);
      expect(seenPayloads[0]).toMatchObject({
        returnId: "r-pay-p173",
        payment_reference: "GIRO-P173",
      });
    } finally {
      postSpy.mockRestore();
    }
  });

  it("cancel dismisses the prompt (nothing re-fired)", async () => {
    mockPaySubstrate();
    payMutateMock.mockImplementation(
      (_payload: unknown, opts: { onError?: (e: Error) => void }) =>
        opts.onError?.(typed403)
    );

    const user = await openDialogAndSubmit();

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
    await user.click(screen.getByTestId("step-up-cancel"));

    await waitFor(() => {
      expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
    });
    expect(payMutateMock).toHaveBeenCalledTimes(1);
  });

  it("P175: a second typed 403 on the verified retry re-opens the pay prompt (the re-arm)", async () => {
    mockPaySubstrate();
    let call = 0;
    payMutateMock.mockImplementation(
      (
        _payload: unknown,
        opts: { onSuccess?: () => void; onError?: (e: Error) => void }
      ) => {
        call += 1;
        opts.onError?.(typed403);
      }
    );

    const user = await openDialogAndSubmit();

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });

    await user.type(screen.getByTestId("step-up-code"), "123456");
    const apiMod = await import("@/lib/api-client");
    const postSpy = vi.spyOn(apiMod.api, "post").mockResolvedValueOnce({});
    try {
      await user.click(screen.getByTestId("step-up-verify"));
      // the retry ALSO refuses (the window expired mid-retry) — the
      // P174 banking-forms doctrine: the prompt re-opens, never the
      // generic toast's silent dead end.
      await waitFor(() => {
        expect(payMutateMock).toHaveBeenCalledTimes(2);
      });
      await waitFor(() => {
        expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
      });
      expect(call).toBe(2);
    } finally {
      postSpy.mockRestore();
    }
  });

  it("P177: the pay flow's enrolment refusal renders the enrolment-required panel", async () => {
    // The registered forward item (the five-surface batch): the typed
    // 403 mfa_enrolment_required refusal — an MFA-policy-gated org
    // whose actor has NO device — renders the persistent enrolment
    // panel (the login-page P157 copy class). Today: only the
    // transient generic toast fires; nothing persistent renders.
    mockPaySubstrate();
    const enrolment403 = new ApiError(
      403,
      "Your organisation requires two-factor authentication for your " +
        "role. Enable it within your enrolment window; past it, ask your " +
        "organisation manager to re-save the MFA policy to re-issue the " +
        "window.",
      undefined,
      "mfa_enrolment_required"
    );
    payMutateMock.mockImplementation(
      (
        _payload: unknown,
        opts: { onSuccess?: () => void; onError?: (e: Error) => void }
      ) => {
        opts.onError?.(enrolment403);
      }
    );

    await openDialogAndSubmit();

    await waitFor(() => {
      expect(
        screen.getByTestId("mfa-enrolment-required")
      ).toBeInTheDocument();
    });
    expect(
      screen.getByText(/within your enrolment window/i)
    ).toBeInTheDocument();
    expect(
      screen.getByText(/organisation manager to re-save the MFA policy/i)
    ).toBeInTheDocument();
    // no code prompt for a member with no factor
    expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
  });
});

describe("ReportsClient filing flow — the step-up prompt wiring (P175)", () => {
  /**
   * P175 (the cycle's NEW-A): the filing surface receives the P173
   * pay-flow treatment — the oldest step-up wiring (P137) had three
   * defects the re-validation found live: the verified retry dropped
   * filing_reference (statutory evidence loss on the MFA path), the
   * confirmation dialog never yielded on the 403 (its overlay sat
   * over the prompt's inputs), and the retry had no typed-403 re-arm
   * (a second refusal was the generic toast's silent dead end). */

  const reviewedRow = {
    id: "r-file-p175",
    return_type: "F5",
    period_start: "2026-01-01",
    period_end: "2026-01-31",
    filing_due_date: "2026-02-28",
    status: "REVIEWED",
    days_until_due: 0,
    net_gst: "900.0000",
  };

  const typed403 = new ApiError(
    403,
    "This action needs a fresh two-factor code — verify with an authenticator code.",
    undefined,
    "mfa_step_up_required",
    { ttl_seconds: 300, scope: "filing", factor: "totp" }
  );

  function mockFilingSubstrate() {
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [reviewedRow], count: 1 } })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    // P326/Wave B: the filing dialog now rides the return detail (the
    // zero-basis residual lane) — this substrate must declare it quiet
    // rather than inherit a stale mockReturnValue from the P109
    // family's rate-NULL fixture (the dialog would gate on a phantom
    // residual and the MFA-path rows would never reach the mutation).
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({ data: undefined })
    );
  }

  async function openFilingDialogAndSubmit(reference: string) {
    const user = userEvent.setup();
    renderPage();
    await user.click(screen.getByRole("tab", { name: /gst f5/i }));
    await user.click(
      await screen.findByRole("button", { name: /^file$/i })
    );
    // the dialog's myTax acknowledgement field — the statutory
    // evidence the first attempt carries (and the P175 pin: the
    // retry must carry it too).
    await user.type(screen.getByLabelText(/mytax acknowledgement/i), reference);
    const dialog = screen.getByRole("dialog");
    const submit = within(dialog).getByRole("button", {
      name: /mark as filed/i,
    });
    await user.click(submit);
    return user;
  }

  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: ORG,
      isLoading: false,
      hasPermission: (permission: string) => permission === "can_file_gst",
    } as unknown as ReturnType<typeof authModule.useAuth>);
  });

  afterEach(() => cleanup());

  it("the typed 403 refusal renders the step-up prompt AND the confirmation dialog yields", async () => {
    mockFilingSubstrate();
    fileMutateMock.mockImplementation(
      (_payload: unknown, opts: { onError?: (e: Error) => void }) =>
        opts.onError?.(typed403)
    );

    await openFilingDialogAndSubmit("MYTAX-ACK-175");

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
    expect(
      screen.getByText(/this filing action needs a fresh/i)
    ).toBeInTheDocument();
    // the P173 dialog-yield doctrine, carried back to the filing
    // surface that inspired it: the overlay must not sit over the
    // prompt's inputs.
    await waitFor(() => {
      expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    });
  });

  it("the verified retry re-fires the same file mutation with the captured payload INCLUDING filing_reference", async () => {
    mockFilingSubstrate();
    let call = 0;
    const seenPayloads: unknown[] = [];
    fileMutateMock.mockImplementation(
      (payload: unknown, opts: { onError?: (e: Error) => void }) => {
        seenPayloads.push(payload);
        call += 1;
        if (call === 1) {
          opts.onError?.(typed403);
        }
      }
    );

    const user = await openFilingDialogAndSubmit("MYTACK-175-2");

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });

    await user.type(screen.getByTestId("step-up-code"), "123456");
    const apiMod = await import("@/lib/api-client");
    const postSpy = vi.spyOn(apiMod.api, "post").mockResolvedValueOnce({});
    try {
      await user.click(screen.getByTestId("step-up-verify"));
      await waitFor(() => {
        expect(fileMutateMock).toHaveBeenCalledTimes(2);
      });
      // the statutory-evidence pin: the retry carries the FULL
      // captured payload — filing_reference included (the P175
      // find: the id-only capture dropped it).
      expect(seenPayloads[1]).toEqual(seenPayloads[0]);
      expect(seenPayloads[0]).toMatchObject({
        returnId: "r-file-p175",
        filing_reference: "MYTACK-175-2",
      });
    } finally {
      postSpy.mockRestore();
    }
  });

  it("a second typed 403 on the retry re-opens the prompt (the re-arm)", async () => {
    mockFilingSubstrate();
    let call = 0;
    fileMutateMock.mockImplementation(
      (_payload: unknown, opts: { onError?: (e: Error) => void }) => {
        call += 1;
        opts.onError?.(typed403);
      }
    );

    const user = await openFilingDialogAndSubmit("MYTACK-175-3");

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });

    await user.type(screen.getByTestId("step-up-code"), "123456");
    const apiMod = await import("@/lib/api-client");
    const postSpy = vi.spyOn(apiMod.api, "post").mockResolvedValueOnce({});
    try {
      await user.click(screen.getByTestId("step-up-verify"));
      // the retry ALSO refuses (the window expired mid-retry) — the
      // prompt must re-open, never the generic toast's dead end.
      await waitFor(() => {
        expect(fileMutateMock).toHaveBeenCalledTimes(2);
      });
      await waitFor(() => {
        expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
      });
      expect(call).toBe(2);
    } finally {
      postSpy.mockRestore();
    }
  });

  it("cancel dismisses the prompt (nothing re-fired)", async () => {
    mockFilingSubstrate();
    fileMutateMock.mockImplementation(
      (_payload: unknown, opts: { onError?: (e: Error) => void }) =>
        opts.onError?.(typed403)
    );

    const user = await openFilingDialogAndSubmit("MYTACK-175-4");

    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });
    await user.click(screen.getByTestId("step-up-cancel"));

    await waitFor(() => {
      expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
    });
    expect(fileMutateMock).toHaveBeenCalledTimes(1);
  });

  // P250: the coverage dialog's wiring — the returns table's
  // Coverage action opens the per-return position
  it("r5: the returns table's Coverage action opens the per-return position dialog", async () => {
    mockFilingSubstrate();
    // the row actions gate on FILED rows (the P246 Settlement
    // precedent) — the coverage action rides the same gate
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({
        data: {
          results: [
            { ...reviewedRow, id: "r-coverage-p250", status: "FILED" },
          ],
          count: 1,
        },
      })
    );
    const user = userEvent.setup();

    renderPage();

    // the returns table renders under the GST tab (the helper's
    // own idiom — the tab first, then the rows)
    await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
    expect(await screen.findByText("FILED")).toBeInTheDocument();

    // the Coverage row action opens the dialog (the conditional
    // mount — the P150 payment-dialog pattern)
    const coverageButtons = await screen.findAllByRole("button", {
      name: "Coverage",
    });
    await user.click(coverageButtons[0]);

    await waitFor(() => {
      expect(screen.getByText("GST InvoiceNow coverage")).toBeInTheDocument();
    });
    // the honest empty posture renders (the mocked position)
    expect(
      screen.getByText(/No covered documents recorded for this period yet/)
    ).toBeInTheDocument();
    // the activation honesty renders verbatim
    expect(screen.getByText(/access-point presence only/)).toBeInTheDocument();
  });

  // P273: the coverage action's REACHABILITY — the declaration form
  // (the only UI write path, the full P273 vocabulary) exists for the
  // OPEN period it covers. The P250 wiring rode the Settlement
  // precedent's FILED-only gate — but the POST refuses a filed period
  // (coverage_period_filed), so the form was unreachable for its
  // primary use case (declare the period's non-Peppol purchases +
  // exclusions BEFORE filing). Found live at the P273 screenshot
  // capture: the demo substrate's open return rendered no Coverage
  // action at all.
  it("r6: a COMPUTED (open) return renders the Coverage action — the declaration form reachable pre-filing", async () => {
    mockFilingSubstrate();
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({
        data: {
          results: [
            { ...reviewedRow, id: "r-coverage-p273-open", status: "COMPUTED" },
          ],
          count: 1,
        },
      })
    );
    const user = userEvent.setup();

    renderPage();
    await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
    expect(await screen.findByText("COMPUTED")).toBeInTheDocument();

    const coverageButtons = await screen.findAllByRole("button", {
      name: "Coverage",
    });
    await user.click(coverageButtons[0]);

    await waitFor(() => {
      expect(screen.getByText("GST InvoiceNow coverage")).toBeInTheDocument();
    });
    // the OPEN period's dialog renders the declaration form (the
    // full-vocabulary form reachable at last — never the filed-gate
    // note, which is the FILED row's own honest posture)
    expect(
      screen.getByLabelText(/Document reference/i)
    ).toBeInTheDocument();
    expect(
      screen.queryByText(/already filed/)
    ).not.toBeInTheDocument();
  });

  it("r6b: the EXPIRED tombstone renders no Coverage action — the F7 request's dead record is not a coverage surface", async () => {
    mockFilingSubstrate();
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({
        data: {
          results: [
            { ...reviewedRow, id: "r-coverage-p273-exp", status: "EXPIRED" },
          ],
          count: 1,
        },
      })
    );
    const user = userEvent.setup();

    renderPage();
    await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
    expect(await screen.findByText("EXPIRED")).toBeInTheDocument();

    expect(
      screen.queryByRole("button", { name: "Coverage" })
    ).toBeNull();
  });
});

