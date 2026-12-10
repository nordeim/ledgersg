"use client";

import { useState } from "react";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertCircle } from "lucide-react";
import { MoneyInput } from "@/components/ui/money-input";
import { useMakePayment, useBankAccounts } from "@/hooks/use-banking";
import { ApiError } from "@/lib/api-client";
import { localTodayISO } from "@/shared/format";
import { paymentMakeInputSchema } from "@/shared/schemas";
import {
  TAX_POINT_FILED_PERIOD_ACK_REQUIRED_CODE,
  taxPointFiledPeriodAckDetailsSchema,
  type TaxPointFiledPeriodAckDetails,
} from "@/shared/schemas";
import type { PaymentMakeInput } from "@/shared/schemas";
import { FiledPeriodConfirm } from "./filed-period-confirm";
// P137/H-02 (the second leg): the per-operation step-up surface — the
// typed 403 mfa_step_up_required branch renders the prompt; the
// verified retry re-fires the same mutation (the 5-minute window is
// open).
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";
import { EnrolmentRequiredPanel } from "@/app/(dashboard)/_components/enrolment-required-panel";
import { ContactPicker } from "@/components/contact-picker";
import { AllocationSection } from "./allocation-section";
import type { PaymentAllocationEntry } from "@/shared/schemas/payment";
import { z } from "zod";

/**
 * P9/B-5: the Make Payment form — the banking page's "Make Payment" button
 * set `showMakeForm` state that nothing read (no form existed), while
 * useMakePayment + POST /payments/make/ were real and unconsumed. Payables
 * could never be recorded, so aged payables could never be populated by UI
 * action. Mirrors the receive form with supplier-side contact search.
 */

interface MakePaymentFormProps {
  orgId: string;
  onSuccess?: () => void;
  onCancel?: () => void;
}

const PAYMENT_METHODS = [
  { value: "BANK_TRANSFER", label: "Bank Transfer" },
  { value: "CHEQUE", label: "Cheque" },
  { value: "CASH", label: "Cash" },
  { value: "PAYNOW", label: "PayNow" },
  { value: "CREDIT_CARD", label: "Credit Card" },
  { value: "GIRO", label: "GIRO" },
  { value: "OTHER", label: "Other" },
] as const;

export function MakePaymentForm({ orgId, onSuccess, onCancel }: MakePaymentFormProps) {
  const { data: accountsData, isLoading: isLoadingAccounts } = useBankAccounts(orgId, { is_active: true });
  const makePayment = useMakePayment(orgId);

  const [formData, setFormData] = useState<Partial<PaymentMakeInput>>({
    contact_id: "",
    bank_account_id: "",
    // P21/FE-M3: the LOCAL calendar day (was the UTC day).
    payment_date: localTodayISO(),
    amount: "",
    currency: "SGD",
    exchange_rate: "1.000000",
    payment_method: "BANK_TRANSFER",
    payment_reference: "",
    notes: "",
  });
  const [allocations, setAllocations] = useState<PaymentAllocationEntry[]>([]);

  const [errors, setErrors] = useState<Record<string, string>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  // P134 (F-01 option (2)): the typed-409 confirm state — the parsed
  // refusal disclosure (rendered by FiledPeriodConfirm) until the
  // operator acknowledges or cancels.
  const [ackDetails, setAckDetails] = useState<TaxPointFiledPeriodAckDetails | null>(null);
  // P137/H-02 (the second leg): the typed-403 step-up state — the
  // MFA-enabled actor's refusal (the refusal IS the disclosure: the
  // body carries the TTL + the scope) renders the prompt until the
  // operator verifies or cancels.
  const [needStepUp, setNeedStepUp] = useState(false);
  // P139/H-02: the refusal's own factor disclosure (details.factor —
  // the prompt branches on it: the code input vs the passkey ceremony)
  const [stepUpFactor, setStepUpFactor] = useState<"totp" | "webauthn">("totp");
  // P177 (the five-surface batch): the enrolment-flavour refusal's
  // persistent surface — the receive form's own row mirrored.
  const [enrolmentRequired, setEnrolmentRequired] = useState(false);

  const handleChange = (field: keyof PaymentMakeInput, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors((prev) => {
        const newErrors = { ...prev };
        delete newErrors[field];
        return newErrors;
      });
    }
  };

  const validateForm = (): boolean => {
    try {
      paymentMakeInputSchema.parse(formData);
      setErrors({});
      return true;
    } catch (error) {
      if (error instanceof z.ZodError) {
        const newErrors: Record<string, string> = {};
        error.issues.forEach((issue) => {
          if (issue.path && issue.path.length > 0) {
            const field = String(issue.path[0]);
            newErrors[field] = issue.message;
          }
        });
        setErrors(newErrors);
      }
      return false;
    }
  };

  const submitPayment = async (acknowledge_filed_period: boolean) => {
    await makePayment.mutateAsync({
      ...(formData as PaymentMakeInput),
      // P9/B-3b: settle the supplier's open bills (PAY- documents
      // populate aged payables).
      ...(allocations.length > 0 ? { allocations } : {}),
      // P134 (F-01 option (2)): the acknowledged retry carries the
      // flag (the first attempt omits it — the backend refuses the
      // crossing with the typed 409 the confirm surface renders).
      acknowledge_filed_period,
    });
    onSuccess?.();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validateForm()) return;

    setIsSubmitting(true);
    setAckDetails(null);
    setNeedStepUp(false);
    setEnrolmentRequired(false);

    try {
      await submitPayment(false);
    } catch (error) {
      // P137/H-02 (the second leg): the typed 403 step-up refusal — an
      // MFA-enabled actor without a fresh window; the prompt's verify
      // re-fires this same mutation.
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        setNeedStepUp(true);
        setStepUpFactor(
          error.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
        setIsSubmitting(false);
        return;
      }
      // P177 (the five-surface batch): the enrolment flavour — the
      // panel IS the disclosure (the login-page P157 copy class).
      if (error instanceof ApiError && error.code === "mfa_enrolment_required") {
        setEnrolmentRequired(true);
        setIsSubmitting(false);
        return;
      }
      // P134 (F-01 option (2)): the typed 409 refusal — the confirm
      // dialog renders the refusal's own disclosure (the filed period
      // the tax point would move into; the refusal IS the disclosure).
      if (
        error instanceof ApiError &&
        error.code === TAX_POINT_FILED_PERIOD_ACK_REQUIRED_CODE &&
        error.details
      ) {
        const parsed = taxPointFiledPeriodAckDetailsSchema.safeParse(error.details);
        if (parsed.success) {
          setAckDetails(parsed.data);
          setIsSubmitting(false);
          return;
        }
      }
      setIsSubmitting(false);
    }
  };

  // P134: the acknowledged retry — the flag rides the same payload.
  // P176 (Leg A, the P175 blast-radius fix): a typed 403 mid-flow (the
  // step-up window expired while the operator read the filed-period
  // disclosure) re-opens the prompt — the P175 hook-level toast skip
  // removed the generic toast from this path; without this branch the
  // confirm dialog disappeared with ZERO feedback. The prompt is the
  // disclosure.
  const handleAcknowledge = async () => {
    setIsSubmitting(true);
    setAckDetails(null);
    try {
      await submitPayment(true);
    } catch (error) {
      // P176: the typed 403 re-arms the prompt (the P174/P175 retry
      // pattern, carried to the THIRD banking retry path).
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        setStepUpFactor(
          error.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
        setIsSubmitting(false);
        setNeedStepUp(true);
        return;
      }
      // P177 (the five-surface batch): the enrolment flavour on the
      // acknowledge retry (the P176 pattern doctrine — every retry
      // path handles the typed refusals it can meet).
      if (error instanceof ApiError && error.code === "mfa_enrolment_required") {
        setEnrolmentRequired(true);
        setIsSubmitting(false);
        return;
      }
      setIsSubmitting(false);
    }
  };

  // P137 (the second leg): the verified retry — the window is open,
  // the same mutation re-fires unchanged (no flags ride the retry).
  // P174: a SECOND typed 403 on the retry (the window expired
  // mid-retry) re-opens the prompt — the refusal IS the disclosure,
  // never a silent dead end (the backend seam repair's web half).
  // P176 (Leg A): a typed 409 on the retry (the window is FRESH — the
  // gate passes, the crossing check fires) renders the confirm
  // surface exactly like the first attempt, never a wasted second
  // click.
  const handleStepUpVerified = async () => {
    setIsSubmitting(true);
    setNeedStepUp(false);
    try {
      await submitPayment(false);
    } catch (error) {
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        setStepUpFactor(
          error.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
        setIsSubmitting(false);
        setNeedStepUp(true);
        return;
      }
      // P176 (Leg A): the typed 409 on the retry — the confirm
      // surface renders the refusal's own disclosure (the P134
      // first-attempt branch, carried to the retry path).
      if (
        error instanceof ApiError &&
        error.code === TAX_POINT_FILED_PERIOD_ACK_REQUIRED_CODE &&
        error.details
      ) {
        const parsed = taxPointFiledPeriodAckDetailsSchema.safeParse(error.details);
        if (parsed.success) {
          setAckDetails(parsed.data);
          setIsSubmitting(false);
          return;
        }
      }
      setIsSubmitting(false);
    }
  };

  const bankAccounts = accountsData?.results || [];

  return (
    <Card className="border-border bg-carbon rounded-sm w-full max-w-2xl">
      <form onSubmit={handleSubmit}>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle className="font-display text-lg text-text-primary">
            Make Payment
          </CardTitle>
        </CardHeader>

        <CardContent className="space-y-4">
          {/* P134 (F-01 option (2)): the typed-409 confirm — the refusal
              body's own disclosure, retried with the acknowledgement. */}
          {ackDetails && (
            <FiledPeriodConfirm
              details={ackDetails}
              onConfirm={handleAcknowledge}
              onCancel={() => setAckDetails(null)}
              disabled={isSubmitting}
            />
          )}

          {/* P137/H-02 (the second leg): the typed-403 step-up prompt —
              the MFA-enabled actor's fresh-code surface; the verified
              retry re-fires the same mutation. */}
          {needStepUp && (
            <StepUpPrompt
              factor={stepUpFactor}
              scope="payments"
              onVerified={() => void handleStepUpVerified()}
              onCancel={() => setNeedStepUp(false)}
            />
          )}

          {/* P177 (the five-surface batch): the enrolment-flavour
              refusal's persistent surface (the receive form's own
              row mirrored). */}
          {enrolmentRequired && (
            <EnrolmentRequiredPanel onClose={() => setEnrolmentRequired(false)} />
          )}

          {/* Error Alert — P176 (Leg A, F-3): the typed-code gate (the
              receive form's own row mirrored) — a typed step-up
              refusal renders the StepUpPrompt and a typed 409 renders
              the FiledPeriodConfirm, never a generic failure Alert
              ALONGSIDE; non-typed failures keep this surface. */}
          {makePayment.isError &&
            !(
              makePayment.error instanceof ApiError &&
              (makePayment.error.code === "mfa_step_up_required" ||
                makePayment.error.code === "mfa_enrolment_required" ||
                makePayment.error.code ===
                  TAX_POINT_FILED_PERIOD_ACK_REQUIRED_CODE)
            ) && (
            <Alert variant="destructive" className="rounded-sm">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                Failed to make payment. Please check your input and try again.
              </AlertDescription>
            </Alert>
          )}

          <div className="grid grid-cols-2 gap-4">
            {/* Supplier */}
            <div className="space-y-2">
              <label className="text-sm text-text-secondary">
                Supplier <span className="text-alert">*</span>
              </label>
              <ContactPicker
                orgId={orgId}
                type="supplier"
                value={formData.contact_id || ""}
                onChange={(id) => handleChange("contact_id", id)}
                disabled={isSubmitting}
                invalid={!!errors.contact_id}
              />
              {errors.contact_id && (
                <p role="alert" className="text-sm text-alert">{errors.contact_id}</p>
              )}
            </div>

            {/* Bank Account */}
            <div className="space-y-2">
              <label className="text-sm text-text-secondary">
                Bank Account <span className="text-alert">*</span>
              </label>
              <Select
                value={formData.bank_account_id}
                onValueChange={(value) => handleChange("bank_account_id", value)}
                disabled={isLoadingAccounts || isSubmitting}
              >
                <SelectTrigger className="rounded-sm" aria-label="Bank account">
                  <SelectValue placeholder="Select account" />
                </SelectTrigger>
                <SelectContent>
                  {bankAccounts.map((account) => (
                    <SelectItem key={account.id} value={account.id}>
                      {account.account_name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              {errors.bank_account_id && (
                <p role="alert" className="text-sm text-alert">{errors.bank_account_id}</p>
              )}
            </div>

            {/* Amount */}
            <div className="space-y-2">
              <label className="text-sm text-text-secondary">
                Amount <span className="text-alert">*</span>
              </label>
              <MoneyInput
                value={formData.amount || ""}
                onChange={(value) => handleChange("amount", value)}
                ariaLabel="Payment amount"
                disabled={isSubmitting}
              />
              {errors.amount && (
                <p role="alert" className="text-sm text-alert">{errors.amount}</p>
              )}
            </div>

            {/* Payment Date */}
            <div className="space-y-2">
              <label className="text-sm text-text-secondary">
                Payment Date <span className="text-alert">*</span>
              </label>
              <Input
                type="date"
                aria-label="Payment date"
                value={formData.payment_date || ""}
                onChange={(e) => handleChange("payment_date", e.target.value)}
                className="rounded-sm"
                disabled={isSubmitting}
              />
              {errors.payment_date && (
                <p role="alert" className="text-sm text-alert">{errors.payment_date}</p>
              )}
            </div>

            {/* Payment Method */}
            <div className="space-y-2">
              <label className="text-sm text-text-secondary">
                Payment Method <span className="text-alert">*</span>
              </label>
              <Select
                value={formData.payment_method}
                onValueChange={(value) => handleChange("payment_method", value)}
                disabled={isSubmitting}
              >
                <SelectTrigger className="rounded-sm" aria-label="Payment method">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {PAYMENT_METHODS.map((method) => (
                    <SelectItem key={method.value} value={method.value}>
                      {method.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              {errors.payment_method && (
                <p role="alert" className="text-sm text-alert">{errors.payment_method}</p>
              )}
            </div>

            {/* Reference */}
            <div className="space-y-2">
              <label className="text-sm text-text-secondary">Reference</label>
              <Input
                aria-label="Reference"
                placeholder="e.g., BILL-000012"
                value={formData.payment_reference || ""}
                onChange={(e) => handleChange("payment_reference", e.target.value)}
                className="rounded-sm"
                disabled={isSubmitting}
              />
            </div>
          </div>

          {/* Notes */}
          <div className="space-y-2">
            <label className="text-sm text-text-secondary">Notes</label>
            <Input
              aria-label="Notes"
              placeholder="Additional notes..."
              value={formData.notes || ""}
              onChange={(e) => handleChange("notes", e.target.value)}
              className="rounded-sm"
              disabled={isSubmitting}
            />
          </div>

          {/* P9/B-3b: settle the supplier's open bills with this payment */}
          <AllocationSection
            orgId={orgId}
            contactId={formData.contact_id || ""}
            documentType="PURCHASE_INVOICE"
            allocations={allocations}
            onChange={setAllocations}
            disabled={isSubmitting}
          />
        </CardContent>

        <CardFooter className="flex justify-end gap-2">
          <Button
            type="button"
            variant="outline"
            onClick={onCancel}
            disabled={isSubmitting}
            className="rounded-sm"
          >
            Cancel
          </Button>
          <Button
            type="submit"
            disabled={isSubmitting || isLoadingAccounts}
            className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
          >
            {isSubmitting ? "Recording…" : "Make Payment"}
          </Button>
        </CardFooter>
      </form>
    </Card>
  );
}
