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

const STATUS_STYLES: Record<string, string> = {
  SUBMITTED: "bg-emerald-500/10 text-emerald-600",
  DECLARED: "bg-blue-500/10 text-blue-600",
  PENDING: "bg-amber-500/10 text-amber-600",
  OVERDUE_NEVER_SUBMITTED: "bg-red-500/10 text-red-600",
  EXCLUDED: "bg-muted text-muted-foreground",
};

const BADGES: Array<{ key: keyof CoveragePosition["totals"]; label: string }> = [
  { key: "submitted", label: "SUBMITTED" },
  { key: "declared", label: "DECLARED" },
  { key: "pending", label: "PENDING" },
  { key: "overdue", label: "OVERDUE" },
  { key: "excluded", label: "EXCLUDED" },
];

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

  const [form, setForm] = useState({
    document_ref: "",
    counterparty_name: "",
    document_date: "",
    net_amount: "",
    gst_amount: "",
    evidence_ref: "",
  });
  const [error, setError] = useState<string | null>(null);
  const [declared, setDeclared] = useState(false);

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
        direction: "INWARD",
        channel: "NON_PEPPOL",
        document_type: "INVOICE",
        document_ref: form.document_ref,
        document_date: form.document_date,
        counterparty_name: form.counterparty_name,
        supply_type: "STANDARD_RATED",
        net_amount: form.net_amount,
        gst_amount: form.gst_amount,
        evidence_ref: form.evidence_ref.trim() || null,
        submitted_at: new Date().toISOString(),
      });
      setDeclared(true);
      setForm({
        document_ref: "",
        counterparty_name: "",
        document_date: "",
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
            deadline (the GST filing date vs the document&apos;s own
            due date). The statuses are computed at the read: a row
            without evidence past its deadline is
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
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-5">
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

            {/* the never-submitted gap callout — the audit's own
                disclosure. P271: the UNEVIDENCED populations both fire
                it — never-attempted AND declared-but-unevidenced (a
                submitted_at without evidence_ref is the operator's
                own assertion of intent, never a statutory submission
                — the P263 doctrine); the green all-clear claims
                "evidence or an honest exclusion", so it must never
                fire over a DECLARED row (it carries neither). */}
            {(totals?.never_submitted ?? 0) + (totals?.declared ?? 0) > 0 ? (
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
                        <td className="py-1 pr-2">{row.deadline}</td>
                        <td className="py-1 pr-2">
                          <span
                            className={`rounded px-1.5 py-0.5 font-medium ${
                              STATUS_STYLES[row.submission_status] ??
                              "bg-muted text-muted-foreground"
                            }`}
                          >
                            {row.submission_status}
                          </span>
                        </td>
                        <td className="py-1 pr-2">
                          {row.evidence_ref ?? "—"}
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
                fabricated SUBMITTED. */}
            <div className="rounded-md border p-3">
              <div className="mb-2 text-sm font-medium">
                Declare a purchase document (INWARD, non-Peppol)
              </div>
              <div className="mb-2 text-xs text-muted-foreground">
                The document&apos;s own date, inside the return&apos;s period —
                the declaration is your assertion of intent; the IRAS
                submission reference only if you have one.
              </div>
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                <Input
                  aria-label="Document reference"
                  placeholder="Document reference (e.g. SUP-BILL-010)"
                  value={form.document_ref}
                  onChange={(e) =>
                    setForm({ ...form, document_ref: e.target.value })
                  }
                />
                <Input
                  aria-label="Counterparty name"
                  placeholder="Counterparty name"
                  value={form.counterparty_name}
                  onChange={(e) =>
                    setForm({ ...form, counterparty_name: e.target.value })
                  }
                />
                <Input
                  aria-label="Document date"
                  type="date"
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
                <Input
                  aria-label="GST amount"
                  placeholder="GST amount"
                  inputMode="decimal"
                  value={form.gst_amount}
                  onChange={(e) =>
                    setForm({ ...form, gst_amount: e.target.value })
                  }
                />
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
                  !form.counterparty_name ||
                  !form.document_date
                }
              >
                Declare document
              </Button>
            </div>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}
