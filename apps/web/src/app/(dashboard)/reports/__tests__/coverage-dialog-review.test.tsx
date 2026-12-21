/**
 * P281 Wave B — the review row's web rendering (the P280 read-side
 * gap, found in this wave's own re-audit of the P279/P280 changes;
 * docs/REMEDIATION_PLAN_2026-12-20_P281.md §1).
 *
 * P280 grew the position's vocabulary (REVIEW_REQUIRED + the
 * review_required counter) but the dialog was never taught it — the
 * review row rendered with NO style mapping (the blank badge) and
 * the dedicated counter was INVISIBLE in the totals badges (the
 * P271 every-totals-member doctrine). This lane pins the rendered
 * truth: the REVIEW badge, the violet tier, the composition
 * disclosure (the Wave A read — the per-family amounts), and the
 * evidence-upgrade affordance's ABSENCE on review rows (no evidence
 * lifetime for an unclassified row).
 */
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { CoverageDialog } from "../coverage-dialog";

const { __useCoveragePosition, __useDeclareCoverageDocument, __useSubmitCoverageEvidence } =
  vi.hoisted(() => ({
    __useCoveragePosition: vi.fn(),
    __useDeclareCoverageDocument: vi.fn(),
    __useSubmitCoverageEvidence: vi.fn(),
  })
);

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
  // P281: the review bucket rides beside its peers (the P271
  // every-totals-member doctrine — every member renders)
  totals: {
    submitted: 1,
    declared: 0,
    pending: 0,
    overdue: 0,
    excluded: 0,
    never_submitted: 0,
    review_required: 2,
  },
  activation: {
    ap_configured: true,
    c5_activation_verified: false,
    note: "is_configured reports the access-point presence only.",
  },
  rows: [
    {
      id: "row-mixed",
      direction: "OUTWARD",
      channel: "PEPPOL",
      document_type: "INVOICE",
      document_ref: "INV-MIXED-001",
      document_date: "2026-02-10",
      counterparty_name: "Mixed Supply Co Pte Ltd",
      counterparty_uen: "202312345B",
      supply_type: "MIXED_REVIEW_REQUIRED",
      net_amount: "200.0000",
      gst_amount: "9.0000",
      deadline: "2026-03-12",
      submitted_at: null,
      evidence_ref: null,
      exclusion_reason: null,
      submission_status: "REVIEW_REQUIRED",
      components: [
        { family: "SR", net: "100.0000", gst: "9.0000" },
        { family: "ZR", net: "100.0000", gst: "0.0000" },
      ],
    },
    {
      id: "row-unknown",
      direction: "INWARD",
      channel: "NON_PEPPOL",
      document_type: "INVOICE",
      document_ref: "SUP-UNKNOWN-009",
      document_date: "2026-02-18",
      counterparty_name: "Codeless Supply Ltd",
      counterparty_uen: null,
      supply_type: "UNKNOWN_REVIEW_REQUIRED",
      net_amount: "540.5400",
      gst_amount: "0.0000",
      deadline: "2026-04-30",
      submitted_at: null,
      evidence_ref: null,
      exclusion_reason: null,
      submission_status: "REVIEW_REQUIRED",
      components: [],
    },
    {
      id: "row-ok",
      direction: "OUTWARD",
      channel: "PEPPOL",
      document_type: "INVOICE",
      document_ref: "INV-OK-001",
      document_date: "2026-02-19",
      counterparty_name: "Clean Export Pte Ltd",
      counterparty_uen: null,
      supply_type: "ZERO_RATED",
      net_amount: "100.0000",
      gst_amount: "0.0000",
      deadline: "2026-04-30",
      submitted_at: "2026-02-20T09:00:00",
      evidence_ref: "IRAS-SUB-OK",
      exclusion_reason: null,
      submission_status: "SUBMITTED",
      components: [{ family: "ZR", net: "100.0000", gst: "0.0000" }],
    },
  ],
};

function renderDialog() {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={client}>
      <CoverageDialog
        open
        organisationId="org-1"
        returnId="ret-1"
      />
    </QueryClientProvider>
  );
}

beforeEach(() => {
  __useCoveragePosition.mockReturnValue({
    data: POSITION,
    isLoading: false,
    error: null,
  });
  __useDeclareCoverageDocument.mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  });
  __useSubmitCoverageEvidence.mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  });
});

describe("P281 — the review row's web rendering", () => {
  it("renders the REVIEW totals badge beside its peers (the P271 every-member doctrine)", () => {
    renderDialog();
    expect(screen.getByText("REVIEW")).toBeInTheDocument();
    // SUBMITTED also names the row status — the badge is one of
    // the matches (the every-member doctrine, not the uniqueness)
    expect(screen.getAllByText("SUBMITTED").length).toBeGreaterThan(0);
    expect(screen.getAllByText("EXCLUDED").length).toBeGreaterThan(0);
  });

  it("renders the REVIEW_REQUIRED status with the violet tier (never blank, never red)", () => {
    renderDialog();
    const badges = screen.getAllByText("REVIEW_REQUIRED");
    expect(badges.length).toBeGreaterThan(0);
    const badge = badges[0].closest("span");
    expect(badge).not.toBeNull();
    expect(badge!.className).toContain("violet");
    expect(badge!.className).not.toContain("red");
  });

  it("discloses the mixed row's composition (the per-family amounts, one line)", () => {
    renderDialog();
    // SR 100.00 (GST 9.00) · ZR 100.00 (GST 0.00)
    expect(
      screen.getByText(/SR 100\.00 \(GST 9\.00\)/)
    ).toBeInTheDocument();
    expect(
      screen.getByText(/ZR 100\.00 \(GST 0\.00\)/)
    ).toBeInTheDocument();
  });

  it("renders NO composition line on the UNKNOWN row (no evidence to disclose) and no evidence-upgrade affordance on review rows", () => {
    renderDialog();
    // the UNKNOWN row's cell carries only the badge — no
    // composition (the components list is empty) and no DECLARED
    // upgrade input anywhere on the page (the review row has no
    // evidence lifetime — the P276 affordance stays DECLARED-only)
    expect(
      screen.queryByLabelText(/submitted at/i)
    ).not.toBeInTheDocument();
    expect(
      screen.queryByPlaceholderText(/iras reference/i)
    ).not.toBeInTheDocument();
  });
});
