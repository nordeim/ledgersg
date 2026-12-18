/**
 * P250 — the GST InvoiceNow coverage ledger's web surface (the
 * P249 backend's member panel, per
 * docs/REMEDIATION_PLAN_2026-12-18_P250.md): the CoverageDialog
 * component tests — the distinct compliance ledger productized
 * (the audit's own remedy's first item, the member surface).
 *
 * The postures: the honest position badges (the
 * submitted/pending/overdue/excluded counts), the never-submitted
 * gap callout (the audit's "required documents never attempted"),
 * the activation honesty note (the H03 naming ask, verbatim), the
 * ledger rows with the computed statuses + the earlier-of deadline,
 * the INWARD declaration form (the typed 400 refusals surfaced
 * inline), and the honest states (loading, the empty position).
 */
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { CoverageDialog } from "../coverage-dialog";
import { ApiError } from "@/lib/api-client";

const { __useCoveragePosition, __useDeclareCoverageDocument } = vi.hoisted(
  () => ({
    __useCoveragePosition: vi.fn(),
    __useDeclareCoverageDocument: vi.fn(),
  })
);

vi.mock("@/hooks/use-organisation", () => ({
  useCoveragePosition: __useCoveragePosition,
  useDeclareCoverageDocument: __useDeclareCoverageDocument,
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
    period_start: "2026-01-01",
    period_end: "2026-03-31",
    filing_due_date: "2026-04-30",
  },
  totals: { submitted: 2, pending: 1, overdue: 1, excluded: 1, never_submitted: 2 },
  activation: {
    ap_configured: true,
    c5_activation_verified: false,
    note: "is_configured reports the access-point presence only; C5/IRAS activation and SG Peppol Directory onboarding are the organisation's own setup and are not verified here.",
  },
  rows: [
    {
      id: "row-1",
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
      id: "row-2",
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
      submission_status: "OVERDUE_NEVER_SUBMITTED",
    },
    {
      id: "row-3",
      direction: "INWARD",
      channel: "NON_PEPPOL",
      document_type: "INVOICE",
      document_ref: "SUP-BILL-EXCL",
      document_date: "2026-02-19",
      counterparty_name: "Overseas Supply Ltd",
      counterparty_uen: null,
      supply_type: "OUT_OF_SCOPE",
      net_amount: "100.0000",
      gst_amount: "0.0000",
      deadline: "2026-04-30",
      submitted_at: null,
      evidence_ref: null,
      exclusion_reason: "Imported under an approved GST scheme (IMS); no InvoiceNow obligation.",
      submission_status: "EXCLUDED",
    },
  ],
};

function renderDialog(props: Partial<Parameters<typeof CoverageDialog>[0]> = {}) {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={qc}>
      <CoverageDialog
        open
        onClose={() => {}}
        returnId="ret-1"
        orgId="org-1"
        {...props}
      />
    </QueryClientProvider>
  );
}

beforeEach(() => {
  __useCoveragePosition.mockReturnValue({ data: POSITION, isLoading: false });
  __useDeclareCoverageDocument.mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  });
});

describe("P250 CoverageDialog — the honest coverage position", () => {
  it("r1: renders the position badges, the gap callout, and the activation honesty note", () => {
    renderDialog();

    expect(screen.getByText("SUBMITTED 2")).toBeInTheDocument();
    expect(screen.getByText("PENDING 1")).toBeInTheDocument();
    expect(screen.getByText("OVERDUE 1")).toBeInTheDocument();
    expect(screen.getByText("EXCLUDED 1")).toBeInTheDocument();

    // the never-submitted gap callout (the audit's own disclosure)
    expect(
      screen.getByText(/2 covered document\(s\) with no submission evidence/)
    ).toBeInTheDocument();

    // the H03 activation honesty, verbatim in the UI
    expect(screen.getByText(/access-point presence only/)).toBeInTheDocument();
    expect(screen.getByText(/C5\/IRAS activation/)).toBeInTheDocument();
  });

  it("r2: renders the ledger rows with the computed statuses and the earlier-of deadlines", () => {
    renderDialog();

    expect(screen.getByText("INV-001")).toBeInTheDocument();
    expect(screen.getByText("SUP-BILL-009")).toBeInTheDocument();
    // the submitted row's evidence
    expect(screen.getByText("IRAS-SUB-001")).toBeInTheDocument();
    // the overdue row's honest status badge
    expect(screen.getByText("OVERDUE_NEVER_SUBMITTED")).toBeInTheDocument();
    // the exclusion's honest reason
    expect(
      screen.getByText(/Imported under an approved GST scheme/)
    ).toBeInTheDocument();
    // the earlier-of deadline column (the filing due date repeats
    // across the rows + the return header — the honest multiplicity)
    expect(screen.getByText("2026-03-12")).toBeInTheDocument();
    expect(screen.getAllByText("2026-04-30").length).toBeGreaterThanOrEqual(2);
  });

  it("r3: the declaration form submits a valid INWARD document and surfaces the typed duplicate refusal inline", async () => {
    const user = userEvent.setup();
    const mutateAsync = vi.fn().mockResolvedValue({});
    __useDeclareCoverageDocument.mockReturnValue({
      mutateAsync,
      isPending: false,
    });
    renderDialog();

    await user.type(screen.getByLabelText(/Document reference/i), "SUP-BILL-NEW");
    await user.type(screen.getByLabelText(/Counterparty/i), "New Supply Pte Ltd");
    await user.type(screen.getByLabelText(/Net amount/i), "100");
    await user.type(screen.getByLabelText(/GST amount/i), "7");
    await user.click(screen.getByRole("button", { name: /Declare document/i }));

    await waitFor(() => {
      expect(mutateAsync).toHaveBeenCalledTimes(1);
    });
    const payload = mutateAsync.mock.calls[0][0];
    expect(payload.direction).toBe("INWARD");
    expect(payload.channel).toBe("NON_PEPPOL");
    expect(payload.document_ref).toBe("SUP-BILL-NEW");
    expect(payload.net_amount).toBe("100");
    expect(payload.gst_amount).toBe("7");

    // the success cleared the form — the honest re-type before the
    // duplicate attempt (the second declaration of the same ref)
    await user.type(screen.getByLabelText(/Document reference/i), "SUP-BILL-NEW");
    await user.type(screen.getByLabelText(/Counterparty/i), "New Supply Pte Ltd");
    await user.type(screen.getByLabelText(/Net amount/i), "100");
    await user.type(screen.getByLabelText(/GST amount/i), "7");

    // the typed duplicate refusal — the 400's code surfaces inline,
    // never a generic error
    const duplicate = new ApiError(
      400,
      "A ledger row for this document already exists in the period's coverage.",
      undefined,
      "coverage_duplicate_document"
    );
    mutateAsync.mockRejectedValueOnce(duplicate);
    await user.click(screen.getByRole("button", { name: /Declare document/i }));
    await waitFor(() => {
      expect(
        screen.getByText(/already exists in the period's coverage/)
      ).toBeInTheDocument();
    });
  });

  it("r4a: renders the loading skeleton honestly", () => {
    __useCoveragePosition.mockReturnValue({ data: undefined, isLoading: true });
    renderDialog();
    expect(screen.getByTestId("dialog-open")).toBeInTheDocument();
  });

  it("r4b: renders the empty position — the honest zero posture, never a fake one", () => {
    __useCoveragePosition.mockReturnValue({
      data: { ...POSITION, rows: [], totals: {
        submitted: 0, pending: 0, overdue: 0, excluded: 0, never_submitted: 0,
      } },
      isLoading: false,
    });
    renderDialog();

    expect(
      screen.getByText(/No covered documents recorded for this period yet/)
    ).toBeInTheDocument();
  });
});
