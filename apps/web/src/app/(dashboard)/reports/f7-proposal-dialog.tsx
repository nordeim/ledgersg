"use client";

import { Loader2 } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { useF7Proposal, useGenerateGSTReturn } from "@/hooks/use-reports";

/**
 * P153 / M-04 — the F7 assistance view: the explicitly-labelled DRAFT
 * figures from the subledger, as the audit's fix prescribes — pre-fill
 * PROPOSED revised figures the operator confirms box-by-box, with the
 * delta against the SOURCE period's filed figures (the M-02 trail
 * shape). The refusal-to-invent doctrine is UNCHANGED: the dialog is
 * a read + the operator's own compute — nothing is applied
 * automatically.
 */

const BOX_LABELS: Record<string, string> = {
  box1_std_rated_supplies: "Box 1 — Standard-rated supplies",
  box2_zero_rated_supplies: "Box 2 — Zero-rated supplies",
  box3_exempt_supplies: "Box 3 — Exempt supplies",
  box4_total_supplies: "Box 4 — Total supplies",
  box5_total_taxable_purchases: "Box 5 — Total taxable purchases",
  box6_output_tax: "Box 6 — Output tax due",
  box7_input_tax_claimable: "Box 7 — Input tax claimable",
  box8_net_gst: "Box 8 — Net GST",
};

function fmt(value: string | null): string {
  if (value === null || value === undefined) return "—";
  const n = Number(value);
  if (Number.isNaN(n)) return value;
  return n.toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

function fmtDelta(value: string | null): string {
  if (value === null || value === undefined) return "—";
  const n = Number(value);
  if (Number.isNaN(n)) return value;
  return `${n > 0 ? "+" : ""}${n.toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

export function F7ProposalDialog({
  orgId,
  f7ReturnId,
  periodStart,
  periodEnd,
  open,
  onOpenChange,
}: {
  orgId: string;
  f7ReturnId: string;
  periodStart: string;
  periodEnd: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const proposal = useF7Proposal(orgId, open ? f7ReturnId : null);
  const compute = useGenerateGSTReturn(orgId);

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent
        data-testid="f7-proposal-dialog"
        className="max-w-2xl max-h-[85vh] overflow-y-auto"
      >
        <DialogHeader>
          <DialogTitle>
            F7 proposed revised figures — {periodStart} → {periodEnd}
          </DialogTitle>
          <DialogDescription>
            The subledger&apos;s current figures as DRAFT figures you confirm
            box-by-box. Not applied automatically — the platform refuses
            to invent the revised figures (compute, review, then file).
          </DialogDescription>
        </DialogHeader>

        {proposal.isLoading ? (
          <div className="flex items-center gap-2 py-8 text-sm text-text-muted">
            <Loader2 className="h-4 w-4 animate-spin" /> Loading the
            proposal…
          </div>
        ) : proposal.isError ? (
          <p className="py-6 text-sm text-alert">
            The proposal could not be loaded (the F7 must be a DRAFT with a
            FILED source period).
          </p>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border text-left text-text-muted">
                <th scope="col" className="py-2 pr-4 font-medium">Box</th>
                <th scope="col" className="py-2 pr-4 text-right font-medium">
                  Originally filed
                </th>
                <th scope="col" className="py-2 pr-4 text-right font-medium">
                  Proposed (draft)
                </th>
                <th scope="col" className="py-2 text-right font-medium">Delta</th>
              </tr>
            </thead>
            <tbody>
              {proposal.data?.boxes.map((row) => (
                <tr
                  key={row.box}
                  data-testid={`row-${row.box}`}
                  className="border-b border-border/50"
                >
                  <td className="py-2 pr-4 text-text-primary">
                    {BOX_LABELS[row.box] ?? row.box}
                  </td>
                  <td className="py-2 pr-4 text-right font-mono text-text-secondary">
                    {fmt(row.filed)}
                  </td>
                  <td className="py-2 pr-4 text-right font-mono text-text-primary">
                    {row.proposed === null ? (
                      <span className="text-text-muted">
                        operator-supplied (filed with evidence)
                      </span>
                    ) : (
                      fmt(row.proposed)
                    )}
                  </td>
                  <td className="py-2 text-right font-mono">
                    {row.delta === null ? (
                      <span className="text-text-muted">—</span>
                    ) : (
                      <span
                        data-testid={`delta-${row.box}`}
                        className={
                          Number(row.delta) === 0
                            ? "text-text-muted"
                            : "text-alert"
                        }
                      >
                        {fmtDelta(row.delta)}
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        <DialogFooter>
          <Button
            variant="outline"
            disabled={compute.isPending}
            onClick={() => compute.mutate(f7ReturnId)}
          >
            {compute.isPending ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
            ) : null}
            Compute with the proposed figures
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
