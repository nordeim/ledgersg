/**
 * P204 — the supply-class payload rows (TDD RED first).
 *
 * The P203 forward register's web-polish tail: the API carries the
 * supply_class flag since 3.99.10 (the backend create serializer's
 * ChoiceField, default STANDARD — any document type); the WEB now
 * threads it —
 *   - buildDocumentPayload carries the form's picked word (the
 *     SALES-side vocabulary: STANDARD / REMOTE_SERVICE / LVG — the
 *     imported words stay the purchase-side API's own channel);
 *   - buildCreditNotePayload INHERITS the original's class (the OVR
 *     netting correctness: a REMOTE_SERVICE correction must net the
 *     B2C slice, else the monitor inflates by the un-netted credit
 *     note — the same doctrine as the same-contact rule);
 *   - the quote→invoice conversion carries the quote's class (the
 *     backend rider — the class-loss fix).
 */

import { describe, it, expect } from "vitest";
import {
  buildDocumentPayload,
  buildCreditNotePayload,
} from "../invoice-submit";
import {
  createEmptyInvoice,
  invoiceSchema,
  type Invoice,
  type TaxCode,
} from "@/shared/schemas/invoice";

const TAX_CODE_MAP = new Map<TaxCode, string>([["SR", "sr-row-uuid"]]);

function readyInvoice(): Invoice {
  const invoice = createEmptyInvoice();
  invoice.issue_date = "2026-12-13";
  invoice.due_date = "2026-12-31";
  invoice.customer = {
    ...invoice.customer,
    name: "Acme Pte Ltd",
  };
  invoice.lines = [
    {
      // the line id is the schema's own uuid format (the parse rows
      // exercise the full invoiceSchema contract)
      id: crypto.randomUUID(),
      description: "Consulting",
      quantity: "10",
      unit_price: "100.00",
      discount_pct: "0",
      tax_code: "SR",
      is_bcrs_deposit: false,
      account_id: "acc-4000",
      line_subtotal: "1000.0000",
      gst_amount: "90.0000",
      line_total: "1090.0000",
    },
  ];
  return invoice;
}

describe("buildDocumentPayload — the supply class (P204)", () => {
  it("carries the picked class through the create contract", () => {
    const invoice = readyInvoice();
    invoice.supply_class = "REMOTE_SERVICE";

    const payload = buildDocumentPayload(invoice, "contact-1", TAX_CODE_MAP);

    expect(payload.supply_class).toBe("REMOTE_SERVICE");
  });

  it("defaults the ordinary supply to STANDARD", () => {
    const payload = buildDocumentPayload(readyInvoice(), "contact-1", TAX_CODE_MAP);

    expect(payload.supply_class).toBe("STANDARD");
  });

  it("keeps the default through the schema's parse (the form state's own gate)", () => {
    const invoice = readyInvoice();
    delete (invoice as Record<string, unknown>).supply_class;
    const parsed = invoiceSchema.parse(invoice);

    expect(parsed.supply_class).toBe("STANDARD");
  });

  it("accepts exactly the three sales-side words and refuses the imported words", () => {
    const invoice = readyInvoice();

    for (const word of ["STANDARD", "REMOTE_SERVICE", "LVG"] as const) {
      invoice.supply_class = word;
      expect(invoiceSchema.parse(invoice).supply_class).toBe(word);
    }

    invoice.supply_class = "IMPORTED_SERVICE" as Invoice["supply_class"];
    const result = invoiceSchema.safeParse(invoice);
    expect(result.success).toBe(false);
  });
});

describe("buildCreditNotePayload — the original's class inherits (P204)", () => {
  const original = {
    id: "orig-uuid",
    contact: { id: "contact-9" },
    supply_class: "REMOTE_SERVICE",
  };

  it("the correcting credit note carries the original's class", () => {
    const payload = buildCreditNotePayload(
      readyInvoice(),
      original,
      TAX_CODE_MAP
    );

    expect(payload.supply_class).toBe("REMOTE_SERVICE");
  });

  it("a legacy original with no class falls back to STANDARD", () => {
    const payload = buildCreditNotePayload(
      readyInvoice(),
      { id: "orig-uuid", contact: { id: "contact-9" }, supply_class: null },
      TAX_CODE_MAP
    );

    expect(payload.supply_class).toBe("STANDARD");
  });
});
