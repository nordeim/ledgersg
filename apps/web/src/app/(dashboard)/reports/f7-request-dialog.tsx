"use client";

/**
 * P319/D (r3's M-03, the UI-flow closure) — the F7RequestDialog: the
 * web surface for the F7 request API (POST /gst/returns/{id}/request-f7/
 * — P111/B; the P153 routing fix exposed the seam, and the P318 Wave A
 * reversal closed the ledger double-post: the UI flow is safe to walk
 * now).
 *
 * The contract (mirrored from the API's own gates): the reason is the
 * evidence trail (>= 1 char — the statutory record's own disclosure of
 * WHY an error-correction return is requested). The F7 lands as a DRAFT
 * covering the source period — compute the revised figures (the F7
 * proposal view is the assistance), review them, then file within the
 * 14-day IRAS request window.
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

const requestF7Schema = z.object({
  reason: z
    .string()
    .min(1, "The reason is required — the evidence trail for the F7 request")
    .max(500, "The reason is at most 500 characters"),
});

type RequestF7Form = z.infer<typeof requestF7Schema>;

export function F7RequestDialog({
  open,
  onOpenChange,
  isPending,
  periodStart,
  periodEnd,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  isPending: boolean;
  /** The FILED source period (the disclosure: which statutory record). */
  periodStart: string;
  periodEnd: string;
  onSubmit: (payload: { reason: string }) => void;
}) {
  const {
    register,
    handleSubmit,
    formState: { errors, isValid },
  } = useForm<RequestF7Form>({
    resolver: zodResolver(requestF7Schema),
    mode: "onChange",
    defaultValues: {
      reason: "",
    },
  });

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent
        data-testid="f7-request-dialog"
        className="max-w-md rounded-sm border-border bg-carbon"
      >
        <DialogHeader>
          <DialogTitle>
            Request an F7 — {periodStart} → {periodEnd}
          </DialogTitle>
          <DialogDescription>
            An F7 error-disclosure return is created as a DRAFT covering
            this filed period. Compute the revised figures (the F7
            proposal view assists), review them, then file within the
            14-day IRAS request window.
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit((values) => onSubmit(values))}>
          <div className="space-y-1 py-2">
            <label
              htmlFor="f7-request-reason"
              className="text-xs font-medium text-text-secondary"
            >
              Reason (the evidence trail)
            </label>
            <textarea
              id="f7-request-reason"
              data-testid="f7-request-reason"
              rows={3}
              className="w-full rounded-sm border border-border bg-void px-2 py-1.5 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-1 focus:ring-accent-primary"
              placeholder="Why the error-correction return is requested (e.g. the Box 5 figure mis-stated the quarter's purchases)"
              {...register("reason")}
            />
            {errors.reason ? (
              <p role="alert" className="text-xs text-alert">
                {errors.reason.message}
              </p>
            ) : null}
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
              data-testid="f7-request-submit"
            >
              {isPending ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
              ) : null}
              Request the F7
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
