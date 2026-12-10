"use client";

import { useState } from "react";
import { Download, Info, Loader2, ScrollText } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/providers/auth-provider";
import { api, ApiError, endpoints } from "@/lib/api-client";
import { useAuditLog, type AuditEventRow } from "@/hooks/use-audit-log";
// P137/H-02 (the second leg): the export's step-up surface — the
// typed 403 refusal renders the prompt; the verified retry re-fires
// the same download.
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";
import { EnrolmentRequiredPanel } from "@/app/(dashboard)/_components/enrolment-required-panel";

/**
 * P105/B — the Settings "Audit trail" card: the first web reader of
 * audit.event_log (the governance console). Mounted only for
 * can_manage_org holders (the backend's own gate — the trail carries
 * user emails, IP addresses, request paths); the pager rides the P24
 * envelope (results/count/next/previous), the filters (action +
 * entity table) ride the query.
 */

const PAGE_SIZE = 10;

const selectClasses =
  "h-9 w-full rounded-sm border border-border bg-surface px-3 py-2 text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary/50 focus:border-accent-primary disabled:cursor-not-allowed disabled:opacity-50";

export function AuditLogCard({ orgId }: { orgId: string }) {
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_org");

  const [action, setAction] = useState("");
  const [entityTable, setEntityTable] = useState("");
  const [offset, setOffset] = useState(0);
  // P137/H-02 (the second leg): the export's step-up state — the
  // governance export (the org's whole trail as CSV) is one of the
  // audit's named sensitive surfaces; the typed 403 refusal renders
  // the prompt, the verified retry re-fires the same download.
  const [exportStepUp, setExportStepUp] = useState(false);
  // P177 (the five-surface batch): the enrolment-flavour refusal's
  // persistent surface — the login-page P157 copy class.
  const [enrolmentRequired, setEnrolmentRequired] = useState(false);
  // P139/H-02: the refusal's own factor disclosure (details.factor)
  const [exportStepUpFactor, setExportStepUpFactor] = useState<
    "totp" | "webauthn"
  >("totp");
  const [exporting, setExporting] = useState(false);
  // P176 (Leg E, F-5): the export's generic failure surface — a
  // non-typed error (network, 500) must not be silently swallowed
  // (the typed 403 re-arms the prompt; every other error gets this
  // surface). Cleared at the next attempt.
  const [exportError, setExportError] = useState(false);

  const { data, isLoading, isError } = useAuditLog(orgId, {
    action: action || undefined,
    entityTable: entityTable || undefined,
    limit: PAGE_SIZE,
    offset,
  });

  // P137/H-02 (the second leg): the governance export — the org's
  // whole trail as CSV (the audit's named export surface). The typed
  // 403 mfa_step_up_required refusal (an MFA-enabled actor without a
  // fresh window) renders the prompt; the verified retry re-fires
  // this same download. The filters ride the query (the backend's
  // own action/entity_table filter pair).
  const handleExport = async () => {
    setExporting(true);
    setExportStepUp(false);
    setExportError(false);
    setEnrolmentRequired(false);
    const query = new URLSearchParams();
    if (action) query.set("action", action);
    if (entityTable) query.set("entity_table", entityTable);
    const qs = query.toString();
    try {
      const blob = await api.blob(
        qs ? `${endpoints.auditLog(orgId).export}?${qs}` : endpoints.auditLog(orgId).export
      );
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `ledgersg-audit-log-${orgId}.csv`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (error) {
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        setExportStepUp(true);
        setExportStepUpFactor(
          error.details?.factor === "webauthn" ? "webauthn" : "totp"
        );
      } else if (
        error instanceof ApiError &&
        error.code === "mfa_enrolment_required"
      ) {
        // P177 (the five-surface batch): the enrolment flavour — the
        // panel IS the disclosure (no code prompt: the member has no
        // factor yet).
        setEnrolmentRequired(true);
      } else {
        // P176 (Leg E, F-5): the honest surface — the export failed,
        // the operator knows (a silent swallow is the exact defect the
        // audit's F-5 named)
        setExportError(true);
      }
    } finally {
      setExporting(false);
    }
  };

  if (!canManage) return null;

  const rows = data?.results ?? [];
  const count = data?.count ?? 0;
  // P127/H-05 (audit 2): the host-level changed_fields disclosure
  // window — non-null means the org's history spans a period where the
  // change-tracking column did not exist (the rows were backfilled as
  // empty), and an auditor reading that window cannot distinguish "no
  // fields changed" from "not tracked then". The banner discloses it.
  const cutoff = data?.field_level_deltas_from ?? null;
  const hasPrev = (data?.previous ?? null) !== null;
  const hasNext = (data?.next ?? null) !== null;

  return (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="text-base font-medium text-text-primary">
          Audit trail
        </CardTitle>
        <div className="flex items-center gap-2">
          {/* P137/H-02 (the second leg): the governance export — the
              audit's named export surface (the org's whole trail as
              CSV), step-up-gated server-side for MFA-enabled actors. */}
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="h-8 rounded-sm border-border"
            disabled={exporting}
            onClick={() => void handleExport()}
          >
            {exporting ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden />
            ) : (
              <Download className="h-3.5 w-3.5" aria-hidden />
            )}
            Export CSV
          </Button>
          <ScrollText className="h-4 w-4 text-text-muted" aria-hidden />
        </div>
      </CardHeader>
      <CardContent className="space-y-3">
        {/* P137/H-02 (the second leg): the export's step-up prompt — the
            typed 403 refusal's own surface; the verified retry re-fires
            the same download. */}
        {exportStepUp && (
          <StepUpPrompt
            factor={exportStepUpFactor}
            scope="exports"
            onVerified={() => void handleExport()}
            onCancel={() => setExportStepUp(false)}
          />
        )}
        {/* P177 (the five-surface batch): the enrolment-flavour
            refusal's persistent surface (the login-page P157 copy
            class — the enrolment-window story + the manager-rescue
            remedy). */}
        {enrolmentRequired && (
          <EnrolmentRequiredPanel
            onClose={() => setEnrolmentRequired(false)}
          />
        )}
        {/* P176 (Leg E, F-5): the export's generic failure surface —
            never a silent swallow (cleared at the next attempt). */}
        {exportError && (
          <p
            role="alert"
            data-testid="audit-export-error"
            className="text-sm text-alert"
          >
            Export failed — check your connection and try again.
          </p>
        )}
        <p className="text-xs text-text-muted">
          The organisation&rsquo;s immutable event trail (append-only —
          corrections are reversals, never edits). Who approved what, when the
          void landed, who unlocked the member — the governance read.
        </p>
        {cutoff && (
          <div
            role="note"
            aria-label="changed fields disclosure"
            className="flex items-start gap-2 rounded-sm border border-border bg-surface p-2 text-xs text-text-secondary"
          >
            <Info className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent-primary" aria-hidden />
            <p>
              Events before <span className="font-medium text-text-primary">{cutoff.slice(0, 10)}</span>{" "}
              do not include field-level change details — change tracking
              shipped later, and the earlier rows were backfilled as empty.
            </p>
          </div>
        )}
        <div className="flex flex-wrap gap-2 items-end">
          <div className="space-y-1 w-40">
            <label htmlFor="audit-action-filter" className="text-xs text-text-secondary">
              Action
            </label>
            <select
              id="audit-action-filter"
              className={selectClasses}
              value={action}
              onChange={(e) => {
                setAction(e.target.value);
                setOffset(0);
              }}
            >
              <option value="">All actions</option>
              {[
                "CREATE",
                "UPDATE",
                "DELETE",
                "APPROVE",
                "VOID",
                "REVERSE",
                "FILE",
                "SEND",
                "RECONCILE",
                "LOGIN",
                "LOGOUT",
                "EXPORT",
                "IMPORT",
                "SETTINGS_CHANGE",
                "PASSWORD_RESET",
                "EMAIL_VERIFIED",
                "ACCOUNT_LOCKED",
                "ACCOUNT_UNLOCKED",
                "CONSENT_GRANT",
                "CONSENT_WITHDRAW",
                "DATA_EXPORT",
                "DATA_ERASE",
                "PEPPOL_ACK",
                "PDPA_BREACH_LOGGED",
                "PDPA_BREACH_UPDATED",
                // P133/B: the P131 override-evidence action joins the
                // ad-hoc filter path (the dedicated card is the
                // curated surface; this option is the auditor's own
                // drill-down beside it)
                "PERIOD_LOCK_OVERRIDE",
              ].map((a) => (
                <option key={a} value={a}>
                  {a}
                </option>
              ))}
            </select>
          </div>
          <div className="space-y-1 w-44">
            <label htmlFor="audit-entity-filter" className="text-xs text-text-secondary">
              Entity table
            </label>
            <input
              id="audit-entity-filter"
              className={selectClasses}
              type="text"
              placeholder="document, contact, journal_entry…"
              value={entityTable}
              onChange={(e) => {
                setEntityTable(e.target.value.trim());
                setOffset(0);
              }}
            />
          </div>
        </div>
        {isLoading ? (
          <p className="text-xs text-text-muted flex items-center gap-2">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden /> Loading the trail…
          </p>
        ) : isError ? (
          <p className="text-xs text-alert" role="alert">
            The audit trail could not be loaded.
          </p>
        ) : rows.length === 0 ? (
          <p className="text-xs text-text-secondary" aria-label="the empty state">
            No audit events match{action || entityTable ? " the filters" : ""} — the
            trail starts when the organisation acts.
          </p>
        ) : (
          <div className="space-y-1" aria-label="the audit trail">
            {rows.map((row: AuditEventRow) => (
              <div
                key={row.id}
                className="flex flex-wrap items-center gap-2 rounded-sm border border-border px-3 py-2 text-xs"
                aria-label={`audit event ${row.action}`}
              >
                <Badge variant="outline" className="rounded-sm">
                  {row.action}
                </Badge>
                <span className="text-text-secondary">
                  {row.entity_schema}.{row.entity_table}
                </span>
                {(row.changed_fields ?? []).length > 0 && (
                  <span className="text-text-muted">
                    [{(row.changed_fields ?? []).join(", ")}]
                  </span>
                )}
                <span className="text-text-muted ml-auto">
                  {row.actor_email ?? "system"} · {new Date(row.created_at).toLocaleString()}
                </span>
              </div>
            ))}
          </div>
        )}
        {(hasPrev || hasNext) && (
          <div className="flex items-center gap-2" aria-label="the pagination controls">
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="rounded-sm border-border h-7"
              disabled={!hasPrev}
              onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
              aria-label="Previous page"
            >
              Previous
            </Button>
            <span className="text-xs text-text-muted">
              {offset + 1}–{offset + rows.length} of {count}
            </span>
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="rounded-sm border-border h-7"
              disabled={!hasNext}
              onClick={() => setOffset(offset + PAGE_SIZE)}
              aria-label="Next page"
            >
              Next
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
