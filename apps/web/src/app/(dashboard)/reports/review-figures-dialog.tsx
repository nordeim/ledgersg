"use client";

/**
 * P321/Wave A — the ReviewFiguresDialog: the web surface for the P319
 * review-figures capability (POST /gst/returns/{id}/review/ with the
 * optional {boxes, override_reason} body — the REVIEWER certifies the
 * FINAL figures under the review transaction).
 *
 * The pre-P321 gap (this wave's own A row, the r3-M-03 class on the
 * P319 seam itself): the capability was API-only — `useReviewGSTReturn`
 * posted {} (the P10 one-click plain review), while the UI's own
 * statutory surfaces (the reg-34 note + the LPA hint) instructed
 * operators to "override Box 7 through the reviewed box-override path"
 * — an operation the web app could not perform.
 *
 * The contract (mirrored from the backend's own gates): the 17
 * OVERRIDABLE boxes pre-filled with the row's CURRENT values (the
 * derived 4/8/18/20 never render — the server re-derives them under
 * the review's own write); the submit stays disabled until >= 1 box
 * CHANGED and the override_reason passes the >= 10-char evidence gate;
 * the payload carries ONLY the changed boxes (the delta-certification
 * semantics — the same snapshot-delta trail the backend records).
 *
 * The P322/Wave A closure (the bound-mirroring — this dialog family's
 * zod convention applied to its newest member): the two bounds that
 * rode a full HTTP round-trip to the backend's typed 400 now answer
 * client-side — every CHANGED box value must be Decimal-parseable and
 * finite (the `_validate_override_box_value` pair mirrored by the
 * shared `decimal-gate` module), and the override_reason carries the
 * 500-char cap (the serializer's CharField(max_length=500) mirrored by
 * the textarea's maxLength + the state-level belt-and-braces gate —
 * the same gates the P319/D dialogs carry in their zod schemas).
 *
 * The P323/Wave B extension: the backend's own new gates (the box
 * columns' NUMERIC(19,4) precision + magnitude bounds — the wave's A
 * row) ride the same predicate — the family's exact-mirror exemplar
 * stays current with its API's full gate set.
 *
 * The form rides its own keyed inner component (the mount-time state
 * seed — the initialiser pattern, never an effect): the edits start
 * from the row's current values at mount, and the mount cycles with
 * the dialog's own open/close (Radix unmounts the content — the state
 * dies with the close, never carried between rows).
 */

import { Loader2 } from "lucide-react";
import * as React from "react";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { useGSTReturn } from "@/hooks/use-reports";
import {
  decimalPlacesOf,
  integerDigitsOf,
} from "@/lib/decimal-gate";

/** The P323 bound extension (the wave's own A row mirrored at the
 * client): the box columns are NUMERIC(19,4) — the value must carry
 * at most 4 decimal places and fewer than 10^15's 16 integer digits,
 * the same bounds the backend's `_validate_override_box_value` now
 * refuses at the boundary (the parse+finite+precision+magnitude
 * family, one predicate — the shared module's counters). */
function isWithinBoxBounds(value: string): boolean {
  const places = decimalPlacesOf(value);
  const digits = integerDigitsOf(value);
  return (
    places !== null && digits !== null && places <= 4 && digits <= 15
  );
}

/** The 17 OVERRIDABLE_BOX_FIELDS (the backend's own frozenset — the
 * value boxes + the manual sections; the derived identities
 * 4/8/18/20 are server-derived and never tendered). */
const OVERRIDABLE_BOXES: [string, string][] = [
  ["box1_std_rated_supplies", "Box 1 — Standard-rated supplies"],
  ["box2_zero_rated_supplies", "Box 2 — Zero-rated supplies"],
  ["box3_exempt_supplies", "Box 3 — Exempt supplies"],
  ["box5_total_taxable_purchases", "Box 5 — Total taxable purchases"],
  ["box6_output_tax", "Box 6 — Output tax due"],
  ["box7_input_tax_claimable", "Box 7 — Input tax claimed"],
  ["box9_imports_under_schemes", "Box 9 — Goods imported under suspension schemes"],
  ["box10_tourist_refund", "Box 10 — Tourist refund claims"],
  ["box11_bad_debt_relief", "Box 11 — Bad debt relief claims"],
  ["box12_pre_reg_input_tax", "Box 12 — Pre-registration input tax claims"],
  ["box13_total_revenue", "Box 13 — Total value of revenue"],
  ["box14_reverse_charge_supplies", "Box 14 — Reverse charge supplies"],
  ["box15_electronic_marketplace", "Box 15 — Marketplace digital services"],
  ["box16_lvg_marketplace", "Box 16 — LVG supplied for third parties"],
  ["box17_lvg_own_supply", "Box 17 — Own imported LVG supplies"],
  ["box19_deferred_import_gst", "Box 19 — Deferred import GST payable"],
  ["box21_imports_under_scheme", "Box 21 — Value of goods imported under the scheme"],
];

export function ReviewFiguresDialog({
  open,
  onOpenChange,
  isPending,
  orgId,
  returnId,
  periodStart,
  periodEnd,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  isPending: boolean;
  orgId: string;
  returnId: string;
  periodStart: string;
  periodEnd: string;
  onSubmit: (payload: {
    boxes: Record<string, string>;
    override_reason: string;
  }) => void;
}) {
  // the detail query rides the same key F5BoxesPanel rides — the
  // dialog's own fetch of the row's current boxes (gated on open)
  const detail = useGSTReturn(orgId, open ? returnId : null);

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent
        data-testid="review-figures-dialog"
        className="max-w-2xl rounded-sm border-border bg-carbon"
      >
        <DialogHeader>
          <DialogTitle>Certify the figures</DialogTitle>
          <DialogDescription>
            The reviewer certifies the FINAL figures for {periodStart} →{" "}
            {periodEnd} — the certified boxes ride the row under the review
            transaction, and the filing files exactly what the reviewer saw.
            Edit only the boxes that need correction (the derived totals
            re-derive); the change trail carries the evidence reason.
          </DialogDescription>
        </DialogHeader>

        {detail.isLoading ? (
          <p
            className="py-2 text-sm text-text-secondary"
            data-testid="review-figures-loading"
          >
            Loading the computed boxes…
          </p>
        ) : detail.isError || !detail.data ? (
          <p className="py-2 text-sm text-alert" data-testid="review-figures-error">
            Failed to load the computed boxes. Compute the return first.
          </p>
        ) : (
          <ReviewFiguresForm
            key={returnId}
            original={detail.data.boxes ?? {}}
            isPending={isPending}
            onOpenChange={onOpenChange}
            onSubmit={onSubmit}
          />
        )}
      </DialogContent>
    </Dialog>
  );
}

function ReviewFiguresForm({
  original,
  isPending,
  onOpenChange,
  onSubmit,
}: {
  original: Record<string, string>;
  isPending: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (payload: {
    boxes: Record<string, string>;
    override_reason: string;
  }) => void;
}) {
  const [values, setValues] = React.useState<Record<string, string>>(() => {
    const seed: Record<string, string> = {};
    for (const [key] of OVERRIDABLE_BOXES) {
      seed[key] = original[key] ?? "0.00";
    }
    return seed;
  });
  const [reason, setReason] = React.useState("");

  const changedBoxes: Record<string, string> = {};
  for (const [key] of OVERRIDABLE_BOXES) {
    if (values[key] !== (original[key] ?? "0.00")) {
      changedBoxes[key] = values[key];
    }
  }
  const changedCount = Object.keys(changedBoxes).length;
  const reasonPasses = reason.trim().length >= 10;
  // the P322 bound-mirroring + the P323 extension: the malformed,
  // non-finite, over-precise and over-magnitude CHANGED values answer
  // inline — never a typed-400 round-trip
  const reasonOverCap = reason.trim().length > 500;
  const hasInvalidBox = Object.values(changedBoxes).some(
    (value) => !isWithinBoxBounds(value),
  );
  const canSubmit =
    changedCount > 0 &&
    reasonPasses &&
    !reasonOverCap &&
    !hasInvalidBox &&
    !isPending;

  return (
    <div className="space-y-3 py-2">
      <div
        className="grid grid-cols-1 gap-2 sm:grid-cols-2"
        data-testid="review-figures-grid"
      >
        {OVERRIDABLE_BOXES.map(([key, label]) => (
          <div key={key} className="space-y-1">
            <label
              htmlFor={`review-figures-${key}`}
              className="text-xs font-medium text-text-secondary"
            >
              {label}
            </label>
            <input
              id={`review-figures-${key}`}
              type="text"
              inputMode="decimal"
              data-testid={`review-figures-${key}`}
              className="w-full rounded-sm border border-border bg-void px-2 py-1.5 font-mono text-sm text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-primary"
              value={values[key] ?? ""}
              onChange={(event) =>
                setValues((previous) => ({
                  ...previous,
                  [key]: event.target.value,
                }))
              }
            />
            {key in changedBoxes && !isWithinBoxBounds(changedBoxes[key]) ? (
              <p
                role="alert"
                className="text-xs text-alert"
                data-testid={`review-figures-error-${key}`}
              >
                The box value must be a finite decimal number with at
                most 4 decimal places and less than 10^15 (the same
                bounds the review API carries).
              </p>
            ) : null}
          </div>
        ))}
      </div>
      <div className="space-y-1">
        <label
          htmlFor="review-figures-reason"
          className="text-xs font-medium text-text-secondary"
        >
          Evidence reason (the change trail)
        </label>
        <textarea
          id="review-figures-reason"
          rows={3}
          maxLength={500}
          data-testid="review-figures-reason"
          className="w-full rounded-sm border border-border bg-void px-2 py-1.5 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-1 focus:ring-accent-primary"
          placeholder="Why the certified figures differ from the computed subledger (at least 10 characters — the evidence trail)"
          value={reason}
          onChange={(event) => setReason(event.target.value)}
        />
        {reason.length > 0 && !reasonPasses ? (
          <p role="alert" className="text-xs text-alert">
            The evidence reason is at least 10 characters (the same gate the
            review API carries).
          </p>
        ) : null}
        {reasonOverCap ? (
          <p
            role="alert"
            className="text-xs text-alert"
            data-testid="review-figures-reason-cap-error"
          >
            The evidence reason is at most 500 characters (the same cap the
            review API carries).
          </p>
        ) : null}
        {changedCount > 0 ? (
          <p
            className="text-xs text-text-muted"
            data-testid="review-figures-changed-count"
          >
            {changedCount} box{changedCount === 1 ? "" : "es"} certified — only
            the changed boxes ride the payload.
          </p>
        ) : null}
      </div>
      <div className="flex justify-end gap-2 pt-1">
        <Button
          type="button"
          variant="outline"
          data-testid="review-figures-cancel"
          disabled={isPending}
          onClick={() => onOpenChange(false)}
        >
          Cancel
        </Button>
        <Button
          type="button"
          data-testid="review-figures-submit"
          disabled={!canSubmit}
          onClick={() =>
            onSubmit({ boxes: changedBoxes, override_reason: reason.trim() })
          }
        >
          {isPending ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : null}
          Certify the figures
        </Button>
      </div>
    </div>
  );
}
