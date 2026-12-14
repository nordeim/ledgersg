import { z } from "zod";

/*
 * LEDGERSG DASHBOARD SCHEMA
 *
 * Purpose: Type-safe dashboard metrics with IRAS compliance context
 */

// GST Threshold Status
export const GST_THRESHOLD_STATUS = ["SAFE", "WARNING", "CRITICAL", "EXCEEDED"] as const;

// Compliance Alert Severity
export const ALERT_SEVERITY = ["LOW", "MEDIUM", "HIGH", "CRITICAL"] as const;

// Compliance Alert Schema
export const complianceAlertSchema = z.object({
  id: z.string().uuid(),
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
  invoices_peppol_pending: z.number(),

  // Period Info
  current_gst_period: gstPeriodSchema,

  // Last Updated
  last_updated: z.string(), // ISO timestamp
});

export type DashboardMetrics = z.infer<typeof dashboardMetricsSchema>;
