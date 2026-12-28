"use client";

/**
 * P319/D (r3's M-03, the UI-flow closure) — the DeclareFinalDialog: the
 * web surface for the F8's three explicit declarations (POST
 * /gst/returns/{id}/declare-final/ — P189/M-08: the stated
 * input-tax-claimed total, the explicit ZERO, the going-concern
 * EXCEPTION; the service cross-checks the stated total against the
 * schedule's claimed-class sum and refuses the mismatch with both
 * numbers).
 *
 * The F8's filing gate requires the declaration to be RESOLVED
 * (retained_assets_undeclared) — this dialog is the completeness
 * evidence's own surface.
 */

import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import * as React from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { integerDigitsOf, significantDecimalPlacesOf } from "@/lib/decimal-gate";

const declareFinalSchema = z.object({
  retained_assets_total_omv: z
    .string()
    .min(1, "The stated total OMV is required")
    .refine((v) => Number(v) >= 0, "The total must be non-negative")
    // P323/Wave B (the same-class sweep): the DRF DecimalField(19,4)'s
    // own bounds mirrored — the Infinity class passed the non-negative
    // refine and the >4dp / >=10^15 values rode the round-trip to the
    // typed 400s. The counters ride the shared decimal-gate module
    // (the significant-places variant — the DRF precision check is
    // VALUE-based, so the API's own 4dp-rendered echoes pass).
    .refine(
      (v) => {
        const places = significantDecimalPlacesOf(v);
        const digits = integerDigitsOf(v);
        return places !== null && digits !== null && places <= 4 && digits <= 15;
      },
      "The total must be a finite decimal number with at most 4 decimal places and less than 10^15 (the same bounds the declare API carries).",
    ),
  retained_assets_none: z.boolean(),
  going_concern_exception: z.boolean(),
});

type DeclareFinalForm = z.infer<typeof declareFinalSchema>;

export function DeclareFinalDialog({
  open,
  onOpenChange,
  isPending,
  declared,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  isPending: boolean;
  /** The F8's current declaration (the detail read's own state). */
  declared: {
    retained_assets_total_omv: string;
    retained_assets_none: boolean;
    going_concern_exception: boolean;
  } | null;
  onSubmit: (payload: {
    retained_assets_total_omv: string;
    retained_assets_none: boolean;
    going_concern_exception: boolean;
  }) => void;
}) {
  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors, isValid },
  } = useForm<DeclareFinalForm>({
    resolver: zodResolver(declareFinalSchema),
    mode: "onChange",
    defaultValues: {
      retained_assets_total_omv: declared?.retained_assets_total_omv ?? "",
      retained_assets_none: declared?.retained_assets_none ?? false,
      going_concern_exception: declared?.going_concern_exception ?? false,
    },
  });

  // the invoice-form family's own convention: react-hook-form's
  // watch() subscription model is not compiler-memoizable (the
  // disable comments are single-line, directly above each call)
  // eslint-disable-next-line react-hooks/incompatible-library
  const retainedAssetsNone = watch("retained_assets_none");
  const goingConcernException = watch("going_concern_exception");

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent
        data-testid="declare-final-dialog"
        className="max-w-md rounded-sm border-border bg-carbon"
      >
        <DialogHeader>
          <DialogTitle>Declare the final return&apos;s basis</DialogTitle>
          <DialogDescription>
            The F8&apos;s three explicit declarations — the schedule&apos;s
            stated total OMV (cross-checked against the recorded rows), the
            explicit zero (no retained assets), and the going-concern
            exception. The filing gate requires a resolved declaration.
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit((values) => onSubmit(values))}>
          <div className="space-y-3 py-2">
            <div className="space-y-1">
              <label
                htmlFor="declare-total-omv"
                className="text-xs font-medium text-text-secondary"
              >
                Retained-asset total OMV (S$)
              </label>
              <input
                id="declare-total-omv"
                data-testid="declare-total-omv"
                inputMode="decimal"
                className="w-full rounded-sm border border-border bg-void px-2 py-1.5 font-mono text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-1 focus:ring-accent-primary"
                placeholder="e.g. 20500.00 (must match the schedule's sum)"
                {...register("retained_assets_total_omv")}
              />
              {errors.retained_assets_total_omv ? (
                <p role="alert" className="text-xs text-alert">
                  {errors.retained_assets_total_omv.message}
                </p>
              ) : null}
            </div>
            <div className="space-y-2 text-sm text-text-secondary">
              <label
                htmlFor="declare-none"
                className="flex items-center gap-2"
              >
                <input
                  id="declare-none"
                  type="checkbox"
                  data-testid="declare-none"
                  className="h-4 w-4 rounded-sm border-border accent-accent-primary"
                  checked={retainedAssetsNone}
                  onChange={(e) =>
                    setValue("retained_assets_none", e.target.checked)
                  }
                />
                Explicit zero — no retained assets at deregistration
              </label>
              <label
                htmlFor="declare-gc-exception"
                className="flex items-center gap-2"
              >
                <input
                  id="declare-gc-exception"
                  type="checkbox"
                  data-testid="declare-gc-exception"
                  className="h-4 w-4 rounded-sm border-border accent-accent-primary"
                  checked={goingConcernException}
                  onChange={(e) =>
                    setValue("going_concern_exception", e.target.checked)
                  }
                />
                Going-concern exception — the whole business transferred to
                a GST-registered person
              </label>
            </div>
          </div>

          <DialogFooter className="pt-2">
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              disabled={isPending || !isValid}
              data-testid="declare-final-submit"
            >
              {isPending ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
              ) : null}
              Record the declarations
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
