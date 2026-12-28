"use client";

/**
 * P319/D (r3's M-03, the UI-flow closure) — the RetainedAssetsDialog:
 * the web surface for the F8's retained-asset schedule (POST/DELETE
 * /gst/returns/{id}/retained-assets/ — P189/M-08, re-aimed P195/H-06;
 * the schedule list rides the return detail's retained_asset_schedule).
 *
 * The contract (mirrored from the API's own gates): one row at a time —
 * the description (<= 200 chars), a non-negative open market value, the
 * input-tax-claimed fact, the OUTGOING going-concern transfer flag, the
 * INCOMING acquired-as-going-concern class, the operator's own source
 * reference (<= 120 chars). The schedule is writable on a DRAFT/REVIEWED
 * F8 only — a FILED F8 is the statutory record. A declared final-return
 * declaration is voided by the schedule change (re-declare before
 * filing — the P232 staleness closure).
 */

import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2, Trash2 } from "lucide-react";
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
import type { RetainedAssetRow } from "@/hooks/use-reports";
import { integerDigitsOf, significantDecimalPlacesOf } from "@/lib/decimal-gate";

const assetSchema = z.object({
  description: z
    .string()
    .min(1, "The description is required")
    .max(200, "The description is at most 200 characters"),
  open_market_value: z
    .string()
    .min(1, "The open market value is required")
    .refine((v) => Number(v) > 0, "The value must be positive")
    // P323/Wave B (the same-class sweep): the DRF DecimalField(19,4)'s
    // own bounds mirrored — the Infinity class passed the positive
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
      "The value must be a finite decimal number with at most 4 decimal places and less than 10^15 (the same bounds the retained-assets API carries).",
    ),
  input_tax_claimed: z.boolean(),
  going_concern_transfer: z.boolean(),
  acquired_as_going_concern: z.boolean(),
  source_document_ref: z.string().max(120, "The reference is at most 120 characters"),
});

type AssetForm = z.infer<typeof assetSchema>;

export function RetainedAssetsDialog({
  open,
  onOpenChange,
  isPending,
  schedule,
  periodStart,
  periodEnd,
  onAdd,
  onRemove,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  isPending: boolean;
  /** The F8's current schedule rows (the detail read's own list). */
  schedule: RetainedAssetRow[];
  periodStart: string;
  periodEnd: string;
  onAdd: (payload: {
    description: string;
    open_market_value: string;
    input_tax_claimed: boolean;
    going_concern_transfer: boolean;
    acquired_as_going_concern: boolean;
    source_document_ref: string;
  }) => void;
  onRemove: (assetId: string) => void;
}) {
  const {
    register,
    handleSubmit,
    watch,
    setValue,
    reset,
    formState: { errors, isValid },
  } = useForm<AssetForm>({
    resolver: zodResolver(assetSchema),
    mode: "onChange",
    defaultValues: {
      description: "",
      open_market_value: "",
      input_tax_claimed: false,
      going_concern_transfer: false,
      acquired_as_going_concern: false,
      source_document_ref: "",
    },
  });

  const inputTaxClaimed = watch("input_tax_claimed");
  const goingConcernTransfer = watch("going_concern_transfer");
  const acquiredAsGoingConcern = watch("acquired_as_going_concern");

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent
        data-testid="retained-assets-dialog"
        className="max-w-2xl max-h-[85vh] overflow-y-auto rounded-sm border-border bg-carbon"
      >
        <DialogHeader>
          <DialogTitle>
            Retained assets — the F8 schedule ({periodStart} → {periodEnd})
          </DialogTitle>
          <DialogDescription>
            The goods retained after deregistration with their open market
            values (IRAS: output tax is due on qualifying retained assets
            above S$10,000 — the deemed supply lands in Boxes 1 and 6 at the
            filing). A schedule change voids a stale final declaration —
            re-declare before filing.
          </DialogDescription>
        </DialogHeader>

        {schedule.length > 0 ? (
          <table className="w-full text-sm" data-testid="retained-assets-table">
            <thead>
              <tr className="border-b border-border text-left text-text-muted">
                <th scope="col" className="py-2 pr-4 font-medium">
                  Asset
                </th>
                <th scope="col" className="py-2 pr-4 text-right font-medium">
                  OMV
                </th>
                <th scope="col" className="py-2 pr-4 font-medium">
                  Class
                </th>
                <th scope="col" className="py-2 text-right font-medium">
                  Row
                </th>
              </tr>
            </thead>
            <tbody>
              {schedule.map((asset) => (
                <tr
                  key={asset.id}
                  data-testid={`retained-asset-row-${asset.id}`}
                  className="border-b border-border/50"
                >
                  <td className="py-2 pr-4 text-text-primary">
                    {asset.description}
                    {asset.source_document_ref ? (
                      <span className="ml-1 font-mono text-xs text-text-muted">
                        ({asset.source_document_ref})
                      </span>
                    ) : null}
                  </td>
                  <td className="py-2 pr-4 text-right font-mono text-text-primary">
                    {Number(asset.open_market_value).toLocaleString("en-SG", {
                      minimumFractionDigits: 2,
                      maximumFractionDigits: 2,
                    })}
                  </td>
                  <td className="py-2 pr-4 text-xs text-text-secondary">
                    {asset.input_tax_claimed ? "input tax claimed" : "no claim"}
                    {asset.going_concern_transfer
                      ? " · outgoing going-concern"
                      : ""}
                    {asset.acquired_as_going_concern
                      ? " · acquired as going-concern"
                      : ""}
                  </td>
                  <td className="py-2 text-right">
                    <Button
                      variant="ghost"
                      size="sm"
                      className="h-8 rounded-sm"
                      disabled={isPending}
                      onClick={() => onRemove(asset.id)}
                      aria-label={`Remove the retained asset ${asset.description}`}
                    >
                      <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p
            data-testid="retained-assets-empty"
            className="py-4 text-sm text-text-secondary"
          >
            No retained assets recorded yet — add the first row below.
          </p>
        )}

        <form
          onSubmit={handleSubmit((values) => {
            onAdd(values);
            reset();
          })}
          className="space-y-3 border-t border-border pt-3"
        >
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div className="space-y-1">
              <label
                htmlFor="asset-description"
                className="text-xs font-medium text-text-secondary"
              >
                Description
              </label>
              <input
                id="asset-description"
                data-testid="asset-description"
                className="w-full rounded-sm border border-border bg-void px-2 py-1.5 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-1 focus:ring-accent-primary"
                placeholder="e.g. Office equipment retained"
                {...register("description")}
              />
              {errors.description ? (
                <p role="alert" className="text-xs text-alert">
                  {errors.description.message}
                </p>
              ) : null}
            </div>
            <div className="space-y-1">
              <label
                htmlFor="asset-omv"
                className="text-xs font-medium text-text-secondary"
              >
                Open market value (S$)
              </label>
              <input
                id="asset-omv"
                data-testid="asset-omv"
                inputMode="decimal"
                className="w-full rounded-sm border border-border bg-void px-2 py-1.5 font-mono text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-1 focus:ring-accent-primary"
                placeholder="e.g. 10500.00"
                {...register("open_market_value")}
              />
              {errors.open_market_value ? (
                <p role="alert" className="text-xs text-alert">
                  {errors.open_market_value.message}
                </p>
              ) : null}
            </div>
          </div>
          <div className="space-y-1">
            <label
              htmlFor="asset-source-ref"
              className="text-xs font-medium text-text-secondary"
            >
              Source reference (optional — your own evidence pointer)
            </label>
            <input
              id="asset-source-ref"
              data-testid="asset-source-ref"
              className="w-full rounded-sm border border-border bg-void px-2 py-1.5 font-mono text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-1 focus:ring-accent-primary"
              placeholder="e.g. FA-2026-0031"
              {...register("source_document_ref")}
            />
          </div>
          <div className="space-y-2 text-sm text-text-secondary">
            {(
              [
                ["input_tax_claimed", "Input tax was claimed on this asset"],
                [
                  "going_concern_transfer",
                  "Outgoing: transferred as part of a going-concern sale",
                ],
                [
                  "acquired_as_going_concern",
                  "Incoming: acquired as part of a going-concern purchase",
                ],
              ] as const
            ).map(([field, label]) => (
              <label
                key={field}
                htmlFor={`asset-${field}`}
                className="flex items-center gap-2"
              >
                <input
                  id={`asset-${field}`}
                  type="checkbox"
                  data-testid={`asset-${field}`}
                  className="h-4 w-4 rounded-sm border-border accent-accent-primary"
                  // eslint-disable-next-line react-hooks/incompatible-library -- the invoice-form family's own comment
                  checked={watch(field)}
                  onChange={(e) => setValue(field, e.target.checked)}
                />
                {label}
              </label>
            ))}
          </div>

          <DialogFooter className="pt-2">
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
            >
              Done
            </Button>
            <Button
              type="submit"
              disabled={isPending || !isValid}
              data-testid="asset-add-submit"
            >
              {isPending ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
              ) : null}
              Add the asset row
            </Button>
          </DialogFooter>
        </form>
        <p className="text-xs text-text-muted">
          Checked classes: {inputTaxClaimed ? "claimed" : "unclaimed"}
          {goingConcernTransfer ? " · outgoing GC" : ""}
          {acquiredAsGoingConcern ? " · acquired GC" : ""} — the claimed or
          acquired-as-going-concern OMV drives the S$10,000 deemed-tax
          conjunct.
        </p>
      </DialogContent>
    </Dialog>
  );
}
