"use client";

/**
 * P150 / Leg B — the PaymentDialog: the web surface for the P149
 * payment API (POST /gst/returns/{id}/pay/ — the settlement evidence
 * on the FILED statutory record).
 *
 * The contract (mirrored from the API's own gates): a payment date
 * (default today), a positive amount (default the return's net GST —
 * the IRAS bill), a reference ≤ 100 chars (the GIRO/advice number —
 * mandatory: the evidence's own identifier). One-shot — the second
 * payment is the backend's typed refusal (the amendment path is the
 * remedy).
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

const paymentSchema = z.object({
  payment_date: z.string().min(1, "The payment date is required"),
  payment_amount: z
    .string()
    .min(1, "The amount is required")
    .refine((v) => Number(v) > 0, "The amount must be positive")
    // P323/Wave B (the same-class sweep): the DRF DecimalField(15,2)'s
    // own bounds mirrored — the Infinity class passed the positive
    // refine (Number("Infinity") > 0) and the >2dp / >=10^13 values
    // rode the round-trip to the typed 400s. The counters ride the
    // shared decimal-gate module (the significant-places variant — the
    // DRF precision check is VALUE-based, so the form's own 4dp
    // pre-filled default "90.0000" passes exactly as it does
    // server-side).
    .refine(
      (v) => {
        const places = significantDecimalPlacesOf(v);
        const digits = integerDigitsOf(v);
        return places !== null && digits !== null && places <= 2 && digits <= 13;
      },
      "The amount must be a finite decimal number with at most 2 decimal places and less than 10^13 (the same bounds the payment API carries).",
    ),
  payment_reference: z.string().min(1, "The reference is required").max(100),
});

type PaymentForm = z.infer<typeof paymentSchema>;

export function PaymentDialog({
  open,
  onOpenChange,
  isPending,
  netGst,
  periodEnd,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  isPending: boolean;
  /** The return's net GST (Box 18) — the amount's default (the IRAS bill). */
  netGst: string;
  /** The period's end (the disclosure: which statutory record). */
  periodEnd: string;
  onSubmit: (payload: {
    payment_date: string;
    payment_amount: string;
    payment_reference: string;
  }) => void;
}) {
  const {
    register,
    handleSubmit,
    formState: { errors, isValid },
  } = useForm<PaymentForm>({
    resolver: zodResolver(paymentSchema),
    mode: "onChange",
    defaultValues: {
      payment_date: new Date().toISOString().slice(0, 10),
      payment_amount: netGst,
      payment_reference: "",
    },
  });

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-md rounded-sm border-border bg-carbon">
        <DialogHeader>
          <DialogTitle className="font-display text-xl text-text-primary">
            Record GST payment
          </DialogTitle>
          <DialogDescription>
            The settlement evidence for the filed return (period ending{" "}
            {periodEnd}). One payment per return — the second is refused
            (the amendment path is the remedy).
          </DialogDescription>
        </DialogHeader>
        <form
          className="space-y-4"
          onSubmit={handleSubmit((values) => onSubmit(values))}
        >
          <div className="space-y-2">
            <label
              htmlFor="payment-date"
              className="text-sm font-medium text-text-secondary"
            >
              Payment date
            </label>
            <input
              id="payment-date"
              type="date"
              {...register("payment_date")}
              disabled={isPending}
              className="w-full rounded-sm border border-border bg-surface px-3 py-2 text-sm text-text-primary"
            />
            {errors.payment_date && (
              <p className="text-xs text-accent-destructive" role="alert">
                {errors.payment_date.message}
              </p>
            )}
          </div>
          <div className="space-y-2">
            <label
              htmlFor="payment-amount"
              className="text-sm font-medium text-text-secondary"
            >
              Amount (SGD)
            </label>
            <input
              id="payment-amount"
              type="text"
              inputMode="decimal"
              {...register("payment_amount")}
              disabled={isPending}
              className="w-full rounded-sm border border-border bg-surface px-3 py-2 text-sm text-text-primary"
            />
            {errors.payment_amount && (
              <p className="text-xs text-accent-destructive" role="alert">
                {errors.payment_amount.message}
              </p>
            )}
          </div>
          <div className="space-y-2">
            <label
              htmlFor="payment-reference"
              className="text-sm font-medium text-text-secondary"
            >
              Reference
            </label>
            <input
              id="payment-reference"
              type="text"
              maxLength={100}
              placeholder="e.g. GIRO-2026-01 / myTax advice number"
              {...register("payment_reference")}
              disabled={isPending}
              className="w-full rounded-sm border border-border bg-surface px-3 py-2 text-sm text-text-primary"
            />
            {errors.payment_reference && (
              <p className="text-xs text-accent-destructive" role="alert">
                {errors.payment_reference.message}
              </p>
            )}
          </div>
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              className="rounded-sm border-border"
              onClick={() => onOpenChange(false)}
              disabled={isPending}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              disabled={isPending || !isValid}
            >
              {isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
              ) : (
                "Record payment"
              )}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
