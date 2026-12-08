import { z } from "zod";

// P21/FE-M3: the shared local-today helper (was the UTC day).

/**
 * LEDGERSG PAYMENT SCHEMA
 *
 * IRAS Compliance: Payment tracking for Singapore businesses
 * Financial Precision: 4 decimal places (internal), 6dp for exchange rates
 *
 * Backend Reference: apps/backend/apps/banking/serializers/payment.py
 */

// Payment Types
export const PAYMENT_TYPES = ["RECEIVED", "MADE"] as const;

// Payment Methods (shared with Bank Account)
export const PAYMENT_METHODS = [
  "BANK_TRANSFER",
  "CHEQUE",
  "CASH",
  "PAYNOW",
  "CREDIT_CARD",
  "GIRO",
  "OTHER",
] as const;

/**
 * Payment Schema (Read - from API)
 *
 * Matches PaymentSerializer from backend
 */
export const paymentSchema = z.object({
  id: z.string().uuid(),
  org: z.string().uuid(),
  payment_type: z.enum(PAYMENT_TYPES),
  payment_number: z.string().min(1).max(50),
  payment_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  contact: z.string().uuid(),
  contact_name: z.string().optional(),
  bank_account: z.string().uuid(),
  bank_account_name: z.string().optional(),
  currency: z.string().length(3).toUpperCase(),
  exchange_rate: z.string().regex(/^\d+\.\d{6}$/), // 6dp for FX
  amount: z.string().regex(/^\d+\.\d{4}$/), // 4dp
  base_amount: z.string().regex(/^\d+\.\d{4}$/),
  fx_gain_loss: z.string().regex(/^\d+\.\d{4}$/),
  payment_method: z.enum(PAYMENT_METHODS),
  payment_method_display: z.string().optional(),
  payment_reference: z.string().max(100).optional().nullable(),
  journal_entry: z.string().uuid().optional().nullable(),
  is_reconciled: z.boolean(),
  is_voided: z.boolean(),
  notes: z.string().optional().nullable(),
  created_at: z.string(),
  updated_at: z.string(),
});

/**
 * Payment Receive Input Schema (Write - to API)
 *
 * Matches PaymentReceiveSerializer from backend
 * Used for receiving payments from customers
 */
export const paymentReceiveInputSchema = z
  .object({
    contact_id: z.string().uuid({ message: "Contact ID must be a valid UUID" }),
    bank_account_id: z.string().uuid({ message: "Bank account ID must be a valid UUID" }),
    payment_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, {
      message: "Payment date must be in YYYY-MM-DD format",
    }),
    amount: z.string().regex(/^\d*\.?\d{0,4}$/, "Invalid amount format").refine((val) => {
      const num = parseFloat(val);
      return num > 0;
    }, "Amount must be greater than 0"),
    currency: z.string().length(3).toUpperCase().default("SGD"),
    exchange_rate: z.string().regex(/^\d*\.?\d{0,6}$/, "Invalid exchange rate format").default("1.000000"),
    payment_method: z.enum(PAYMENT_METHODS),
    payment_reference: z.string().max(100).optional(),
    notes: z.string().optional(),
    allocations: z
      .array(
        z.object({
          document_id: z.string().uuid(),
          allocated_amount: z.string().regex(/^\d*\.?\d{0,4}$/),
        })
      )
      .optional(),
    // P134 (audit 1's F-01 option (2)): the explicit acknowledgement for
    // a crossing that moves a supply's tax point into an
    // already-FILED/AMENDED GST period — absent/false makes the crossing
    // allocation answer the typed 409 refusal (the forms render the
    // confirm dialog from the refusal's details); true retries with the
    // move + the warning + the acknowledged audit marker. Additive: the
    // no-flag payload behaves as today until a crossing fires.
    acknowledge_filed_period: z.boolean().optional(),
  })
  .refine(
    (data) => {
      if (!data.allocations || data.allocations.length === 0) return true;
      const totalAllocated = data.allocations.reduce((sum, alloc) => {
        return sum + parseFloat(alloc.allocated_amount);
      }, 0);
      const paymentAmount = parseFloat(data.amount);
      return totalAllocated <= paymentAmount;
    },
    {
      message: "Total allocations cannot exceed payment amount",
      path: ["allocations"],
    }
  );

/**
 * Payment Make Input Schema (Write - to API)
 *
 * Matches PaymentMakeSerializer from backend
 * Used for making payments to suppliers
 */
export const paymentMakeInputSchema = z
  .object({
    contact_id: z.string().uuid({ message: "Contact ID must be a valid UUID" }),
    bank_account_id: z.string().uuid({ message: "Bank account ID must be a valid UUID" }),
    payment_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, {
      message: "Payment date must be in YYYY-MM-DD format",
    }),
    amount: z.string().regex(/^\d*\.?\d{0,4}$/, "Invalid amount format").refine((val) => {
      const num = parseFloat(val);
      return num > 0;
    }, "Amount must be greater than 0"),
    currency: z.string().length(3).toUpperCase().default("SGD"),
    exchange_rate: z.string().regex(/^\d*\.?\d{0,6}$/, "Invalid exchange rate format").default("1.000000"),
    payment_method: z.enum(PAYMENT_METHODS),
    payment_reference: z.string().max(100).optional(),
    notes: z.string().optional(),
    allocations: z
      .array(
        z.object({
          document_id: z.string().uuid(),
          allocated_amount: z.string().regex(/^\d*\.?\d{0,4}$/),
        })
      )
      .optional(),
    // P134 (audit 1's F-01 option (2)): the explicit acknowledgement for
    // a crossing that moves a supply's tax point into an
    // already-FILED/AMENDED GST period — absent/false makes the crossing
    // allocation answer the typed 409 refusal (the forms render the
    // confirm dialog from the refusal's details); true retries with the
    // move + the warning + the acknowledged audit marker. Additive: the
    // no-flag payload behaves as today until a crossing fires.
    acknowledge_filed_period: z.boolean().optional(),
  })
  .refine(
    (data) => {
      if (!data.allocations || data.allocations.length === 0) return true;
      const totalAllocated = data.allocations.reduce((sum, alloc) => {
        return sum + parseFloat(alloc.allocated_amount);
      }, 0);
      const paymentAmount = parseFloat(data.amount);
      return totalAllocated <= paymentAmount;
    },
    {
      message: "Total allocations cannot exceed payment amount",
      path: ["allocations"],
    }
  );

/**
 * Payment Allocation Input Schema
 *
 * Matches PaymentAllocationInputSerializer from backend
 */
export const paymentAllocationInputSchema = z.object({
  document_id: z.string().uuid({ message: "Document ID must be a valid UUID" }),
  allocated_amount: z
    .string()
    .regex(/^\d*\.?\d{0,4}$/, "Invalid amount format")
    .refine((val) => {
      const num = parseFloat(val);
      return num > 0;
    }, "Allocated amount must be greater than 0"),
});

/**
 * Payment Void Input Schema
 *
 * Matches PaymentVoidSerializer from backend
 */
export const paymentVoidInputSchema = z.object({
  reason: z.string().min(1).max(500),
});

/**
 * P130/audit-1 F-01: the allocation response's TYPED warning — when the
 * earlier-of rule moves a document's tax point into an already-FILED
 * GST period, the allocate response carries the disclosure here (the
 * additive ``warnings`` array; the backend reference is
 * apps/banking/services/payment_service.py — the logging-only era
 * closed).
 */
export const taxPointFiledPeriodWarningSchema = z.object({
  code: z.literal("tax_point_crosses_filed_return"),
  message: z.string(),
  document_id: z.string().uuid(),
  document_number: z.string(),
  tax_point_moved_to: z.string(),
  filed_period: z.object({
    period_start: z.string(),
    period_end: z.string(),
    status: z.string(),
    return_type: z.string(),
  }),
});

/** The POST /payments/{id}/allocate/ payload: the payment plus the
 * optional typed warnings (present only on a filed-period crossing). */
export type PaymentAllocateResponse = Payment & {
  warnings?: z.infer<typeof taxPointFiledPeriodWarningSchema>[];
};
/**
 * P134 (audit 1's F-01 option (2)): the typed 409 refusal's details —
 * the refusal IS the disclosure (the same filed-period payload the
 * warning carries). The forms parse the ApiError's details with this
 * to render the confirm dialog straight from the 409 body.
 */
export const taxPointFiledPeriodAckDetailsSchema = z.object({
  document_id: z.string().uuid(),
  document_number: z.string(),
  tax_point_moved_to: z.string(),
  filed_period: z.object({
    period_start: z.string(),
    period_end: z.string(),
    status: z.string(),
    return_type: z.string(),
  }),
});

/** The typed refusal code the backend answers on the unacknowledged
 * crossing (common/exceptions.py::TaxPointFiledPeriodAckRequired). */
export const TAX_POINT_FILED_PERIOD_ACK_REQUIRED_CODE =
  "tax_point_filed_period_ack_required" as const;

export type TaxPointFiledPeriodAckDetails = z.infer<
  typeof taxPointFiledPeriodAckDetailsSchema
>;


// Export types
export type Payment = z.infer<typeof paymentSchema>;
export type PaymentReceiveInput = z.infer<typeof paymentReceiveInputSchema>;
export type PaymentMakeInput = z.infer<typeof paymentMakeInputSchema>;

/**
 * Payment Allocation Schema (Read — the detail endpoint's ad-hoc key).
 *
 * Matches PaymentAllocationSerializer from backend
 * (apps/backend/apps/banking/serializers/allocation.py) — the payload
 * GET /payments/{id}/ returns under `allocations`.
 */
export const paymentAllocationSchema = z.object({
  id: z.string().uuid(),
  payment: z.string().uuid(),
  document: z.string().uuid(),
  document_number: z.string(),
  document_total: z.string(),
  allocated_amount: z.string(),
  base_allocated_amount: z.string(),
  created_at: z.string(),
});

/** The GET payment-detail payload: the payment plus its allocations. */
export type PaymentDetail = Payment & {
  allocations: z.infer<typeof paymentAllocationSchema>[];
};

/** P9/B-3b: one allocation row — the backend's inline contract
 * (PaymentAllocationInputSerializer: document_id + allocated_amount). */
export interface PaymentAllocationEntry {
  document_id: string;
  allocated_amount: string;
}
export type PaymentVoidInput = z.infer<typeof paymentVoidInputSchema>;
