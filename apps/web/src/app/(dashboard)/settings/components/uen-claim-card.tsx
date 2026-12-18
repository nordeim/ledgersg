"use client";

/**
 * P247 — the UenClaimCard: the UEN claim position's member surface
 * (the web UI trio's second row, per
 * docs/REMEDIATION_PLAN_2026-12-18_P247.md) — audit 1's LSG16-M06
 * productization half: the claim lifecycle SHOWN, not shell-only.
 *
 * The postures: VERIFIED (the evidence record — the operator's
 * verification reference + date), PENDING (a reservation, not a
 * verified identity: the window countdown + the filing-gate
 * disclosure — the `require_verified_uen_filing` statutory control,
 * never a silent surprise at File time), EXPIRED (the computed
 * state — the past-window reservation reads expired at the read),
 * LEGACY (the pre-rung holding, disclosed). DISCLOSURE-ONLY by
 * design: the lifecycle actions ride the operator shell (the P210
 * read doctrine); this card is the honest read.
 *
 * Tailwind v4 discipline: only the compiled-in utility family —
 * no arbitrary-value runtime classes.
 */

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

import { useUenClaimPosition } from "@/hooks/use-organisation";

const STATUS_STYLES: Record<string, string> = {
  VERIFIED:
    "bg-emerald-500/10 text-emerald-600",
  PENDING:
    "bg-amber-500/10 text-amber-600",
  EXPIRED:
    "bg-muted text-muted-foreground",
  RELEASED:
    "bg-muted text-muted-foreground",
  LEGACY:
    "bg-secondary text-secondary-foreground",
};

const STATUS_COPY: Record<string, string> = {
  VERIFIED:
    "Verified — the claim carries its operator evidence record (the verification reference + date).",
  PENDING:
    "PENDING — a reservation, not a verified identity. The operator shell verifies (an evidence reference); the filing gate stays closed until VERIFIED (require_verified_uen_filing).",
  EXPIRED:
    "EXPIRED — the reservation window closed without verification. The UEN re-claims through the org's UEN change flow.",
  RELEASED:
    "RELEASED — the claim was released (org deactivation or transfer); the UEN is unreserved.",
  LEGACY:
    "LEGACY — a pre-rung holding: the org's own UEN, no claim row (never re-released by the sweeper).",
};

export function UenClaimCard({ orgId }: { orgId: string }) {
  const { data, isLoading } = useUenClaimPosition(orgId);

  const claim = data?.uen_claim;

  return (
    <Card>
      <CardHeader>
        <CardTitle>UEN claim position</CardTitle>
        <p className="text-sm text-muted-foreground">
          The organisation&apos;s UEN reservation lifecycle — the
          identity the statutory workflows (GST filing, Peppol
          transmission) ride.
        </p>
      </CardHeader>
      <CardContent>
        {isLoading || !claim ? (
          <div className="space-y-2">
            <Skeleton className="h-4 w-40" />
            <Skeleton className="h-4 w-64" />
            <Skeleton className="h-4 w-52" />
          </div>
        ) : (
          <div className="space-y-3">
            {/* the lifecycle badge */}
            <div className="flex items-center gap-2">
              <span
                className={`inline-flex items-center rounded-md px-2 py-0.5 text-xs font-semibold ${
                  STATUS_STYLES[claim.claim_status] ?? STATUS_STYLES.RELEASED
                }`}
              >
                {claim.claim_status}
              </span>
              <span className="font-mono text-sm">
                {claim.claim_uen ?? claim.uen}
              </span>
            </div>

            {/* the posture copy — the honest disclosure */}
            <p className="text-xs text-muted-foreground">
              {STATUS_COPY[claim.claim_status] ?? ""}
            </p>

            {/* the window — the PENDING reservation's countdown */}
            {claim.claim_status === "PENDING" && claim.days_remaining !== null ? (
              <p className="text-xs">
                Reservation window:{" "}
                <span className="font-medium">
                  {claim.days_remaining} days remaining
                </span>
                {claim.expires_at
                  ? ` (expires ${claim.expires_at.slice(0, 10)})`
                  : ""}
                .
              </p>
            ) : null}
            {claim.claim_status === "EXPIRED" && claim.days_remaining === 0 ? (
              <p className="text-xs">
                Reservation window: <span className="font-medium">0 days</span>{" "}
                — the window closed.
              </p>
            ) : null}

            {/* the evidence record — VERIFIED only */}
            {claim.claim_status === "VERIFIED" ? (
              <div className="rounded-md border bg-muted/40 p-3 text-xs">
                <p>
                  Evidence reference:{" "}
                  <span className="font-mono">
                    {claim.evidence_reference ?? "—"}
                  </span>
                </p>
                <p className="mt-1">
                  Verified at:{" "}
                  {claim.verified_at
                    ? claim.verified_at.slice(0, 16).replace("T", " ")
                    : "—"}
                </p>
              </div>
            ) : null}

            {/* the filing-gate disclosure — the statutory posture
                (PENDING/EXPIRED/RELEASED never file silently) */}
            {claim.claim_status !== "VERIFIED" &&
            claim.claim_status !== "LEGACY" ? (
              <p className="rounded-md border border-amber-500/40 bg-amber-500/10 p-2 text-xs">
                The filing gate stays closed until VERIFIED — the
                File action is refused with the operator-shell
                remedy when the require_verified_uen_filing policy
                is on.
              </p>
            ) : null}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
