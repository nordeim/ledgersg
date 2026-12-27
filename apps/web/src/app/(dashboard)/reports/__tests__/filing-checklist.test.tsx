/**
 * P151 / Leg B — the filing checklist UI (audit 2's H-02 phase 3):
 * the filing-confirmation dialog's three-step checklist (transcribe →
 * confirm → the receipt disclosure) + the FilingDeclarationCard (the
 * FILED record's own receipt: the myTax confirmation, the
 * computed-snapshot hash, the overrides/amendments counts).
 */
import { cleanup, render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, expect, it, vi } from "vitest";
import * as authModule from "@/providers/auth-provider";
import * as reportHooks from "@/hooks/use-reports";

import { FilingDeclarationCard } from "../filing-declaration-card";
import { ReportsClient } from "../reports-client";

vi.mock("@/providers/auth-provider", () => ({ useAuth: vi.fn() }));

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
  useTurnoverStatus: vi.fn(() => ({ data: undefined, isLoading: false }))
}));

const DECLARATION = {
  filer: "11111111-1111-1111-1111-111111111111",
  filed_at: "2026-12-09T06:00:00Z",
  boxes: {},
  computed_snapshot: { box6_output_tax: "900.0000" },
  snapshot_sha256:
    "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  overrides: [
    {
      box: "box6_output_tax",
      computed: "900.0000",
      filed: "850.0000",
      reason: "the tourist-refund adjustment",
      filer: "11111111-1111-1111-1111-111111111111",
      at: "2026-12-09T06:00:00Z",
    },
  ],
  filing_reference: "MYTAX-2026-01",
  amendments: [
    { reason: "the box-6 correction", filer: null, at: "2026-12-09T07:00:00Z", previous_status: "FILED" },
  ],
};

describe("FilingDeclarationCard (P151/Leg B — the FILED record's receipt)", () => {
  it("renders the receipt: the myTax confirmation, the snapshot hash, the counts", () => {
    render(<FilingDeclarationCard declaration={DECLARATION} />);
    expect(screen.getByText(/MYTAX-2026-01/)).toBeTruthy();
    const hashEl = screen.getByTestId("filing-declaration-hash");
    expect(hashEl.textContent).toMatch(/^e3b0c442/);
    expect(hashEl.getAttribute("title")).toBe(DECLARATION.snapshot_sha256);
    expect(screen.getByText(/1 box override/i)).toBeTruthy();
    expect(screen.getByText(/1 amendment/i)).toBeTruthy();
  });

  it("discloses the verification recipe (the hash is recomputable)", () => {
    render(<FilingDeclarationCard declaration={DECLARATION} />);
    expect(screen.getAllByText(/SHA-256/i).length).toBeGreaterThan(0);
  });

  it("stays quiet when there is no declaration (the pre-rung row)", () => {
    const { container } = render(
      <FilingDeclarationCard declaration={null} />
    );
    expect(container.querySelector("[data-testid='filing-declaration-card']")).toBeNull();
  });
});

describe("The filing checklist (the H-02 phase-3 dialog)", () => {
  it("the dialog carries the three-step checklist + the hash disclosure", async () => {
    // the client render with the mocked hooks (the P145 test file's
    // own pattern: currentOrg + hasPermission)
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: { id: "org-1", name: "Reports Org", gst_registered: true },
      isLoading: false,
      hasPermission: (permission: string) => permission === "can_file_gst",
    } as unknown as ReturnType<typeof authModule.useAuth>);
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue({
      data: {
        results: [
          {
            id: "ret-1",
            period_start: "2026-01-01",
            period_end: "2026-01-31",
            filing_due_date: "2026-02-28",
            status: "REVIEWED",
            paid_at: null,
            days_until_due: 10,
            net_gst: "900.00",
          },
        ],
        count: 1,
      },
      isLoading: false,
      isError: false,
    } as never);
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue({
      data: null,
      isLoading: false,
      isError: false,
    } as never);
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue({
      data: { results: [], count: 0 },
      isLoading: false,
      isError: false,
    } as never);
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue({
      data: undefined,
      isLoading: false,
      isError: false,
    } as never);
    vi.mocked(reportHooks.useAgedReport).mockReturnValue({
      data: undefined,
      isLoading: false,
      isError: false,
    } as never);

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });
    render(
      <QueryClientProvider client={queryClient}>
        <ReportsClient />
      </QueryClientProvider>
    );

    // the GST tab, then the File button on the REVIEWED row
    const user = (await import("@testing-library/user-event")).default.setup();
    await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
    await user.click(await screen.findByRole("button", { name: "File" }));

    const dialog = await screen.findByRole("dialog");
    const dialogText = dialog.textContent ?? "";
    // the three steps: transcribe → confirm → the receipt
    expect(dialogText).toMatch(/transcribe/i);
    expect(dialogText).toMatch(/myTax/i);
    expect(dialogText).toMatch(/computed-snapshot hash/i);
    cleanup();
  });
});

// ---------------------------------------------------------------------------
// P176 / Leg D (audit 1's H-03 residual) — the "unconfirmed" chip: a
// FILED record whose myTax acknowledgement is empty (a legacy row, or a
// direct service-construction) must never LOOK fully-filed — the
// display names the missing statutory evidence.
// ---------------------------------------------------------------------------

describe("P176 — the unconfirmed FILED display (the H-03 residual)", () => {
  it("an empty filing_reference renders the unconfirmed chip (the evidence is missing — the display says so)", () => {
    const legacy = { ...DECLARATION, filing_reference: "" };
    render(<FilingDeclarationCard declaration={legacy} />);
    expect(screen.getByText(/unconfirmed/i)).toBeInTheDocument();
    // the receipt row still renders — the chip names what is missing,
    // it does not hide the record
    expect(screen.getByText(/filing declaration/i)).toBeInTheDocument();
  });

  it("a present filing_reference renders no chip (the confirmed shape)", () => {
    render(<FilingDeclarationCard declaration={DECLARATION} />);
    expect(screen.queryByText(/unconfirmed/i)).not.toBeInTheDocument();
    expect(screen.getByText("MYTAX-2026-01")).toBeInTheDocument();
  });
});
