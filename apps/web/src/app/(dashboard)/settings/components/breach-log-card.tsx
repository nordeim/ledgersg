"use client";

import { useState } from "react";
import { Loader2, ShieldAlert } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { useAuth } from "@/providers/auth-provider";
import { useToast } from "@/hooks/use-toast";
import {
  useBreachLog,
  useLogBreach,
  useAssessBreach,
  type BreachClass,
  type BreachLogRow,
  type BreachOutcome,
} from "@/hooks/use-pdpa";

/**
 * P105-A — the Settings "Data-breach log" card: the P104/B
 * breach-notification API's first web consumer (the DPO console).
 *
 * Every member sees the records (the member read — the KEPT-either-way
 * s26 trail); the log + assess controls are gated on can_manage_org
 * (the backend's own gate). The honest scope: the platform RECORDS the
 * operator's assessment — it does not detect breaches (the detection
 * class is a tenant-side process); the record is KEPT even when the
 * conclusion is not-notifiable (s26's own record-keeping duty).
 *
 * P107 — the s26D notification clock chip: the row carries the
 * derived clock (OVERDUE / DUE_IN_N_DAYS / NOTIFIED / NOT_RUNNING) —
 * the DPO's warning surface for the statutory 3-calendar-day window.
 */

const selectClasses =
  "h-10 w-full rounded-sm border border-border bg-surface px-3 py-2 text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-accent-primary/50 focus:border-accent-primary disabled:cursor-not-allowed disabled:opacity-50";

const BREACH_CLASSES: BreachClass[] = [
  "UNAUTHORISED_ACCESS",
  "UNAUTHORISED_DISCLOSURE",
  "LOSS",
  "ALTERATION",
  "DESTRUCTION",
];

const OUTCOMES: BreachOutcome[] = [
  "NOT_NOTIFIABLE",
  "NOTIFIABLE_PDPC",
  "NOTIFIABLE_PDPC_INDIVIDUALS",
];

/**
 * P107 — the s26D clock chip: the derived status maps to the honest
 * copy (the overdue row is the alert — the platform never lets the
 * statutory window lapse silently).
 */
function clockChip(row: BreachLogRow): {
  label: string;
  className: string;
  testId: string;
} {
  switch (row.clock_status) {
    case "OVERDUE":
      return {
        label: "s26D OVERDUE — notify PDPC immediately",
        className: "border-alert text-alert",
        testId: "breach-clock-overdue",
      };
    case "NOTIFIED":
      return {
        label: "PDPC notified",
        className: "border-success text-success",
        testId: "breach-clock-notified",
      };
    case "NOT_RUNNING":
      return {
        label: "No clock (not notifiable)",
        className: "",
        testId: "breach-clock-not-running",
      };
    default: {
      // DUE_IN_N_DAYS — the running window
      const days = row.clock_status.match(/DUE_IN_(\d+)_DAYS/)?.[1] ?? "?";
      const urgent = Number(days) <= 1;
      return {
        label: `PDPC notification due in ${days} day${days === "1" ? "" : "s"}`,
        className: urgent ? "border-warning text-warning" : "",
        testId: "breach-clock-running",
      };
    }
  }
}

export function BreachLogCard({ orgId }: { orgId: string }) {
  const { hasPermission } = useAuth();
  const canManage = hasPermission("can_manage_org");
  const { toast } = useToast();

  const { data, isLoading, isError } = useBreachLog(orgId);
  const logBreach = useLogBreach(orgId);
  const assessBreach = useAssessBreach(orgId);

  const breaches = data?.results ?? [];

  // the log form (discovered_at, class, count, description, containment)
  const [discoveredAt, setDiscoveredAt] = useState("");
  const [breachClass, setBreachClass] = useState<BreachClass>("UNAUTHORISED_DISCLOSURE");
  const [affectedCount, setAffectedCount] = useState("");
  const [description, setDescription] = useState("");
  const [containment, setContainment] = useState("");
  const [formError, setFormError] = useState<string | null>(null);
  // the assess dialog's target + picked outcome
  const [assessTarget, setAssessTarget] = useState<BreachLogRow | null>(null);
  const [outcome, setOutcome] = useState<BreachOutcome>("NOT_NOTIFIABLE");
  const [pdpcAt, setPdpcAt] = useState("");
  const [individualsAt, setIndividualsAt] = useState("");
  const [assessError, setAssessError] = useState<string | null>(null);

  const handleLog = async () => {
    setFormError(null);
    if (!discoveredAt) {
      setFormError("The discovery date/time is required — s26's clock starts at discovery.");
      return;
    }
    if (!affectedCount || Number.isNaN(Number(affectedCount)) || Number(affectedCount) < 0) {
      setFormError("The affected count must be a number (0 or more).");
      return;
    }
    if (!description.trim()) {
      setFormError("The description is required (what happened, minimised).");
      return;
    }
    try {
      const row = await logBreach.mutateAsync({
        discovered_at: new Date(discoveredAt).toISOString(),
        breach_class: breachClass,
        affected_count: Number(affectedCount),
        description: description.trim(),
        containment_action: containment.trim(),
      });
      toast({
        title: "Breach logged (OPEN)",
        description:
          row.affected_count >= 500
            ? "Significant scale (≥ 500 individuals) — the PDPC notification duty is in play."
            : "The record is kept either way — s26's own record-keeping duty.",
      });
      setDiscoveredAt("");
      setAffectedCount("");
      setDescription("");
      setContainment("");
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "The log request failed.");
    }
  };

  const openAssess = (row: BreachLogRow) => {
    setAssessTarget(row);
    setOutcome(row.assessment_outcome ?? "NOT_NOTIFIABLE");
    setPdpcAt(row.pdpc_notified_at ? row.pdpc_notified_at.slice(0, 16) : "");
    setIndividualsAt(
      row.individuals_notified_at ? row.individuals_notified_at.slice(0, 16) : ""
    );
    setAssessError(null);
  };

  const handleAssess = async () => {
    if (!assessTarget) return;
    setAssessError(null);
    try {
      await assessBreach.mutateAsync({
        id: assessTarget.id,
        assessment_outcome: outcome,
        pdpc_notified_at: pdpcAt ? new Date(pdpcAt).toISOString() : null,
        individuals_notified_at: individualsAt ? new Date(individualsAt).toISOString() : null,
      });
      toast({
        title: "Assessment recorded",
        description: "The record is KEPT either way — the assessment survives a not-notifiable conclusion.",
      });
      setAssessTarget(null);
    } catch (err) {
      setAssessError(err instanceof Error ? err.message : "The assessment request failed.");
    }
  };

  return (
    <Card className="border-border bg-carbon rounded-sm">
      <CardHeader className="flex flex-row items-center justify-between space-y-0">
        <CardTitle className="text-base font-medium text-text-primary">
          Data-breach log (PDPA s26)
        </CardTitle>
        <ShieldAlert className="h-4 w-4 text-text-muted" aria-hidden />
      </CardHeader>
      <CardContent className="space-y-3">
        <p className="text-xs text-text-muted">
          The suspected-breach record a DPO-operator writes into — the
          assessment decision, the PDPC and individuals notification duties.
          The platform records the operator&rsquo;s assessment; it does not
          detect breaches. The record is kept even when the conclusion is
          not-notifiable.
        </p>
        {isLoading ? (
          <p className="text-xs text-text-muted flex items-center gap-2">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden /> Loading the breach log…
          </p>
        ) : isError ? (
          <p className="text-xs text-alert" role="alert">
            The breach log could not be loaded.
          </p>
        ) : breaches.length === 0 ? (
          <p className="text-xs text-text-secondary" aria-label="the empty state">
            No breach records for this organisation.
          </p>
        ) : (
          <div className="space-y-2">
            {breaches.map((row) => (
              <div
                key={row.id}
                className="rounded-sm border border-border p-3 space-y-1"
                aria-label={`breach record ${row.breach_class}`}
              >
                <div className="flex flex-wrap items-center gap-2 text-sm text-text-primary">
                  <Badge variant="outline" className="rounded-sm text-xs">
                    {row.breach_class}
                  </Badge>
                  <Badge variant="outline" className="rounded-sm text-xs">
                    {row.status}
                  </Badge>
                  <Badge
                    variant="outline"
                    className="rounded-sm text-xs"
                    data-testid={row.is_significant_scale ? "significant-scale" : undefined}
                  >
                    {row.is_significant_scale ? "≥ 500 — PDPC duty" : `${row.affected_count} affected`}
                  </Badge>
                  <span className="text-xs text-text-muted">
                    discovered {new Date(row.discovered_at).toLocaleString()}
                  </span>
                  {row.assessment_outcome && (
                    <Badge variant="outline" className="rounded-sm text-xs">
                      {row.assessment_outcome}
                    </Badge>
                  )}
                  {row.clock_status !== "NOT_RUNNING" && (
                    <Badge
                      variant="outline"
                      className={`rounded-sm text-xs ${clockChip(row).className}`}
                      data-testid={clockChip(row).testId}
                    >
                      {clockChip(row).label}
                    </Badge>
                  )}
                  {row.pdpc_due_at && row.clock_status !== "NOTIFIED" && (
                    <span className="text-xs text-text-muted">
                      due {new Date(row.pdpc_due_at).toLocaleString()}
                    </span>
                  )}
                  {canManage && !row.assessment_outcome && (
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      className="rounded-sm border-border h-7 ml-auto"
                      onClick={() => openAssess(row)}
                      aria-label="Record the s26B assessment"
                    >
                      Assess
                    </Button>
                  )}
                </div>
                <p className="text-xs text-text-secondary break-words">{row.description}</p>
                <p className="text-xs text-text-muted">
                  logged {new Date(row.created_at).toLocaleString()} by {row.reported_by_email}
                </p>
              </div>
            ))}
          </div>
        )}
        {!canManage ? (
          <p className="text-xs text-text-secondary">
            Your role does not carry the manage-organisation permission — the
            log and assessment writes are operator surfaces.
          </p>
        ) : (
          <div className="space-y-2 rounded-sm border border-border p-3">
            <p className="text-xs font-medium text-text-primary">Log a suspected breach</p>
            <div className="grid gap-2 md:grid-cols-2">
              <div className="space-y-1">
                <label htmlFor="breach-discovered-at" className="text-xs text-text-secondary">
                  Discovered at (s26&rsquo;s clock)
                </label>
                <Input
                  id="breach-discovered-at"
                  type="datetime-local"
                  value={discoveredAt}
                  onChange={(e) => {
                    setDiscoveredAt(e.target.value);
                    setFormError(null);
                  }}
                  className="rounded-sm"
                />
              </div>
              <div className="space-y-1">
                <label htmlFor="breach-class" className="text-xs text-text-secondary">
                  Breach class (s26A)
                </label>
                <select
                  id="breach-class"
                  className={selectClasses}
                  value={breachClass}
                  onChange={(e) => setBreachClass(e.target.value as BreachClass)}
                >
                  {BREACH_CLASSES.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
              </div>
              <div className="space-y-1">
                <label htmlFor="breach-affected" className="text-xs text-text-secondary">
                  Affected individuals
                </label>
                <Input
                  id="breach-affected"
                  type="number"
                  min={0}
                  value={affectedCount}
                  onChange={(e) => {
                    setAffectedCount(e.target.value);
                    setFormError(null);
                  }}
                  className="rounded-sm"
                />
              </div>
              <div className="space-y-1">
                <label htmlFor="breach-containment" className="text-xs text-text-secondary">
                  Containment action (optional)
                </label>
                <Input
                  id="breach-containment"
                  value={containment}
                  onChange={(e) => setContainment(e.target.value)}
                  className="rounded-sm"
                />
              </div>
            </div>
            <div className="space-y-1">
              <label htmlFor="breach-description" className="text-xs text-text-secondary">
                Description (what happened, minimised)
              </label>
              <Input
                id="breach-description"
                value={description}
                onChange={(e) => {
                  setDescription(e.target.value);
                  setFormError(null);
                }}
                className="rounded-sm"
              />
            </div>
            {formError && (
              <p className="text-xs text-alert" role="alert">
                {formError}
              </p>
            )}
            <Button
              type="button"
              className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
              onClick={handleLog}
              disabled={logBreach.isPending}
              // P319/E3 (r3's L-02, WCAG 2.5.3 label-content-name): the
              // accessible name must CONTAIN the visible text ("Log
              // breach"), never replace it.
              aria-label="Log breach — record the suspected breach"
            >
              {logBreach.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
              ) : (
                "Log breach"
              )}
            </Button>
          </div>
        )}
        <Dialog open={assessTarget !== null} onOpenChange={(open) => !open && setAssessTarget(null)}>
          <DialogContent className="border-border bg-carbon">
            <DialogHeader>
              <DialogTitle className="font-display text-lg text-text-primary">
                Record the s26B assessment
              </DialogTitle>
              <DialogDescription className="text-text-secondary">
                The assessment decision and the two notification-duty stamps. A
                changed outcome supersedes and re-audits; the record is KEPT
                either way — even a not-notifiable conclusion survives
                (s26&rsquo;s own record-keeping duty).
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-2">
              <div className="space-y-1">
                <label htmlFor="assess-outcome" className="text-xs text-text-secondary">
                  Assessment outcome
                </label>
                <select
                  id="assess-outcome"
                  className={selectClasses}
                  value={outcome}
                  onChange={(e) => setOutcome(e.target.value as BreachOutcome)}
                >
                  {OUTCOMES.map((o) => (
                    <option key={o} value={o}>
                      {o}
                    </option>
                  ))}
                </select>
              </div>
              <div className="grid gap-2 md:grid-cols-2">
                <div className="space-y-1">
                  <label htmlFor="assess-pdpc" className="text-xs text-text-secondary">
                    PDPC notified at (optional)
                  </label>
                  <Input
                    id="assess-pdpc"
                    type="datetime-local"
                    value={pdpcAt}
                    onChange={(e) => setPdpcAt(e.target.value)}
                    className="rounded-sm"
                  />
                </div>
                <div className="space-y-1">
                  <label htmlFor="assess-individuals" className="text-xs text-text-secondary">
                    Individuals notified at (optional)
                  </label>
                  <Input
                    id="assess-individuals"
                    type="datetime-local"
                    value={individualsAt}
                    onChange={(e) => setIndividualsAt(e.target.value)}
                    className="rounded-sm"
                  />
                </div>
              </div>
              {assessError && (
                <p className="text-xs text-alert" role="alert">
                  {assessError}
                </p>
              )}
            </div>
            <DialogFooter className="gap-2">
              <Button
                type="button"
                variant="outline"
                className="rounded-sm border-border"
                onClick={() => setAssessTarget(null)}
              >
                Cancel
              </Button>
              <Button
                type="button"
                className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
                onClick={handleAssess}
                disabled={assessBreach.isPending}
              >
                {assessBreach.isPending ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                ) : (
                  "Record assessment"
                )}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </CardContent>
    </Card>
  );
}
