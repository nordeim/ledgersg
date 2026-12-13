/**
 * Invoice Submission Adapter (P3/D-1)
 *
 * Pure mapping from the invoice form state to the backend create
 * contracts — no React, fully unit-testable:
 *
 *   POST /api/v1/{org}/invoicing/contacts/
 *     { contact_type: "CUSTOMER", name, email, uen, address_line_1,
 *       is_customer: true }
 *
 *   POST /api/v1/{org}/invoicing/documents/
 *     { document_type: "SALES_INVOICE", contact_id, issue_date, due_date,
 *       reference, notes, lines: [{ account_id, description, quantity,
 *       unit_price, discount_pct, tax_code_id, is_bcrs_deposit }] }
 *
 * Contract notes (validated against apps/invoicing/serializers.py:164 and
 * document_service._add_lines):
 *   - the backend `core.document_sequence` owns document numbering — the
 *     form's local `invoice_number` is a display/reference value only and
 *     is intentionally NOT sent
 *   - computed client preview fields (line_subtotal/gst_amount/line_total,
 *     line id) are dropped; the server recalculates authoritatively
 *   - `discount_pct` is applied server-side since the P3/H-03 remediation
 */

import { Decimal } from "decimal.js";

import type { Invoice, InvoiceInput } from "@/shared/schemas/invoice";
import type { TaxCode } from "@/shared/schemas/invoice";

export interface ContactPayload {
  contact_type: "CUSTOMER";
  name: string;
  email?: string;
  uen?: string;
  address_line_1?: string;
  is_customer: boolean;
}

export interface DocumentLinePayload {
  account_id: string;
  description: string;
  quantity: string;
  unit_price: string;
  discount_pct: string;
  tax_code_id: string;
  is_bcrs_deposit: boolean;
}

export interface DocumentPayload {
  document_type: "SALES_INVOICE" | "SALES_QUOTE";
  contact_id: string;
  issue_date: string;
  due_date: string;
  reference?: string;
  notes?: string;
  lines: DocumentLinePayload[];
  /** P204: the picked supply class (the 3.99.10 create contract's
   * ChoiceField — the sales-side words only; STANDARD = the ordinary
   * supply, the backend's own default). */
  supply_class: string;
}

export function buildContactPayload(invoice: Invoice): ContactPayload {
  const customer = invoice.customer;
  return {
    contact_type: "CUSTOMER",
    name: customer.name,
    email: customer.email || undefined,
    uen: customer.uen || undefined,
    address_line_1: customer.address || undefined,
    is_customer: true,
  };
}

export function buildDocumentPayload(
  invoice: Invoice,
  contactId: string,
  taxCodeIdByCode: ReadonlyMap<TaxCode, string>,
  documentType: DocumentPayload["document_type"] = "SALES_INVOICE"
): DocumentPayload {
  return {
    document_type: documentType,
    contact_id: contactId,
    issue_date: invoice.issue_date,
    due_date: invoice.due_date,
    reference: invoice.reference || undefined,
    notes: invoice.notes || undefined,
    // P204: the picked supply class threads through the create
    // contract (the schema's own default keeps it STANDARD)
    supply_class: invoice.supply_class,
    lines: invoice.lines.map((line) => ({
      account_id: line.account_id,
      description: line.description,
      quantity: line.quantity,
      unit_price: line.unit_price,
      discount_pct: line.discount_pct,
      tax_code_id: taxCodeIdByCode.get(line.tax_code) ?? "",
      is_bcrs_deposit: line.is_bcrs_deposit,
    })),
  };
}

/**
 * P45/FE-P45-M1: the credit-note create contract — a credit note is the
 * correction of a SPECIFIC original tax invoice (the P14/H-4 rules:
 * the contact must match the original's, the reference is required),
 * so the payload derives its identity from the original rather than a
 * picked contact. No `due_date` — the service derives it from the
 * contact's payment terms; the numbering stays the backend's.
 * P204: the original's supply class INHERITS — the OVR netting
 * correctness (a REMOTE_SERVICE correction must net the B2C slice,
 * else the monitor inflates by the un-netted credit note; the
 * backend's CREDIT_NOTE sign nets negative only for flagged rows —
 * the same doctrine as the same-contact rule).
 */
export interface CreditNotePayload {
  document_type: "SALES_CREDIT_NOTE";
  contact_id: string;
  related_document_id: string;
  issue_date: string;
  reference?: string;
  notes?: string;
  lines: DocumentLinePayload[];
  /** P204: the ORIGINAL's class (the correction inherits what it
   * corrects; a legacy original with no class falls back STANDARD). */
  supply_class: string;
}

/**
 * Build the credit-note create payload from the form state + the
 * original invoice it corrects. The contact is the ORIGINAL's contact
 * (locked — the same-contact rule makes any other choice a guaranteed
 * 400), and `related_document_id` is the original's id.
 */
export function buildCreditNotePayload(
  invoice: Invoice,
  original: { id: string; contact: { id: string }; supply_class?: string | null },
  taxCodeIdByCode: ReadonlyMap<TaxCode, string>
): CreditNotePayload {
  return {
    document_type: "SALES_CREDIT_NOTE",
    contact_id: original.contact.id,
    related_document_id: original.id,
    issue_date: invoice.issue_date,
    reference: invoice.reference || undefined,
    notes: invoice.notes || undefined,
    // P204: the original's class inherits (the OVR netting rule); a
    // legacy original with no class falls back the backend's default
    supply_class: original.supply_class ?? "STANDARD",
    lines: invoice.lines.map((line) => ({
      account_id: line.account_id,
      description: line.description,
      quantity: line.quantity,
      unit_price: line.unit_price,
      discount_pct: line.discount_pct,
      tax_code_id: taxCodeIdByCode.get(line.tax_code) ?? "",
      is_bcrs_deposit: line.is_bcrs_deposit,
    })),
  };
}

/**
 * The remaining creditable against an original invoice — the client-side
 * mirror of the backend's cumulative cap (P14/H-4 + P18/BE-M2/M6): the
 * original's total (incl. GST) minus the sum of the NON-VOID existing
 * credit notes' totals (incl. GST). The display is advisory — the
 * backend holds the row lock and stays the authority; this number can
 * race a concurrent credit note.
 */
export function remainingCreditable(
  originalTotalIncl: string,
  existingCns: ReadonlyArray<{ status?: string; total_incl: string }>
): string {
  let credited = new Decimal("0");
  for (const cn of existingCns) {
    if (cn.status === "VOID") continue;
    credited = credited.plus(new Decimal(cn.total_incl || "0"));
  }
  return new Decimal(originalTotalIncl || "0")
    .minus(credited)
    .toDecimalPlaces(4)
    .toFixed(4);
}

/** The shape of an original-invoice detail line the pre-copy reads (the
 * structural subset of InvoiceDetailLine — pure data, no hooks import). */
export interface OriginalLineSource {
  description: string;
  quantity: string;
  unit_price: string;
  discount_pct: string;
  account_id: string;
  tax_code_code: string | null;
  is_bcrs_deposit: boolean;
}

/**
 * P46/FE-P46-M2: the credit-line pre-copy — map the ORIGINAL invoice's
 * detail lines to the form's line model so a correction starts from what
 * was invoiced instead of retyping it (the P45 register's own "suggested
 * next"; shipped as an OPT-IN button — the empty start stays the default).
 *
 * Mapping contract:
 *   - the money/quantity/discount values COPY through Decimal.toString()
 *     (trailing zeros trimmed): the detail's 4-decimal strings would
 *     VIOLATE the form schema's regexes (quantity/discount allow at most
 *     2 decimals) — "1.0000" copies as "1", "500.0000" as "500";
 *   - the tax code comes from the detail's `tax_code_code` — this
 *     system's own create contract requires a tax_code_id per line, so a
 *     real code is always present; a null code (foreign/legacy data)
 *     falls back to the schema's own default ("SR" — the same default a
 *     fresh blank line gets), and the live preview recomputes so the
 *     user SEES the resulting total immediately;
 *   - the computed preview fields are zeroed — the GST engine owns the
 *     live math on render, never the copy;
 *   - every row gets a FRESH id (the form's keying; the original's line
 *     ids belong to the original's rows).
 */
export function copyOriginalLines(
  original: { lines: ReadonlyArray<OriginalLineSource> }
): InvoiceInput["lines"] {
  return original.lines.map((line) => ({
    id: crypto.randomUUID(),
    description: line.description,
    quantity: new Decimal(line.quantity || "0").toString(),
    unit_price: new Decimal(line.unit_price || "0").toString(),
    discount_pct: new Decimal(line.discount_pct || "0").toString(),
    tax_code: (line.tax_code_code ?? "SR") as InvoiceInput["lines"][number]["tax_code"],
    is_bcrs_deposit: line.is_bcrs_deposit,
    account_id: line.account_id,
    line_subtotal: "0.00",
    gst_amount: "0.00",
    line_total: "0.00",
  }));
}

/**
 * Pre-flight validation for the pieces the backend contract requires that
 * the form schema alone does not enforce (posting account per line,
 * server-resolved tax-code row per line, customer). Returns a list of
 * human-readable problems; empty list = ready to submit.
 *
 * P10/H-1: `requireCustomerName` is false when the form is picking an
 * EXISTING contact (the name lives on the picked row, not the form state);
 * the caller checks the picked id separately.
 */
export function validateSubmissionReadiness(
  invoice: Invoice,
  taxCodeIdByCode: ReadonlyMap<TaxCode, string>,
  options: { requireCustomerName?: boolean } = {}
): string[] {
  const { requireCustomerName = true } = options;
  const problems: string[] = [];

  if (requireCustomerName && !invoice.customer.name.trim()) {
    problems.push("Customer name is required.");
  }

  invoice.lines.forEach((line, i) => {
    const lineNumber = i + 1;
    if (!line.account_id) {
      problems.push(`Line ${lineNumber} has no posting account selected.`);
    }
    if (!taxCodeIdByCode.get(line.tax_code)) {
      problems.push(
        `Line ${lineNumber} tax code ${line.tax_code} could not be resolved to ` +
          `a rate row in force on ${invoice.issue_date}.`
      );
    }
  });

  return problems;
}
