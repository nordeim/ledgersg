"use client";

/**
 * P246 — the SettlementDialog: the settlement-ledger web surface
 * (the web UI trio's first row, per
 * docs/REMEDIATION_PLAN_2026-12-18_P246.md) — the P239→P245
 * family's product surface.
 *
 * The two-tier evidence posture: the P239 position read (the
 * declared figures — liability, payments, the state badge) beside
 * the P245 cash arm (the cash_state disclosure with the linked /
 * unlinked figures — the DB proof that money moved). The
 * append-only allocations table renders the ledger rows with the
 * POSTED/REVERSED badges; the POSTED-unlinked rows offer the
 * link-cash action (the P245 endpoint's web surface — the payment
 * picker + the typed-refusal surfacing).
 *
 * Tailwind v4 discipline (the owner's standing ask): only the
 * compiled-in utility family — no arbitrary-value runtime classes.
 */

import * as React from "react";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

export interface SettlementPositionFigure {
  return_id: string;
  return_status: string;
  liability: string;
  payments_total: string;
  refunds_total: string;
  allocated: string;
  outstanding: string;
  credit: string;
  refund_outstanding: string;
  state: string;
  sub_sgbfive_disregard: boolean;
  legacy_payment_evidence: string | null;
  cash_state: string;
  linked_sum: string;
  unlinked_amount: string;
  unmatched_cash: string;
  /** P274 (R1-MED-01's settlement arm): the backend's measured cash
   * figures — the pre-P274 interface dropped both and the dialog
   * hid the reconciliation's own truth. */
  reconciled_cash?: string;
  cash_shortfall?: string;
}

export interface SettlementAllocationRow {
  id: string;
  allocation_type: string;
  amount: string;
  payment_date: string;
  payment_reference: string;
  status: string;
  reverses_allocation_id: string | null;
  linked_payment_id: string | null;
  linked_bank_transaction_id: string | null;
  linked_journal_entry_id: string | null;
  linked_at: string | null;
  linked_by: string | null;
}

export interface SettlementPaymentOption {
  id: string;
  payment_number: string;
  amount: string;
}

const REFUSAL_COPY: Record<string, string> = {
  cash_evidence_already_linked:
    "This payment already backs a live allocation — one cash object backs at most one live allocation (the duplicate-cash-reuse backstop).",
  cash_evidence_org_mismatch:
    "The payment does not exist on this organisation — the link is org-scoped by construction.",
  cash_evidence_currency_mismatch:
    "The payment's currency does not match the organisation's base currency.",
  cash_evidence_one_only:
    "Exactly one cash-evidence key per call — a second cash object is a second allocation.",
  allocation_reversed:
    "This allocation is REVERSED — a reversed row never takes a new cash link.",
};

export function SettlementDialog({
  open,
  onOpenChange,
  position,
  allocations,
  payments,
  isLinkPending,
  linkErrorCode,
  onLinkCash,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  position: SettlementPositionFigure | null;
  allocations: SettlementAllocationRow[];
  payments: SettlementPaymentOption[];
  isLinkPending: boolean;
  linkErrorCode: string | null;
  onLinkCash: (allocationId: string, paymentId: string) => void;
}) {
  // the inline link form's open row (only ONE row's form at a time)
  const [linkingRowId, setLinkingRowId] = React.useState<string | null>(
    null
  );
  const [pickedPaymentId, setPickedPaymentId] = React.useState<
    string | null
  >(null);

  if (!open) return null;

  const cashCopy =
    position?.cash_state === "CASH_RECONCILED"
      ? "Cash evidence reconciled — the DB proof that money moved."
      : position?.cash_state === "PARTIAL_CASH_LINKED"
        ? "Cash evidence partially linked — some allocations still lack their cash object."
        : position?.cash_state === "UNPAID"
          ? "No cash evidence linked at all — the return is UNPAID (the declared figures stand alone until evidence links)."
          : "No cash evidence linked — the declared figures stand alone (DECLARED_SETTLED).";

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[85vh] overflow-y-auto sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle>Settlement position</DialogTitle>
          <DialogDescription>
            The liability/cash reconciliation on the FILED return — the
            declared figures beside the cash evidence (the append-only
            ledger; the statutory record itself is unchanged).
          </DialogDescription>
        </DialogHeader>

        {position ? (
          <div className="space-y-4">
            {/* the P239 figures */}
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
              <div>
                <p
                  className="text-xs text-muted-foreground"
                  aria-label="net liability"
                >
                  Net liability
                </p>
                <p className="font-medium" aria-label="net liability value">
                  {position.liability}
                </p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">
                  Payments total
                </p>
                <p className="font-medium">{position.payments_total}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">
                  Outstanding
                </p>
                <p className="font-medium">{position.outstanding}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">State</p>
                <span className="inline-flex items-center rounded-md bg-primary/10 px-2 py-0.5 text-xs font-semibold text-primary">
                  {position.state}
                </span>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">
                  Linked sum
                </p>
                <p className="font-medium" aria-label="linked sum">
                  {position.linked_sum}
                </p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">
                  Unlinked amount
                </p>
                <p
                  className="font-medium"
                  aria-label="unlinked amount"
                >
                  {position.unlinked_amount}
                </p>
              </div>
              {/* P274: the measured cash figures — the reconciliation's
                  own truth, never hidden behind the linked sum */}
              <div>
                <p className="text-xs text-muted-foreground">
                  Reconciled cash
                </p>
                <p
                  className="font-medium"
                  aria-label="reconciled cash"
                >
                  {position.reconciled_cash ?? "—"}
                </p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">
                  Cash shortfall
                </p>
                <p
                  className="font-medium"
                  aria-label="cash shortfall"
                >
                  {position.cash_shortfall ?? "—"}
                </p>
              </div>
            </div>

            {/* the P245 cash arm — the two-tier evidence posture */}
            <div className="rounded-md border bg-muted/40 p-3">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                  Cash evidence
                </span>
                <span className="inline-flex items-center rounded-md bg-secondary px-2 py-0.5 text-xs font-semibold">
                  {position.cash_state}
                </span>
              </div>
              <p className="mt-1 text-xs text-muted-foreground">
                {cashCopy}
                {position.unmatched_cash !== "0.00"
                  ? ` Unmatched cash (the bank-side residue): ${position.unmatched_cash}.`
                  : ""}
              </p>
            </div>

            {/* the append-only allocations table */}
            <div className="rounded-md border">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b bg-muted/40 text-left text-xs uppercase tracking-wide text-muted-foreground">
                    <th className="px-3 py-2">Type</th>
                    <th className="px-3 py-2">Amount</th>
                    <th className="px-3 py-2">Date</th>
                    <th className="px-3 py-2">Reference</th>
                    <th className="px-3 py-2">Status</th>
                    <th className="px-3 py-2">Cash evidence</th>
                  </tr>
                </thead>
                <tbody>
                  {allocations.map((row) => (
                    <tr
                      key={row.id}
                      className="border-b last:border-b-0"
                      data-testid="settlement-allocation-row"
                    >
                      <td className="px-3 py-2">
                        {row.allocation_type}
                      </td>
                      <td className="px-3 py-2 font-medium">
                        {row.amount}
                      </td>
                      <td className="px-3 py-2">{row.payment_date}</td>
                      <td className="px-3 py-2">
                        {row.payment_reference}
                      </td>
                      <td className="px-3 py-2">
                        <span
                          className={
                            row.status === "POSTED"
                              ? "inline-flex items-center rounded-md bg-emerald-500/10 px-2 py-0.5 text-xs font-semibold text-emerald-600"
                              : "inline-flex items-center rounded-md bg-muted px-2 py-0.5 text-xs font-semibold text-muted-foreground"
                          }
                        >
                          {row.status}
                        </span>
                      </td>
                      <td className="px-3 py-2">
                        {row.linked_payment_id || row.linked_bank_transaction_id || row.linked_journal_entry_id ? (
                          <span className="text-xs text-muted-foreground">
                            {row.linked_payment_id
                              ? "payment"
                              : row.linked_bank_transaction_id
                                ? "bank txn"
                                : "journal"}{" "}
                            linked
                            {row.linked_by ? ` by ${row.linked_by}` : ""}
                          </span>
                        ) : row.status === "POSTED" ? (
                          linkingRowId === row.id ? (
                            <div className="flex items-center gap-2">
                              <Select
                                value={pickedPaymentId ?? undefined}
                                onValueChange={(v) =>
                                  setPickedPaymentId(v)
                                }
                              >
                                <SelectTrigger
                                  className="h-8 w-32 text-xs"
                                  aria-label="payment"
                                >
                                  <SelectValue placeholder="Payment" />
                                </SelectTrigger>
                                <SelectContent>
                                  {payments.map((p) => (
                                    <SelectItem
                                      key={p.id}
                                      value={p.id}
                                    >
                                      {p.payment_number} ·{" "}
                                      {p.amount}
                                    </SelectItem>
                                  ))}
                                </SelectContent>
                              </Select>
                              <Button
                                size="sm"
                                className="h-8"
                                disabled={
                                  !pickedPaymentId || isLinkPending
                                }
                                onClick={() => {
                                  if (pickedPaymentId) {
                                    onLinkCash(row.id, pickedPaymentId);
                                  }
                                }}
                              >
                                Link
                              </Button>
                            </div>
                          ) : (
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-7 text-xs"
                              onClick={() => {
                                setLinkingRowId(row.id);
                                setPickedPaymentId(null);
                              }}
                            >
                              Link cash
                            </Button>
                          )
                        ) : (
                          <span className="text-xs text-muted-foreground">
                            —
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {linkErrorCode ? (
              <p
                role="alert"
                className="text-xs font-medium text-destructive"
              >
                {REFUSAL_COPY[linkErrorCode] ??
                  "The link was refused — check the evidence and retry."}
              </p>
            ) : null}
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">
            {/* P286/E3 (report 3's M02): the typed refusal stays, and
            the copy now points at the NEXT STEP — the pre-filing state
            reads as "file first" (the GST F5 tab's own File F5 flow),
            never a dead-end error. */}
            No settlement position — the return is not FILED (the
            reconciliation is evidence against the FILED statutory
            record). File the return first: the{" "}
            <Link
              href="/reports"
              className="font-medium text-primary underline-offset-4 hover:underline"
            >
              File F5
            </Link>{" "}
            action sits on the GST F5 returns list.
          </p>
        )}
      </DialogContent>
    </Dialog>
  );
}
