"use client";

import * as React from "react";
import Link from "next/link";
import {
  Loader2,
  Building2,
  ShieldAlert,
  CheckCircle2,
} from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
// P328/Wave B: the step-up retry path's feedback lane — the two codes
// the P327 hook-level skip silenced need their explicit callsite branch
// (the retry runs with the filing dialog closed; the callsite is the
// only surface left).
import { toast } from "@/hooks/use-toast";
// P21/FE-M3: the shared date helpers (isoYearOf + localTodayISO).
import { isoYearOf, localTodayISO } from "@/shared/format";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { TablePagination } from "@/components/ui/table-pagination";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { useAuth } from "@/providers/auth-provider";
import {
  useFinancialReport,
  useAgedReport,
  useGSTReturns,
  useGenerateGSTReturn,
  useFileGSTReturn,
  useReviewGSTReturn,
  useAmendGSTReturn,
  usePayGSTReturn,
  useCreateGSTReturnPeriods,
  useGSTDeadlines,
  useGSTReturn,
  useTurnoverStatus,
  type FinancialReportLine,
  useLinkCashEvidence,
  useSettlementPosition,
  // P319/D (r3's M-03, the UI-flow closure): the four seams that had
  // no frontend caller — the F7 request, the deadline extension, the
  // retained-asset schedule, and the declare-final declarations.
  useRequestF7,
  useExtendF7Deadline,
  useAddRetainedAsset,
  useDeleteRetainedAsset,
  useDeclareFinal,
} from "@/hooks/use-reports";
import { usePayments } from "@/hooks/use-banking";
import { ApiError } from "@/lib/api-client";
// P137/H-02 (the second leg): the per-operation step-up surface — the
// filing action's typed 403 branch (the MFA-enabled filer without a
// fresh window) renders the prompt; the verified retry re-fires the
// same mutation.
import { StepUpPrompt } from "@/app/(dashboard)/_components/step-up-prompt";
import { EnrolmentRequiredPanel } from "@/app/(dashboard)/_components/enrolment-required-panel";
import { PaymentDialog } from "./payment-dialog";
import { SettlementDialog } from "./settlement-dialog";
import { CoverageDialog } from "./coverage-dialog";
import { F7ProposalDialog } from "./f7-proposal-dialog";
import { FilingDeclarationCard } from "./filing-declaration-card";
import { F7RequestDialog } from "./f7-request-dialog";
import { ReviewFiguresDialog } from "./review-figures-dialog";
import { F7DeadlineDialog } from "./f7-deadline-dialog";
import { RetainedAssetsDialog } from "./retained-assets-dialog";
import { DeclareFinalDialog } from "./declare-final-dialog";

// P198 (L-02-r2's consumer half): the returns list's page size — the
// contacts surface's own CONTACTS_PAGE_SIZE mirror.
const RETURNS_PAGE_SIZE = 20;

/**
 * Real reports page (P8/R-7 — replaced the static Generate-button shell).
 * Statements, the GST F5 lifecycle and aged AR/AP all read live data.
 */

// P21/FE-M3: local calendar day (was UTC — yesterday for users behind
// UTC; the shared helper owns the derivation).
function todayISO(): string {
  return localTodayISO();
}

function firstOfYearISO(): string {
  return `${new Date().getFullYear()}-01-01`;
}

function formatAmount(value: string | undefined): string {
  if (value === undefined) return "—";
  const n = Number(value);
  if (Number.isNaN(n)) return value;
  return n.toLocaleString("en-SG", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function PaidBadge() {
  return (
    <Badge variant="default" className="bg-accent-primary text-void">
      Paid
    </Badge>
  );
}

function StatusBadge({ status }: { status: string }) {
  const variant =
    status === "FILED"
      ? "default"
      : status === "COMPUTED" || status === "REVIEWED"
        ? "secondary"
        : status === "AMENDED"
          ? "outline"
          : "destructive";
  return <Badge variant={variant}>{status}</Badge>;
}

function ReportRows({ lines, amountLabel }: { lines: FinancialReportLine[]; amountLabel: string }) {
  if (lines.length === 0) {
    return (
      <p className="py-6 text-center text-sm text-text-secondary">
        No activity in this period.
      </p>
    );
  }
  return (
    <table className="w-full text-sm">
      <thead>
        <tr className="border-b border-border text-left text-text-muted">
          <th scope="col" className="py-2 pr-4 font-medium">Code</th>
          <th scope="col" className="py-2 pr-4 font-medium">Account</th>
          <th scope="col" className="py-2 text-right font-medium">{amountLabel}</th>
        </tr>
      </thead>
      <tbody>
        {lines.map((line) => (
          <tr key={line.account_code} className="border-b border-border/50">
            <td className="py-2 pr-4 font-mono text-xs text-text-secondary">{line.account_code}</td>
            <td className="py-2 pr-4 text-text-primary">{line.account_name}</td>
            <td className="py-2 text-right font-mono text-text-primary">
              {formatAmount(line.amount)}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export function ReportsClient() {
  const { currentOrg, isLoading: authLoading, hasPermission } = useAuth();
  const orgId = currentOrg?.id ?? null;

  const [startDate, setStartDate] = React.useState(firstOfYearISO());
  const [endDate, setEndDate] = React.useState(todayISO());
  const [asAt, setAsAt] = React.useState(todayISO());

  const pl = useFinancialReport(orgId, "profit_loss", {
    start_date: startDate,
    end_date: endDate,
  });
  const bs = useFinancialReport(orgId, "balance_sheet", { as_at_date: asAt });
  const tb = useFinancialReport(orgId, "trial_balance", { as_at_date: asAt });
  const agedAr = useAgedReport(orgId, "receivables", asAt);
  const agedAp = useAgedReport(orgId, "payables", asAt);
  // P21/FE-M3: the GST year read lexically — new Date(asAt).getFullYear()
  // read the RUNNER's year (2025 for "2026-01-01" behind UTC) and the F5
  // tab queried the wrong year's returns.
  const gstYear = React.useMemo(() => isoYearOf(asAt), [asAt]);
  // P198 (L-02-r2's consumer half): the returns list ADOPTS the paginated
  // envelope — the contacts surface's own mirror (RETURNS_PAGE_SIZE + the
  // offset state + the shared TablePagination). The P27/FE-M3 contract:
  // the switched org is never fetched at a stale offset — the render-time
  // reset (the P25/FE-L3 ledger contract), never an effect (an effect's
  // reset fires a render too late: the new year's FIRST fetch would ride
  // the stale offset).
  const [returnsOffset, setReturnsOffset] = React.useState(0);
  const [lastReturnsOrgId, setLastReturnsOrgId] = React.useState(orgId);
  if (orgId !== lastReturnsOrgId) {
    setLastReturnsOrgId(orgId);
    setReturnsOffset(0);
  }
  const gstReturns = useGSTReturns(orgId, gstYear, {
    limit: RETURNS_PAGE_SIZE,
    offset: returnsOffset,
  });
  const returnsCount = gstReturns.data?.count ?? 0;
  const generateReturn = useGenerateGSTReturn(orgId ?? "");
  const fileReturn = useFileGSTReturn(orgId ?? "");
  // P10/H-3: the full F5 lifecycle — review/amend actions, the deadlines
  // banner, and period creation from the UI (the hooks existed; only
  // compute/file were wired, and the computed boxes never rendered).
  const reviewReturn = useReviewGSTReturn(orgId ?? "");
  const amendReturn = useAmendGSTReturn(orgId ?? "");
  const createPeriods = useCreateGSTReturnPeriods(orgId ?? "");
  const gstDeadlines = useGSTDeadlines(orgId);
  // P155/M-07 (audit 2): the GST-registration turnover monitor — the
  // live rolling-12-month status read (the banner below renders for a
  // monitored org at WATCH and above).
  const turnoverStatus = useTurnoverStatus(orgId);
  const [amending, setAmending] = React.useState<string | null>(null);
  // P150/Leg B: the payment panel's open state (the return id)
  const [paying, setPaying] = React.useState<string | null>(null);
  // P153/M-04: the F7 assistance view's open state (the DRAFT F7 row)
  const [f7ProposalFor, setF7ProposalFor] = React.useState<{
    id: string;
    period_start: string;
    period_end: string;
  } | null>(null);
  const payReturn = usePayGSTReturn(orgId ?? "");
  // P246: the settlement-ledger surface — the dialog's open state +
  // the position query + the link-cash mutation (the org's payment
  // picker rides the banking hook)
  const [settlingFor, setSettlingFor] = React.useState<string | null>(null);
  // P250: the GST InvoiceNow coverage ledger's member surface —
  // the per-return posture (the P246 Settlement precedent)
  const [coverageFor, setCoverageFor] = React.useState<string | null>(null);
  // P319/D (r3's M-03, the UI-flow closure): the four new flows' open
  // states — the F7 request (a FILED row), the deadline extension (an
  // active F7), the F8 retained-asset schedule, and the F8
  // declare-final declarations. Each rides the per-return id pattern
  // the Payment/Settlement/Coverage family established.
  const [requestingF7, setRequestingF7] = React.useState<{
    id: string;
    period_start: string;
    period_end: string;
  } | null>(null);
  // P321/Wave A: the review-figures lane's own target — the row whose
  // figures the reviewer certifies through the dialog (the P319
  // capability's own UI lane; the plain one-click review stays the
  // fast path beside it).
  const [certifyingFiguresFor, setCertifyingFiguresFor] = React.useState<{
    id: string;
    period_start: string;
    period_end: string;
  } | null>(null);
  const [extendingF7, setExtendingF7] = React.useState<{
    id: string;
    filing_due_date: string;
  } | null>(null);
  const [retainedAssetsFor, setRetainedAssetsFor] = React.useState<{
    id: string;
    period_start: string;
    period_end: string;
  } | null>(null);
  const [declaringFinalFor, setDeclaringFinalFor] = React.useState<string | null>(
    null
  );
  const requestF7 = useRequestF7(orgId ?? "");
  const extendF7Deadline = useExtendF7Deadline(orgId ?? "");
  // P334/G1 (report 4's L-09): the deadline extension rides the FILING
  // step-up window (the backend gate landed this wave) — the P330/D2
  // amend pattern: the typed 403 yields the dialog to the prompt, and
  // the verified retry re-fires the captured extension.
  const [extendStepUp, setExtendStepUp] = React.useState(false);
  const [extendStepUpFactor, setExtendStepUpFactor] = React.useState<"totp" | "webauthn">(
    "totp"
  );
  const [extendStepUpPending, setExtendStepUpPending] = React.useState<{
    returnId: string;
    new_deadline: string;
    reason: string;
  } | null>(null);
  // P335/L4: the backend's own refusal copy rides the prompt — a second
  // 403 after a successful verify (sid-lineage change: "re-login is the
  // remedy") used to re-render a bare prompt and the remedy never showed.
  const [extendStepUpNote, setExtendStepUpNote] = React.useState<string | null>(null);
  const handleExtendStepUpVerified = () => {
    const pending = extendStepUpPending;
    setExtendStepUp(false);
    setExtendStepUpNote(null);
    if (pending) {
      extendF7Deadline.mutate(pending, {
        // P335/L3: close only THIS extension's dialog — one opened since
        // the retry began (another row) must survive the success toast.
        // P335/L5: the same for the captured payload — a LATER arm's
        // prompt (armed while this retry was in flight) must keep its own
        // payload, or its Verify is a silent no-op. The note needs no
        // clear here: it was cleared at verify, so a non-null note can
        // only belong to a later arm.
        onSuccess: () => {
          setExtendingF7((cur) => (cur?.id === pending.returnId ? null : cur));
          setExtendStepUpPending((cur) => (cur === pending ? null : cur));
        },
        onError: (error: Error) => {
          if (error instanceof ApiError && error.code === "mfa_step_up_required") {
            setExtendStepUpPending(pending);
            setExtendStepUpFactor(
              error.details?.factor === "webauthn" ? "webauthn" : "totp"
            );
            setExtendStepUpNote(error.message);
            setExtendStepUp(true);
          } else if (
            error instanceof ApiError &&
            error.code === "mfa_enrolment_required"
          ) {
            setEnrolmentRequired(true);
            setExtendStepUpPending(null);
            setExtendStepUpNote(null);
          } else {
            setExtendStepUpPending(null);
            setExtendStepUpNote(null);
          }
        },
      });
    }
  };
  // P336/E1 (REG-01's web half): the F7 REQUEST rides the FILING step-up
  // window too (the backend gate landed in B1 — a statutory submission to
  // IRAS carries both halves of the filing gate). Before this the lane
  // had no 403 branch at all: an MFA-enabled filer met the typed refusal
  // with the raw "Requesting the F7 failed" toast and no way to open the
  // window. The extend/amend pattern verbatim: the typed 403 yields the
  // reason dialog to the prompt with the request payload captured, Verify
  // re-fires the SAME payload, a second 403 carries the backend's remedy
  // copy, and the enrolment flavour routes to the persistent panel.
  const [requestF7StepUp, setRequestF7StepUp] = React.useState(false);
  const [requestF7StepUpFactor, setRequestF7StepUpFactor] = React.useState<
    "totp" | "webauthn"
  >("totp");
  const [requestF7StepUpPending, setRequestF7StepUpPending] = React.useState<{
    returnId: string;
    reason: string;
  } | null>(null);
  const [requestF7StepUpNote, setRequestF7StepUpNote] = React.useState<string | null>(null);
  const handleRequestF7StepUpVerified = () => {
    const pending = requestF7StepUpPending;
    setRequestF7StepUp(false);
    setRequestF7StepUpNote(null);
    if (pending) {
      requestF7.mutate(pending, {
        // P335/L5 (the extend twin): the success clears only ITS OWN
        // captured payload — a later arm's prompt (armed while this retry
        // was in flight) keeps its payload. The reason dialog already
        // yielded to the prompt, so there is no dialog left to close.
        onSuccess: () => {
          setRequestF7StepUpPending((cur) => (cur === pending ? null : cur));
        },
        onError: (error: Error) => {
          if (error instanceof ApiError && error.code === "mfa_step_up_required") {
            // P335/L4: the refusal's own copy rides the re-opened prompt —
            // on a second 403 it is the only place the remedy reaches the
            // operator (the hook skips the toast for every MFA code).
            setRequestF7StepUpPending(pending);
            setRequestF7StepUpFactor(
              error.details?.factor === "webauthn" ? "webauthn" : "totp"
            );
            setRequestF7StepUpNote(error.message);
            setRequestF7StepUp(true);
          } else if (
            error instanceof ApiError &&
            error.code === "mfa_enrolment_required"
          ) {
            setEnrolmentRequired(true);
            setRequestF7StepUpPending(null);
            setRequestF7StepUpNote(null);
          } else {
            // every OTHER refusal toasts exactly once in the HOOK (the
            // P333/B doctrine); the callsite only drops the captured
            // payload so a later verify never re-fires a stale request
            setRequestF7StepUpPending(null);
            setRequestF7StepUpNote(null);
          }
        },
      });
    }
  };
  const addRetainedAsset = useAddRetainedAsset(orgId ?? "");
  const removeRetainedAsset = useDeleteRetainedAsset(orgId ?? "");
  const declareFinal = useDeclareFinal(orgId ?? "");
  // the F8 surfaces' own detail reads (the schedule + the declaration
  // echo ride the return detail) — the RetainedAssets/Coverage
  // precedent's own per-return query shape.
  const retainedAssetsDetail = useGSTReturn(
    orgId,
    retainedAssetsFor ? retainedAssetsFor.id : null
  );
  const declareFinalDetail = useGSTReturn(orgId, declaringFinalFor);
  const settlementPosition = useSettlementPosition(
    orgId ?? "",
    settlingFor
  );
  const linkCash = useLinkCashEvidence(orgId ?? "");
  const [linkErrorCode, setLinkErrorCode] = React.useState<string | null>(
    null
  );
  // the org's payments — the link-cash picker's options (the
  // banking family's own query, RECEIVED rows)
  const payments = usePayments(orgId, { payment_type: "RECEIVED" });

  // P173 (the sid-seam repair's web half): the payment action's
  // step-up state — the typed 403 refusal renders the prompt (the
  // refusal IS the disclosure); the verified retry re-fires the SAME
  // pay mutation with the captured payload unchanged (the P137
  // banking-forms doctrine, the filing flow's own reports
  // precedent). Before this, the pay flow rendered only the generic
  // error toast on mfa_step_up_required.
  const [payStepUp, setPayStepUp] = React.useState(false);
  // P177 (the five-surface batch): the enrolment-flavour refusal's
  // persistent surface — shared by the pay and file flows (the same
  // panel, the login-page P157 copy class).
  const [enrolmentRequired, setEnrolmentRequired] = React.useState(false);
  // P330/D2 (the 2026-12-29 audit report 4's M-03): the AMEND action's
  // step-up — the backend requires the gst_amend window at the amend
  // seam, but the page submitted with no prompt, so an MFA-enrolled
  // filer met the typed 403 with only an error toast. The captured
  // reason re-fires on verify (the P173/P328 captured-payload doctrine).
  const [amendStepUp, setAmendStepUp] = React.useState(false);
  const [amendStepUpFactor, setAmendStepUpFactor] = React.useState<
    "totp" | "webauthn"
  >("totp");
  const [amendStepUpPending, setAmendStepUpPending] = React.useState<{
    returnId: string;
    reason: string;
  } | null>(null);
  const [amendStepUpNote, setAmendStepUpNote] = React.useState<string | null>(null);
  const handleAmendStepUpVerified = () => {
    const pending = amendStepUpPending;
    setAmendStepUp(false);
    setAmendStepUpNote(null);
    if (pending) {
      amendReturn.mutate(pending, {
        // P334/E3: clear the captured payload on success too — the filing
        // twin's symmetry; a stale reason never survives a completed amend.
        // P335/L5: only THIS retry's payload — a later arm's prompt keeps
        // its own (the note: cleared at verify, never here).
        onSuccess: () => {
          setAmending(null);
          setAmendStepUpPending((cur) => (cur === pending ? null : cur));
        },
        onError: (error: Error) => {
          if (error instanceof ApiError && error.code === "mfa_step_up_required") {
            setAmendStepUpPending(pending);
            setAmendStepUpFactor(
              error.details?.factor === "webauthn" ? "webauthn" : "totp"
            );
            setAmendStepUpNote(error.message);
            setAmendStepUp(true);
          } else if (
            error instanceof ApiError &&
            error.code === "mfa_enrolment_required"
          ) {
            // the P329 twin: the enrolment code the hook skips — the
            // persistent panel is the feedback, the captured reason clears
            setEnrolmentRequired(true);
            setAmendStepUpPending(null);
            setAmendStepUpNote(null);
          } else {
            // P333/B: every OTHER refusal — typed or not, a transport
            // fault included — toasts exactly once in the HOOK (the
            // usePayGSTReturn pattern). The pre-P333 catch-alls here
            // toasted the same faults a second time. The callsite keeps
            // only what the hook does not cover: clearing the captured
            // reason, so a later verify never re-fires a stale payload.
            setAmendStepUpPending(null);
            setAmendStepUpNote(null);
          }
        },
      });
    }
  };
  const [payStepUpFactor, setPayStepUpFactor] = React.useState<
    "totp" | "webauthn"
  >("totp");
  const [payStepUpPending, setPayStepUpPending] = React.useState<{
    returnId: string;
    payment_date: string;
    payment_amount: string;
    payment_reference: string;
  } | null>(null);
  const handlePayStepUpVerified = () => {
    const pending = payStepUpPending;
    setPayStepUp(false);
    if (pending) {
      // P175: the retry re-arms the typed-403 branch (the P174
      // banking-forms' doctrine) — a SECOND refusal re-opens the
      // prompt, never the generic toast's silent dead end.
      payReturn.mutate(pending, {
        onSuccess: () => setPaying(null),
        onError: (error: Error) => {
          if (
            error instanceof ApiError &&
            error.code === "mfa_step_up_required"
          ) {
            setPayStepUpPending(pending);
            setPayStepUpFactor(
              error.details?.factor === "webauthn" ? "webauthn" : "totp"
            );
            setPayStepUp(true);
          } else if (
            // P329 (the P328 closure's own missing third code, the
            // pay twin): the enrolment code the pay hook skips (the
            // P177 row) has no surface at the retry — the persistent
            // panel is the feedback, the captured payload clears (the
            // banking retry handlers' own doctrine: "every retry path
            // handles the typed refusals it can meet").
            error instanceof ApiError &&
            error.code === "mfa_enrolment_required"
          ) {
            setEnrolmentRequired(true);
            setPayStepUpPending(null);
          }
        },
      });
    }
  };

  // P145 (audit 1's H-02/H-03): the filing-confirmation dialog state —
  // the one-click FILED transition is gone; the dialog discloses the
  // period lock + the myTax transcription boundary (LedgerSG does not
  // submit to IRAS) and collects the myTax acknowledgement.
  // P176 (Leg D, the H-03 residual): the acknowledgement is REQUIRED —
  // IRAS e-filing always yields a reference; recording it is the
  // statutory evidence the P151 declaration promised (the API boundary
  // refuses a missing/blank reference; this gate never wastes the
  // round trip).
  const [filingConfirm, setFilingConfirm] = React.useState<{
    id: string;
    reference: string;
  } | null>(null);
  const [filingReferenceError, setFilingReferenceError] =
    React.useState(false);
  // P326/Wave B (the P325/L-3 API lane's own UI half): the filer's
  // attestation for the zero-basis residual state — the dialog rides
  // the return detail's apportionment block (residual input tax with
  // NO attribution basis — recovery_rate null, the serializer's own
  // mirror of the service gate's apportionment_rate) and gates the
  // submit on the checkbox (the P176 required-reference precedent —
  // never a wasted round trip).
  const [filingResidualAcknowledged, setFilingResidualAcknowledged] =
    React.useState(false);
  const [filingResidualAlert, setFilingResidualAlert] = React.useState(false);
  const filingDetail = useGSTReturn(
    orgId,
    filingConfirm ? filingConfirm.id : null
  );
  const filingApportionment = filingDetail.data?.apportionment;
  const zeroBasisResidual =
    !!filingApportionment &&
    Number(filingApportionment.residual_input_tax) > 0 &&
    (filingApportionment.recovery_rate ?? null) === null;
  const [showCreatePeriods, setShowCreatePeriods] = React.useState(false);
  const [expandedBoxes, setExpandedBoxes] = React.useState<string | null>(null);
  // P137/H-02 (the second leg): the filing action's step-up state —
  // the typed 403 refusal renders the prompt (the refusal IS the
  // disclosure); the verified retry re-fires the same file mutation.
  const [filingStepUp, setFilingStepUp] = React.useState(false);
  // P139/H-02: the refusal's own factor disclosure (details.factor)
  const [filingStepUpFactor, setFilingStepUpFactor] = React.useState<
    "totp" | "webauthn"
  >("totp");
  // P175 (the cycle's NEW-A): the pending payload carries the FULL
  // first-attempt shape — filing_reference included. The id-only
  // capture silently dropped the myTax acknowledgement on the
  // verified retry (statutory evidence loss on the MFA path — the
  // P173 pay flow's captured-payload doctrine, carried back to the
  // filing surface that inspired it).
  const [filingStepUpPending, setFilingStepUpPending] = React.useState<{
    returnId: string;
    filing_reference?: string;
    // P326/Wave B: the full-payload-capture doctrine — the verified
    // retry re-fires the ACKNOWLEDGED filing (the attestation must
    // not silently drop on the MFA path).
    residual_acknowledged?: boolean;
  } | null>(null);

  // P335/L2: the step-up lanes are ORG-SCOPED. A prompt armed for org A
  // used to survive a switch to org B (the render-time reset above clears
  // only the pagination offset): Verify then re-fired A's payload against
  // B — a confusing 400 after a successful verification. Same convention
  // as that reset (render-time, never an effect).
  const [lastLanesOrgId, setLastLanesOrgId] = React.useState(orgId);
  if (orgId !== lastLanesOrgId) {
    setLastLanesOrgId(orgId);
    setExtendStepUp(false);
    setExtendStepUpPending(null);
    setExtendStepUpNote(null);
    // P336/E1: the F7 request lane is org-scoped like its siblings — a
    // prompt armed for org A must never re-fire A's request against B.
    setRequestF7StepUp(false);
    setRequestF7StepUpPending(null);
    setRequestF7StepUpNote(null);
    setAmendStepUp(false);
    setAmendStepUpPending(null);
    setAmendStepUpNote(null);
    setPayStepUp(false);
    setPayStepUpPending(null);
    setFilingStepUp(false);
    setFilingStepUpPending(null);
    setExtendingF7(null);
    setRequestingF7(null);
    setAmending(null);
    setPaying(null);
  }
  // P154 (audit 1's M-07): the segregation refusal's in-dialog
  // disclosure — the typed reviewer_filer_same refusal renders the
  // actionable copy (the step-up branch's own pattern) instead of the
  // generic toast.
  const [filingSegregationError, setFilingSegregationError] = React.useState(
    false
  );
  // P248 (the trio's LAST row): the refusal's sole-filer four-eyes
  // flavour — the backend's own remedy copy names the break-glass
  // record; the disclosure links the settings card.
  const [filingSegregationSoleFiler, setFilingSegregationSoleFiler] =
    React.useState(false);

  // P137 (the second leg): the verified retry — the window is open, the
  // same filing mutation re-fires with the FULL captured payload.
  // P175: the retry re-arms the typed-403 branch (the P174 banking
  // forms' doctrine) — a SECOND refusal re-opens the prompt, never
  // the generic toast's silent dead end; every other error keeps
  // the hook's toast surface.
  const handleFilingStepUpVerified = () => {
    const pending = filingStepUpPending;
    setFilingStepUp(false);
    if (pending) {
      fileReturn.mutate(pending, {
        onSuccess: () => setFilingStepUpPending(null),
        onError: (error: Error) => {
          if (
            error instanceof ApiError &&
            error.code === "mfa_step_up_required"
          ) {
            setFilingStepUpPending(pending);
            setFilingStepUpFactor(
              error.details?.factor === "webauthn" ? "webauthn" : "totp"
            );
            setFilingStepUp(true);
          } else if (
            // P328/Wave B (the P327 skip's own blast radius, closed):
            // the two codes the hook-level skip silenced surface HERE
            // first on an MFA-enabled filer — the step-up gate runs
            // BEFORE the segregation/residual gates, so the first
            // submit never evaluated them; the retry does, with the
            // filing dialog CLOSED (it yielded to this prompt) — so
            // the in-dialog surfaces the P327 skip cited cannot
            // render. The callsite toasts the refusal's own message:
            // the retry path's explicit branch (the P176 blast-radius
            // doctrine — every consumer of a removed surface gets the
            // new surface or an explicit branch; the retry was the
            // consumer the P327 wave missed).
            error instanceof ApiError &&
            (error.code === "residual_input_tax_unacknowledged" ||
              error.code === "reviewer_filer_same")
          ) {
            toast({
              title: "Filing refused",
              description: error.message,
              variant: "error",
            });
            setFilingStepUpPending(null);
          } else if (
            // P329 (the P328 closure's own missing third code): the
            // enrolment flavour the hook ALSO skips (the P177 row —
            // "the panel IS the feedback") has no surface at the
            // retry — setEnrolmentRequired is set only by the
            // first-submit dialog branch, which never runs here —
            // so the branch the banking retry handlers already carry
            // ("every retry path handles the typed refusals it can
            // meet", receive-payment-form's own doctrine) lands on
            // the reports lane: the persistent panel renders, the
            // captured payload clears.
            error instanceof ApiError &&
            error.code === "mfa_enrolment_required"
          ) {
            setEnrolmentRequired(true);
            setFilingStepUpPending(null);
          }
        },
      });
    }
  };

  if (authLoading) {
    return (
      /* P20/FE-L3: a live region — async loading states were silent to
         screen readers (WCAG 4.1.3 status messages). */
      <div
        role="status"
        aria-live="polite"
        className="flex items-center justify-center gap-2 py-24 text-text-secondary"
      >
        <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
        <span>Loading reports…</span>
      </div>
    );
  }

  // P7/F-12: an authenticated user with no organisation is not an error.
  if (!currentOrg) {
    return (
      <Card className="border-border bg-carbon">
        <CardContent className="flex flex-col items-center gap-3 py-16">
          <Building2 className="h-8 w-8 text-accent-secondary" />
          <p className="font-medium text-text-primary">No organisation selected</p>
          <p className="text-sm text-text-secondary">
            Select an organisation to view its reports.
          </p>
        </CardContent>
      </Card>
    );
  }
  // P11/L-1: Review/File/Amend are the GST-filer's acts — members saw the
  // buttons and got 403 error toasts (the backend gates can_file_gst).
  // Computed after the no-org guard: permission checks need the org context.
  const canFileGst = hasPermission("can_file_gst");

  const reportsPermissionError = [pl, bs, tb, agedAr, agedAp].some(
    (q) => q.error instanceof ApiError && (q.error as ApiError).status === 403
  );
  if (reportsPermissionError) {
    return (
      <Card className="border-border bg-carbon">
        <CardContent className="flex flex-col items-center gap-3 py-16">
          <ShieldAlert className="h-8 w-8 text-alert" />
          <p className="font-medium text-text-primary">Reports permission required</p>
          <p className="text-sm text-text-secondary">
            Your role does not include the reports permission. Ask a manager to
            grant <code>can_view_reports</code>.
          </p>
        </CardContent>
      </Card>
    );
  }

  const dateControls = (
    <div className="flex flex-wrap items-end gap-4">
      <div className="space-y-1">
        <label htmlFor="report-start" className="text-xs font-medium text-text-secondary">
          From
        </label>
        <Input
          id="report-start"
          type="date"
          value={startDate}
          onChange={(e) => setStartDate(e.target.value)}
          className="h-9 w-40 border-border bg-surface"
        />
      </div>
      <div className="space-y-1">
        <label htmlFor="report-end" className="text-xs font-medium text-text-secondary">
          To
        </label>
        <Input
          id="report-end"
          type="date"
          value={endDate}
          onChange={(e) => setEndDate(e.target.value)}
          className="h-9 w-40 border-border bg-surface"
        />
      </div>
      <div className="space-y-1">
        <label htmlFor="report-as-at" className="text-xs font-medium text-text-secondary">
          As at
        </label>
        <Input
          id="report-as-at"
          type="date"
          value={asAt}
          onChange={(e) => {
            setAsAt(e.target.value);
            // P198: the year rides the as-at date — the restart batches
            // into the SAME event (one render, one fetch at offset 0 —
            // the contacts debounce-timer contract, never a stale-offset
            // first fetch)
            setReturnsOffset(0);
          }}
          className="h-9 w-40 border-border bg-surface"
        />
      </div>
    </div>
  );

  const plData = pl.data?.data;
  const bsData = bs.data?.data;
  const tbData = tb.data?.data;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold text-text-primary">Reports</h1>
          <p className="text-sm text-text-secondary mt-1">
            Statements, GST F5 returns and ageing — computed from your books
          </p>
        </div>
      </div>

      {dateControls}

      <Tabs defaultValue="trial-balance">
        <TabsList className="flex-wrap">
          <TabsTrigger value="trial-balance">Trial Balance</TabsTrigger>
          <TabsTrigger value="profit-loss">Profit &amp; Loss</TabsTrigger>
          <TabsTrigger value="balance-sheet">Balance Sheet</TabsTrigger>
          <TabsTrigger value="gst-f5">GST F5</TabsTrigger>
          <TabsTrigger value="aged">Aged AR / AP</TabsTrigger>
        </TabsList>

        <TabsContent value="trial-balance" className="mt-4">
          <Card className="border-border bg-carbon">
            <CardContent className="space-y-4 pt-6">
              <div className="flex items-center justify-between">
                <h2 className="font-display text-lg font-semibold text-text-primary">
                  Trial Balance
                </h2>
                {tbData?.totals && (
                  <Badge variant={tbData.totals.balanced ? "default" : "destructive"}>
                    {tbData.totals.balanced ? "Balanced" : "Out of balance"}
                  </Badge>
                )}
              </div>
              {tb.isLoading ? (
                <div role="status" aria-live="polite" className="flex items-center justify-center gap-2 py-16 text-text-secondary">
                  <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
                  <span className="text-sm">Computing trial balance…</span>
                </div>
              ) : tb.isError ? (
                <p className="py-8 text-center text-sm text-alert">
                  Failed to compute trial balance.
                </p>
              ) : (tbData?.lines?.length ?? 0) === 0 ? (
                <p className="py-8 text-center text-sm text-text-secondary">
                  No journal activity as at this date.
                </p>
              ) : (
                <>
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b border-border text-left text-text-muted">
                        <th scope="col" className="py-2 pr-4 font-medium">Code</th>
                        <th scope="col" className="py-2 pr-4 font-medium">Account</th>
                        <th scope="col" className="py-2 text-right font-medium">Debits</th>
                        <th scope="col" className="py-2 text-right font-medium">Credits</th>
                      </tr>
                    </thead>
                    <tbody>
                      {tbData?.lines.map((line) => (
                        <tr key={line.account_id} className="border-b border-border/50">
                          <td className="py-2 pr-4 font-mono text-xs text-text-secondary">
                            {line.account_code}
                          </td>
                          <td className="py-2 pr-4 text-text-primary">{line.account_name}</td>
                          <td className="py-2 text-right font-mono text-text-primary">
                            {formatAmount(line.total_debits)}
                          </td>
                          <td className="py-2 text-right font-mono text-text-primary">
                            {formatAmount(line.total_credits)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                    <tfoot>
                      <tr className="border-t-2 border-border font-medium">
                        <td colSpan={2} className="py-2 text-text-secondary">Totals</td>
                        <td className="py-2 text-right font-mono">
                          {formatAmount(tbData?.totals.total_debits)}
                        </td>
                        <td className="py-2 text-right font-mono">
                          {formatAmount(tbData?.totals.total_credits)}
                        </td>
                      </tr>
                    </tfoot>
                  </table>
                </>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="profit-loss" className="mt-4">
          <Card className="border-border bg-carbon">
            <CardContent className="space-y-4 pt-6">
              <h2 className="font-display text-lg font-semibold text-text-primary">
                Profit &amp; Loss
              </h2>
              {pl.isLoading ? (
                <div role="status" aria-live="polite" className="flex items-center justify-center gap-2 py-16 text-text-secondary">
                  <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
                  <span className="text-sm">Computing profit &amp; loss…</span>
                </div>
              ) : pl.isError ? (
                <p className="py-8 text-center text-sm text-alert">
                  Failed to compute profit &amp; loss.
                </p>
              ) : (
                <div className="space-y-6">
                  <section className="space-y-2">
                    <h3 className="text-sm font-semibold uppercase tracking-wide text-text-secondary">
                      Revenue
                    </h3>
                    <ReportRows lines={plData?.sections.revenue ?? []} amountLabel="Amount" />
                    <p className="text-right font-mono text-sm text-text-secondary">
                      Total revenue: {formatAmount(plData?.revenue_total)}
                    </p>
                  </section>
                  <section className="space-y-2">
                    <h3 className="text-sm font-semibold uppercase tracking-wide text-text-secondary">
                      Expenses
                    </h3>
                    <ReportRows lines={plData?.sections.expenses ?? []} amountLabel="Amount" />
                    <p className="text-right font-mono text-sm text-text-secondary">
                      Total expenses: {formatAmount(plData?.expense_total)}
                    </p>
                  </section>
                  <div className="flex items-center justify-between border-t-2 border-border pt-4">
                    <span className="font-medium text-text-primary">Net profit</span>
                    <span className="font-mono text-lg font-semibold text-text-primary">
                      {formatAmount(plData?.net_profit)}
                    </span>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="balance-sheet" className="mt-4">
          <Card className="border-border bg-carbon">
            <CardContent className="space-y-4 pt-6">
              <div className="flex items-center justify-between">
                <h2 className="font-display text-lg font-semibold text-text-primary">
                  Balance Sheet
                </h2>
                {bsData && (
                  <Badge variant={bsData.balanced ? "default" : "destructive"}>
                    {bsData.balanced ? "Balanced" : "Out of balance"}
                  </Badge>
                )}
              </div>
              {bs.isLoading ? (
                <div role="status" aria-live="polite" className="flex items-center justify-center gap-2 py-16 text-text-secondary">
                  <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
                  <span className="text-sm">Computing balance sheet…</span>
                </div>
              ) : bs.isError ? (
                <p className="py-8 text-center text-sm text-alert">
                  Failed to compute balance sheet.
                </p>
              ) : (
                <div className="space-y-6">
                  <section className="space-y-2">
                    <h3 className="text-sm font-semibold uppercase tracking-wide text-text-secondary">
                      Assets
                    </h3>
                    <ReportRows lines={bsData?.sections.assets ?? []} amountLabel="Amount" />
                    <p className="text-right font-mono text-sm text-text-secondary">
                      Total assets: {formatAmount(bsData?.assets_total)}
                    </p>
                  </section>
                  <section className="space-y-2">
                    <h3 className="text-sm font-semibold uppercase tracking-wide text-text-secondary">
                      Liabilities
                    </h3>
                    <ReportRows lines={bsData?.sections.liabilities ?? []} amountLabel="Amount" />
                    <p className="text-right font-mono text-sm text-text-secondary">
                      Total liabilities: {formatAmount(bsData?.liabilities_total)}
                    </p>
                  </section>
                  <section className="space-y-2">
                    <h3 className="text-sm font-semibold uppercase tracking-wide text-text-secondary">
                      Equity
                    </h3>
                    <ReportRows lines={bsData?.sections.equity ?? []} amountLabel="Amount" />
                    <p className="text-right font-mono text-sm text-text-secondary">
                      Retained earnings: {formatAmount(bsData?.retained_earnings)}
                    </p>
                    <p className="text-right font-mono text-sm text-text-secondary">
                      Total equity incl. retained:{" "}
                      {formatAmount(
                        bsData
                          ? (
                              Number(bsData.equity_total) + Number(bsData.retained_earnings)
                            ).toFixed(4)
                          : undefined
                      )}
                    </p>
                  </section>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="gst-f5" className="mt-4">
          <Card className="border-border bg-carbon">
            <CardContent className="space-y-4 pt-6">
              <div className="flex items-center justify-between">
                <h2 className="font-display text-lg font-semibold text-text-primary">
                  GST F5 Returns ({gstYear})
                </h2>
                <Button
                  variant="outline"
                  size="sm"
                  className="h-8 rounded-sm border-border"
                  onClick={() => setShowCreatePeriods(true)}
                >
                  Create return periods
                </Button>
              </div>

              {/* P10/H-3: the next filing deadline, from the real endpoint.
                  P160 (audit 2's I-04): the derived late flag — an
                  unfiled return past its due date renders the overdue
                  badge instead of the day countdown (IRAS assesses the
                  penalties; the badge only says "past due, unfiled"). */}
              {gstDeadlines.data?.results?.[0] && (
                <p className="text-sm text-text-secondary" data-testid="gst-deadline-banner">
                  Next filing due:{" "}
                  <span className="font-medium text-text-primary">
                    {gstDeadlines.data.results[0].filing_due_date}
                  </span>{" "}
                  {gstDeadlines.data.results[0].filing_late ? (
                    <span className="font-medium text-alert" data-testid="filing-late-badge">
                      — OVERDUE, unfiled past the due date
                    </span>
                  ) : (
                    <span>({gstDeadlines.data.results[0].days_until_due} days)</span>
                  )}{" "}
                  — period{" "}
                  {gstDeadlines.data.results[0].period_start} →{" "}
                  {gstDeadlines.data.results[0].period_end}
                </p>
              )}

              {/* P155/M-07 (audit 2): the GST-registration turnover
                  monitor — the non-registered org's compulsory-
                  registration surface. Renders ONLY for a monitored
                  org at WATCH and above (a quiet NONE and the
                  registered org's answered question stay quiet).
                  P182 (audit 2's H-02, ADR-P182): the STATUTORY copy —
                  CRITICAL rides the completed calendar year + the
                  30-January application deadline; WARNING rides the
                  operator's declared evidenced forecast; WATCH rides
                  the informational run-rate notify band. */}
              {turnoverStatus.data?.monitored &&
                turnoverStatus.data.alert_level !== "NONE" && (
                  <div
                    data-testid="turnover-monitor-banner"
                    data-regime={
                      turnoverStatus.data.registration_regime ?? "NONE"
                    }
                    className={`rounded-sm border px-4 py-3 text-sm ${
                      turnoverStatus.data.alert_level === "CRITICAL"
                        ? "border-alert bg-alert/10 text-text-primary"
                        : "border-warning/40 bg-warning/10 text-text-primary"
                    }`}
                  >
                    {turnoverStatus.data.registration_regime === "RC" ? (
                      /* P203 (the ADR-P202 execution contract): the RC
                          class monitor — the banner names the org's OWN
                          regime class and renders THAT class's IRAS test
                          (IRAS e-Tax Guide *GST: Reverse Charge* 10th
                          ed. §10.1.1: the imported services + LVG within
                          the RC scope strictly > S$1M in a 12-month
                          period). */
                      <>
                        <p className="font-medium">
                          GST reverse-charge threshold —{" "}
                          {turnoverStatus.data.alert_level === "CRITICAL"
                            ? "compulsory reverse-charge registration reached"
                            : turnoverStatus.data.alert_level === "WARNING"
                              ? "compulsory reverse-charge registration expected"
                              : "approaching the threshold"}
                          {" "}(
                          {turnoverStatus.data.alert_level === "CRITICAL"
                            ? `${turnoverStatus.data.retrospective_pct}% of the S$1M imported-services threshold — the ${turnoverStatus.data.basis_year} calendar year`
                            : turnoverStatus.data.alert_level === "WARNING"
                              ? `${turnoverStatus.data.prospective_pct}% of the S$1M imported-services threshold on the declared 12-month forecast`
                              : `${turnoverStatus.data.rolling_pct}% of the S$1M imported-services threshold on the trailing 12 months`}
                          )
                        </p>
                        <p className="mt-1 text-text-secondary">
                          {turnoverStatus.data.alert_level === "CRITICAL"
                            ? `Your ${turnoverStatus.data.basis_year} calendar-year imported services and low-value goods exceeded S$1M — IRAS requires reverse-charge registration (the self-accounted output tax then lands in the F5's verified boxes).`
                            : turnoverStatus.data.alert_level === "WARNING"
                              ? `Your declared 12-month imported-services forecast exceeds S$1M (${turnoverStatus.data.declared_forecast?.basis ?? "the evidence basis on record"}) — IRAS requires reverse-charge registration within 30 days of that expectation.`
                              : "IRAS requires reverse-charge registration within 30 days of your imported services and low-value goods exceeding S$1M in a 12-month period. Monitor as you approach the threshold."}
                        </p>
                        <p
                          data-testid="turnover-monitor-regime-note"
                          className="mt-1 text-xs text-text-muted"
                        >
                          This monitor tracks the reverse-charge (RC)
                          regime — the domestic and overseas-vendor (OVR)
                          questions assess under their own IRAS rules.
                        </p>
                      </>
                    ) : turnoverStatus.data.registration_regime === "OVR" ? (
                      /* P203: the OVR class monitor (the OVR
                          remote-services guide §2.1: the global turnover
                          > S$1M condition is operator-DECLARED — the
                          platform never invents the figure it cannot
                          see — AND the B2C remote/LVG slice > S$100K). */
                      <>
                        <p className="font-medium">
                          Overseas vendor registration threshold —{" "}
                          {turnoverStatus.data.alert_level === "CRITICAL"
                            ? "compulsory OVR registration reached"
                            : "approaching the thresholds"}
                          {" "}(
                          {turnoverStatus.data.alert_level === "CRITICAL"
                            ? `${turnoverStatus.data.b2c_pct}% of the S$100K B2C threshold and ${turnoverStatus.data.global_pct}% of the S$1M global-turnover condition on the declared figure`
                            : `${turnoverStatus.data.b2c_pct}% of the S$100K B2C threshold on the trailing 12 months`}
                          )
                        </p>
                        <p className="mt-1 text-text-secondary">
                          {turnoverStatus.data.alert_level === "CRITICAL"
                            ? "Your B2C supplies of remote services and low-value goods to Singapore customers exceeded S$100K on a declared global turnover exceeding S$1M — IRAS requires overseas vendor registration."
                            : "IRAS requires overseas vendor registration when the annual global turnover exceeds S$1M AND the B2C supplies of remote services and low-value goods to Singapore exceed S$100K — the global figure rides your declaration (Settings → Registration class)."}
                        </p>
                        <p
                          data-testid="turnover-monitor-regime-note"
                          className="mt-1 text-xs text-text-muted"
                        >
                          This monitor tracks the overseas-vendor (OVR)
                          regime — the domestic and reverse-charge (RC)
                          questions assess under their own IRAS rules.
                        </p>
                      </>
                    ) : (
                      <>
                        <p className="font-medium">
                          GST registration threshold —{" "}
                          {turnoverStatus.data.alert_level === "CRITICAL" ? (
                            <>
                              compulsory registration reached
                              {turnoverStatus.data.overdue
                                ? " — the application window has closed"
                                : ""}
                            </>
                          ) : turnoverStatus.data.alert_level === "WARNING" ? (
                            <>compulsory registration expected</>
                          ) : (
                            <>approaching the threshold</>
                          )}
                          {turnoverStatus.data.alert_level === "CRITICAL" ? (
                            <>
                              {" "}(
                              {turnoverStatus.data.retrospective_pct}% of the
                              S$1M threshold — the {turnoverStatus.data.basis_year}{" "}
                              calendar year, capital-asset sales excluded)
                            </>
                          ) : turnoverStatus.data.alert_level === "WARNING" ? (
                            <>
                              {" "}(
                              {turnoverStatus.data.prospective_pct}% of the S$1M
                              threshold on the declared 12-month forecast)
                            </>
                          ) : (
                            <>
                              {" "}(
                              {turnoverStatus.data.rolling_pct}% of the S$1M
                              threshold on the trailing 12 months)
                            </>
                          )}
                        </p>
                        <p className="mt-1 text-text-secondary">
                          {turnoverStatus.data.alert_level === "CRITICAL"
                            ? `Your ${turnoverStatus.data.basis_year} calendar-year taxable turnover exceeded S$1M — IRAS requires the registration application by ${turnoverStatus.data.application_deadline ?? "30 January of the following year"}${turnoverStatus.data.overdue ? " (the window has closed — registration is overdue)" : ""}.`
                            : turnoverStatus.data.alert_level === "WARNING"
                              ? `Your declared 12-month forecast exceeds S$1M (${turnoverStatus.data.forecast?.basis ?? "the evidence basis on record"}) — IRAS requires registration within 30 days of that expectation.`
                              : "IRAS requires registration within 30 days of your taxable turnover exceeding S$1M (the completed calendar year, capital-asset sales excluded). Monitor as you approach the threshold."}
                        </p>
                        {/* P199 (the forward register's regime row): the
                            monitor's honest target class — the ADR-P182
                            out-of-scope note made user-visible. The
                            reverse-charge and overseas-vendor registration
                            regimes assess under their own IRAS rules; this
                            monitor answers the domestic unregistered
                            business question only. */}
                        <p
                          data-testid="turnover-monitor-regime-note"
                          className="mt-1 text-xs text-text-muted"
                        >
                          This monitor tracks the domestic unregistered
                          business — the reverse-charge and overseas vendor
                          (OVR) registration regimes are assessed
                          separately.
                        </p>
                      </>
                    )}
                  </div>
                )}

              {/* P137/H-02 (the second leg): the filing action's step-up
                  prompt — the typed 403 refusal's own surface; the
                  verified retry re-fires the same file mutation. */}
              {filingStepUp && (
                <StepUpPrompt
                  factor={filingStepUpFactor}
                  scope="filing"
                  onVerified={handleFilingStepUpVerified}
                  onCancel={() => {
                    setFilingStepUp(false);
                    setFilingStepUpPending(null);
                  }}
                />
              )}

              {/* P173 (the sid-seam repair's web half): the payment
                  action's step-up prompt — the typed 403 refusal's own
                  surface; the verified retry re-fires the same pay
                  mutation with the captured payload. */}
              {payStepUp && (
                <StepUpPrompt
                  factor={payStepUpFactor}
                  scope="gst_payment"
                  onVerified={handlePayStepUpVerified}
                  onCancel={() => {
                    setPayStepUp(false);
                    setPayStepUpPending(null);
                  }}
                />
              )}

              {/* P330/D2: the amend action's step-up prompt — the gst_amend
                  scope the backend's amend seam demands; the verified retry
                  re-fires the amendment with the captured reason. */}
              {amendStepUp && (
                <StepUpPrompt
                  factor={amendStepUpFactor}
                  scope="gst_amend"
                  note={amendStepUpNote ?? undefined}
                  onVerified={handleAmendStepUpVerified}
                  onCancel={() => {
                    setAmendStepUp(false);
                    setAmendStepUpPending(null);
                    setAmendStepUpNote(null);
                  }}
                />
              )}

              {/* P177 (the five-surface batch): the enrolment-flavour
                  refusal's persistent surface — shared by the file and
                  pay flows (the login-page P157 copy class: the
                  enrolment-window story + the manager-rescue remedy). */}
              {enrolmentRequired && (
                <EnrolmentRequiredPanel
                  onClose={() => setEnrolmentRequired(false)}
                />
              )}

              {gstReturns.isLoading ? (
                <div role="status" aria-live="polite" className="flex items-center justify-center gap-2 py-16 text-text-secondary">
                  <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
                  <span className="text-sm">Loading returns…</span>
                </div>
              ) : gstReturns.isError ? (
                <p className="py-8 text-center text-sm text-alert">
                  Failed to load GST returns.
                </p>
              ) : (gstReturns.data?.results.length ?? 0) === 0 ? (
                <div className="flex flex-col items-center gap-2 py-10">
                  <p className="text-sm text-text-secondary">
                    No GST return periods for {gstYear}.
                  </p>
                  <p className="text-xs text-text-muted">
                    Create periods with a filing frequency and start date, then
                    compute generates the F5 boxes from your documents.
                  </p>
                </div>
              ) : (
                <React.Fragment>
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-border text-left text-text-muted">
                      <th scope="col" className="py-2 pr-4 font-medium">Period</th>
                      <th scope="col" className="py-2 pr-4 font-medium">Due</th>
                      <th scope="col" className="py-2 pr-4 font-medium">Status</th>
                      <th scope="col" className="py-2 pr-4 text-right font-medium">Net GST</th>
                      <th scope="col" className="py-2 text-right font-medium">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {gstReturns.data?.results.map((row) => (
                      <React.Fragment key={row.id}>
                        <tr className="border-b border-border/50">
                          <td className="py-2 pr-4 text-text-primary">
                            {row.period_start} → {row.period_end}
                          </td>
                          <td className="py-2 pr-4 text-text-secondary">{row.filing_due_date}</td>
                          <td className="py-2 pr-4">
                            <StatusBadge status={row.status} />
                            {row.paid_at && <PaidBadge />}
                          </td>
                          <td className="py-2 pr-4 text-right font-mono text-text-primary">
                            {formatAmount(row.net_gst)}
                          </td>
                          <td className="py-2 text-right">
                            <div className="inline-flex flex-wrap gap-2 justify-end">
                              {row.return_type === "F7" && row.status === "DRAFT" && (
                                <Button
                                  variant="outline"
                                  size="sm"
                                  className="h-8 rounded-sm border-border"
                                  onClick={() =>
                                    setF7ProposalFor({
                                      id: row.id,
                                      period_start: row.period_start,
                                      period_end: row.period_end,
                                    })
                                  }
                                >
                                  Proposed figures
                                </Button>
                              )}
                              {/* P319/D (r3's M-03): the auditor-exception
                                  deadline extension — the active-F7 web
                                  caller for the extend-f7-deadline seam
                                  (the auditor exception to the 14-day
                                  request window; an EXPIRED F7 is not an
                                  active request surface). */}
                              {row.return_type === "F7" &&
                                row.status !== "EXPIRED" && (
                                  <Button
                                    variant="outline"
                                    size="sm"
                                    className="h-8 rounded-sm border-border"
                                    onClick={() =>
                                      setExtendingF7({
                                        id: row.id,
                                        filing_due_date: row.filing_due_date,
                                      })
                                    }
                                  >
                                    Extend deadline
                                  </Button>
                                )}
                              {/* P319/D (r3's M-03): the F8 flows — the
                                  retained-asset schedule + the declare-final
                                  declarations (the filing gate requires a
                                  resolved declaration; a FILED F8 is the
                                  immutable statutory record). */}
                              {canFileGst &&
                                row.return_type === "F8" &&
                                row.status !== "EXPIRED" &&
                                row.status !== "FILED" &&
                                row.status !== "AMENDED" && (
                                  <>
                                    <Button
                                      variant="outline"
                                      size="sm"
                                      className="h-8 rounded-sm border-border"
                                      onClick={() =>
                                        setRetainedAssetsFor({
                                          id: row.id,
                                          period_start: row.period_start,
                                          period_end: row.period_end,
                                        })
                                      }
                                    >
                                      Retained assets
                                    </Button>
                                    <Button
                                      variant="outline"
                                      size="sm"
                                      className="h-8 rounded-sm border-border"
                                      onClick={() =>
                                        setDeclaringFinalFor(row.id)
                                      }
                                    >
                                      Declare final
                                    </Button>
                                  </>
                                )}
                              <Button
                                variant="outline"
                                size="sm"
                                className="h-8 rounded-sm border-border"
                                aria-expanded={expandedBoxes === row.id}
                                onClick={() =>
                                  setExpandedBoxes(
                                    expandedBoxes === row.id ? null : row.id
                                  )
                                }
                              >
                                View boxes
                              </Button>
                              <Button
                                variant="outline"
                                size="sm"
                                className="h-8 rounded-sm border-border"
                                disabled={
                                  generateReturn.isPending || row.status === "FILED"
                                }
                                onClick={() => generateReturn.mutate(row.id)}
                              >
                                {generateReturn.isPending ? (
                                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                                ) : (
                                  <CheckCircle2 className="h-3.5 w-3.5" />
                                )}
                                Compute
                              </Button>
                              {canFileGst && row.status === "COMPUTED" && (
                                <Button
                                  variant="outline"
                                  size="sm"
                                  className="h-8 rounded-sm border-border"
                                  disabled={reviewReturn.isPending}
                                  onClick={() => reviewReturn.mutate(row.id)}
                                >
                                  Review
                                </Button>
                              )}
                              {/* P321/Wave A: the review-figures lane — the
                                  P319 capability's own UI surface (the
                                  reg-34 note + the LPA hint's own remedy,
                                  now performable). */}
                              {canFileGst && row.status === "COMPUTED" && (
                                <Button
                                  variant="outline"
                                  size="sm"
                                  className="h-8 rounded-sm border-border"
                                  disabled={reviewReturn.isPending}
                                  title="Review with corrected figures — the certification lane (the filing files exactly what the reviewer saw)"
                                  data-testid={`certify-figures-${row.id}`}
                                  onClick={() =>
                                    setCertifyingFiguresFor({
                                      id: row.id,
                                      period_start: row.period_start,
                                      period_end: row.period_end,
                                    })
                                  }
                                >
                                  Certify figures
                                </Button>
                              )}
                              {canFileGst && (
                                <Button
                                  variant="outline"
                                  size="sm"
                                  className="h-8 rounded-sm border-border"
                                  disabled={
                                    fileReturn.isPending ||
                                    (row.status !== "COMPUTED" && row.status !== "REVIEWED")
                                  }
                                  title={
                                    row.status !== "COMPUTED" && row.status !== "REVIEWED"
                                      ? "Only COMPUTED or REVIEWED returns can be filed (compute it first)"
                                      : "File this F5 return"
                                  }
                                  onClick={() => {
                                    // P145 (audit 1's H-02): the confirmation
                                    // dialog opens instead of the one-click
                                    // mutation; the step-up branch rides the
                                    // dialog's confirm action below.
                                    setFilingConfirm({ id: row.id, reference: "" });
                                    setFilingResidualAcknowledged(false);
                                    setFilingResidualAlert(false);
                                  }}
                                >
                                  File
                                </Button>
                              )}
                              {canFileGst && row.status === "FILED" && (
                                <>
                                  <Button
                                    variant="ghost"
                                    size="sm"
                                    className="h-8 rounded-sm"
                                    onClick={() => {
                                      setSettlingFor(row.id);
                                      setLinkErrorCode(null);
                                    }}
                                  >
                                    Settlement
                                  </Button>
                                  {!row.paid_at && (
                                    <Button
                                      variant="outline"
                                      size="sm"
                                      className="h-8 rounded-sm border-border"
                                      onClick={() => setPaying(row.id)}
                                    >
                                      Record payment
                                    </Button>
                                  )}
                                  <Button
                                    variant="outline"
                                    size="sm"
                                    className="h-8 rounded-sm border-border"
                                    onClick={() => setAmending(row.id)}
                                  >
                                    Amend
                                  </Button>
                                  {/* P319/D (r3's M-03): the F7 request —
                                      the web caller for the request-f7
                                      seam (the P318 Wave A reversal
                                      closed the ledger double-post; the
                                      flow is safe to walk from the UI). */}
                                  <Button
                                    variant="outline"
                                    size="sm"
                                    className="h-8 rounded-sm border-border"
                                    onClick={() =>
                                      setRequestingF7({
                                        id: row.id,
                                        period_start: row.period_start,
                                        period_end: row.period_end,
                                      })
                                    }
                                  >
                                    Request F7
                                  </Button>
                                </>
                              )}
                              {/* P273 (the coverage action's REACHABILITY):
                                  the P250 wiring rode the Settlement
                                  precedent's FILED-only gate — but the
                                  declaration POST refuses a filed period
                                  (coverage_period_filed), so the form was
                                  unreachable for its primary use case
                                  (declare the period's non-Peppol purchases
                                  + exclusions BEFORE filing). The action
                                  now rides its OWN condition: every
                                  non-tombstone row (the EXPIRED F7 record
                                  is not a coverage surface); the dialog's
                                  filed-gate (the P273 additive status
                                  disclosure) renders the honest
                                  already-filed note on the immutable
                                  family, and the form serves the open
                                  periods. */}
                              {canFileGst && row.status !== "EXPIRED" && (
                                <Button
                                  variant="outline"
                                  size="sm"
                                  className="h-8 rounded-sm"
                                  onClick={() => setCoverageFor(row.id)}
                                >
                                  Coverage
                                </Button>
                              )}
                            </div>
                          </td>
                        </tr>
                        {expandedBoxes === row.id && (
                          <tr className="border-b border-border/50">
                            <td colSpan={5} className="py-3">
                              <F5BoxesPanel orgId={orgId ?? ""} returnId={row.id} />
                            </td>
                          </tr>
                        )}
                      </React.Fragment>
                    ))}
                  </tbody>
                </table>
                {/* P198 (L-02-r2's consumer half): the shared page control —
                    the truthful total under the returns table (the contacts
                    surface's own mirror; rendered only when rows exist). */}
                {returnsCount > 0 && (
                  <TablePagination
                    offset={returnsOffset}
                    limit={RETURNS_PAGE_SIZE}
                    count={returnsCount}
                    onPageChange={setReturnsOffset}
                  />
                )}
                </React.Fragment>
              )}

                {/* P145 (audit 1's H-02/H-03): the filing-confirmation
                    dialog — the period lock + the myTax boundary disclosed
                    BEFORE the mutation; the optional acknowledgement rides
                    the existing filing_reference field (no API change). */}
                <Dialog
                  open={filingConfirm !== null}
                  onOpenChange={(open) => !open && setFilingConfirm(null)}
                >
                  <DialogContent>
                    <DialogHeader>
                      <DialogTitle>File this F5 return</DialogTitle>
                      <DialogDescription>
                        Filing records the return in LedgerSG and locks the
                        period — postings dated inside it are refused
                        afterwards. LedgerSG does not submit to IRAS.
                      </DialogDescription>
                    </DialogHeader>
                    {/* P151/Leg B (the H-02 phase-3): the filing
                        checklist — the transcription workflow the
                        record-then-transcribe boundary requires. */}
                    <ol className="list-decimal space-y-1 pl-5 text-sm text-text-secondary">
                      <li>
                        <span className="font-medium text-text-primary">
                          Transcribe
                        </span>{" "}
                        the figures below into the myTax Portal (F5 form).
                      </li>
                      <li>
                        <span className="font-medium text-text-primary">
                          Confirm
                        </span>{" "}
                        the submission and copy the myTax acknowledgement,
                        then record it here.
                      </li>
                      <li>
                        <span className="font-medium text-text-primary">
                          Receipt
                        </span>
                        : the filed record keeps the computed-snapshot hash —
                        the tamper evidence to verify against your myTax
                        receipt.
                      </li>
                    </ol>
                    {/* P326/Wave B: the zero-basis residual disclosure +
                        the filer's attestation — rendered ONLY on the
                        state the typed L-3 gate keys on (residual
                        input tax with NO attribution basis; the quiet
                        controls stay quiet). The checkbox is the lane
                        the typed 400's own remedy copy names. */}
                    {zeroBasisResidual && (
                      <div
                        data-testid="residual-disclosure"
                        className="rounded-sm border border-alert/40 bg-alert/10 px-3 py-2"
                      >
                        <p className="text-sm font-medium text-text-primary">
                          Residual input tax S$
                          {filingApportionment?.residual_input_tax} has no
                          attribution basis this period
                        </p>
                        <label className="mt-2 flex items-start gap-2 text-sm text-text-secondary">
                          <input
                            type="checkbox"
                            data-testid="residual-acknowledgment"
                            checked={filingResidualAcknowledged}
                            onChange={(event) => {
                              setFilingResidualAcknowledged(
                                event.target.checked
                              );
                              setFilingResidualAlert(false);
                            }}
                            className="mt-0.5"
                          />
                          <span>
                            I acknowledge the un-attributed residual — the
                            filing records my attestation on the declaration
                            (the filer&rsquo;s own lane; a tax-approved
                            longer-period rate may ride the box override with
                            workings instead).
                          </span>
                        </label>
                      </div>
                    )}
                    <label
                      className="text-sm font-medium"
                      htmlFor="filing-reference"
                    >
                      myTax acknowledgement <span className="text-alert">*</span>
                    </label>
                    <input
                      id="filing-reference"
                      className="h-9 w-full rounded-sm border border-border bg-transparent px-3 text-sm"
                      value={filingConfirm?.reference ?? ""}
                      onChange={(event) => {
                        setFilingReferenceError(false);
                        setFilingConfirm((current) =>
                          current
                            ? { ...current, reference: event.target.value }
                            : null
                        );
                      }}
                      placeholder="e.g. the myTax submission reference"
                      aria-required="true"
                    />
                    {/* P176 (Leg D): the client-side required gate — the
                        API boundary refuses the blank reference; this
                        gate never wastes the round trip. */}
                    {filingReferenceError && (
                      <p
                        role="alert"
                        className="text-sm text-alert"
                        data-testid="filing-reference-required"
                      >
                        Copy the myTax acknowledgement from your submission
                        receipt and record it here — the filed record&rsquo;s
                        statutory evidence.
                      </p>
                    )}
                    {/* P326/Wave B: the typed-400 belt-and-braces lane —
                        the client gate never wastes the round trip, and
                        the server refusal surfaces the same actionable
                        copy in-dialog (the dialog stays open on it). */}
                    {filingResidualAlert && (
                      <p
                        role="alert"
                        className="text-sm text-alert"
                        data-testid="residual-unacknowledged-alert"
                      >
                        Acknowledge the un-attributed residual input tax to
                        file (the checkbox above) — or apply a tax-approved
                        longer-period rate via the box override with
                        workings, or let the residual wait for a period with
                        supplies.
                      </p>
                    )}
                    <DialogFooter>
                      {filingSegregationError && (
                        <p
                          role="alert"
                          className="text-sm text-alert text-left"
                          data-testid="segregation-refusal"
                        >
                          Segregation of duties: this return was reviewed by
                          the filing member — another member with filing
                          rights must file it (or review it themselves).
                        </p>
                      )}
                      {filingSegregationSoleFiler && (
                        <p
                          role="alert"
                          className="text-sm text-alert text-left"
                          data-testid="segregation-sole-filer"
                        >
                          Sole-filer four-eyes: record the break-glass
                          emergency in{" "}
                          <Link
                            href="/settings"
                            className="underline underline-offset-2"
                          >
                            Settings
                          </Link>{" "}
                          — the explicit, time-limited, operator-reviewed
                          grant (or have the org manager turn the policy
                          off).
                        </p>
                      )}
                      <Button
                        variant="outline"
                        onClick={() => setFilingConfirm(null)}
                      >
                        Cancel
                      </Button>
                      <Button
                        onClick={() => {
                          if (!filingConfirm) return;
                          // P176 (Leg D): the required-reference gate —
                          // blank/whitespace never reaches the mutation
                          if (!filingConfirm.reference.trim()) {
                            setFilingReferenceError(true);
                            return;
                          }
                          // P326/Wave B: the zero-basis residual gate —
                          // the unacknowledged state never reaches the
                          // mutation (the same never-waste-the-round-trip
                          // doctrine; the API's own typed 400 is the
                          // belt-and-braces lane)
                          if (zeroBasisResidual && !filingResidualAcknowledged) {
                            setFilingResidualAlert(true);
                            return;
                          }
                          setFilingSegregationError(false);
                          setFilingSegregationSoleFiler(false);
                          setFilingReferenceError(false);
                          fileReturn.mutate(
                            {
                              returnId: filingConfirm.id,
                              filing_reference: filingConfirm.reference.trim(),
                              // P326/Wave B: the attestation rides the
                              // payload exactly when the filer checked it
                              // (the legacy shape stays byte-identical).
                              residual_acknowledged:
                                filingResidualAcknowledged || undefined,
                            },
                            {
                              onSuccess: () => setFilingConfirm(null),
                              onError: (error: Error) => {
                                if (
                                  error instanceof ApiError &&
                                  error.code === "mfa_step_up_required"
                                ) {
                                  // P175: the FULL payload is captured
                                  // (filing_reference included) and the
                                  // dialog YIELDS — its overlay must not
                                  // sit over the prompt's inputs (the
                                  // P173 pay-flow doctrine, carried back
                                  // to the filing surface that inspired
                                  // it).
                                  setFilingStepUpPending({
                                    returnId: filingConfirm.id,
                                    // P176: the gate already refused the
                                    // blank reference — the capture is
                                    // the trimmed evidence, always
                                    // present on this path
                                    filing_reference:
                                      filingConfirm.reference.trim(),
                                    // P326/Wave B: the attestation rides
                                    // the captured payload (the P175
                                    // doctrine — the verified retry
                                    // re-fires the acknowledged filing).
                                    residual_acknowledged:
                                      filingResidualAcknowledged || undefined,
                                  });
                                  setFilingConfirm(null);
                                  setFilingStepUp(true);
                                  setFilingStepUpFactor(
                                    error.details?.factor === "webauthn"
                                      ? "webauthn"
                                      : "totp"
                                  );
                                } else if (
                                  error instanceof ApiError &&
                                  error.code === "mfa_enrolment_required"
                                ) {
                                  // P177 (the five-surface batch): the
                                  // enrolment flavour — the dialog yields
                                  // and the persistent panel renders (the
                                  // login-page P157 copy class; no code
                                  // prompt: the member has no factor).
                                  setFilingConfirm(null);
                                  setEnrolmentRequired(true);
                                } else if (
                                  error instanceof ApiError &&
                                  error.code === "residual_input_tax_unacknowledged"
                                ) {
                                  // P326/Wave B: the typed 400 keeps the
                                  // dialog OPEN with the actionable copy
                                  // (the P154 segregation doctrine's own
                                  // shape — the client gate's belt and
                                  // braces lane).
                                  setFilingResidualAlert(true);
                                } else if (
                                  error instanceof ApiError &&
                                  error.code === "reviewer_filer_same"
                                ) {
                                  // P154 (audit 1's M-07): the segregation
                                  // refusal stays IN the dialog with the
                                  // actionable copy — the dialog only
                                  // closes on success or cancel.
                                  setFilingSegregationError(true);
                                  // P248: the sole-filer four-eyes flavour
                                  // (the remedy copy names the break-glass)
                                  // links the settings card.
                                  setFilingSegregationSoleFiler(
                                    /break-glass/i.test(
                                      error.message ?? ""
                                    )
                                  );
                                }
                              },
                            }
                          );
                        }}
                      >
                        Mark as filed
                      </Button>
                    </DialogFooter>
                  </DialogContent>
                </Dialog>
              {/* Create-periods dialog (P10/H-3 — the empty state's "created
                  from the API" text replaced by a real affordance). */}
              {showCreatePeriods && (
                <CreatePeriodsDialog
                  open={showCreatePeriods}
                  onOpenChange={setShowCreatePeriods}
                  isPending={createPeriods.isPending}
                  onSubmit={(payload) => {
                    createPeriods.mutate(payload, {
                      onSuccess: () => setShowCreatePeriods(false),
                    });
                  }}
                />
              )}

              {/* P246: the settlement-ledger dialog (the web UI
                  trio's first row — the P239 position read + the
                  P245 cash arm + the link-cash action). */}
              <SettlementDialog
                open={!!settlingFor}
                onOpenChange={(open) => {
                  if (!open) {
                    setSettlingFor(null);
                    setLinkErrorCode(null);
                  }
                }}
                position={settlementPosition.data ?? null}
                allocations={settlementPosition.data?.allocations ?? []}
                payments={(payments.data?.results ?? []).map((pm: {
                  id: string;
                  payment_number: string;
                  amount: string;
                }) => ({
                  id: pm.id,
                  payment_number: pm.payment_number,
                  amount: pm.amount,
                }))}
                isLinkPending={linkCash.isPending}
                linkErrorCode={linkErrorCode}
                onLinkCash={(allocationId, paymentId) => {
                  if (!settlingFor) return;
                  linkCash.mutate(
                    {
                      returnId: settlingFor,
                      allocationId,
                      paymentId,
                    },
                    {
                      onError: (error: Error) => {
                        setLinkErrorCode(
                          error instanceof ApiError
                            ? (error.code ?? null)
                            : null
                        );
                      },
                      onSuccess: () => setLinkErrorCode(null),
                    }
                  );
                }}
              />

              {/* P250: the GST InvoiceNow coverage dialog (the P249
                  backend's member surface — the per-return posture:
                  the computed statuses, the never-submitted gap, the
                  activation honesty, the INWARD declaration). The
                  conditional mount is the P150 payment-dialog
                  pattern — the position query fires only when the
                  dialog opens. */}
              {coverageFor && (
                <CoverageDialog
                  open
                  onClose={() => setCoverageFor(null)}
                  orgId={orgId ?? ""}
                  returnId={coverageFor}
                />
              )}

              {/* P150/Leg B: the payment dialog (the P149 API's web
                  surface — the settlement evidence on the FILED
                  statutory record). */}
              {paying && (() => {
                const row = (gstReturns.data?.results ?? []).find(
                  (r) => r.id === paying
                );
                return (
                  <PaymentDialog
                    open={!!paying}
                    onOpenChange={(open) => !open && setPaying(null)}
                    isPending={payReturn.isPending}
                    netGst={row?.net_gst ?? "0.00"}
                    periodEnd={row?.period_end ?? ""}
                    onSubmit={(payload) => {
                      payReturn.mutate(
                        { returnId: paying, ...payload },
                        {
                          onSuccess: () => setPaying(null),
                          onError: (error: Error) => {
                            // P173: the typed 403 renders the step-up
                            // prompt (the refusal IS the disclosure) —
                            // the filing flow's own branch, carried to
                            // the payment seam the backend repair
                            // reopened. The dialog yields (the overlay
                            // must not sit over the prompt); the
                            // verified retry re-fires with the captured
                            // payload.
                            if (
                              error instanceof ApiError &&
                              error.code === "mfa_step_up_required"
                            ) {
                              setPayStepUpPending({
                                returnId: paying,
                                ...payload,
                              });
                              setPayStepUpFactor(
                                error.details?.factor === "webauthn"
                                  ? "webauthn"
                                  : "totp"
                              );
                              setPaying(null);
                              setPayStepUp(true);
                            } else if (
                              error instanceof ApiError &&
                              error.code === "mfa_enrolment_required"
                            ) {
                              // P177 (the five-surface batch): the
                              // enrolment flavour — the dialog yields
                              // and the persistent panel renders (the
                              // file flow's own arm mirrored).
                              setPaying(null);
                              setEnrolmentRequired(true);
                            }
                          },
                        }
                      );
                    }}
                  />
                );
              })()}

              {/* P153/M-04: the F7 assistance view — the proposed
                  revised figures (a read; the operator computes + files). */}
              {f7ProposalFor && (
                <F7ProposalDialog
                  orgId={orgId ?? ""}
                  f7ReturnId={f7ProposalFor.id}
                  periodStart={f7ProposalFor.period_start}
                  periodEnd={f7ProposalFor.period_end}
                  open={!!f7ProposalFor}
                  onOpenChange={(open) => !open && setF7ProposalFor(null)}
                />
              )}

              {/* P319/D (r3's M-03, the UI-flow closure): the four new
                  flows' own dialogs — the F7 request, the deadline
                  extension, the retained-asset schedule, and the
                  declare-final declarations. */}
              {/* P321/Wave A: the review-figures lane's own dialog (the
                  P319 capability's UI closure — this session's own A
                  row). */}
              {certifyingFiguresFor && (
                <ReviewFiguresDialog
                  open={!!certifyingFiguresFor}
                  onOpenChange={(open) => !open && setCertifyingFiguresFor(null)}
                  isPending={reviewReturn.isPending}
                  orgId={orgId ?? ""}
                  returnId={certifyingFiguresFor.id}
                  periodStart={certifyingFiguresFor.period_start}
                  periodEnd={certifyingFiguresFor.period_end}
                  onSubmit={({ boxes, override_reason }) => {
                    reviewReturn.mutate(
                      {
                        returnId: certifyingFiguresFor.id,
                        boxes,
                        override_reason,
                      },
                      { onSuccess: () => setCertifyingFiguresFor(null) }
                    );
                  }}
                />
              )}
              {requestingF7 && (
                <F7RequestDialog
                  open={!!requestingF7}
                  onOpenChange={(open) => !open && setRequestingF7(null)}
                  isPending={requestF7.isPending}
                  periodStart={requestingF7.period_start}
                  periodEnd={requestingF7.period_end}
                  onSubmit={({ reason }) => {
                    const payload = { returnId: requestingF7.id, reason };
                    requestF7.mutate(payload, {
                      onSuccess: () => setRequestingF7(null),
                      onError: (error: Error) => {
                        // P336/E1: the typed filing step-up refusal opens
                        // the prompt with the request captured (the hook
                        // skips the code — the P175/P328 doctrine)
                        if (
                          error instanceof ApiError &&
                          error.code === "mfa_step_up_required"
                        ) {
                          setRequestF7StepUpPending(payload);
                          setRequestF7StepUpFactor(
                            error.details?.factor === "webauthn" ? "webauthn" : "totp"
                          );
                          setRequestF7StepUpNote(error.message);
                          setRequestF7StepUp(true);
                          // the reason dialog yields to the prompt (the
                          // modal overlay never stacks)
                          setRequestingF7(null);
                        } else if (
                          error instanceof ApiError &&
                          error.code === "mfa_enrolment_required"
                        ) {
                          setEnrolmentRequired(true);
                          setRequestingF7(null);
                        }
                      },
                    });
                  }}
                />
              )}
              {/* P336/E1 (WEB I-3): the request lane's prompt carries its
                  OWN test id — three "filing" prompts share the page, and
                  the generic id could not say which lane was open. */}
              {requestF7StepUp && (
                <StepUpPrompt
                  factor={requestF7StepUpFactor}
                  scope="filing"
                  note={requestF7StepUpNote ?? undefined}
                  testId="f7-request-step-up-prompt"
                  onVerified={handleRequestF7StepUpVerified}
                  onCancel={() => {
                    setRequestF7StepUp(false);
                    setRequestF7StepUpPending(null);
                    setRequestF7StepUpNote(null);
                  }}
                />
              )}
              {extendingF7 && (
                <F7DeadlineDialog
                  open={!!extendingF7}
                  onOpenChange={(open) => !open && setExtendingF7(null)}
                  isPending={extendF7Deadline.isPending}
                  currentDeadline={extendingF7.filing_due_date}
                  onSubmit={({ new_deadline, reason }) => {
                    const payload = {
                      returnId: extendingF7.id,
                      new_deadline,
                      reason,
                    };
                    extendF7Deadline.mutate(payload, {
                      onSuccess: () => setExtendingF7(null),
                      onError: (error: Error) => {
                        if (
                          error instanceof ApiError &&
                          error.code === "mfa_step_up_required"
                        ) {
                          // the dialog yields to the prompt (P175)
                          setExtendStepUpPending(payload);
                          setExtendStepUpFactor(
                            error.details?.factor === "webauthn" ? "webauthn" : "totp"
                          );
                          setExtendStepUpNote(error.message);
                          setExtendStepUp(true);
                          setExtendingF7(null);
                        } else if (
                          error instanceof ApiError &&
                          error.code === "mfa_enrolment_required"
                        ) {
                          setEnrolmentRequired(true);
                          setExtendingF7(null);
                        }
                      },
                    });
                  }}
                />
              )}
              {extendStepUp && (
                <StepUpPrompt
                  factor={extendStepUpFactor}
                  scope="filing"
                  note={extendStepUpNote ?? undefined}
                  onVerified={handleExtendStepUpVerified}
                  onCancel={() => {
                    setExtendStepUp(false);
                    setExtendStepUpPending(null);
                    setExtendStepUpNote(null);
                  }}
                />
              )}
              {retainedAssetsFor && (
                <RetainedAssetsDialog
                  open={!!retainedAssetsFor}
                  onOpenChange={(open) => !open && setRetainedAssetsFor(null)}
                  isPending={
                    addRetainedAsset.isPending || removeRetainedAsset.isPending
                  }
                  schedule={retainedAssetsDetail.data?.retained_asset_schedule ?? []}
                  periodStart={retainedAssetsFor.period_start}
                  periodEnd={retainedAssetsFor.period_end}
                  onAdd={(payload) => {
                    addRetainedAsset.mutate({
                      returnId: retainedAssetsFor.id,
                      ...payload,
                    });
                  }}
                  onRemove={(assetId) => {
                    removeRetainedAsset.mutate({
                      returnId: retainedAssetsFor.id,
                      assetId,
                    });
                  }}
                />
              )}
              {declaringFinalFor && (
                <DeclareFinalDialog
                  open={!!declaringFinalFor}
                  onOpenChange={(open) => !open && setDeclaringFinalFor(null)}
                  isPending={declareFinal.isPending}
                  declared={declareFinalDetail.data?.retained_asset_declaration ?? null}
                  onSubmit={(payload) => {
                    declareFinal.mutate(
                      { returnId: declaringFinalFor, ...payload },
                      { onSuccess: () => setDeclaringFinalFor(null) }
                    );
                  }}
                />
              )}

              {/* Amend-reason dialog (the backend requires a reason). */}
              {amending && (
                <AmendReasonDialog
                  open={!!amending}
                  onOpenChange={(open) => !open && setAmending(null)}
                  isPending={amendReturn.isPending}
                  onSubmit={(reason) => {
                    const payload = { returnId: amending as string, reason };
                    amendReturn.mutate(payload, {
                      onSuccess: () => setAmending(null),
                      onError: (error: Error) => {
                        // P330/D2: the typed step-up refusal opens the
                        // gst_amend prompt with the reason captured (the
                        // hook skips the code — the P175/P328 doctrine)
                        if (
                          error instanceof ApiError &&
                          error.code === "mfa_step_up_required"
                        ) {
                          setAmendStepUpPending(payload);
                          setAmendStepUpFactor(
                            error.details?.factor === "webauthn" ? "webauthn" : "totp"
                          );
                          setAmendStepUpNote(error.message);
                          setAmendStepUp(true);
                          // the reason dialog yields to the prompt (the
                          // filing dialog's own shape — the payload is
                          // captured, the modal overlay never stacks)
                          setAmending(null);
                        } else if (
                          error instanceof ApiError &&
                          error.code === "mfa_enrolment_required"
                        ) {
                          setEnrolmentRequired(true);
                          setAmending(null);
                        }
                      },
                    });
                  }}
                />
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="aged" className="mt-4 space-y-4">
          {(
            [
              ["Receivables", agedAr],
              ["Payables", agedAp],
            ] as const
          ).map(([label, query]) => (
            <Card key={label} className="border-border bg-carbon">
              <CardContent className="space-y-4 pt-6">
                <div className="flex items-center justify-between">
                  <h2 className="font-display text-lg font-semibold text-text-primary">
                    Aged {label}
                  </h2>
                  <span className="font-mono text-sm text-text-secondary">
                    Total: {formatAmount(query.data?.totals.outstanding_total)}
                  </span>
                </div>
                {query.isLoading ? (
                  <div role="status" aria-live="polite" className="flex items-center justify-center gap-2 py-12 text-text-secondary">
                    <Loader2 className="h-5 w-5 animate-spin" aria-hidden />
                    <span className="text-sm">Computing aged {label.toLowerCase()}…</span>
                  </div>
                ) : query.isError ? (
                  <p className="py-8 text-center text-sm text-alert">
                    Failed to compute aged {label.toLowerCase()}.
                  </p>
                ) : (query.data?.results.length ?? 0) === 0 ? (
                  <p className="py-8 text-center text-sm text-text-secondary">
                    Nothing outstanding as at this date.
                  </p>
                ) : (
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b border-border text-left text-text-muted">
                        <th scope="col" className="py-2 pr-4 font-medium">Contact</th>
                        <th scope="col" className="py-2 pr-4 font-medium">Docs</th>
                        <th scope="col" className="py-2 pr-4 text-right font-medium">Current</th>
                        <th scope="col" className="py-2 pr-4 text-right font-medium">1–30</th>
                        <th scope="col" className="py-2 pr-4 text-right font-medium">31–60</th>
                        <th scope="col" className="py-2 pr-4 text-right font-medium">61–90</th>
                        <th scope="col" className="py-2 text-right font-medium">90+</th>
                      </tr>
                    </thead>
                    <tbody>
                      {query.data?.results.map((row) => (
                        <tr key={row.contact_id} className="border-b border-border/50">
                          <td className="py-2 pr-4 text-text-primary">{row.contact_name}</td>
                          <td className="py-2 pr-4 text-text-secondary">{row.document_count}</td>
                          <td className="py-2 pr-4 text-right font-mono">{formatAmount(row.current)}</td>
                          <td className="py-2 pr-4 text-right font-mono">{formatAmount(row.d1_30)}</td>
                          <td className="py-2 pr-4 text-right font-mono">{formatAmount(row.d31_60)}</td>
                          <td className="py-2 pr-4 text-right font-mono">{formatAmount(row.d61_90)}</td>
                          <td className="py-2 text-right font-mono text-alert">
                            {formatAmount(row.d90_plus)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </CardContent>
            </Card>
          ))}
        </TabsContent>
      </Tabs>
    </div>
  );
}

// ---------------------------------------------------------------------------
// P10/H-3 — the F5 lifecycle helpers
// ---------------------------------------------------------------------------

/** IRAS box labels (the schema's own convention, gst.return CHECKs). */
// P11/H-2: the keys are the DETAIL serializer's real keys
// (box1_std_rated_supplies…) — the old box1…box14 keys never matched the
// payload, so every box rendered "—" and the P10 "boxes visible before
// File" deliverable was non-functional.
// P99/A11: the panel renders the full 21-box F5 form (the pre-P99 panel
// stopped at 10 labels; the current IRAS form carries Boxes 16-21 — the
// LVG/imports half). The derived pair (18/20) is marked with its identity,
// the manual boxes render "—" until captured at filing.
const F5_BOX_LABELS: [string, string][] = [
  ["box1_std_rated_supplies", "Box 1 — Standard-rated supplies"],
  ["box2_zero_rated_supplies", "Box 2 — Zero-rated supplies"],
  ["box3_exempt_supplies", "Box 3 — Exempt supplies"],
  ["box4_total_supplies", "Box 4 — Total supplies (1+2+3)"],
  ["box5_total_taxable_purchases", "Box 5 — Total taxable purchases"],
  ["box6_output_tax", "Box 6 — Output tax due"],
  ["box7_input_tax_claimable", "Box 7 — Input tax claimed"],
  ["box8_net_gst", "Box 8 — Net GST (6−7)"],
  ["box9_imports_under_schemes", "Box 9 — Goods imported under suspension schemes"],
  ["box10_tourist_refund", "Box 10 — Tourist refund claims"],
  ["box11_bad_debt_relief", "Box 11 — Bad debt relief claims"],
  ["box12_pre_reg_input_tax", "Box 12 — Pre-registration input tax claims"],
  ["box13_total_revenue", "Box 13 — Total value of revenue"],
  ["box14_reverse_charge_supplies", "Box 14 — Reverse charge supplies"],
  ["box15_electronic_marketplace", "Box 15 — Marketplace digital services"],
  ["box16_lvg_marketplace", "Box 16 — LVG supplied for third parties (marketplace/redeliverer)"],
  ["box17_lvg_own_supply", "Box 17 — Own imported LVG supplies"],
  ["box18_net_gst_copy", "Box 18 — Net GST per Box 8 (= Box 8)"],
  ["box19_deferred_import_gst", "Box 19 — Deferred import GST payable"],
  ["box20_total_tax", "Box 20 — Total tax to be paid/claimed (18+19)"],
  ["box21_imports_under_scheme", "Box 21 — Value of goods imported under the scheme"],
];

function F5BoxesPanel({ orgId, returnId }: { orgId: string; returnId: string }) {
  const detail = useGSTReturn(orgId, returnId);

  if (detail.isLoading) {
    return (
      <p className="text-sm text-text-secondary py-2">Loading the computed boxes…</p>
    );
  }
  if (detail.isError || !detail.data) {
    return (
      <p className="text-sm text-alert py-2">
        Failed to load the computed boxes.{" "}
        {detail.data === null && "Compute the return first."}
      </p>
    );
  }
  const boxes = detail.data.boxes ?? {};
  // P151/Leg B: the FILED record's receipt (the declaration card —
  // quiet for the pre-rung rows)
  const declaration = detail.data.filing_declaration ?? null;
  const showDeclaration = detail.data.status === "FILED" && declaration !== null;
  // P146/F-05: the whole-dollar filing presentation (the filer-facing
  // transcription surface)
  const filingAmounts = detail.data.filing_amounts ?? boxes;
  return (
    <div className="rounded-sm border border-border bg-surface/40 p-3" data-testid="f5-boxes-panel">
      {showDeclaration ? <FilingDeclarationCard declaration={declaration} /> : null}
      {/* P108/E: the statutory warnings (the apportionment mixing note —
          exempt supplies + reverse charge in the same period). */}
      {(detail.data.warnings ?? []).map((warning) => (
        <p
          key={warning}
          data-testid="f5-warning-banner"
          className="mb-2 rounded-sm border border-warning bg-warning/10 px-2 py-1 text-xs text-warning"
        >
          {warning}
        </p>
      ))}
      {/* P108/D: the de-minimis note — IRAS does not collect or refund
          net GST under S$5 (and it is not carried forward). */}
      {detail.data.net_gst_de_minimis && (
        <p
          data-testid="f5-de-minimis-note"
          className="mb-2 rounded-sm border border-info text-xs text-info px-2 py-1"
        >
          Net GST is under S$5 — IRAS does not collect or refund it, and the
          amount is not carried forward to the next return.
        </p>
      )}
      {/* P124 (audit 2's H-02, "count + surface"): the FX-fallback
          count note — the P120 backend half counts the document lines
          with no stamped SGD base amount (legacy pre-P82 or
          direct-created rows); the boxes fall back to the
          transaction-currency amount for them, which may misstate the
          SGD statutory boxes. The note surfaces the count so the
          filer re-stamps the documents and recomputes before
          filing. */}
      {detail.data.legacy_fallback_rows > 0 && (
        <p
          data-testid="f5-fallback-note"
          className="mb-2 rounded-sm border border-warning bg-warning/10 px-2 py-1 text-xs text-warning"
        >
          {detail.data.legacy_fallback_rows} document line
          {detail.data.legacy_fallback_rows === 1 ? "" : "s"} in this period
          had no stamped SGD base amount — the boxes fall back to the
          transaction-currency amount for them, which may misstate the SGD
          statutory boxes. Re-stamp the documents (or re-issue them), then
          recompute the return.
        </p>
      )}
      {/* P183 (audit 2's H-03, ADR-P183): the Box-13 reconciliation
          note — Box 13 is the P&L basis (the GL read on REVENUE-typed
          accounts); the document-sum basis is disclosed and the
          variance warned when the two diverge (journal-only revenue,
          non-revenue document lines, period-window differences). The
          filer reviews the reconciliation before filing; the REVIEWED
          transition is the attestation. */}
      {Number(detail.data.box13_gl_variance ?? 0) !== 0 && (
        <p
          data-testid="f5-box13-variance-note"
          className="mb-2 rounded-sm border border-warning bg-warning/10 px-2 py-1 text-xs text-warning"
        >
          Box 13 (revenue) {detail.data.boxes.box13_total_revenue} is the
          P&amp;L basis and diverges from the document-sum basis (
          {detail.data.box13_document_basis}) by{" "}
          {detail.data.box13_gl_variance} — review the reconciliation
          (journal-only revenue, non-revenue document lines, or
          period-window differences) before filing; pass the REVIEWED
          transition to attest the figures.
        </p>
      )}
      {/* P109/D: the partial-exemption apportionment card — the stored
          workings of the standard method (IRAS e-Tax Guide "GST: Partial
          Exemption and Input Tax Recovery": residual input tax
          apportioned by taxable/total supplies, the ratio the WHOLE
          percent; the reg-28 De Minimis flag, disclosure only). */}
      {detail.data.apportionment?.residual_input_tax &&
        Number(detail.data.apportionment.residual_input_tax) > 0 && (
          <div
            data-testid="f5-apportionment-card"
            className="mb-2 rounded-sm border border-border bg-surface/60 px-2 py-1.5 text-xs"
          >
            <p className="font-medium text-text-primary">
              Input-tax apportionment (the standard method)
            </p>
            <dl className="mt-1 grid grid-cols-1 sm:grid-cols-2 gap-x-4 gap-y-0.5 text-text-secondary">
              <div className="flex items-center justify-between gap-2">
                <dt>Residual input tax</dt>
                <dd className="font-mono text-text-primary">
                  {detail.data.apportionment.residual_input_tax}
                </dd>
              </div>
              <div className="flex items-center justify-between gap-2">
                <dt>Recovery rate</dt>
                <dd className="font-mono text-text-primary">
                  {detail.data.apportionment.recovery_rate !== null
                    ? `${detail.data.apportionment.recovery_rate}%`
                    : "—"}
                </dd>
              </div>
              <div className="flex items-center justify-between gap-2">
                <dt>Apportioned claim (in Box 7)</dt>
                <dd className="font-mono text-text-primary">
                  {detail.data.apportionment.apportioned_input_tax}
                </dd>
              </div>
              <div className="flex items-center justify-between gap-2">
                <dt>Basis (taxable / total)</dt>
                <dd className="font-mono text-text-primary">
                  {detail.data.apportionment.taxable_supplies} /{" "}
                  {detail.data.apportionment.total_supplies}
                </dd>
              </div>
              {/* P156 (audit 1's M-09): the completed standard method's
                  own surfaces — the reg-33 split (Box 3 keeps every
                  exempt supply; the reg-33 value rides the numerator
                  when the Regulation 35 Test passes, IRAS guide para
                  7.1(d)(i)) and the operator's declared reg 29(3)
                  incidental value (the denominator deduction, N2/N3).
                  Quiet at zero — the plain-ES period renders the P109
                  shape unchanged. */}
              {Number(detail.data.apportionment.exempt_reg33_supplies ?? 0) >
                0 && (
                <div
                  data-testid="f5-apportionment-reg33-row"
                  className="flex items-center justify-between gap-2"
                >
                  <dt>Regulation 33 exempt supplies</dt>
                  <dd className="font-mono text-text-primary">
                    {detail.data.apportionment.exempt_reg33_supplies}
                  </dd>
                </div>
              )}
              {Number(
                detail.data.apportionment.exempt_incidental_supplies ?? 0
              ) > 0 && (
                <div
                  data-testid="f5-apportionment-incidental-row"
                  className="flex items-center justify-between gap-2"
                >
                  <dt>Declared incidental exempt (reg 29(3))</dt>
                  <dd className="font-mono text-text-primary">
                    {detail.data.apportionment.exempt_incidental_supplies}
                  </dd>
                </div>
              )}
            </dl>
            {detail.data.apportionment.de_minimis_satisfied && (
              <p
                data-testid="f5-apportionment-de-minimis"
                className="mt-1.5 rounded-sm border border-info text-info px-2 py-1"
              >
                De Minimis rule (IRAS reg 28) satisfied — all input tax may be
                claimable this period; the computed Box 7 keeps the
                apportioned figure (file the full claim via the box override
                with workings).
              </p>
            )}
            {/* P156 (audit 1's M-09): the Regulation 35 Test's verdict —
                the chip names the branch the compute took. */}
            {detail.data.apportionment.reg35_test_satisfied && (
              <p
                data-testid="f5-apportionment-reg35-chip"
                className="mt-1.5 rounded-sm border border-info text-info px-2 py-1"
              >
                Regulation 35 Test satisfied (IRAS guide para 6.2) — the
                regulation 33 exempt value rides the apportionment
                numerator (para 7.1(d)(i)).
              </p>
            )}
            {/* P156 (audit 1's M-09): para 8.2's provisional label —
                every period's claim is only provisionally allowed until
                the longer-period adjustment (para 8.10 — the first F5
                after the tax year). */}
            <p
              data-testid="f5-apportionment-provisional-note"
              className="mt-1.5 text-text-muted"
            >
              The apportioned claim is provisional (IRAS para 8.2) — the
              longer-period adjustment recomputes it at the tax year&rsquo;s
              end.
            </p>
            {/* P157 (the P156 register's #2): the LIVE reg-34 note —
                renders only for the classified org (the org's
                gst_org_classification setting; DISCLOSURE-ONLY — the
                box-override path stays the remedy). */}
            {detail.data.apportionment?.org_classification ===
              "regulation_34_business" && (
              <p
                data-testid="f5-apportionment-reg34-note"
                className="mt-1.5 text-text-muted"
              >
                This organisation is classified as a regulation 34
                business — the regulation-33 numerator treatment does not
                apply (IRAS para 5.1); override Box 7 through the reviewed
                box-override path.
              </p>
            )}
            {/* P156/Leg B: the LPA hint — the Apr-Jun quarter (the first
                return after the 1 Apr–31 Mar tax year) is the surface
                the adjustment proposal reads (GET lpa-proposal, the
                P153 F7-proposal precedent — a pure read). */}
            {(detail.data.period_start ?? "").split("-")[1] === "04" && (
              <p
                data-testid="f5-apportionment-lpa-hint"
                className="mt-1 rounded-sm border border-border px-2 py-1 text-text-secondary"
              >
                This is the first quarter after the tax year — the
                longer-period adjustment proposal is available (GET
                /gst/returns/{String(returnId)}/lpa-proposal/); adjust the
                difference in Box 7 via the box override with a reason.
              </p>
            )}
          </div>
        )}
      {/* P146/F-05: the filer-facing table renders the whole-dollar
          FILING presentation (filing_amounts — cents dropped toward
          zero, never rounded, the IRAS F7-concession practice); the
          exact subledger figures stay on the API's boxes block. */}
      <dl className="grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-1 text-sm">
        {F5_BOX_LABELS.map(([key, label]) => (
          <div key={key} className="flex items-center justify-between gap-2">
            <dt className="text-text-secondary">{label}</dt>
            <dd className="font-mono text-text-primary">
              {filingAmounts[key] !== undefined ? filingAmounts[key] : "—"}
            </dd>
          </div>
        ))}
      </dl>
      <p className="text-xs text-text-muted mt-1">
        Whole dollars — the IRAS filing presentation (cents dropped toward
        zero, never rounded); tax boxes keep their exact figures.
      </p>
      <p className="text-xs text-text-muted mt-2">
        Computed {detail.data.computed_at ?? "—"} · status {detail.data.status}
      </p>
    </div>
  );
}

function CreatePeriodsDialog({
  open,
  onOpenChange,
  isPending,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  isPending: boolean;
  onSubmit: (payload: {
    filing_frequency: "MONTHLY" | "QUARTERLY";
    start_date: string;
  }) => void;
}) {
  const [frequency, setFrequency] = React.useState<"MONTHLY" | "QUARTERLY">(
    "QUARTERLY"
  );
  const [startDate, setStartDate] = React.useState(todayISO());

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="border-border bg-carbon rounded-sm max-w-md">
        <DialogHeader>
          <DialogTitle className="font-display text-xl text-text-primary">
            Create return periods
          </DialogTitle>
          <DialogDescription>
            Draft F5 periods are created for the frequency from the start date;
            compute generates the boxes from your documents.
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-3">
          <div className="space-y-2">
            <label
              htmlFor="gst-frequency"
              className="text-sm font-medium text-text-secondary"
            >
              Filing frequency
            </label>
            <select
              id="gst-frequency"
              value={frequency}
              onChange={(e) =>
                setFrequency(e.target.value as "MONTHLY" | "QUARTERLY")
              }
              className="h-10 w-full rounded-sm border border-border bg-surface px-3 text-sm text-text-primary"
            >
              <option value="QUARTERLY">Quarterly</option>
              <option value="MONTHLY">Monthly</option>
            </select>
          </div>
          <Input
            label="Period start"
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            disabled={isPending}
          />
        </div>
        <DialogFooter>
          <Button
            type="button"
            variant="outline"
            className="rounded-sm border-border"
            onClick={() => onOpenChange(false)}
            disabled={isPending}
          >
            Cancel
          </Button>
          <Button
            type="button"
            className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
            disabled={isPending || !startDate}
            onClick={() => onSubmit({ filing_frequency: frequency, start_date: startDate })}
          >
            {isPending ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
            ) : (
              "Create Periods"
            )}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function AmendReasonDialog({
  open,
  onOpenChange,
  isPending,
  onSubmit,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  isPending: boolean;
  onSubmit: (reason: string) => void;
}) {
  const [reason, setReason] = React.useState("");

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="border-border bg-carbon rounded-sm max-w-md">
        <DialogHeader>
          <DialogTitle className="font-display text-xl text-text-primary">
            Amend filed return
          </DialogTitle>
          <DialogDescription>
            The return is marked for amendment — a reason is required (max 500
            characters).
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-2">
          <label
            htmlFor="amend-reason"
            className="text-sm font-medium text-text-secondary"
          >
            Reason
          </label>
          <textarea
            id="amend-reason"
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            maxLength={500}
            rows={3}
            className="w-full rounded-sm border border-border bg-surface px-3 py-2 text-sm text-text-primary"
            placeholder="e.g. Box 1 included an exempt supply"
            disabled={isPending}
          />
        </div>
        <DialogFooter>
          <Button
            type="button"
            variant="outline"
            className="rounded-sm border-border"
            onClick={() => onOpenChange(false)}
            disabled={isPending}
          >
            Cancel
          </Button>
          <Button
            type="button"
            className="rounded-sm bg-accent-primary text-void hover:bg-accent-primary-dim"
            disabled={isPending || !reason.trim()}
            onClick={() => onSubmit(reason.trim())}
          >
            {isPending ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
            ) : (
              "Submit Amendment"
            )}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
