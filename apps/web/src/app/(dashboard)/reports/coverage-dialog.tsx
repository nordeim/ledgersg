/**
 * P250 — the GST InvoiceNow coverage ledger's web surface (the
 * P249 backend's member panel, per
 * docs/REMEDIATION_PLAN_2026-12-18_P250.md): the CoverageDialog —
 * the distinct compliance ledger's honest posture on the reports
 * page (the per-return position beside the returns it covers).
 *
 * The disclosure doctrine: the never-submitted gap (the audit's
 * "required documents never attempted") and the activation honesty
 * (is_configured is the AP presence, NOT the C5/IRAS activation —
 * the H03 naming ask) render VERBATIM; the statuses are the
 * backend's own computed-at-read figures, never a client-side
 * re-derivation.
 *
 * Tailwind v4 discipline: only the compiled-in utility family —
 * no arbitrary-value runtime classes.
 */

import { useState } from "react";
import { useSubmitCoverageEvidence } from "@/hooks/use-organisation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

import {
  useCoveragePosition,
  useDeclareCoverageDocument,
} from "@/hooks/use-organisation";
import type { CoveragePosition } from "@/hooks/use-organisation";
import { ApiError } from "@/lib/api-client";
import { decimalPlacesOf, integerDigitsOf } from "@/lib/decimal-gate";

const STATUS_STYLES: Record<string, string> = {
  SUBMITTED: "bg-emerald-500/10 text-emerald-600",
  DECLARED: "bg-blue-500/10 text-blue-600",
  PENDING: "bg-amber-500/10 text-amber-600",
  OVERDUE_NEVER_SUBMITTED: "bg-red-500/10 text-red-600",
  EXCLUDED: "bg-muted text-muted-foreground",
  // P276 Wave B (report 7's LSG27-M04): the timeliness dimensions —
  // LATE_SUBMITTED rides the amber family (the warning tier, beside
  // the OVERDUE amber — the disclosure, never a gate); TIMING_UNKNOWN
  // rides the slate family (the information tier — an honest
  // unknown, never a red alarm).
  LATE_SUBMITTED: "bg-amber-500/15 text-amber-700",
  TIMING_UNKNOWN: "bg-slate-500/10 text-slate-600",
  // P281: the review tier — violet (the operator's own resolution,
  // never a red overdue alarm and never a silently green row)
  REVIEW_REQUIRED: "bg-violet-500/10 text-violet-600",
};

const BADGES: Array<{ key: keyof CoveragePosition["totals"]; label: string }> = [
  { key: "submitted", label: "SUBMITTED" },
  { key: "declared", label: "DECLARED" },
  { key: "pending", label: "PENDING" },
  { key: "overdue", label: "OVERDUE" },
  { key: "excluded", label: "EXCLUDED" },
  // P281: the review bucket — visible beside its peers (the P271
  // every-totals-member doctrine)
  { key: "review_required", label: "REVIEW" },
];

/** P276 Wave A — the manual-evidence UPGRADE affordance: a DECLARED
 * row (declared without its IRAS reference) gains its evidence
 * exactly once — the P275 backend's one-shot seam, surfaced at the
 * row it belongs to. The affordance is ABSENT on SUBMITTED rows (an
 * evidenced row never re-points) and on EXCLUDED rows (no evidence
 * lifetime at all). The submitted-at input is OPTIONAL: an omitted
 * timestamp reads TIMING_UNKNOWN on the honest position (never a
 * fabricated "now"). */
function EvidenceUpgradeCell({
  orgId,
  row,
}: {
  orgId: string;
  row: {
    direction: string;
    document_type: string;
    document_ref: string;
  };
}) {
  const submitEvidence = useSubmitCoverageEvidence(orgId);
  const [open, setOpen] = useState(false);
  const [ref, setRef] = useState("");
  const [submittedAt, setSubmittedAt] = useState("");
  const [error, setError] = useState<string | null>(null);

  if (!open) {
    return (
      <button
        type="button"
        className="rounded border border-input px-1.5 py-0.5 text-xs text-muted-foreground hover:bg-accent"
        onClick={() => {
          setOpen(true);
          setError(null);
        }}
      >
        Add evidence
      </button>
    );
  }
  return (
    <div className="flex flex-col gap-1">
      <Input
        placeholder="IRAS submission reference"
        value={ref}
        onChange={(e: React.ChangeEvent<HTMLInputElement>) => {
          setRef(e.target.value);
          setError(null);
        }}
        className="h-7 w-44"
      />
      <Input
        type="datetime-local"
        aria-label="Submitted at (optional)"
        value={submittedAt}
        onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
          setSubmittedAt(e.target.value)
        }
        className="h-7 w-44"
      />
      <div className="flex gap-1">
        <Button
          type="button"
          size="sm"
          disabled={!ref.trim() || submitEvidence.isPending}
          onClick={async () => {
            setError(null);
            try {
              await submitEvidence.mutateAsync({
                direction: row.direction,
                document_type: row.document_type,
                document_ref: row.document_ref,
                evidence_ref: ref.trim(),
                ...(submittedAt ? { submitted_at: submittedAt } : {}),
              });
              setOpen(false);
            } catch (err) {
              const message =
                err instanceof Error ? err.message : "The upgrade failed.";
              setError(message);
            }
          }}
        >
          Submit evidence
        </Button>
        <Button
          type="button"
          size="sm"
          variant="ghost"
          onClick={() => {
            setOpen(false);
            setError(null);
          }}
        >
          Cancel
        </Button>
      </div>
      {error ? (
        <div className="text-xs text-red-600">{error}</div>
      ) : null}
    </div>
  );
}

export function CoverageDialog({
  open,
  onClose,
  orgId,
  returnId,
}: {
  open: boolean;
  onClose: () => void;
  orgId: string;
  returnId?: string;
}) {
  const { data, isLoading } = useCoveragePosition(orgId, returnId);
  const declare = useDeclareCoverageDocument(orgId, returnId);

  // P273 (the immutable family the POST refuses with
  // coverage_period_filed): the form gates on the return's own status
  // — disclosed by the P273 additive read key — so the operator never
  // fills an unactionable form over a filed/amended/expired period.
  const IMMUTABLE_STATUSES = new Set(["FILED", "AMENDED", "EXPIRED"]);
  const periodFiled =
    data?.return.status !== undefined &&
    IMMUTABLE_STATUSES.has(data.return.status);

  const [form, setForm] = useState({
    document_ref: "",
    counterparty_name: "",
    document_date: "",
    // P273 (the write seam's affordance close): the POST's own full
    // vocabulary — the pre-P273 form hardcoded all three (INWARD /
    // INVOICE / STANDARD_RATED), leaving the honest exclusion
    // (OUT_OF_SCOPE + its reason), the EXEMPT/ZERO_RATED purchases,
    // the CREDIT_NOTE/DEBIT_NOTE purchases, and the OUTWARD
    // non-Peppol evidence UNDECLARABLE from the only UI write path
    // — while the gap callout instructed "Declare their evidence or
    // the honest exclusion below".
    direction: "INWARD",
    document_type: "INVOICE",
    supply_type: "STANDARD_RATED",
    exclusion_reason: "",
    net_amount: "",
    gst_amount: "",
    evidence_ref: "",
  });
  const [error, setError] = useState<string | null>(null);
  const [declared, setDeclared] = useState(false);

  // P323/Wave B (the zero-gate member's closure — the same-class sweep's
  // own register): the coverage service's `_amount` gates mirrored
  // client-side — a malformed ("abc"), non-finite ("Infinity"),
  // over-precise (>4 decimal places) or over-magnitude (>=10^15) amount
  // rode the full HTTP round-trip to the typed 400 `coverage_invalid_amount`
  // before the operator learned the bound. The counters ride the shared
  // decimal-gate module (the string's expanded form, never the float).
  const amountWithinBounds = (value: string): boolean => {
    const places = decimalPlacesOf(value);
    const digits = integerDigitsOf(value);
    return (
      places !== null && digits !== null && places <= 4 && digits <= 15
    );
  };
  const netAmountError =
    form.net_amount !== "" && !amountWithinBounds(form.net_amount);
  const gstAmountError =
    form.supply_type === "STANDARD_RATED" &&
    form.gst_amount !== "" &&
    !amountWithinBounds(form.gst_amount);

  const totals = data?.totals;

  async function onDeclare() {
    setError(null);
    setDeclared(false);
    try {
      // P272 (the write seam's evidence honesty): the form sends the
      // operator's OWN date (the pre-P272 form hardcoded today, which
      // the P256 period-membership check refused for every
      // past-period return — the dialog's primary use case) and NO
      // fabricated evidence: the pre-P272 form manufactured the
      // synthetic "DECLARED-{ref}" string the backend read as
      // SUBMITTED (statutory evidence the operator never supplied,
      // masking the P263/P271 DECLARED doctrine from the only UI
      // write path). Now the declaration of intent rides
      // submitted_at, and the IRAS reference rides the payload ONLY
      // when the operator has one.
      await declare.mutateAsync({
        // P273: the operator's OWN choices — the selects carry the
        // POST's full vocabulary (the pre-P273 form hardcoded
        // INWARD/INVOICE/STANDARD_RATED). The counterparty falls back
        // honestly: empty sends null (the backend's "Unknown
        // counterparty" fallback — the P272 null-honesty arm), and a
        // non-standard supply carries no GST (the A06 rule the
        // coverage_gst_not_allowed refusal guards at the server).
        direction: form.direction,
        channel: "NON_PEPPOL",
        document_type: form.document_type,
        document_ref: form.document_ref,
        document_date: form.document_date,
        counterparty_name: form.counterparty_name.trim() || null,
        supply_type: form.supply_type,
        net_amount: form.net_amount,
        gst_amount:
          form.supply_type === "STANDARD_RATED" ? form.gst_amount : "0",
        exclusion_reason:
          form.supply_type === "OUT_OF_SCOPE"
            ? form.exclusion_reason.trim() || null
            : null,
        evidence_ref: form.evidence_ref.trim() || null,
        submitted_at: new Date().toISOString(),
      });
      setDeclared(true);
      setForm({
        document_ref: "",
        counterparty_name: "",
        document_date: "",
        direction: "INWARD",
        document_type: "INVOICE",
        supply_type: "STANDARD_RATED",
        exclusion_reason: "",
        net_amount: "",
        gst_amount: "",
        evidence_ref: "",
      });
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else if (err instanceof Error) {
        setError(err.message);
      } else {
        setError("The declaration failed — try again.");
      }
    }
  }

  return (
    <Dialog open={open} onOpenChange={(next) => !next && onClose()}>
      <DialogContent className="max-h-[85vh] overflow-y-auto sm:max-w-3xl">
        <DialogHeader>
          <DialogTitle>GST InvoiceNow coverage</DialogTitle>
          <DialogDescription>
            The distinct compliance ledger — covered supplies AND
            purchases, Peppol and non-Peppol, with the earlier-of
            deadline (the return&apos;s actual filing date vs its
            filing due date). The statuses are computed at the read:
            a row without evidence past its deadline is
            OVERDUE_NEVER_SUBMITTED — never silently green.
          </DialogDescription>
        </DialogHeader>

        {isLoading ? (
          <div className="space-y-2" aria-label="loading">
            <Skeleton className="h-8 w-full" />
            <Skeleton className="h-8 w-2/3" />
            <Skeleton className="h-24 w-full" />
          </div>
        ) : !data ? (
          <p className="text-sm text-muted-foreground">
            The coverage position is unavailable — try again.
          </p>
        ) : (
          <div className="space-y-4">
            {/* the honest position badges (P271: the DECLARED member
                joins the P249-born four — the five disjoint buckets
                count every row exactly once) */}
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
              {/* P285/A4 (report 4 F-L01): six members at the small
                  tier — grid-cols-5 left the sixth badge orphaned
                  on its own row; two rows of three hold the
                  every-member doctrine without overflow. */}
              {BADGES.map(({ key, label }) => (
                <div
                  key={key}
                  className="rounded-md border p-2 text-center"
                  aria-label={`${label} ${totals?.[key] ?? 0}`}
                >
                  <div className="text-xs text-muted-foreground">
                    {label}
                  </div>
                  <div className="text-lg font-semibold">
                    {label} {totals?.[key] ?? 0}
                  </div>
                </div>
              ))}
            </div>

            {/* P286/E2 (the P285/B2 counters reach the operator): the
            additive disclosure — LATE_SUBMITTED/TIMING_UNKNOWN rows
            count inside SUBMITTED (an evidenced submission is a
            submission); this muted line is the honesty layer, never a
            hidden bucket. */}
            {(totals?.late_submitted ?? 0) > 0 ||
            (totals?.timing_unknown ?? 0) > 0 ? (
              <p
                className="mt-2 text-xs text-muted-foreground"
                data-testid="late-timing-disclosure"
              >
                {`${totals?.late_submitted ?? 0} late`}
                {" · "}
                {`${totals?.timing_unknown ?? 0} timing unknown`}
                {" — counted in SUBMITTED (the disclosure, never a hidden bucket)"}
              </p>
            ) : null}

            {/* the never-submitted gap callout — the audit's own
                disclosure. P271: the UNEVIDENCED populations both fire
                it — never-attempted AND declared-but-unevidenced (a
                submitted_at without evidence_ref is the operator's
                own assertion of intent, never a statutory submission
                — the P263 doctrine); the green all-clear claims
                "evidence or an honest exclusion", so it must never
                fire over a DECLARED row (it carries neither). */}
            {/* P274 (the false-all-clear family — six of the eight
                reports): the reconciliation counts gate the green
                message FIRST — a stale, over- or under-complete
                ledger never reads "every covered document carries
                its evidence" over a period the ledger cannot
                honestly describe. */}
            {(data.missing_source_rows ?? 0) > 0 ||
            (data.extra_source_rows ?? 0) > 0 ||
            (data.stale_source_rows ?? 0) > 0 ||
            data.activation.ledger_stale ? (
              <div className="rounded-md border border-amber-500/40 bg-amber-500/5 p-3 text-sm text-amber-700">
                <span className="font-semibold">
                  The coverage ledger needs a rebuild before its
                  position can be read honestly
                </span>{" "}
                —{" "}
                {(data.missing_source_rows ?? 0) > 0 &&
                  `${data.missing_source_rows} covered document(s) missing from the ledger. `}
                {(data.extra_source_rows ?? 0) > 0 &&
                  `${data.extra_source_rows} ledger row(s) no longer match the sources. `}
                {(data.stale_source_rows ?? 0) > 0 &&
                  `${data.stale_source_rows} row(s) carry stale content. `}
                Recompute the period&apos;s GST return to re-materialise
                the ledger (the write seam), then read the position
                again.
              </div>
            ) : (totals?.never_submitted ?? 0) + (totals?.declared ?? 0) > 0 ? (
              <div className="rounded-md border border-red-500/40 bg-red-500/5 p-3 text-sm text-red-700">
                <span className="font-semibold">
                  {(totals?.never_submitted ?? 0) + (totals?.declared ?? 0)} covered
                  document(s) with no submission evidence
                </span>{" "}
                — the coverage gap IRAS asks about (
                {(totals?.declared ?? 0) > 0 && (
                  <>
                    {totals?.declared} declared but unevidenced
                    {(totals?.never_submitted ?? 0) > 0 ? ", " : ""}
                  </>
                )}
                {(totals?.never_submitted ?? 0) > 0 && (
                  <>{totals?.never_submitted} never attempted</>
                )}
                ). Declare their evidence or the honest exclusion
                below.
              </div>
            ) : (totals?.review_required ?? 0) > 0 ? (
              // P285/A2 (reports 4 F-H05, 5 M-08, 6 M01): the review
              // warning — an unresolved classification is NOT a
              // compliance all-clear. The violet tier (the P280
              // vocabulary's own colour doctrine: review is a
              // classification debt, never a red breach).
              <div className="rounded-md border border-violet-500/40 bg-violet-500/5 p-3 text-sm text-violet-700">
                <span className="font-semibold">
                  {totals?.review_required} covered document(s) need their
                  tax classification resolved
                </span>{" "}
                — resolve the flagged documents&apos; supply types and
                recompute the period before reading this position as
                complete.
              </div>
            ) : (
              <div className="rounded-md border border-emerald-500/40 bg-emerald-500/5 p-3 text-sm text-emerald-700">
                Every covered document carries its submission evidence or
                an honest exclusion.
              </div>
            )}

            {/* the activation honesty — the H03 naming ask, verbatim */}
            <div className="rounded-md border bg-muted/30 p-3 text-xs text-muted-foreground">
              {data.activation.ap_configured
                ? "An access point is configured. "
                : "No access point is configured. "}
              is_configured reports the access-point presence only;
              C5/IRAS activation and SG Peppol Directory onboarding
              are the organisation&apos;s own setup and are not
              verified here.
            </div>

            {/* the ledger rows */}
            {data.rows.length === 0 ? (
              <p className="text-sm text-muted-foreground">
                No covered documents recorded for this period yet — the
                sales documents materialise when the ledger is built,
                and purchases arrive through the declaration below.
              </p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr className="border-b text-left text-muted-foreground">
                      <th className="py-1 pr-2">Ref</th>
                      <th className="py-1 pr-2">Direction</th>
                      <th className="py-1 pr-2">Channel</th>
                      <th className="py-1 pr-2">Counterparty</th>
                      <th className="py-1 pr-2">Deadline</th>
                      <th className="py-1 pr-2">Status</th>
                      <th className="py-1 pr-2">Evidence</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.rows.map((row) => (
                      <tr key={row.id} className="border-b align-top">
                        <td className="py-1 pr-2 font-medium">
                          {row.document_ref}
                          {row.exclusion_reason ? (
                            <div className="font-normal text-muted-foreground">
                              {row.exclusion_reason}
                            </div>
                          ) : null}
                        </td>
                        <td className="py-1 pr-2">{row.direction}</td>
                        <td className="py-1 pr-2">{row.channel}</td>
                        <td className="py-1 pr-2">
                          {row.counterparty_name}
                        </td>
                        <td className="py-1 pr-2">
                          {/* P285/A3 (reports 4 F-M05, 6 M01): the
                              effective deadline renders FIRST — the
                              operator sees the date the timeliness
                              assessment actually used (the early-filing
                              projection), never only the stored one. */}
                          {row.effective_deadline ?? row.deadline}
                        </td>
                        <td className="py-1 pr-2">
                          <span
                            className={`rounded px-1.5 py-0.5 font-medium ${
                              STATUS_STYLES[row.submission_status] ??
                              "bg-muted text-muted-foreground"
                            }`}
                          >
                            {row.submission_status}
                          </span>
                          {/* P281: the composition disclosure — the
                              review row's own resolution evidence
                              (the per-family amounts, one line, the
                              operator's own context) */}
                          {row.submission_status === "REVIEW_REQUIRED" &&
                          (row.components?.length ?? 0) > 0 ? (
                            <div className="mt-1 text-[11px] leading-tight text-muted-foreground">
                              {row.components
                                .map(
                                  (c) =>
                                    `${c.family} ${Number(c.net).toFixed(2)} (GST ${Number(c.gst).toFixed(2)})`
                                )
                                .join(" · ")}
                            </div>
                          ) : null}
                        </td>
                        <td className="py-1 pr-2">
                          {row.evidence_ref ?? (
                            row.submission_status === "DECLARED" ? (
                              // P276 Wave A: the one-shot upgrade
                              // affordance on the DECLARED row only
                              <EvidenceUpgradeCell
                                orgId={orgId}
                                row={row}
                              />
                            ) : (
                              "—"
                            )
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* the declaration form — the INWARD purchases / the non-Peppol evidence.
                P272: the operator's OWN date + the OPTIONAL IRAS
                reference — a declaration without a reference is the
                honest DECLARED status (the P263 doctrine), never a
                fabricated SUBMITTED.
                P273: the form's full vocabulary — the direction /
                document-type / supply-type selects (the POST's own
                documented use cases, reachable at last), the
                exclusion reason (required when OUT_OF_SCOPE — the A06
                invariant's client-side mirror), the period-bounded
                date input, and the filed-period gate. */}
            {periodFiled ? (
              <div className="rounded-md border border-amber-500/40 bg-amber-500/5 p-3 text-sm text-amber-700">
                The period&apos;s return is already filed — the coverage
                ledger for a filed period is the filed evidence, never
                rewritten. A new declaration belongs to the next open
                period.
              </div>
            ) : (
            <div className="rounded-md border p-3">
              <div className="mb-2 text-sm font-medium">
                Declare a document (purchase or non-Peppol evidence)
              </div>
              <div className="mb-2 text-xs text-muted-foreground">
                The document&apos;s own date, inside the return&apos;s period
                ({data.return.period_start} to {data.return.period_end})
                — the declaration is your assertion of intent; the IRAS
                submission reference only if you have one.
              </div>
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                <select
                  aria-label="Direction"
                  value={form.direction}
                  onChange={(e) =>
                    setForm({ ...form, direction: e.target.value })
                  }
                  className="flex h-10 w-full rounded-md border border-border bg-transparent px-3 py-2 text-sm"
                >
                  <option value="INWARD">
                    INWARD — a purchase received
                  </option>
                  <option value="OUTWARD">
                    OUTWARD — non-Peppol sales evidence
                  </option>
                </select>
                <select
                  aria-label="Document type"
                  value={form.document_type}
                  onChange={(e) =>
                    setForm({ ...form, document_type: e.target.value })
                  }
                  className="flex h-10 w-full rounded-md border border-border bg-transparent px-3 py-2 text-sm"
                >
                  <option value="INVOICE">INVOICE</option>
                  <option value="CREDIT_NOTE">CREDIT_NOTE</option>
                  <option value="DEBIT_NOTE">DEBIT_NOTE</option>
                </select>
                <select
                  aria-label="Supply type"
                  value={form.supply_type}
                  onChange={(e) =>
                    setForm({ ...form, supply_type: e.target.value })
                  }
                  className="flex h-10 w-full rounded-md border border-border bg-transparent px-3 py-2 text-sm"
                >
                  <option value="STANDARD_RATED">STANDARD_RATED</option>
                  <option value="ZERO_RATED">ZERO_RATED</option>
                  <option value="EXEMPT">EXEMPT</option>
                  <option value="OUT_OF_SCOPE">
                    OUT_OF_SCOPE (the honest exclusion)
                  </option>
                </select>
                <Input
                  aria-label="Document reference"
                  placeholder="Document reference (e.g. SUP-BILL-010)"
                  value={form.document_ref}
                  onChange={(e) =>
                    setForm({ ...form, document_ref: e.target.value })
                  }
                />
                <Input
                  aria-label="Counterparty name (optional)"
                  placeholder="Counterparty name (leave blank for Unknown counterparty)"
                  value={form.counterparty_name}
                  onChange={(e) =>
                    setForm({ ...form, counterparty_name: e.target.value })
                  }
                />
                <Input
                  aria-label="Document date"
                  type="date"
                  min={data.return.period_start}
                  max={data.return.period_end}
                  value={form.document_date}
                  onChange={(e) =>
                    setForm({ ...form, document_date: e.target.value })
                  }
                />
                <Input
                  aria-label="IRAS submission reference (optional)"
                  placeholder="IRAS submission reference (optional)"
                  value={form.evidence_ref}
                  onChange={(e) =>
                    setForm({ ...form, evidence_ref: e.target.value })
                  }
                />
                <Input
                  aria-label="Net amount"
                  placeholder="Net amount"
                  inputMode="decimal"
                  value={form.net_amount}
                  onChange={(e) =>
                    setForm({ ...form, net_amount: e.target.value })
                  }
                />
                {netAmountError ? (
                  <p
                    role="alert"
                    className="text-xs text-alert"
                    data-testid="coverage-net-amount-error"
                  >
                    The net amount must be a finite decimal number with at
                    most 4 decimal places and less than 10^15 (the same
                    bounds the coverage API carries).
                  </p>
                ) : null}
                <Input
                  aria-label="GST amount"
                  placeholder="GST amount"
                  inputMode="decimal"
                  disabled={form.supply_type !== "STANDARD_RATED"}
                  value={
                    form.supply_type === "STANDARD_RATED"
                      ? form.gst_amount
                      : "0"
                  }
                  onChange={(e) =>
                    setForm({ ...form, gst_amount: e.target.value })
                  }
                />
                {gstAmountError ? (
                  <p
                    role="alert"
                    className="text-xs text-alert"
                    data-testid="coverage-gst-amount-error"
                  >
                    The GST amount must be a finite decimal number with at
                    most 4 decimal places and less than 10^15 (the same
                    bounds the coverage API carries).
                  </p>
                ) : null}
                {form.supply_type === "OUT_OF_SCOPE" ? (
                  <Input
                    aria-label="Exclusion reason"
                    placeholder="Exclusion reason (required — why the document is out of scope)"
                    value={form.exclusion_reason}
                    onChange={(e) =>
                      setForm({ ...form, exclusion_reason: e.target.value })
                    }
                  />
                ) : null}
              </div>
              {error ? (
                <div className="mt-2 rounded bg-red-500/10 p-2 text-xs text-red-700">
                  {error}
                </div>
              ) : null}
              {declared ? (
                <div className="mt-2 rounded bg-emerald-500/10 p-2 text-xs text-emerald-700">
                  Declared — the row is in the ledger.
                </div>
              ) : null}
              <Button
                className="mt-2"
                size="sm"
                onClick={onDeclare}
                disabled={
                  declare.isPending ||
                  !form.document_ref ||
                  !form.document_date ||
                  (form.supply_type === "OUT_OF_SCOPE" &&
                    !form.exclusion_reason.trim()) ||
                  // P323: the amounts must pass the mirrored gates — the
                  // empty amount rides the same disabled state as the
                  // empty ref/date (the backend's own `Decimal("")`
                  // refusal), never a round-trip
                  !amountWithinBounds(form.net_amount) ||
                  !amountWithinBounds(
                    form.supply_type === "STANDARD_RATED"
                      ? form.gst_amount
                      : "0"
                  )
                }
              >
                Declare document
              </Button>
            </div>
            )}
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}
