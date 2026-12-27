"use client";

/**
 * P248 — the BreakGlassCard: the sole-filer break-glass record's
 * member surface (the web UI trio's LAST row, per
 * docs/REMEDIATION_PLAN_2026-12-18_P248.md) — audit 3's LSG17-M04
 * productization: "P241 break-glass dialog when filing under
 * strict four-eyes".
 *
 * The postures: NONE (the honest default — no emergency recorded;
 * the record action, gated on can_file_gst the POST's own gate),
 * ACTIVE (the explicit, time-limited grant: the reason + the
 * window countdown), EXPIRED / REVOKED (the past records), REVIEWED
 * (the operator's review record). The typed 400 refusals surface
 * inline. The review/revocation ride the operator shell (the P210
 * read doctrine — the card says so).
 *
 * Tailwind v4 discipline: only the compiled-in utility family —
 * no arbitrary-value runtime classes.
 */

import { useState } from "react";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

import { useAuth } from "@/providers/auth-provider";
import { useBreakGlassPosition, useRecordBreakGlass } from "@/hooks/use-organisation";

const STATUS_STYLES: Record<string, string> = {
  ACTIVE: "bg-emerald-500/10 text-emerald-600",
  NONE: "bg-muted text-muted-foreground",
  EXPIRED: "bg-muted text-muted-foreground",
  REVIEWED: "bg-blue-500/10 text-blue-600",
  REVOKED: "bg-muted text-muted-foreground",
};

export function BreakGlassCard({ orgId }: { orgId: string }) {
  const { hasPermission } = useAuth();
  const canFile = hasPermission("can_file_gst");

  const { data, isLoading } = useBreakGlassPosition(orgId);
  const recordBreakGlass = useRecordBreakGlass(orgId);

  const [reason, setReason] = useState("");
  const [error, setError] = useState<string | null>(null);

  const record = data?.filing_break_glass;
  const status = record?.record_status;
  const live = status === "ACTIVE";

  const submit = async () => {
    setError(null);
    try {
      await recordBreakGlass.mutateAsync({ reason: reason.trim() });
      setReason("");
    } catch (err) {
      // the typed refusals surface inline — never a bare toast
      setError(err instanceof Error ? err.message : "The record failed.");
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Sole-filer break-glass</CardTitle>
        <p className="text-sm text-muted-foreground">
          The explicit, time-limited, audited emergency record for
 the sole-filer four-eyes shape — the filing gate&apos;s own
 remedy when the organisation has no second filer.
        </p>
      </CardHeader>
      <CardContent>
        {isLoading || !record ? (
          <div className="space-y-2">
            <Skeleton className="h-4 w-40" />
            <Skeleton className="h-4 w-64" />
            <Skeleton className="h-4 w-52" />
          </div>
        ) : (
          <div className="space-y-3">
            {/* the posture badge */}
            <div className="flex items-center gap-2">
              <span
                className={`inline-flex items-center rounded-md px-2 py-0.5 text-xs font-semibold ${
                  STATUS_STYLES[status ?? "NONE"] ?? STATUS_STYLES.NONE
                }`}
              >
                {status}
              </span>
              {record.window_days !== null ? (
                <span className="text-xs text-muted-foreground">
                  window: {record.window_days} days
                </span>
              ) : null}
            </div>

            {/* the posture copy */}
            {status === "NONE" ? (
              <p className="text-xs text-muted-foreground">
                No emergency recorded — the four-eyes filing gate is
                enforced as-is (the sole filer must add a second
                filing-capable member or record the explicit
                break-glass below).
              </p>
            ) : null}
            {live ? (
              <>
                <p className="text-xs text-muted-foreground">
                  The explicit grant stands — the sole filer may file
                  within its window.
                </p>
                {/* the record's own words */}
                <div className="rounded-md border bg-muted/40 p-3 text-xs">
                  <p className="font-medium">{record.reason}</p>
                  <p className="mt-1 text-muted-foreground">
                    {record.days_remaining !== null
                      ? `${record.days_remaining} days remaining`
                      : ""}
                    {record.expires_at
                      ? ` (expires ${record.expires_at.slice(0, 10)})`
                      : ""}
                  </p>
                </div>
              </>
            ) : null}
            {status === "REVIEWED" ? (
              <div className="rounded-md border bg-muted/40 p-3 text-xs">
                <p className="font-medium">{record.reason}</p>
                <p className="mt-1 text-muted-foreground">
                  Reviewed: {record.review_note}
                </p>
              </div>
            ) : null}
            {status === "EXPIRED" || status === "REVOKED" ? (
              <p className="text-xs text-muted-foreground">
                The record has {status === "EXPIRED" ? "expired" : "been revoked"} —
                the four-eyes gate is enforced as-is again.
              </p>
            ) : null}

            {/* the record action — NONE only (the one-live-record
                honesty), gated on the POST's own floor */}
            {status === "NONE" ? (
              <div className="space-y-2">
                <label
                  htmlFor="break-glass-reason"
                  className="text-sm font-medium text-text-primary"
                >
                  Reason for the emergency
                </label>
                <Textarea
                  id="break-glass-reason"
                  aria-label="Reason for the emergency break-glass filing"
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  placeholder="Reason for the emergency — the explicit, audited words the operator review will read."
                  disabled={!canFile}
                />
                <Button
                  size="sm"
                  onClick={submit}
                  disabled={!canFile || !reason.trim() || recordBreakGlass.isPending}
                >
                  Record the emergency
                </Button>
                {!canFile ? (
                  <p className="text-xs text-muted-foreground">
                    The record is the filer&apos;s own deliberate act
                    (can_file_gst).
                  </p>
                ) : null}
                {error ? (
                  <p className="rounded-md border border-destructive/40 bg-destructive/10 p-2 text-xs">
                    {error}
                  </p>
                ) : null}
              </div>
            ) : null}

            {/* the operator-shell copy — the review/revocation ride
                the shell, never an HTTP surface */}
            {status !== "NONE" ? (
              <p className="text-xs text-muted-foreground">
                The review and revocation ride the operator shell
                (filing_break_glass_admin) — the independent-review
                channel for the sole-filer shape.
              </p>
            ) : null}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
