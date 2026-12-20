"use client";

import * as React from "react";
import { FormProvider, useForm, useFieldArray, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowLeft, Copy, Loader2, Plus } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  invoiceSchema,
  createEmptyInvoice,
  createEmptyLine,
  type Invoice,
  type InvoiceInput,
  type TaxCode,
} from "@/shared/schemas/invoice";
import { InvoiceLineRow, type LineAccountOption } from "@/components/invoice/invoice-line-row";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AlertCircle } from "lucide-react";
import { calculateFromLines } from "@/lib/gst-engine";
import { localTodayISO } from "@/shared/format";
import {
  buildCreditNotePayload,
  copyOriginalLines,
  remainingCreditable,
  validateSubmissionReadiness,
} from "@/lib/invoice-submit";
import { useAuth } from "@/providers/auth-provider";
import {
  useInvoice,
  useInvoices,
  useCreateCreditNote,
} from "@/hooks/use-invoices";
import { useTaxCodes } from "@/hooks/use-tax-codes";
import { useRevenueAccounts } from "@/hooks/use-accounts";

/**
 * P45/FE-P45-M1: the credit-note creation form — the follow-through of the
 * void dialog's own instruction ("paid invoices require a credit note
 * instead", the P8/G-3 posture). The backend's POST contract (P14/H-4 +
 * P18/BE-M2/M6: the original reference, the same-contact rule, the
 * non-VOID rule, the locked cumulative cap) is real and tested — this form
 * is its first UI producer.
 *
 * The design (the P8/P14-era registered "own form design", shipped):
 *   - the contact is LOCKED to the original's (displayed as fixed
 *     context, never a picker — the same-contact rule makes any other
 *     choice a guaranteed 400);
 *   - no due date (the service derives it from the contact's payment
 *     terms) and no local document number (the backend owns numbering);
 *   - the line editor is the invoice form's own money path (InvoiceLineRow
 *     + the server-resolved tax codes + the GST engine preview);
 *   - the remaining creditable is displayed with an advisory warning when
 *     the entered total exceeds it — the backend's row-locked cap stays
 *     the authority, and its 400 message surfaces verbatim on submit.
 */

interface CreditNoteFormProps {
  /** The id of the ORIGINAL invoice the credit note corrects. */
  originalId: string;
}

/** The first message anywhere in a react-hook-form error tree (line
 * errors nest: errors.lines[i].field.message); null when no node carries
 * one. The RHF `ref` values are DOM elements — skipped, not walked. */
function firstValidationMessage(node: unknown): string | null {
  if (!node || typeof node !== "object") return null;
  const record = node as { message?: unknown };
  if (typeof record.message === "string" && record.message) {
    return record.message;
  }
  for (const value of Object.values(record)) {
    if (typeof Element !== "undefined" && value instanceof Element) {
      continue;
    }
    const nested = firstValidationMessage(value);
    if (nested) return nested;
  }
  return null;
}

export function CreditNoteForm({ originalId }: CreditNoteFormProps) {
  const { currentOrg } = useAuth();
  const orgId = currentOrg?.id ?? null;
  const router = useRouter();

  const { data: original, isLoading, isError } = useInvoice(orgId as string, originalId);
  const createCreditNote = useCreateCreditNote(orgId ?? "");

  // The already-credited query (P45/BE-P45-M1): which credit notes
  // correct THIS invoice — the remaining-creditable display's input.
  const { data: existingCns } = useInvoices(orgId, {
    type: "SALES_CREDIT_NOTE",
    related_document_id: originalId,
  });

  const [isSubmitting, setIsSubmitting] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  const defaultValues = React.useMemo(
    () =>
      ({
        ...createEmptyInvoice(),
        // The correction posts against today, not the original's date.
        issue_date: localTodayISO(),
        due_date: localTodayISO(),
        terms: "",
      }) as InvoiceInput,
    []
  );

  const methods = useForm<InvoiceInput>({
    resolver: zodResolver(invoiceSchema),
    defaultValues,
    mode: "onChange",
  });

  const {
    control,
    handleSubmit,
    watch,
  } = methods;

  // react-hook-form's watch() subscription model is not compiler-
  // compatible by design — the documented disable (P274/LOW-02)
  // eslint-disable-next-line react-hooks/incompatible-library
  const issueDate = watch("issue_date");
  const { data: taxCodes } = useTaxCodes(orgId, issueDate);
  const { data: revenueAccounts } = useRevenueAccounts(orgId);

  const { fields, append, remove, replace } = useFieldArray({
    control,
    name: "lines",
  });

  // P46/FE-P46-M2: the credit-line pre-copy — the OPT-IN "Copy lines
  // from {original}" button (the P45 register's own "suggested next").
  // The empty start stays the default (a stray submit on a pre-copied
  // full-value form would credit the original's ENTIRE total — the
  // safe-start posture P45 shipped deliberately); one click pre-fills
  // the editor with the original's lines for the copy-then-reduce
  // correction flow. After the first copy the button DISABLES — a
  // re-copy would silently clobber the user's edits (the remove-line
  // button already covers reduction).
  const [hasCopied, setHasCopied] = React.useState(false);
  const canCopyOriginal = original !== undefined && original.lines.length > 0;
  const handleCopyOriginalLines = () => {
    if (!original || original.lines.length === 0) return;
    replace(copyOriginalLines(original));
    setHasCopied(true);
  };

  // P45 (the live-totals truth): useWatch — the subscription hook —
  // drives the sidebar's live totals. In jsdom the form-owner's own
  // methods.watch("lines") does NOT re-render on nested line changes
  // (the P45 spec's own gates caught this); useWatch re-renders in BOTH
  // jsdom and the real browser. (The production InvoiceForm's
  // methods.watch("lines") preview WORKS in the real browser — live-proven
  // in session 92: the initial "dead preview" reading was a probe's own
  // assertion-string bug, a false alarm.)
  const watchedLines = useWatch({ control, name: "lines" });

  // P45: the schema's own customer gate — the original's contact mirrors
  // into the form state exactly the way the InvoiceForm's picker mirrors
  // a picked row (customer.id + customer.name), so the locked contact
  // satisfies the schema without any editable surface.
  React.useEffect(() => {
    if (!original) return;
    methods.setValue("customer.id", original.contact.id, {
      shouldValidate: false,
    });
    methods.setValue("customer.name", original.contact.name, {
      shouldValidate: false,
    });
  }, [original, methods]);

  const rateOverrides = React.useMemo<
    Partial<Record<TaxCode, string>> | undefined
  >(() => {
    if (!taxCodes || taxCodes.length === 0) return undefined;
    const map: Partial<Record<TaxCode, string>> = {};
    for (const tc of taxCodes) {
      map[tc.code] = tc.rate;
    }
    return map;
  }, [taxCodes]);

  const { totals } = React.useMemo(
    () =>
      calculateFromLines(
        (watchedLines ?? []) as Invoice["lines"],
        rateOverrides
      ),
    [watchedLines, rateOverrides]
  );

  // P45 (the InvoiceForm's own convention, one level deeper): a failed
  // schema validation must surface its FIRST message — a silent no-op on
  // the money form's submit is a lie. Line errors nest under
  // errors.lines[i].field (Object.values(errors)[0].message is the
  // array wrapper with no own message), so walk the tree.
  const onInvalidSubmit = (errors: Record<string, unknown>) => {
    setError(
      firstValidationMessage(errors) ??
        "The credit note could not be issued — check the form."
    );
  };

  const accountOptions: LineAccountOption[] = React.useMemo(
    () =>
      (revenueAccounts ?? []).map((acc) => ({
        id: acc.id,
        code: acc.code,
        name: acc.name,
      })),
    [revenueAccounts]
  );

  const handleAddLine = () => {
    append(createEmptyLine() as InvoiceInput["lines"][number]);
  };

  const handleRemoveLine = (index: number) => {
    if (fields.length > 1) {
      remove(index);
    }
  };

  const onSubmit = async (data: InvoiceInput) => {
    if (!original) return;
    setIsSubmitting(true);
    setError(null);

    try {
      const taxCodeIdByCode = new Map(
        (taxCodes ?? []).map((tc) => [tc.code, tc.id] as const)
      );

      const problems = validateSubmissionReadiness(
        data as Invoice,
        taxCodeIdByCode,
        { requireCustomerName: false }
      );
      if (problems.length > 0) {
        setError(problems[0]);
        return;
      }

      const creditNote = await createCreditNote.mutateAsync(
        buildCreditNotePayload(
          data as Invoice,
          {
            id: original.id,
            contact: { id: original.contact.id },
            // P204: the original's class inherits (the OVR netting rule)
            supply_class: original.supply_class,
          },
          taxCodeIdByCode
        )
      );

      if (!creditNote.id) {
        setError("The server response did not include the created credit note id.");
        return;
      }
      router.push(`/invoices/${creditNote.id}`);
    } catch (err) {
      // The backend's cap/validation messages surface verbatim (the
      // P7/F-7 envelope reader) — e.g. the cumulative-cap 400.
      setError(
        err instanceof Error ? err.message : "Failed to save credit note"
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!orgId) {
    return (
      <div className="flex items-center justify-center py-24 text-text-secondary">
        <Loader2 className="h-5 w-5 animate-spin mr-2" />
        Loading organisation…
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center gap-2 py-24 text-text-secondary">
        <Loader2 className="h-5 w-5 animate-spin" />
        <span>Loading original invoice…</span>
      </div>
    );
  }

  if (isError || !original) {
    return (
      <div className="space-y-4">
        <Link
          href={`/invoices/${originalId}`}
          aria-label="Back to the invoice"
          className="inline-flex h-10 w-10 items-center justify-center border border-border text-text-secondary hover:bg-surface"
        >
          <ArrowLeft className="h-4 w-4" />
        </Link>
        <Card className="border-border bg-carbon">
          <CardContent className="flex flex-col items-center gap-3 py-16">
            <AlertCircle className="h-8 w-8 text-alert" />
            <p className="font-medium text-text-primary">
              Failed to load the original invoice
            </p>
            <p className="text-sm text-text-secondary">
              The invoice this credit note corrects could not be loaded. It may
              have been deleted, or the connection to the server failed.
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  // The remaining creditable — the advisory mirror of the backend's
  // locked cumulative cap (VOID credit notes excluded).
  const remaining = remainingCreditable(
    original.total_incl,
    existingCns?.results ?? []
  );
  const remainingDisplay = Number(remaining).toLocaleString("en-SG", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  const enteredTotal = Number(totals.total_amount || "0");
  const exceedsRemaining =
    enteredTotal > 0 && enteredTotal > Number(remaining) + 1e-9;


  return (
    <FormProvider {...methods}>
      <form onSubmit={handleSubmit(onSubmit, onInvalidSubmit)} className="space-y-6">
      {error && (
        <div
          className="bg-alert/10 border border-alert rounded-sm p-4 flex items-start gap-3"
          role="alert"
        >
          <AlertCircle className="h-5 w-5 text-alert flex-shrink-0 mt-0.5" />
          <p className="text-sm text-alert">{error}</p>
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Main column */}
        <div className="lg:col-span-2 space-y-6">
          {/* The original invoice context — the correction's anchor */}
          <Card className="border-border bg-carbon rounded-sm">
            <CardHeader className="pb-3">
              <CardTitle className="font-display text-lg text-text-primary">
                Credit note against {original.document_number}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-text-muted">Original invoice</p>
                  <p className="font-mono text-text-primary">
                    {original.document_number}
                  </p>
                </div>
                <div>
                  <p className="text-text-muted">Invoice date</p>
                  <p className="text-text-primary">{original.issue_date}</p>
                </div>
                <div>
                  <p className="text-text-muted">Customer (locked)</p>
                  <p className="text-text-primary">
                    {original.contact.name}
                  </p>
                </div>
                <div>
                  <p className="text-text-muted">Invoice total (incl. GST)</p>
                  <p className="font-mono text-text-primary">
                    {original.currency}{" "}
                    {Number(original.total_incl).toLocaleString("en-SG", {
                      minimumFractionDigits: 2,
                      maximumFractionDigits: 2,
                    })}
                  </p>
                </div>
              </div>
              <p className="text-xs text-text-muted">
                The credit note corrects this invoice — the customer is the
                invoice&apos;s own (a credit note must reference the original
                tax invoice it corrects, with the same customer).
              </p>
            </CardContent>
          </Card>

          {/* Credit note details */}
          <Card className="border-border bg-carbon rounded-sm">
            <CardHeader className="pb-3">
              <CardTitle className="font-display text-lg text-text-primary">
                Credit Note Details
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <Input
                  label="Issue Date"
                  type="date"
                  {...methods.register("issue_date")}
                  error={methods.formState.errors.issue_date?.message}
                />
                <Input
                  label="Reference"
                  {...methods.register("reference")}
                  placeholder="Optional reference"
                />
              </div>
            </CardContent>
          </Card>

          {/* Line items — the invoice form's own money path */}
          <Card className="border-border bg-carbon rounded-sm">
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle className="font-display text-lg text-text-primary">
                Credit Lines
              </CardTitle>
              <div className="flex items-center gap-2">
                {canCopyOriginal && (
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={handleCopyOriginalLines}
                    disabled={hasCopied}
                    title={
                      hasCopied
                        ? "The original's lines are already copied — edit them below"
                        : `Pre-fill the editor with the lines of ${original.document_number}`
                    }
                    className="rounded-sm border-border text-text-secondary"
                  >
                    <Copy className="h-4 w-4 mr-2" />
                    Copy lines from {original.document_number}
                  </Button>
                )}
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={handleAddLine}
                  className="rounded-sm border-border text-text-secondary"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  Add Line
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <div
                className="grid grid-cols-12 gap-2 pb-2 border-b border-border text-xs font-medium text-text-secondary"
                aria-hidden="true"
              >
                <div className="col-span-1"></div>
                <div className="col-span-3">Description</div>
                <div className="col-span-1 text-right">Qty</div>
                <div className="col-span-2 text-right">Price</div>
                <div className="col-span-1 text-right">Disc%</div>
                <div className="col-span-1">Account</div>
                <div className="col-span-1">Tax</div>
                <div className="col-span-1 text-right">Total</div>
                <div className="col-span-1"></div>
              </div>

              <div>
                {fields.map((field, index) => (
                  <InvoiceLineRow
                    key={field.id}
                    index={index}
                    isGSTRegistered={currentOrg?.gst_registered ?? true}
                    onRemove={() => handleRemoveLine(index)}
                    accounts={accountOptions}
                    taxCodes={taxCodes}
                  />
                ))}
              </div>

              {methods.formState.errors.lines && (
                <p className="text-sm text-alert mt-2" role="alert">
                  {methods.formState.errors.lines.message}
                </p>
              )}
            </CardContent>
          </Card>

          {/* Notes */}
          <Card className="border-border bg-carbon rounded-sm">
            <CardHeader className="pb-3">
              <CardTitle className="font-display text-lg text-text-primary">
                Notes
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div>
                <label
                  htmlFor="credit-note-notes"
                  className="text-sm font-medium text-text-secondary mb-1.5 block"
                >
                  Notes
                </label>
                <textarea
                  id="credit-note-notes"
                  {...methods.register("notes")}
                  rows={3}
                  className="flex w-full rounded-sm border bg-surface px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent-primary/50 focus-visible:border-accent-primary disabled:opacity-50 disabled:cursor-not-allowed transition-colors resize-none border-border"
                  placeholder="Reason for the credit — shown on the credit note PDF…"
                />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Sidebar — the totals + the remaining creditable */}
        <div className="lg:col-span-1">
          <Card className="border-border bg-carbon rounded-sm sticky top-20">
            <CardHeader className="pb-3">
              <CardTitle className="font-display text-lg text-text-primary">
                Credit Total
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-sm text-text-secondary">Subtotal</span>
                <span className="text-sm font-mono tabular-nums text-text-primary">
                  {totals.display_subtotal}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-text-secondary">GST</span>
                <span className="text-sm font-mono tabular-nums text-accent-primary">
                  {totals.display_gst}
                </span>
              </div>
              <div className="border-t border-border" />
              <div className="flex justify-between items-center">
                <span className="text-base font-display font-medium text-text-primary">
                  Total
                </span>
                <span
                  className="text-xl font-mono tabular-nums slashed-zero font-bold text-accent-primary"
                  aria-live="polite"
                  aria-atomic="true"
                >
                  {totals.display_total}
                </span>
              </div>

              {/* The remaining creditable — the advisory mirror of the
                  backend's locked cumulative cap */}
              <div className="flex justify-between items-center border-t border-border pt-3">
                <span className="text-sm text-text-secondary">
                  Remaining creditable on {original.document_number}
                </span>
                <span className="text-sm font-mono tabular-nums text-text-primary">
                  {original.currency} {remainingDisplay}
                </span>
              </div>

              {exceedsRemaining && (
                <div
                  className="bg-alert/10 border border-alert rounded-sm p-3"
                  role="alert"
                >
                  <p className="text-sm text-alert">
                    The entered total ({totals.display_total}) exceeds the
                    remaining creditable ({remainingDisplay}) — the server
                    will refuse the credit. Reduce the lines or void an
                    existing credit note first.
                  </p>
                </div>
              )}

              <Button
                type="submit"
                className="w-full rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                disabled={isSubmitting}
                aria-busy={isSubmitting}
              >
                {isSubmitting ? (
                  <span className="flex items-center gap-2">
                    <span className="w-4 h-4 border-2 border-void/30 border-t-void rounded-full animate-spin" />
                    Processing…
                  </span>
                ) : (
                  "Issue credit note"
                )}
              </Button>

              <p className="text-xs text-text-muted">
                The credit note is created as a draft — approve it to post the
                reversing journal entry.
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </form>
    </FormProvider>
  );
}
