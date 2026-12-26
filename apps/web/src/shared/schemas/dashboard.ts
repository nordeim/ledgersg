import { z } from "zod";

/*
 * LEDGERSG DASHBOARD SCHEMA
 *
 * Purpose: Type-safe dashboard metrics with IRAS compliance context
 */

// GST Threshold Status — P274 (R1-UI-02/R4-UI-02/R6-M08/R7-L01/R8-L01):
// the UNAVAILABLE member the backend's degraded shape already emits
// (the pre-P274 schema could not parse the honest failure payload)
export const GST_THRESHOLD_STATUS = ["SAFE", "WARNING", "CRITICAL", "EXCEEDED", "UNAVAILABLE"] as const;

// Compliance Alert Severity
export const ALERT_SEVERITY = ["LOW", "MEDIUM", "HIGH", "CRITICAL"] as const;

// Compliance Alert Schema — P274: the id is the backend's own
// `overdue_{org}` / `gst_filing_{org}` / `gst_filing_overdue_{return}`
// shape, never a UUID
export const complianceAlertSchema = z.object({
  id: z.string(),
  severity: z.enum(ALERT_SEVERITY),
  title: z.string(),
  message: z.string(),
  action_required: z.string(),
  deadline: z.string().optional(), // ISO date
  dismissed: z.boolean().default(false),
});

// GST Period Schema
export const gstPeriodSchema = z.object({
  start_date: z.string(),
  end_date: z.string(),
  filing_due_date: z.string(),
  days_remaining: z.number(),
});

// Dashboard Metrics Schema
export const dashboardMetricsSchema = z.object({
  // Financial Metrics
  gst_payable: z.string(), // 4dp internal
  gst_payable_display: z.string(), // 2dp display
  // P286/E1 (report 5's L-03): the UNFILED liability sibling — the sum
  // of box18 over COMPUTED/REVIEWED returns (the current-period Box 8
  // stays the card's own value; this line answers the audit's exhibit:
  // a dashboard reading 0.00 while an unfiled computed return accrues
  // penalties)
  unfiled_gst_liability: z.string(), // 4dp internal
  unfiled_gst_liability_display: z.string(), // 2dp display
  outstanding_receivables: z.string(),
  outstanding_payables: z.string(),
  revenue_mtd: z.string(),
  revenue_ytd: z.string(),
  cash_on_hand: z.string(),

  // GST Threshold Monitoring (IRAS Compliance)
  gst_threshold_status: z.enum(GST_THRESHOLD_STATUS),
  gst_threshold_utilization: z.number(), // 0-100 percentage
  current_turnover: z.string(), // Current rolling 12-month taxable turnover (P209/R9-L8 — the pre-P209 gst_threshold_amount misnomer renamed)
  gst_threshold_limit: z.string(), // S$1,000,000

  // Compliance Alerts
  compliance_alerts: z.array(complianceAlertSchema),

  // Invoice Statistics
  invoices_pending: z.number(),
  invoices_overdue: z.number(),
  // P310 (Wave D2, the audits' M-03/M-02 row): the payables twin —
  // the bills' own overdue count beside the receivables figure.
  bills_overdue: z.number(),
  invoices_peppol_pending: z.number(),

  // Period Info
  current_gst_period: gstPeriodSchema,

  // Last Updated
  last_updated: z.string(), // ISO timestamp

  // P274: the backend's honest health keys (present since P263 —
  // the schema never carried them; a degraded dashboard parsed as
  // a healthy zero)
  dashboard_state: z.enum(["ok", "degraded", "empty"]).optional(),
  gst_threshold_basis: z.string().optional(),
  degraded_reason: z.string().optional().nullable(),
});

export type DashboardMetrics = z.infer<typeof dashboardMetricsSchema>;
