"use client";

import { useMemo, useState } from "react";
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
import { Input } from "@/components/ui/input";
import { useCreateBankAccount, useUpdateBankAccount } from "@/hooks/use-banking";
import { useAccounts } from "@/hooks/use-accounts";
import { bankAccountInputSchema, type BankAccount } from "@/shared/schemas/bank-account";
import { uenRegex } from "@/shared/schemas/uen";
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";
import { EnrolmentRequiredPanel } from "@/app/(dashboard)/_components/enrolment-required-panel";
import { ApiError } from "@/lib/api-client";

/**
 * P9/B-4: the bank-account creation dialog — the "Add Bank Account"/"Add
 * Account" buttons were dead (no onClick, no form anywhere) while the
 * backend + create hook were real. A new organisation could not add a
 * bank account through the UI, gating the whole payments surface.
 *
 * P10/M-6: an edit mode — pass `account` and the dialog prefills from the
 * row and PATCHes via useUpdateBankAccount (the hook existed with zero
 * consumers). Account number, currency, and GL account are immutable by
 * backend contract (BankAccountUpdateSerializer); they render disabled —
 * the honest affordance over hiding them.
 *
 * Validation mirrors the backend (BankAccountCreateSerializer) via the
 * shared zod schema; the GL account must be one of the org's bank-type
 * accounts (the seeded 1100 series qualify).
 */

interface Props {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  orgId: string;
  /** When set, the dialog edits this account instead of creating one. */
  account?: BankAccount | null;
}

const EMPTY_FORM = {
  account_name: "",
  bank_name: "",
  account_number: "",
  currency: "SGD",
  gl_account: "",
  paynow_type: "",
  paynow_id: "",
  is_default: false,
};

export function BankAccountDialog({ open, onOpenChange, orgId, account }: Props) {
  const isEdit = !!account;
  const createAccount = useCreateBankAccount(orgId);
  const updateAccount = useUpdateBankAccount(orgId, account?.id ?? "");
  // P9/B-4: query the bank-type accounts directly (server-side; the
  // seeded 1100 series are CHILDREN of the 1000 header, so the plain
  // list's top-level default hid them from the client-side filter).
  const { data: accountsData, isLoading: accountsLoading } = useAccounts(orgId, {
    is_active: true,
    is_bank: true,
  });

  const bankAccounts = useMemo(
    () => (accountsData ?? []).filter((a) => a.is_bank),
    [accountsData]
  );

  const [form, setForm] = useState(() =>
    account
      ? {
          account_name: account.account_name,
          bank_name: account.bank_name,
          account_number: account.account_number,
          currency: account.currency,
          gl_account: account.gl_account,
          paynow_type: account.paynow_type ?? "",
          paynow_id: account.paynow_id ?? "",
          is_default: account.is_default,
        }
      : { ...EMPTY_FORM }
  );
  const [errors, setErrors] = useState<Record<string, string>>({});
  // P194 (audit 2's M-08): the update is step-up-gated — the typed 403
  // renders the shared prompt; the verified re-fire re-runs the same
  // payload (the window is open); the enrolment flavour renders the
  // panel instead.
  const [updateStepUp, setUpdateStepUp] = useState(false);
  const [updateStepUpFactor, setUpdateStepUpFactor] = useState<"totp" | "webauthn">("totp");
  const [updateEnrolment, setUpdateEnrolment] = useState(false);

  const set = (key: keyof typeof form, value: string | boolean) => {
    setForm((prev) => ({ ...prev, [key]: value }));
    setErrors((prev) => {
      if (!prev[key]) return prev;
      const next = { ...prev };
      delete next[key];
      return next;
    });
  };

  // P194 (audit 2's M-08): the update mutation's typed-403 branch — the
  // prompt renders, the verified re-fire re-runs the same payload
  const updateMutationErrorHandler = (error: Error) => {
    if (error instanceof ApiError && error.code === "mfa_step_up_required") {
      setUpdateStepUp(true);
      setUpdateStepUpFactor(
        error.details?.factor === "webauthn" ? "webauthn" : "totp"
      );
    } else if (
      error instanceof ApiError &&
      error.code === "mfa_enrolment_required"
    ) {
      setUpdateEnrolment(true);
    }
  };

  const refireUpdateStepUp = () => {
    setUpdateStepUp(false);
    updateAccount.mutate(
      {
        account_name: form.account_name,
        bank_name: form.bank_name,
        paynow_type: form.paynow_type
          ? (form.paynow_type as "UEN" | "MOBILE" | "NRIC")
          : null,
        paynow_id: form.paynow_type ? form.paynow_id : null,
        is_default: form.is_default,
      },
      {
        onSuccess: () => {
          onOpenChange(false);
        },
        onError: updateMutationErrorHandler,
      }
    );
  };

  // The create schema's PayNow refines (pair + per-type format), mirrored
  // for the edit path — the update schema is field-optional so the pair
  // rule lives here. The pair is the EFFECTIVE one (type "None" disables
  // the ID input — its leftover value is not sent), same as the create
  // path's pre-parse normalization.
  const paynowFieldErrors = (record: Record<string, string>) => {
    const effType = form.paynow_type || null;
    const effId = form.paynow_type ? form.paynow_id : null;
    if (effType && !effId) {
      record.paynow_id = "PayNow type and ID must both be set or both be null";
      return record;
    }
    if (effType && effId) {
      const id = effId;
      // P19/FE-M1: the shared ACRA regex (the create path validates with
      // it — the pre-P19 length-only check accepted any ≤10-char garbage).
      if (effType === "UEN" && !uenRegex.test(id.trim().toUpperCase())) {
        record.paynow_id = "Invalid PayNow ID format for type";
      } else if (effType === "MOBILE" && !id.startsWith("+")) {
        record.paynow_id = "Invalid PayNow ID format for type";
      } else if (effType === "NRIC" && id.length !== 9) {
        record.paynow_id = "Invalid PayNow ID format for type";
      }
    }
    return record;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (isEdit) {
      const fieldErrors: Record<string, string> = {};
      if (!form.account_name.trim()) fieldErrors.account_name = "Account name required";
      if (!form.bank_name.trim()) fieldErrors.bank_name = "Bank name required";
      paynowFieldErrors(fieldErrors);
      if (Object.keys(fieldErrors).length > 0) {
        setErrors(fieldErrors);
        return;
      }

      // The update-serializer fields only; unset PayNow goes out as null
      // (the M-1 wire contract — "" would violate the DB CHECK). The type
      // narrows via the select's fixed option set (UEN/MOBILE/NRIC).
      updateAccount.mutate(
        {
          account_name: form.account_name,
          bank_name: form.bank_name,
          paynow_type: form.paynow_type
            ? (form.paynow_type as "UEN" | "MOBILE" | "NRIC")
            : null,
          paynow_id: form.paynow_type ? form.paynow_id : null,
          is_default: form.is_default,
        },
        {
          onSuccess: () => {
            onOpenChange(false);
          },
          // P194 (audit 2's M-08): the step-up refusal renders the prompt
          // (the verified re-fire runs this same payload); the enrolment
          // flavour renders the panel
          onError: updateMutationErrorHandler,
        }
      );
      return;
    }

    const parsed = bankAccountInputSchema.safeParse({
      account_name: form.account_name,
      bank_name: form.bank_name,
      account_number: form.account_number,
      currency: form.currency,
      gl_account: form.gl_account,
      paynow_type: form.paynow_type ? form.paynow_type : null,
      paynow_id: form.paynow_type ? form.paynow_id : null,
      is_default: form.is_default,
    });

    if (!parsed.success) {
      const fieldErrors: Record<string, string> = {};
      for (const issue of parsed.error.issues) {
        const key = String(issue.path[0] ?? "form");
        if (!fieldErrors[key]) fieldErrors[key] = issue.message;
      }
      setErrors(fieldErrors);
      return;
    }

    createAccount.mutate(parsed.data, {
      onSuccess: () => {
        setForm({ ...EMPTY_FORM });
        onOpenChange(false);
      },
    });
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="border-border bg-carbon rounded-sm max-w-lg">
        <DialogHeader>
          <DialogDescription id="bank-account-dialog-description" className="sr-only">
            Create or edit a bank account record
          </DialogDescription>
          <DialogTitle className="font-display text-xl text-text-primary">
            {isEdit ? "Edit Bank Account" : "Add Bank Account"}
          </DialogTitle>
          <DialogDescription className="text-text-secondary">
            {isEdit
              ? "Account number, currency, and ledger account are fixed after creation — deactivate and re-add the account if those are wrong."
              : "Bank accounts feed payments, imports, and reconciliation."}
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-4" noValidate>
          {/* P194 (audit 2's M-08): the edit path's step-up prompt — the
              typed 403 refusal's own surface (the window opens, the same
              payload re-fires); the enrolment flavour renders the panel. */}
          {isEdit && updateStepUp && (
            <StepUpPrompt
              scope="bank_details"
              factor={updateStepUpFactor}
              onVerified={refireUpdateStepUp}
              onCancel={() => setUpdateStepUp(false)}
            />
          )}
          {isEdit && updateEnrolment && (
            <EnrolmentRequiredPanel onClose={() => setUpdateEnrolment(false)} />
          )}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label htmlFor="ba-name" className="text-sm text-text-secondary">
                Account name <span className="text-alert">*</span>
              </label>
              <Input
                id="ba-name"
                value={form.account_name}
                onChange={(e) => set("account_name", e.target.value)}
                placeholder="Operating Account"
                className="rounded-sm"
              />
              {errors.account_name && (
                <p className="text-sm text-alert">{errors.account_name}</p>
              )}
            </div>
            <div className="space-y-2">
              <label htmlFor="ba-bank" className="text-sm text-text-secondary">
                Bank name <span className="text-alert">*</span>
              </label>
              <Input
                id="ba-bank"
                value={form.bank_name}
                onChange={(e) => set("bank_name", e.target.value)}
                placeholder="DBS Bank"
                className="rounded-sm"
              />
              {errors.bank_name && (
                <p className="text-sm text-alert">{errors.bank_name}</p>
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label htmlFor="ba-number" className="text-sm text-text-secondary">
                Account number <span className="text-alert">*</span>
              </label>
              <Input
                id="ba-number"
                value={form.account_number}
                onChange={(e) => set("account_number", e.target.value)}
                placeholder="1234567890"
                className="rounded-sm"
                disabled={isEdit}
              />
              {errors.account_number && (
                <p className="text-sm text-alert">{errors.account_number}</p>
              )}
            </div>
            <div className="space-y-2">
              <label htmlFor="ba-currency" className="text-sm text-text-secondary">
                Currency
              </label>
              <Input
                id="ba-currency"
                value={form.currency}
                onChange={(e) => set("currency", e.target.value.toUpperCase())}
                maxLength={3}
                className="rounded-sm"
                disabled={isEdit}
              />
              {errors.currency && (
                <p className="text-sm text-alert">{errors.currency}</p>
              )}
            </div>
          </div>

          <div className="space-y-2">
            <label htmlFor="ba-gl" className="text-sm text-text-secondary">
              GL account <span className="text-alert">*</span>
            </label>
            <select
              id="ba-gl"
              value={form.gl_account}
              onChange={(e) => set("gl_account", e.target.value)}
              disabled={isEdit}
              className="flex h-10 w-full items-center justify-between rounded-sm border border-border bg-surface px-3 py-2 text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary/50 focus:border-accent-primary disabled:cursor-not-allowed disabled:opacity-50"
            >
              <option value="">
                {accountsLoading
                  ? "Loading accounts…"
                  : bankAccounts.length === 0
                    ? "No bank-type accounts"
                    : "Select the ledger account"}
              </option>
              {bankAccounts.map((account) => (
                <option key={account.id} value={account.id}>
                  {account.code} — {account.name}
                </option>
              ))}
            </select>
            <p className="text-xs text-text-muted">
              {isEdit
                ? "Fixed at creation (the ledger account keeps history intact)."
                : "Bank-type accounts from your chart (the seeded 1100 series)."}
            </p>
            {errors.gl_account && (
              <p className="text-sm text-alert">{errors.gl_account}</p>
            )}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label htmlFor="ba-paynow-type" className="text-sm text-text-secondary">
                PayNow type
              </label>
              <select
                id="ba-paynow-type"
                value={form.paynow_type || ""}
                onChange={(e) => set("paynow_type", e.target.value)}
                className="flex h-10 w-full items-center justify-between rounded-sm border border-border bg-surface px-3 py-2 text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary/50 focus:border-accent-primary disabled:cursor-not-allowed disabled:opacity-50"
              >
                <option value="">None</option>
                <option value="UEN">UEN</option>
                <option value="MOBILE">Mobile</option>
                <option value="NRIC">NRIC</option>
              </select>
            </div>
            <div className="space-y-2">
              <label htmlFor="ba-paynow-id" className="text-sm text-text-secondary">
                PayNow ID
              </label>
              <Input
                id="ba-paynow-id"
                value={form.paynow_id}
                onChange={(e) => set("paynow_id", e.target.value)}
                placeholder={form.paynow_type === "MOBILE" ? "+65…" : "Required with a type"}
                className="rounded-sm"
                disabled={!form.paynow_type}
              />
              {errors.paynow_id && (
                <p className="text-sm text-alert">{errors.paynow_id}</p>
              )}
            </div>
          </div>

          <label
            htmlFor="ba-default"
            className="flex items-center gap-3 text-sm text-text-primary cursor-pointer"
          >
            <input
              id="ba-default"
              type="checkbox"
              checked={form.is_default}
              onChange={(e) => set("is_default", e.target.checked)}
              className="h-4 w-4 rounded-sm"
            />
            Make this the default account
          </label>

          <DialogFooter className="gap-2">
            <Button
              type="button"
              variant="outline"
              className="rounded-sm"
              onClick={() => onOpenChange(false)}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              disabled={isEdit ? updateAccount.isPending : createAccount.isPending}
            >
              {(isEdit ? updateAccount.isPending : createAccount.isPending) && (
                <Loader2 className="h-4 w-4 mr-2 animate-spin" aria-hidden />
              )}
              {isEdit
                ? updateAccount.isPending
                  ? "Saving…"
                  : "Save Changes"
                : createAccount.isPending
                  ? "Adding…"
                  : "Add Account"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
