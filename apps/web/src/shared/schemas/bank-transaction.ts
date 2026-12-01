import { z } from "zod";

/**
 * LEDGERSG BANK TRANSACTION SCHEMA
 *
 * IRAS Compliance: Bank transaction tracking for reconciliation
 * Financial Precision: 4 decimal places (internal)
 *
 * Backend Reference: apps/backend/apps/banking/serializers/bank_transaction.py
 */

// Import Sources
export const IMPORT_SOURCES = ["CSV", "OFX", "MT940", "API"] as const;

/**
 * Bank Transaction Schema (Read - from API)
 *
 * Matches BankTransactionSerializer from backend
 */
export const bankTransactionSchema = z.object({
  id: z.string().uuid(),
  org: z.string().uuid(),
  bank_account: z.string().uuid(),
  bank_account_name: z.string().optional(),
  transaction_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  value_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).optional().nullable(),
  description: z.string().min(1).max(500),
  reference: z.string().max(100).optional().nullable(),
  amount: z.string().regex(/^\d+\.\d{4}$/), // 4dp internal precision
  running_balance: z.string().regex(/^\d+\.\d{4}$/).optional().nullable(),
  is_reconciled: z.boolean(),
  reconciled_at: z.string().optional().nullable(),
  matched_payment: z.string().uuid().optional().nullable(),
  import_source: z.enum(IMPORT_SOURCES),
  external_id: z.string().max(100).optional().nullable(),
  created_at: z.string(),
  updated_at: z.string(),
});


// Export types
export type BankTransaction = z.infer<typeof bankTransactionSchema>;
