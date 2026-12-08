"use client";

import { Loader2, LockKeyhole } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/providers/auth-provider";
import { useAuditLog, type AuditEventRow } from "@/hooks/use-audit-log";

/**
 * P133/B — the Settings "Period-lock overrides" card: audit 2's M-03's
 * UI half (the P131 seam's surface). The P131 leg shipped the ticket
 * gate + the PERIOD_LOCK_OVERRIDE evidence row; this card is the
 * governance read of those rows — the org's override history with its
 * tickets, so a legitimate correction is indistinguishable from
 * misuse at a glance. Mounted only for can_manage_org holders (the
 * same gate the audit trail rides); the rows come from the existing
 * audit endpoint's ?action= filter — no new API surface.
 */

const LIMIT = 10;

// the P131 evidence row's new_data shape (the trigger-built payload)
type OverrideFacts = {
  ticket?: unknown;
  entry_date?: unknown;
  moved_from?: unknown;
  table?: unknown;
};

const asDate = (value: unknown): string | null => {
  if (typeof value !== "string" || !value) return null;
  return value.slice(0, 10);
};

function factsOf(row: AuditEventRow): OverrideFacts {
  return (row.new_data ?? {}) as OverrideFacts;
}

function FactPair({ facts }: { facts: OverrideFacts }) {
  const entryDate = asDate(facts.entry_date);
  const movedFrom = asDate(facts.moved_from);
  if (!entryDate && !movedFrom) return null;
  if (movedFrom && entryDate) {
    return (
      <span className="text-text-secondary">
        moved {movedFrom} <span aria-hidden>→</span> {entryDate}
      </span>
    );
  }
  return <span className="text-text-secondary">{entryDate ?? movedFrom}</span>;
}

export function PeriodLockOverrideCard({ orgId }: { orgId: string }) {
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_org");

  const { data, isLoading, isError } = useAuditLog(
    canManage ? orgId : null,
    { action: "PERIOD_LOCK_OVERRIDE", limit: LIMIT },
  );

  if (!canManage) return null;

  const rows = data?.results ?? [];

  return (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="text-base font-medium text-text-primary">
          Period-lock overrides
        </CardTitle>
        <LockKeyhole className="h-4 w-4 text-text-muted" aria-hidden />
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-xs text-text-muted">
          Writes made through a locked GST period carry a mandatory
          ticket (the operator override contract) — every such write
          lands here with its ticket, so a correction stays
          distinguishable from misuse.
        </p>
        {isLoading ? (
          <p className="text-xs text-text-muted flex items-center gap-2">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden />{" "}
            Loading the override history…
          </p>
        ) : isError ? (
          <p className="text-xs text-alert" role="alert">
            The override history could not be loaded.
          </p>
        ) : rows.length === 0 ? (
          <p className="text-xs text-text-secondary" aria-label="the empty state">
            No period-lock overrides — the periods hold.
          </p>
        ) : (
          <div className="space-y-1" aria-label="the override history">
            {rows.map((row: AuditEventRow) => {
              const facts = factsOf(row);
              const ticket =
                typeof facts.ticket === "string" ? facts.ticket : null;
              return (
                <div
                  key={row.id}
                  className="flex flex-wrap items-center gap-2 rounded-sm border border-border px-3 py-2 text-xs"
                  aria-label="period lock override event"
                >
                  <Badge variant="outline" className="rounded-sm">
                    OVERRIDE
                  </Badge>
                  {ticket ? (
                    <span className="font-medium text-text-primary">
                      {ticket}
                    </span>
                  ) : (
                    <span className="text-alert">no ticket</span>
                  )}
                  <FactPair facts={facts} />
                  <span className="text-text-muted ml-auto">
                    {row.actor_email ?? "system"} ·{" "}
                    {new Date(row.created_at).toLocaleString()}
                  </span>
                </div>
              );
            })}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
