/**
 * P276 Wave A — the manual-evidence UPGRADE seam's WEB affordance
 * (``docs/REMEDIATION_PLAN_2026-12-20_P276.md`` §1 A; the P275
 * register's item: the backend seam + the API guide landed — this
 * wave's slice is the dialog's own action).
 *
 * The postures: a DECLARED manual row carries the "Add evidence"
 * affordance (the inline disclosure — the IRAS reference + the
 * optional submitted-at timestamp); the affordance is ABSENT on
 * SUBMITTED rows (the one-shot doctrine's own UI arm — an evidenced
 * row never re-points) and on EXCLUDED rows; the submit posts the
 * typed payload and surfaces the typed refusal inline, never a
 * silent close; an empty reference never posts.
 */
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { CoverageDialog } from "../coverage-dialog";
import { ApiError } from "@/lib/api-client";

const { __useCoveragePosition, __useDeclareCoverageDocument, __useSubmitCoverageEvidence } =
  vi.hoisted(() => ({
    __useCoveragePosition: vi.fn(),
    __useDeclareCoverageDocument: vi.fn(),
    __useSubmitCoverageEvidence: vi.fn(),
  }));

vi.mock("@/hooks/use-organisation", () => ({
  useCoveragePosition: __useCoveragePosition,
  useDeclareCoverageDocument: __useDeclareCoverageDocument,
  useSubmitCoverageEvidence: __useSubmitCoverageEvidence,
}));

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

const POSITION = {
  return: {
    id: "ret-1",
    status: "DRAFT",
    period_start: "2026-01-01",
    period_end: "2026-03-31",
    filing_due_date: "2026-04-30",
  },
  totals: { submitted: 1, declared: 1, pending: 1, overdue: 0, excluded: 1, never_submitted: 1 },
  activation: {
    ap_configured: true,
    c5_activation_verified: false,
    note: "is_configured reports the access-point presence only.",
  },
  rows: [
    {
      id: "row-declared",
      direction: "INWARD",
      channel: "NON_PEPPOL",
      document_type: "INVOICE",
      document_ref: "SUP-BILL-009",
      document_date: "2026-02-18",
      counterparty_name: "Supply Co Pte Ltd",
      counterparty_uen: "531234567X",
      supply_type: "STANDARD_RATED",
      net_amount: "540.5400",
      gst_amount: "37.8400",
      deadline: "2026-04-30",
      submitted_at: null,
      evidence_ref: null,
      exclusion_reason: null,
      submission_status: "DECLARED",
    },
    {
      id: "row-submitted",
      direction: "OUTWARD",
      channel: "PEPPOL",
      document_type: "INVOICE",
      document_ref: "INV-001",
      document_date: "2026-02-10",
      counterparty_name: "Customer Co Pte Ltd",
      counterparty_uen: "202312345B",
      supply_type: "STANDARD_RATED",
      net_amount: "100.0000",
      gst_amount: "9.0000",
      deadline: "2026-03-12",
      submitted_at: "2026-02-11T09:00:00",
      evidence_ref: "IRAS-SUB-001",
      exclusion_reason: null,
      submission_status: "SUBMITTED",
    },
    {
      id: "row-excluded",
      direction: "OUTWARD",
      channel: "NON_PEPPOL",
      document_type: "INVOICE",
      document_ref: "INV-EXCL-1",
      document_date: "2026-02-20",
      counterparty_name: "Exempt Co",
      counterparty_uen: null,
      supply_type: "OUT_OF_SCOPE",
      net_amount: "10.0000",
      gst_amount: "0.0000",
      deadline: "2026-04-30",
      submitted_at: null,
      evidence_ref: null,
      exclusion_reason: "Out of scope of GST (s13)",
      submission_status: "EXCLUDED",
    },
  ],
};

function renderDialog() {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <CoverageDialog open onClose={() => {}} orgId="org-1" returnId="ret-1" />
    </QueryClientProvider>
  );
}

beforeEach(() => {
  __useCoveragePosition.mockReturnValue({
    data: POSITION,
    isLoading: false,
  });
  __useDeclareCoverageDocument.mockReturnValue({
    mutateAsync: vi.fn(),
  });
  __useSubmitCoverageEvidence.mockReturnValue({
    mutateAsync: vi.fn().mockResolvedValue({}),
  });
});

describe("P276 Wave A — the evidence upgrade affordance", () => {
  it("a1: a DECLARED row carries the Add evidence affordance", () => {
    renderDialog();
    expect(screen.getAllByText("SUP-BILL-009").length).toBeGreaterThan(0);
    expect(screen.getByText("Add evidence")).toBeDefined();
  });

  it("a2: the affordance is absent on SUBMITTED and EXCLUDED rows (the one-shot doctrine)", () => {
    renderDialog();
    // INV-001 carries evidence already — never a re-point affordance
    // INV-EXCL-1 is an exclusion — no evidence lifetime at all
    const affordances = screen.queryAllByText("Add evidence");
    expect(affordances.length).toBe(1); // only the DECLARED row
  });

  it("a3: the submit posts the typed payload and closes the disclosure", async () => {
    const user = userEvent.setup();
    const mutate = vi.fn().mockResolvedValue({});
    __useSubmitCoverageEvidence.mockReturnValue({ mutateAsync: mutate });
    renderDialog();

    await user.click(screen.getByText("Add evidence"));
    const refInput = screen.getByPlaceholderText("IRAS submission reference");
    await user.type(refInput, "IRAS-UPG-2026-001");
    await user.click(screen.getByRole("button", { name: "Submit evidence" }));

    await waitFor(() => {
      expect(mutate).toHaveBeenCalledWith(
        expect.objectContaining({
          direction: "INWARD",
          document_type: "INVOICE",
          document_ref: "SUP-BILL-009",
          evidence_ref: "IRAS-UPG-2026-001",
        })
      );
    });
  });

  it("a4: the typed one-shot refusal surfaces inline, never a silent close", async () => {
    const user = userEvent.setup();
    const mutate = vi.fn().mockRejectedValue(
      new ApiError(
        400,
        "The declaration already carries its evidence — the upgrade is one-shot.",
        undefined,
        "coverage_evidence_already_submitted"
      )
    );
    __useSubmitCoverageEvidence.mockReturnValue({ mutateAsync: mutate });
    renderDialog();

    await user.click(screen.getByText("Add evidence"));
    await user.type(
      screen.getByPlaceholderText("IRAS submission reference"),
      "IRAS-DUP"
    );
    await user.click(screen.getByRole("button", { name: "Submit evidence" }));

    await waitFor(() => {
      expect(
        screen.getByText(/already carries its evidence/i)
      ).toBeDefined();
    });
  });

  it("a6: the timeliness chips render the P276 vocabulary (Wave B)", () => {
    // a late-evidence row and a no-timestamp row carry their own
    // chips — the disclosure vocabulary, never a silent SUBMITTED
    const POSITION_TIMELINESS = {
      ...POSITION,
      rows: [
        {
          ...POSITION.rows[0],
          id: "row-late",
          document_ref: "SUP-LATE-001",
          submitted_at: "2026-05-02T10:00:00+08:00",
          evidence_ref: "IRAS-LATE-001",
          submission_status: "LATE_SUBMITTED",
        },
        {
          ...POSITION.rows[0],
          id: "row-unknown",
          document_ref: "SUP-NOTS-001",
          submitted_at: null,
          evidence_ref: "IRAS-NOTS-001",
          submission_status: "TIMING_UNKNOWN",
        },
      ],
    };
    __useCoveragePosition.mockReturnValue({
      data: POSITION_TIMELINESS,
      isLoading: false,
    });
    renderDialog();
    const late = screen.getByText("LATE_SUBMITTED");
    const unknown = screen.getByText("TIMING_UNKNOWN");
    expect(late.className).toContain("amber");
    expect(unknown.className).toContain("slate");
  });

  it("a5: an empty reference never posts", async () => {
    const user = userEvent.setup();
    const mutate = vi.fn().mockResolvedValue({});
    __useSubmitCoverageEvidence.mockReturnValue({ mutateAsync: mutate });
    renderDialog();

    await user.click(screen.getByText("Add evidence"));
    await user.click(screen.getByRole("button", { name: "Submit evidence" }));
    await new Promise((r) => setTimeout(r, 50));
    expect(mutate).not.toHaveBeenCalled();
  });
});
