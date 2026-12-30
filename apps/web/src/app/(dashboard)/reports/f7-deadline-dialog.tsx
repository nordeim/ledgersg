"use client";

/**
 * P319/D (r3's M-03, the UI-flow closure) — the F7DeadlineDialog: the
 * web surface for the deadline-extension API (POST /gst/returns/{id}/
 * extend-f7-deadline/ — P231/LSG9-M03, the auditor exception to the
 * 14-day request window).
 *
 * The contract (mirrored from the API's own gates): the new deadline
 * (the IRAS officer's own extension) plus the correspondence evidence
 * (>= 10 chars). The extension lands BEFORE filing on an ACTIVE F7 —
 * the person extending the deadline is not the filer.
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

const extendDeadlineSchema = z.object({
  new_deadline: z.string().min(1, "The new deadline is required"),
  reason: z
    .string()
    .min(10, "The correspondence evidence is at least 10 characters")
    .max(500, "The reason is at most 500 characters"),
});

type ExtendDeadlineForm = z.infer<typeof extendDeadlineSchema>;

export function F7DeadlineDialog({
  open,
  onOpenChange,
  isPending,
  currentDeadline,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  isPending: boolean;
  /** The F7's current filing deadline (the disclosure: what moves). */
  currentDeadline: string;
  onSubmit: (payload: { new_deadline: string; reason: string }) => void;
}) {
  const {
    register,
    handleSubmit,
    formState: { errors, isValid },
  } = useForm<ExtendDeadlineForm>({
    resolver: zodResolver(extendDeadlineSchema),
    mode: "onChange",
    defaultValues: {
      new_deadline: "",
      reason: "",
    },
  });

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      {/* P335/C1: a phone-landscape viewport is 320–390px tall and this
          dialog is ~408px — centred by translate it clipped both ends
          (at 568×320 the whole title bar sat above the screen) while
          Radix's scroll lock kept the clipped content unreachable. The
          sibling dialogs' own bound, in dvh for the mobile viewport. */}
      <DialogContent
        data-testid="f7-deadline-dialog"
        className="max-w-md max-h-[85dvh] overflow-y-auto rounded-sm border-border bg-carbon"
      >
        <DialogHeader>
          <DialogTitle>Extend the F7 deadline</DialogTitle>
          <DialogDescription>
            The IRAS officer&apos;s extension (the auditor exception to the
            14-day request window). The extension lands before filing, with
            its own evidence trail — the person extending the deadline is
            not the filer. Current deadline: {currentDeadline}.
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit((values) => onSubmit(values))}>
          <div className="space-y-3 py-2">
            <div className="space-y-1">
              <label
                htmlFor="f7-deadline-date"
                className="text-xs font-medium text-text-secondary"
              >
                New deadline
              </label>
              <input
                id="f7-deadline-date"
                type="date"
                data-testid="f7-deadline-date"
                className="w-full rounded-sm border border-border bg-void px-2 py-1.5 text-sm text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-primary"
                {...register("new_deadline")}
              />
              {errors.new_deadline ? (
                <p role="alert" className="text-xs text-alert">
                  {errors.new_deadline.message}
                </p>
              ) : null}
            </div>
            <div className="space-y-1">
              <label
                htmlFor="f7-deadline-reason"
                className="text-xs font-medium text-text-secondary"
              >
                Correspondence evidence
              </label>
              <textarea
                id="f7-deadline-reason"
                data-testid="f7-deadline-reason"
                rows={3}
                className="w-full rounded-sm border border-border bg-void px-2 py-1.5 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-1 focus:ring-accent-primary"
                placeholder="The IRAS correspondence reference and what the officer granted (e.g. ref F7-2026-0417, +30 days for the Q1 revision)"
                {...register("reason")}
              />
              {errors.reason ? (
                <p role="alert" className="text-xs text-alert">
                  {errors.reason.message}
                </p>
              ) : null}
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
              data-testid="f7-deadline-submit"
            >
              {isPending ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
              ) : null}
              Record the extension
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
