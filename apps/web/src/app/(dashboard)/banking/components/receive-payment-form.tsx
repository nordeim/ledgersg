"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Loader2, AlertCircle } from "lucide-react";
import { MoneyInput } from "@/components/ui/money-input";
import { useReceivePayment } from "@/hooks/use-banking";
import { ApiError } from "@/lib/api-client";
import { localTodayISO } from "@/shared/format";
import {
  TAX_POINT_FILED_PERIOD_ACK_REQUIRED_CODE,
  taxPointFiledPeriodAckDetailsSchema,
  type TaxPointFiledPeriodAckDetails,
} from "@/shared/schemas";
import { FiledPeriodConfirm } from "./filed-period-confirm";
// P137/H-02 (the second leg): the per-operation step-up surface — the
// typed 403 mfa_step_up_required branch renders the prompt; the
// verified retry re-fires the same mutation.
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";
import { EnrolmentRequiredPanel } from "@/app/(dashboard)/_components/enrolment-required-panel";
import { useBankAccounts } from "@/hooks/use-banking";
import { ContactPicker } from "@/components/contact-picker";
import { AllocationSection } from "./allocation-section";
import type { PaymentAllocationEntry } from "@/shared/schemas/payment";
import { paymentReceiveInputSchema } from "@/shared/schemas";
import type { PaymentReceiveInput } from "@/shared/schemas";
import { z } from "zod";

interface ReceivePaymentFormProps {
  orgId: string;
  onSuccess?: () => void;
  onCancel?: () => void;
  /** P9/B-3b: prefilled by the invoice detail's Record Payment action
   * (deep link into Banking). */
  initialContactId?: string;
  initialAllocations?: PaymentAllocationEntry[];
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

export function ReceivePaymentForm({
  orgId,
  onSuccess,
  onCancel,
  initialContactId,
  initialAllocations,
}: ReceivePaymentFormProps) {
  const { data: accountsData, isLoading: isLoadingAccounts } = useBankAccounts(orgId, { is_active: true });
  const receivePayment = useReceivePayment(orgId);
  
  const [formData, setFormData] = useState<Partial<PaymentReceiveInput>>({
    contact_id: initialContactId ?? "",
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
  const [allocations, setAllocations] = useState<PaymentAllocationEntry[]>(
    initialAllocations ?? []
  );
  
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  // P134 (F-01 option (2)): the typed-409 confirm state — the parsed
  // refusal disclosure (rendered by FiledPeriodConfirm) until the
  // operator acknowledges or cancels.
  const [ackDetails, setAckDetails] = useState<TaxPointFiledPeriodAckDetails | null>(null);
  // P137/H-02 (the second leg): the typed-403 step-up state — the
  // MFA-enabled actor's refusal renders the prompt until the operator
  // verifies or cancels.
  const [needStepUp, setNeedStepUp] = useState(false);
  // P139/H-02: the refusal's own factor disclosure (details.factor —
  // the prompt branches on it: the code input vs the passkey ceremony)
  const [stepUpFactor, setStepUpFactor] = useState<"totp" | "webauthn">("totp");
  // P177 (the five-surface batch): the enrolment-flavour refusal's
  // persistent surface — an MFA-policy-gated org whose actor has NO
  // device gets the enrolment panel (the login-page P157 copy class),
  // never a vanishing toast as the only feedback.
  const [enrolmentRequired, setEnrolmentRequired] = useState(false);

  const handleChange = (field: keyof PaymentReceiveInput, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    // Clear error when field is changed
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
        paymentReceiveInputSchema.parse(formData);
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
    await receivePayment.mutateAsync({
      ...(formData as PaymentReceiveInput),
      // P9/B-3b: inline allocations — the backend settles the invoices
      // (drives PARTIALLY_PAID/PAID) when the rows are present.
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
      // org's MFA policy requires a factor the actor does not have;
      // the panel IS the disclosure (the login-page P157 copy class).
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
      // Error is handled by the hook's onError
      setIsSubmitting(false);
    }
  };

  // P134: the acknowledged retry — the flag rides the same payload.
  // P176 (Leg A, the P175 blast-radius fix): a typed 403 mid-flow (the
  // step-up window expired while the operator read the filed-period
  // disclosure — the allocate gate runs BEFORE the 409 check) re-opens
  // the prompt. The P175 hook-level toast skip removed the generic
  // toast from this path; without this branch the confirm dialog
  // disappeared with ZERO feedback — the exact "silent dead end" class
  // P175 claimed to have eliminated. The prompt is the disclosure.
  const handleAcknowledge = async () => {
    setIsSubmitting(true);
    setAckDetails(null);
    try {
      await submitPayment(true);
    } catch (error) {
      // P176: the typed 403 re-arms the prompt — the refusal IS the
      // disclosure, never a silent dead end (the P174/P175 retry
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
      // acknowledge retry — every retry path handles the typed
      // refusals it can meet (the P176 pattern doctrine).
      if (error instanceof ApiError && error.code === "mfa_enrolment_required") {
        setEnrolmentRequired(true);
        setIsSubmitting(false);
        return;
      }
      // Error is handled by the hook's onError
      setIsSubmitting(false);
    }
  };

  // P137 (the second leg): the verified retry — the window is open,
  // the same mutation re-fires unchanged.
  // P174: a SECOND typed 403 on the retry (the window expired
  // mid-retry) re-opens the prompt — the refusal IS the disclosure,
  // never a silent dead end (the backend seam repair's web half).
  // P176 (Leg A): a typed 409 on the retry (the window is FRESH — the
  // gate passes, the crossing check fires) renders the confirm
  // surface exactly like the first attempt, never a wasted second
  // click. The refusal's own disclosure IS the surface.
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
            Receive Payment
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
              refusal's persistent surface — the login-page P157 copy
              class (the enrolment-window story + the manager-rescue
              remedy). No code input: the member has no factor yet. */}
          {enrolmentRequired && (
            <EnrolmentRequiredPanel onClose={() => setEnrolmentRequired(false)} />
          )}

          {/* Error Alert — P176 (Leg A, F-3): the typed-code gate. A
              typed step-up refusal renders the StepUpPrompt (itself a
              destructive panel) and a typed 409 renders the
              FiledPeriodConfirm — never a generic failure Alert
              ALONGSIDE (the duplicate-feedback class the P175 toast
              skip fixed at the toast level; this is the inline level).
              Non-typed failures (generic Error or untyped ApiError)
              keep this surface (the honest guard). */}
          {receivePayment.isError &&
            !(
              receivePayment.error instanceof ApiError &&
              (receivePayment.error.code === "mfa_step_up_required" ||
                receivePayment.error.code === "mfa_enrolment_required" ||
                receivePayment.error.code ===
                  TAX_POINT_FILED_PERIOD_ACK_REQUIRED_CODE)
            ) && (
            <Alert variant="destructive" className="rounded-sm">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                Failed to receive payment. Please check your input and try again.
              </AlertDescription>
            </Alert>
          )}

          <div className="grid grid-cols-2 gap-4">
            {/* Contact */}
            <div className="space-y-2">
              <label className="text-sm text-text-secondary">
                Customer <span className="text-alert">*</span>
              </label>
              {/* P9/B-3: a real customer picker — the old raw text input was
                  bound to contact_id (a UUID the user cannot know). */}
              <ContactPicker
                orgId={orgId}
                type="customer"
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
              <label className="text-sm text-text-secondary">
                Reference
              </label>
              <Input
                aria-label="Payment reference"
                placeholder="e.g., Invoice #12345"
                value={formData.payment_reference || ""}
                onChange={(e) => handleChange("payment_reference", e.target.value)}
                className="rounded-sm"
                disabled={isSubmitting}
              />
            </div>
          </div>

          {/* Notes */}
          <div className="space-y-2">
            <label className="text-sm text-text-secondary">
              Notes
            </label>
            <Input
              aria-label="Notes"
              placeholder="Additional notes..."
              value={formData.notes || ""}
              onChange={(e) => handleChange("notes", e.target.value)}
              className="rounded-sm"
              disabled={isSubmitting}
            />
          </div>

          {/* P9/B-3b: settle the contact's open invoices with this payment */}
          <AllocationSection
            orgId={orgId}
            contactId={formData.contact_id || ""}
            documentType="SALES_INVOICE"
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
            {isSubmitting ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Processing...
              </>
            ) : (
              "Receive Payment"
            )}
          </Button>
        </CardFooter>
      </form>
    </Card>
  );
}
