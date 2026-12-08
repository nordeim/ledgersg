"use client";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { AlertTriangle, Loader2 } from "lucide-react";
import type { TaxPointFiledPeriodAckDetails } from "@/shared/schemas";

interface FiledPeriodConfirmProps {
  /** The typed 409 refusal's parsed details — the refusal IS the
   * disclosure (the same filed-period payload the P130 warning
   * carries, parsed straight from the ApiError's details). */
  details: TaxPointFiledPeriodAckDetails;
  onConfirm: () => void;
  onCancel: () => void;
  disabled?: boolean;
}

/**
 * P134 (audit 1's F-01 option (2)): the filed-period confirm surface —
 * rendered by both payment forms when the backend answers the typed
 * 409 refusal (``tax_point_filed_period_ack_required``). The operator
 * sees the filed period the tax point would move into + the IRAS
 * remedy copy; "Acknowledge & record" retries the operation with
 * ``acknowledge_filed_period: true`` (the acknowledged move then
 * carries the P130 warning toast + the acknowledged audit marker on
 * the backend). Cancel dismisses — nothing moved, nothing landed.
 */
export function FiledPeriodConfirm({
  details,
  onConfirm,
  onCancel,
  disabled = false,
}: FiledPeriodConfirmProps) {
  const filed = details.filed_period;
  return (
    <Alert variant="destructive" className="rounded-sm" data-testid="filed-period-confirm">
      <AlertTriangle className="h-4 w-4" />
      <AlertDescription>
        <p className="font-medium">
          This payment moves {details.document_number}&apos;s tax point into an
          already-filed GST period.
        </p>
        <p className="mt-1 text-sm">
          The tax point would move to <strong>{details.tax_point_moved_to}</strong>,
          inside the {filed.status} {filed.return_type} period{" "}
          <strong>
            {filed.period_start} to {filed.period_end}
          </strong>
          . The figures of that return are locked — this supply and its output tax
          would feed no filable return. The IRAS remedy is the amendment flow (F7):
          acknowledging records your duty to file the F7 amendment for the locked
          period.
        </p>
        <div className="mt-3 flex justify-end gap-2">
          <Button
            type="button"
            variant="outline"
            onClick={onCancel}
            disabled={disabled}
            className="rounded-sm"
            data-testid="filed-period-confirm-cancel"
          >
            Cancel
          </Button>
          <Button
            type="button"
            onClick={onConfirm}
            disabled={disabled}
            className="rounded-sm bg-alert text-void hover:bg-alert/90"
            data-testid="filed-period-confirm-acknowledge"
          >
            {disabled ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Processing...
              </>
            ) : (
              "Acknowledge & record"
            )}
          </Button>
        </div>
      </AlertDescription>
    </Alert>
  );
}
