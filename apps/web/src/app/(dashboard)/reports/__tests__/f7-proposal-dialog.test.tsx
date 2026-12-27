/**
 * P153 / Leg A web — the F7 proposal dialog (audit 2's M-04): the
 * explicitly-labelled DRAFT figures from the subledger — the source
 * FILED figures against the live compute, per box, with the deltas —
 * which the operator confirms box-by-box (compute, then the existing
 * file flow). The refusal-to-invent doctrine: the dialog never writes.
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { F7ProposalDialog } from "../f7-proposal-dialog";

const proposalFixture = {
  f7_return: "f7-0001",
  source_return: "src-0001",
  source_status: "FILED",
  period_start: "2026-01-01",
  period_end: "2026-01-31",
  draft: true,
  never_applied_automatically: true,
  boxes: [
    {
      box: "box1_std_rated_supplies",
      filed: "10000.0000",
      proposed: "12000.0000",
      delta: "2000.0000",
    },
    {
      box: "box2_zero_rated_supplies",
      filed: "0.0000",
      proposed: "0.0000",
      delta: "0.0000",
    },
    {
      box: "box6_output_tax",
      filed: "900.0000",
      proposed: "1080.0000",
      delta: "180.0000",
    },
    {
      // the operator-supplied class: no computed source (null proposed)
      box: "box9_imports_under_schemes",
      filed: "0.0000",
      proposed: null,
      delta: null,
    },
  ],
};

const computeMock = vi.fn().mockResolvedValue({});

vi.mock("@/hooks/use-reports", () => ({
  useF7Proposal: vi.fn(() => ({ data: proposalFixture, isLoading: false })),
  // P319/D: the four new flows' own hooks (the reports-client imports them)
  useRequestF7: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useExtendF7Deadline: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAddRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeleteRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeclareFinal: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useGenerateGSTReturn: () => ({ mutate: computeMock, isPending: false }),
  useSettlementPosition: vi.fn(() => ({
    data: undefined,
    isLoading: false,
  })),
  useLinkCashEvidence: vi.fn(() => ({
    mutate: vi.fn(),
    isPending: false,
  })),
}));

vi.mock("@/hooks/use-toast", () => ({
  useToast: () => ({ toast: vi.fn() }),
  toast: vi.fn(),
}));

const renderDialog = (onClose = vi.fn()) =>
  render(
    <F7ProposalDialog
      orgId="org-1"
      f7ReturnId="f7-0001"
      periodStart="2026-01-01"
      periodEnd="2026-01-31"
      open
      onOpenChange={onClose}
    />
  );

describe("F7ProposalDialog — the F7 assistance view (P153/M-04)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders the side-by-side with the draft semantics", () => {
    renderDialog();
    expect(screen.getByTestId("f7-proposal-dialog")).toBeTruthy();
    // the draft labelling — the operator confirms, the platform does not invent
    expect(screen.getByText(/draft figures/i)).toBeTruthy();
    expect(screen.getByText(/not applied automatically/i)).toBeTruthy();
    // the box rows: filed / proposed / delta
    expect(screen.getByText("10,000.00")).toBeTruthy();
    expect(screen.getByText("12,000.00")).toBeTruthy();
    expect(screen.getByText("+2,000.00")).toBeTruthy();
  });

  it("shows the operator-supplied class honestly (no computed figure)", () => {
    renderDialog();
    const row = screen.getByTestId("row-box9_imports_under_schemes");
    expect(row.textContent).toMatch(/operator-supplied|filed with evidence/i);
  });

  it("the compute action names what it does (never a silent apply)", async () => {
    const user = userEvent.setup();
    renderDialog();
    const button = screen.getByRole("button", {
      name: /compute with the proposed figures/i,
    });
    await user.click(button);
    expect(computeMock).toHaveBeenCalledWith("f7-0001");
  });

  it("the delta chip highlights the corrections", () => {
    renderDialog();
    const chip = screen.getByTestId("delta-box1_std_rated_supplies");
    expect(chip.className).toMatch(/text-alert|text-warning/);
  });
});
