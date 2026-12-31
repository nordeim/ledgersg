"use client";

import * as React from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  AlertTriangle,
  FileText,
  Calendar,
  Loader2,
} from "lucide-react";
import Link from "next/link";
import { cn } from "@/lib/utils";
import { DashboardActions } from "./dashboard-actions";
import { GSTChartWrapper } from "./gst-chart-wrapper";
import { InvitationsCard } from "./components/invitations-card";
import { useAuth } from "@/providers/auth-provider";
import { useDashboardMetrics } from "@/hooks/use-dashboard";

export function DashboardClient() {
  const { currentOrg, isLoading: authLoading } = useAuth();

  const orgId = currentOrg?.id;

  // P16/FE-H1: consume the shared hook — its query key is
  // [orgId, "dashboard", "metrics"], the orgId-first convention every
  // mutation's invalidation uses. The pre-P16 inline query keyed
  // ["dashboard", orgId], which TanStack prefix-matching NEVER matched —
  // all 10 mutation→dashboard invalidations were silent no-ops and the
  // compliance landing page served stale figures.
  const { data, isLoading, error, refetch } = useDashboardMetrics(orgId ?? "");

  // P274 (R1-UI-02's UI half): a DEGRADED/UNAVAILABLE backend state
  // renders its own banner with a retry — never zero-shaped figures
  // that read as a healthy nil position.
  const degraded =
    data?.dashboard_state === "degraded" ||
    data?.gst_threshold_status === "UNAVAILABLE";

  if (authLoading) {
    return (
      /* P20/FE-L3: a live region — the bare spinner was silent to screen
         readers (WCAG 4.1.3 status messages); carry a text equivalent. */
      <div
        role="status"
        aria-live="polite"
        className="flex items-center justify-center gap-3 h-[60vh]"
      >
        <Loader2 className="h-8 w-8 animate-spin text-accent-primary" aria-hidden />
        <span className="sr-only">Loading dashboard…</span>
      </div>
    );
  }

  if (!orgId) {
    return (
      <div className="space-y-6">
        {/* P88/T4: a pending-only member lands here — their invitation
            arrives on this org-less branch (accepting makes the org
            appear in the switcher). */}
        <InvitationsCard />
        <div className="flex items-center justify-center h-[60vh]">
          <div className="text-center">
            <AlertTriangle className="h-12 w-12 text-warning mx-auto mb-4" />
            <h2 className="text-xl font-semibold text-text-primary mb-2">
              No Organisation Selected
            </h2>
            <p className="text-text-secondary mb-6">
              You don&apos;t have any organisations yet. Create one to get started.
            </p>
            <Link
              href="/settings/organisations/new"
              className="inline-flex items-center px-6 py-3 bg-accent-primary text-void rounded-sm hover:bg-accent-primary-dim transition-colors font-medium"
            >
              Create Organisation
            </Link>
          </div>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div
        role="status"
        aria-live="polite"
        className="flex items-center justify-center gap-3 h-[60vh]"
      >
        <Loader2 className="h-8 w-8 animate-spin text-accent-primary" aria-hidden />
        <span className="sr-only">Loading dashboard metrics…</span>
      </div>
    );
  }

  // P274 (the degraded-state banner): a DEGRADED/UNAVAILABLE backend
  // state renders its own alert with a retry — never zero-shaped
  // figures that read as a healthy nil position. The banner is a
  // const rendered inside the main JSX (the pre-fix shape was a
  // non-JSX expression statement — unrendered AND a lint warning).
  const degradedBanner = degraded && data ? (
    <div className="mb-6 rounded-md border border-amber-500/40 bg-amber-500/5 p-4" role="alert">
      <p className="text-sm font-semibold text-amber-700">
        Dashboard data is currently unavailable
      </p>
      <p className="mt-1 text-xs text-amber-700/80">
        {data.degraded_reason ??
          "The dashboard computation failed — the figures below are placeholders, not a healthy zero."}
      </p>
      <button
        type="button"
        onClick={() => refetch()}
        className="mt-2 rounded-md border border-amber-500/40 px-3 py-1 text-xs font-medium text-amber-700 hover:bg-amber-500/10"
      >
        Retry
      </button>
    </div>
  ) : null;

  if (error) {
    return (
      <div className="flex items-center justify-center h-[60vh]">
        <div className="text-center">
          <AlertTriangle className="h-12 w-12 text-alert mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-text-primary mb-2">
            Failed to load dashboard
          </h2>
          <p className="text-text-secondary">Please try refreshing the page</p>
        </div>
      </div>
    );
  }

  if (!data) {
    return null;
  }

  return (
    <div className="space-y-6">
      {degradedBanner}
      {/* P88/T4: an already-orged user may still have pending invites
          elsewhere — the card is silent when there are none. */}
      <InvitationsCard />

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-text-primary">
            Command Center
          </h1>
          <p className="text-sm text-text-secondary mt-1">
            Real-time compliance and financial overview
          </p>
        </div>
        <DashboardActions />
      </div>

      {/* Compliance Alerts */}
      {/* P337 (verified at 375×667 and 768×1024): the card was one
          non-wrapping row — icon, a `flex-1` text block (flex-basis 0)
          and the action. When the action's natural width met the row, the
          zero-basis text block was squeezed to a 0px box and its words
          painted one per line UNDER the action (measured live: text box
          width 0 on every card at 375 and on the GST card at 768). The
          contract: below sm the card is a COLUMN (the text container,
          then the action shrink-wrapped under it); from sm up the row
          returns unchanged on the desktop — and the text container now
          holds a minimum share of the row (`sm:min-w-48`), so a wide
          action wraps in ITS column instead of collapsing the text. The
          icon stays beside the text at every width (inside the text
          container); `min-w-0` + `wrap-break-word` let a long token wrap
          rather than overflow. Colours stay on the theme tokens. */}
      {data.compliance_alerts.length > 0 && (
        <div className="space-y-2">
          {data.compliance_alerts.map((alert) => (
            <div
              key={alert.id}
              data-testid="compliance-alert-card"
              className={cn(
                "flex flex-col gap-3 p-3 rounded-sm border sm:flex-row sm:items-center",
                alert.severity === "CRITICAL" && "bg-alert/10 border-alert",
                alert.severity === "HIGH" && "bg-warning/10 border-warning",
                alert.severity === "MEDIUM" && "bg-accent-secondary/10 border-accent-secondary",
                alert.severity === "LOW" && "bg-surface border-border"
              )}
            >
              <div className="flex min-w-0 flex-1 items-start gap-3 sm:min-w-48 sm:items-center">
                <AlertTriangle
                  className={cn(
                    "h-5 w-5 flex-shrink-0",
                    alert.severity === "CRITICAL" && "text-alert",
                    alert.severity === "HIGH" && "text-warning",
                    alert.severity === "MEDIUM" && "text-accent-secondary",
                    alert.severity === "LOW" && "text-text-muted"
                  )}
                />
                <div className="min-w-0 flex-1">
                  <p className="wrap-break-word text-sm font-medium text-text-primary">
                    {alert.title}
                  </p>
                  <p className="wrap-break-word text-xs text-text-secondary">{alert.message}</p>
                </div>
              </div>
              <Link
                href="/reports"
                className="min-w-0 self-start rounded-sm border border-border bg-surface px-3 py-1.5 text-xs font-medium text-text-secondary transition-colors hover:bg-carbon hover:text-text-primary sm:self-auto"
              >
                {alert.action_required}
              </Link>
            </div>
          ))}
        </div>
      )}

      {/* Metrics Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {/* GST Payable - Dominant Card */}
        <Card className="border-border bg-carbon rounded-sm md:col-span-2 lg:col-span-2">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div>
                <CardTitle className="font-display text-lg text-text-primary">
                  GST Payable
                </CardTitle>
                <CardDescription>Current period liability (Box 8)</CardDescription>
              </div>
              <Badge
                variant="outline"
                className="border-accent-primary text-accent-primary rounded-sm"
              >
                Box 8
              </Badge>
            </div>
          </CardHeader>
          <CardContent>
            <div className="flex items-baseline gap-2">
              <span className="text-5xl font-mono font-bold text-accent-primary tabular-nums slashed-zero">
                {data.gst_payable_display}
              </span>
              <span className="text-sm text-text-secondary">SGD</span>
            </div>
            {/* P286/E1 (report 5's L-03): the UNFILED liability sibling —
            the card's own value is the CURRENT period's Box 8 (the
            subtitle's basis); this line answers the audit's exhibit
            (a dashboard reading 0.00 while a computed, overdue return
            carried 117.00). The raw 4dp value is parsed (the P11/M-7
            NaN lesson — never parseFloat the display string).
            P287/B2+B3: the basis is PRIOR-period F5/F8 only — the F7
            correction's full-period box18 never masquerades, and the
            current period's own preview stays the card's Box 8 story
            (the copy says "prior"). */}
            {parseFloat(data.unfiled_gst_liability ?? "0") > 0 ? (
              <p
                className="mt-2 text-xs text-amber-600 dark:text-amber-400"
                data-testid="unfiled-gst-liability"
              >
                Unfiled prior returns owed:{" "}
                <span className="font-semibold">
                  {data.unfiled_gst_liability_display}
                </span>
              </p>
            ) : null}
            {/* GST F5 Breakdown Chart */}
            <div className="mt-6 pt-6 border-t border-border">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-text-primary">
                  GST F5 Breakdown
                </h3>
                <Link
                  href="/reports"
                  className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-medium rounded-sm border border-border bg-surface text-text-secondary hover:text-text-primary hover:bg-carbon transition-colors"
                >
                  <FileText className="h-3 w-3" />
                  File F5
                </Link>
              </div>
              {/* P11/M-7: the RAW numeric value — the chart's parseFloat on
              the display string ("SGD 318.00") was NaN, so every real Net
              GST rendered as 0. */}
              <GSTChartWrapper gstPayable={data.gst_payable} />
            </div>
          </CardContent>
        </Card>

        {/* Outstanding Receivables */}
        <Card className="border-border bg-carbon rounded-sm">
          <CardHeader className="pb-3">
            <CardTitle className="font-display text-sm text-text-secondary">
              Outstanding Receivables
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-mono font-bold text-text-primary tabular-nums slashed-zero">
              {data.outstanding_receivables}
            </div>
            <div className="mt-2 flex items-center gap-2 text-sm">
              <FileText className="h-4 w-4 text-accent-secondary" />
              <span className="text-text-secondary">
                {data.invoices_pending} pending
              </span>
            </div>
            {data.invoices_overdue > 0 && (
              <div className="mt-2 text-xs text-alert">
                {data.invoices_overdue} invoices overdue
              </div>
            )}
          </CardContent>
        </Card>

        {/* Cash on Hand */}
        <Card className="border-border bg-carbon rounded-sm">
          <CardHeader className="pb-3">
            <CardTitle className="font-display text-sm text-text-secondary">
              Cash on Hand
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-mono font-bold text-text-primary tabular-nums slashed-zero">
              {data.cash_on_hand}
            </div>
          </CardContent>
        </Card>

        {/* Revenue MTD */}
        <Card className="border-border bg-carbon rounded-sm">
          <CardHeader className="pb-3">
            <CardTitle className="font-display text-sm text-text-secondary">
              Revenue (MTD)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-mono font-bold text-text-primary tabular-nums slashed-zero">
              {data.revenue_mtd}
            </div>
          </CardContent>
        </Card>

        {/* Rolling 12-month sales (P277 Wave B, report 7's LSG27-M09
            display arm): the card names its own basis — a NON-statutory
            rolling-sales view, never the statutory-sounding "GST
            Threshold" (IRAS uses the calendar-year taxable-turnover
            test); the SAFE member renders the information tone. */}
        <Card className="border-border bg-carbon rounded-sm">
          <CardHeader className="pb-3">
            <CardTitle className="font-display text-sm text-text-secondary">
              Rolling 12-month sales
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <span className="text-2xl font-mono font-bold text-text-primary">
                {data.gst_threshold_utilization}%
              </span>
              <Badge
                variant={
                  data.gst_threshold_status === "CRITICAL"
                    ? "destructive"
                    : data.gst_threshold_status === "WARNING"
                    ? "secondary"
                    : "outline"
                }
                className="rounded-sm"
              >
                {data.gst_threshold_status}
              </Badge>
            </div>
            <div className="mt-3">
              <div className="w-full bg-surface h-2 rounded-sm overflow-hidden">
                <div
                  className={cn(
                    "h-full transition-all duration-500",
                    data.gst_threshold_status === "CRITICAL"
                      ? "bg-alert"
                      : data.gst_threshold_status === "WARNING"
                      ? "bg-warning"
                      : "bg-slate-500"
                  )}
                  style={{ width: `${Math.min(data.gst_threshold_utilization, 100)}%` }}
                />
              </div>
              <p className="text-xs text-text-muted mt-2">
                {data.current_turnover} / {data.gst_threshold_limit}
              </p>
              {data.gst_threshold_basis ===
              "rolling_sales_non_statutory" ? (
                <p className="text-[10px] text-text-muted mt-1">
                  A non-statutory rolling sales view — IRAS uses the
                  calendar-year taxable-turnover test for the
                  registration decision.
                </p>
              ) : null}
            </div>
          </CardContent>
        </Card>

        {/* Revenue YTD */}
        <Card className="border-border bg-carbon rounded-sm">
          <CardHeader className="pb-3">
            <CardTitle className="font-display text-sm text-text-secondary">
              Revenue (YTD)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-mono font-bold text-text-primary tabular-nums slashed-zero">
              {data.revenue_ytd}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* GST Period & Recent Activity */}
      <div className="grid gap-4 lg:grid-cols-2">
        {/* GST Filing Period */}
        <Card className="border-border bg-carbon rounded-sm">
          <CardHeader className="pb-3">
            <CardTitle className="font-display text-sm text-text-secondary flex items-center gap-2">
              <Calendar className="w-4 h-4" />
              Current GST Period
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-3 gap-4">
              <div>
                <p className="text-xs text-text-muted">Period Start</p>
                <p className="font-mono text-sm text-text-primary">
                  {data.current_gst_period.start_date}
                </p>
              </div>
              <div>
                <p className="text-xs text-text-muted">Period End</p>
                <p className="font-mono text-sm text-text-primary">
                  {data.current_gst_period.end_date}
                </p>
              </div>
              <div>
                <p className="text-xs text-text-muted">Filing Due</p>
                <p
                  className={cn(
                    "font-mono text-sm",
                    data.current_gst_period.days_remaining <= 7
                      ? "text-alert"
                      : "text-text-primary"
                  )}
                >
                  {data.current_gst_period.filing_due_date}
                  <span className="text-xs text-text-muted ml-2">
                    ({data.current_gst_period.days_remaining} days)
                  </span>
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Quick Stats */}
        <Card className="border-border bg-carbon rounded-sm">
          <CardHeader className="pb-3">
            <CardTitle className="font-display text-sm text-text-secondary">
              Quick Stats
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-3 gap-4">
              <div>
                <p className="text-xs text-text-muted">Pending</p>
                <p className="font-mono text-lg text-text-primary">
                  {data.invoices_pending}
                </p>
              </div>
              <div>
                <p className="text-xs text-text-muted">Overdue</p>
                <p className="font-mono text-lg text-alert">
                  {data.invoices_overdue}
                </p>
              </div>
              <div>
                <p className="text-xs text-text-muted">Peppol Pending</p>
                <p className="font-mono text-lg text-accent-secondary">
                  {data.invoices_peppol_pending}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Last Updated Footer */}
      <div className="text-right text-xs text-text-muted">
        Last updated: {new Date(data.last_updated).toLocaleString()}
      </div>
    </div>
  );
}
