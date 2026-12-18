/**
 * P246 — the settlement-ledger web surface (the web UI trio's first
 * row, per docs/REMEDIATION_PLAN_2026-12-18_P246.md): the
 * SettlementDialog component tests — the P239→P245 family's product
 * surface. The position figures, the P245 cash arm (the
 * DECLARED_SETTLED vs CASH_RECONCILED disclosure), the append-only
 * allocations table, and the link-cash action (the P245 endpoint's
 * typed-refusal surfacing).
 */
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SettlementDialog } from "../settlement-dialog";

const POSITION = {
  return_id: "ret-1",
  return_status: "FILED",
  liability: "900.00",
  payments_total: "900.00",
  refunds_total: "0.00",
  allocated: "900.00",
  outstanding: "0.00",
  credit: "0.00",
  refund_outstanding: "0.00",
  state: "SETTLED",
  sub_sgbfive_disregard: false,
  legacy_payment_evidence: null as string | null,
  // the P245 cash arm
  cash_state: "CASH_RECONCILED",
  linked_sum: "900.00",
  unlinked_amount: "0.00",
  unmatched_cash: "0.00",
};

const ALLOCATIONS = [
  {
    id: "alloc-1",
    allocation_type: "PAYMENT",
    amount: "600.00",
    payment_date: "2026-01-05",
    payment_reference: "GIRO-01",
    status: "POSTED",
    reverses_allocation_id: null,
    linked_payment_id: "pay-1",
    linked_bank_transaction_id: null,
    linked_journal_entry_id: null,
    linked_at: "2026-01-05T10:00:00Z",
    linked_by: "ops@ledgersg",
  },
  {
    id: "alloc-2",
    allocation_type: "PAYMENT",
    amount: "300.00",
    payment_date: "2026-01-06",
    payment_reference: "GIRO-02",
    status: "POSTED",
    reverses_allocation_id: null,
    linked_payment_id: null,
    linked_bank_transaction_id: null,
    linked_journal_entry_id: null,
    linked_at: null,
    linked_by: null,
  },
];

const PAYMENTS = [
  { id: "pay-1", payment_number: "PAY-001", amount: "600.00" },
  { id: "pay-2", payment_number: "PAY-002", amount: "300.00" },
];

function renderDialog(overrides: Record<string, unknown> = {}) {
  const props = {
    open: true,
    onOpenChange: () => {},
    position: POSITION,
    allocations: ALLOCATIONS,
    payments: PAYMENTS,
    isLinkPending: false,
    linkErrorCode: null as string | null,
    onLinkCash: vi.fn(),
    ...overrides,
  };
  render(<SettlementDialog {...props} />);
  return props;
}

describe("SettlementDialog (P246 — the settlement-ledger web surface)", () => {
  it("r1 — renders the position figures with the state badge (the P239 read)", () => {
    renderDialog();
    expect(screen.getByText(/settlement position/i)).toBeTruthy();
    expect(screen.getByText(/SETTLED/i)).toBeTruthy();
    expect(
      screen.getByLabelText(/net liability value/i)
    ).toBeTruthy();
    expect(screen.getByLabelText(/net liability value/i).textContent).toBe(
      "900.00"
    );
  });

  it("r2 — renders the P245 cash arm: the DECLARED_SETTLED vs CASH_RECONCILED disclosure", () => {
    renderDialog();
    // the two-tier evidence posture: the declared state beside the
    // cash state, with the linked/unlinked figures
    expect(screen.getByText(/CASH_RECONCILED/i)).toBeTruthy();
    expect(screen.getByLabelText(/linked sum/i)).toBeTruthy();
    expect(screen.getByLabelText(/unlinked amount/i)).toBeTruthy();
    // the honest copy: the DB proof that money moved
    expect(screen.getByText(/DB proof that money moved/i)).toBeTruthy();
  });

  it("r2b — the DECLARED_SETTLED posture renders the honest no-cash disclosure", () => {
    renderDialog({
      position: {
        ...POSITION,
        state: "OUTSTANDING",
        cash_state: "DECLARED_SETTLED",
        linked_sum: "0.00",
        unlinked_amount: "900.00",
      },
    });
    // the badge + the copy both carry the state — the honest
    // multi-match assertion
    expect(screen.getAllByText(/DECLARED_SETTLED/i).length).toBe(2);
    expect(
      screen.getByText(/No cash evidence linked/i)
    ).toBeTruthy();
  });

  it("r3 — renders the append-only allocations table with the POSTED/REVERSED badges", () => {
    renderDialog();
    expect(screen.getByRole("table")).toBeTruthy();
    expect(screen.getByText("GIRO-01")).toBeTruthy();
    expect(screen.getByText("GIRO-02")).toBeTruthy();
    // the linked row shows its evidence; the unlinked row offers the
    // link action (only POSTED-unlinked rows)
    expect(screen.getByText(/linked by ops@ledgersg/i)).toBeTruthy();
    const links = screen.getAllByRole("button", { name: /link cash/i });
    expect(links.length).toBe(1);
  });

  it("r4 — picking a payment and submitting fires onLinkCash with the right body", async () => {
    const props = renderDialog();
    // open the inline link form on the unlinked row
    fireEvent.click(screen.getByRole("button", { name: /link cash/i }));
    // the Radix Select family: open the trigger, pick the item
    fireEvent.click(await screen.findByLabelText(/payment/i));
    fireEvent.click(await screen.findByText("PAY-002 · 300.00"));
    fireEvent.click(screen.getByRole("button", { name: /^link$/i }));
    await waitFor(
      () => expect(props.onLinkCash).toHaveBeenCalledWith("alloc-2", "pay-2"),
      { timeout: 2000 }
    );
  });

  it("r4b — the 409 conflict surfaces the typed refusal (cash_evidence_already_linked)", () => {
    renderDialog({ linkErrorCode: "cash_evidence_already_linked" });
    expect(
      screen.getByText(/already backs a live allocation/i)
    ).toBeTruthy();
  });

  it("r5 — the closed dialog renders nothing", () => {
    renderDialog({ open: false });
    expect(screen.queryByText(/settlement position/i)).toBeNull();
  });
});
