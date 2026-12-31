/**
 * Reports Hooks - LedgerSG Frontend
 *
 * P8/R-7: the real report contracts — financial statements
 * (GET /reports/financial/), aged receivables/payables (GET
 * /reports/aged/) and the GST F5 return lifecycle (POST generate/file on
 * /gst/returns/). The pre-P8 page was a static shell and its only GST
 * hook pointed at an endpoint that never existed (/gst/f5-compute/ —
 * deleted with this change).
 */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, endpoints, ApiError } from "@/lib/api-client";
import { toast } from "@/hooks/use-toast";

// ---------------------------------------------------------------------------
// Financial statements
// ---------------------------------------------------------------------------

export interface FinancialReportLine {
  account_code: string;
  account_name: string;
  amount: string;
}

export interface ProfitLossData {
  sections: { revenue: FinancialReportLine[]; expenses: FinancialReportLine[] };
  revenue_total: string;
  expense_total: string;
  net_profit: string;
}

export interface BalanceSheetData {
  sections: {
    assets: FinancialReportLine[];
    liabilities: FinancialReportLine[];
    equity: FinancialReportLine[];
  };
  assets_total: string;
  liabilities_total: string;
  equity_total: string;
  retained_earnings: string;
  balanced: boolean;
}

export interface TrialBalanceLine {
  account_id: string;
  account_code: string;
  account_name: string;
  account_type: string;
  total_debits: string;
  total_credits: string;
  balance: string;
}

export interface TrialBalanceData {
  lines: TrialBalanceLine[];
  totals: {
    total_debits: string;
    total_credits: string;
    balanced: boolean;
  };
}

export type FinancialReportType = "profit_loss" | "balance_sheet" | "trial_balance";

export interface FinancialReportParams {
  start_date?: string;
  end_date?: string;
  as_at_date?: string;
}

export function useFinancialReport(
  orgId: string | null | undefined,
  reportType: FinancialReportType,
  params: FinancialReportParams = {}
) {
  const search = new URLSearchParams({ report_type: reportType });
  for (const [key, value] of Object.entries(params)) {
    if (value) search.set(key, value);
  }
  return useQuery({
    queryKey: [orgId, "reports", "financial", reportType, params],
    queryFn: async () => {
      const response = await api.get<{
        report_type: string;
        period_start?: string | null;
        period_end?: string | null;
        as_at_date?: string | null;
        currency: string;
        data: ProfitLossData & BalanceSheetData & TrialBalanceData;
      }>(`${endpoints.reports(orgId as string).financial}?${search.toString()}`);
      return response;
    },
    enabled: !!orgId,
  });
}

// ---------------------------------------------------------------------------
// Aged receivables / payables
// ---------------------------------------------------------------------------

export interface AgedRow {
  contact_id: string;
  contact_name: string;
  document_count: number;
  outstanding_total: string;
  current: string;
  d1_30: string;
  d31_60: string;
  d61_90: string;
  d90_plus: string;
}

export interface AgedReportData {
  type: string;
  as_at: string;
  results: AgedRow[];
  totals: Omit<AgedRow, "contact_id" | "contact_name">;
}

export function useAgedReport(
  orgId: string | null | undefined,
  type: "receivables" | "payables",
  asAt?: string
) {
  const search = new URLSearchParams({ type });
  if (asAt) search.set("as_at", asAt);
  return useQuery({
    queryKey: [orgId, "reports", "aged", type, asAt],
    queryFn: async () =>
      api.get<AgedReportData>(
        `${endpoints.reports(orgId as string).aged}?${search.toString()}`
      ),
    enabled: !!orgId,
  });
}

// ---------------------------------------------------------------------------
// GST returns (F5)
// ---------------------------------------------------------------------------

export interface GSTReturnRow {
  id: string;
  return_type: string;
  period_start: string;
  period_end: string;
  filing_due_date: string;
  status: string;
  /** P150/Leg B: the settlement stamp (null = unpaid) — the Paid badge. */
  paid_at: string | null;
  days_until_due: number;
  /** P160 (audit 2's I-04): the derived late flag — true exactly when
   *  the return is unfiled and past its due date (the backend's pure
   *  instance arithmetic; IRAS assesses the penalties themselves). */
  filing_late: boolean;
  net_gst: string;
}

export function useGSTReturns(
  orgId: string | null | undefined,
  year?: number,
  /** P198 (L-02-r2's consumer half): the page params — the P196
   * paginated envelope (the P28 pushdown family's fifth surface).
   * Without them the fetch stays the byte-identical no-limit shape
   * (the back-compat contract); with them the envelope gains
   * count(TOTAL) + next/previous. */
  page?: { limit: number; offset: number }
) {
  const params = new URLSearchParams();
  if (year) params.set("year", String(year));
  if (page) {
    params.set("limit", String(page.limit));
    params.set("offset", String(page.offset));
  }
  const search = params.toString();
  return useQuery({
    queryKey: [orgId, "gst", "returns", year, page?.limit, page?.offset],
    queryFn: async () =>
      api.get<{ results: GSTReturnRow[]; count: number }>(
        `${endpoints.gst(orgId as string).returns}${search ? `?${search}` : ""}`
      ),
    enabled: !!orgId,
  });
}

export interface GSTReturnDetail {
  id: string;
  return_type: string;
  period_start: string;
  period_end: string;
  filing_due_date: string;
  status: string;
  notes: string;
  boxes: Record<string, string>;
  // P146/F-05: the whole-dollar FILING presentation — the filer-facing
  // transcription surface (cents dropped toward zero, never rounded)
  filing_amounts: Record<string, string>;
  // P108/D: IRAS de-minimis — net GST payable/refundable under S$5 is
  // not collected or refunded (and is not carried forward).
  net_gst_de_minimis: boolean;
  // P108/E: the statutory warnings (the apportionment mixing note).
  warnings: string[];
  // P124 (audit 2's H-02, "count + surface"): the FX-fallback count —
  // document lines with no stamped SGD base amount, which the F5
  // boxes fall back to the transaction-currency amount for (the
  // serializer always sends it; 0 is the normal stamped case).
  legacy_fallback_rows: number;
  /** P183 (ADR-P183): the Box-13 reconciliation disclosure — Box 13 is
   * the P&L basis (the GL journal read); the document-sum basis + the
   * variance are the honest reconciliation (the serializer always
   * sends both; "0.00" variance is the normal tied case). */
  box13_document_basis: string;
  box13_gl_variance: string;
  // P109/D: the partial-exemption apportionment block — the stored
  // workings of the standard method (the residual pool, the basis
  // values, the WHOLE-percent recovery rate, the apportioned claim,
  // the reg-28 flag).
  apportionment: {
    residual_input_tax: string;
    taxable_supplies: string;
    total_supplies: string;
    recovery_rate: number | null;
    apportioned_input_tax: string;
    de_minimis_satisfied: boolean;
    /**
     * P156 (audit 1's M-09): the completed-basis disclosure — the
     * Regulation 35 branch's own numerator/denominator, the reg-33
     * split, the declared reg 29(3) incidental value, and para 8.2's
     * PROVISIONAL label. Optional: pre-P156 rows (and the parity
     * fixtures) carry the P109 six-key shape.
     */
    numerator_used?: string;
    denominator_used?: string;
    exempt_reg33_supplies?: string;
    exempt_non_reg33_supplies?: string;
    exempt_incidental_supplies?: string;
    reg35_test_satisfied?: boolean;
    provisional?: boolean;
    reg34_caveat?: string;
    /** P157 (the P156 register's #2): the org's gst_org_classification
     * setting — "standard" when unset. The classification drives the
     * caveat string; the note row below renders for the classified
     * org (DISCLOSURE-ONLY). */
    org_classification?: string;
  };
  computed_at: string | null;
  filed_at: string | null;
  /** P151/H-02: the structured filing declaration — the FILED
   * record's receipt (null = a pre-v1.2.40 filing). */
  filing_declaration?: {
    filer: string;
    filed_at: string;
    boxes: Record<string, string | null>;
    computed_snapshot: Record<string, string | null>;
    snapshot_sha256: string;
    overrides?: Array<{
      box: string;
      computed: string | null;
      filed: string | null;
      reason: string;
      filer: string;
      at: string;
    }>;
    filing_reference: string;
    amendments?: Array<{
      reason: string;
      filer: string | null;
      at: string;
      previous_status: string;
    }>;
  } | null;
  /** P319/D (r3's M-03, the UI-flow closure): the F8's retained-asset
   * schedule + the raw declaration echo (null for every non-F8 return;
   * the declaration is null on an unresolved pre-declare F8 — the
   * honest state the staleness closure writes back). */
  retained_asset_schedule?: RetainedAssetRow[] | null;
  retained_asset_declaration?: {
    retained_assets_total_omv: string;
    retained_assets_none: boolean;
    going_concern_exception: boolean;
  } | null;
}

export function useGSTReturn(orgId: string | null | undefined, returnId: string | null) {
  return useQuery({
    queryKey: [orgId, "gst", "return", returnId],
    queryFn: async () =>
      api.get<GSTReturnDetail>(
        endpoints.gst(orgId as string).returnDetail(returnId as string)
      ),
    enabled: !!orgId && !!returnId,
  });
}

/** POST /gst/returns/ — create DRAFT period shells (filing_frequency + periods). */
export function useCreateGSTReturnPeriods(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      filing_frequency: "MONTHLY" | "QUARTERLY";
      start_date: string;
      periods?: number;
    }) => api.post(endpoints.gst(orgId).returns, payload),
    onSuccess: () => {
      toast({
        title: "Return periods created",
        description: "Draft GST return periods are ready to compute.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst", "returns"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Failed to create return periods",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** POST /gst/returns/{id}/?force=true — (re)compute the F5 boxes. */
/** P153/M-04: the F7 proposal row — one box of the assistance view. */
export interface F7ProposalBox {
  box: string;
  filed: string | null;
  proposed: string | null;
  delta: string | null;
}

/** P153/M-04: the F7 assistance view — the explicitly-labelled DRAFT
 * figures from the subledger (the source FILED figures against the
 * live compute, per box, with the deltas). A READ: the refusal-to-
 * invent doctrine is unchanged. */
export interface F7Proposal {
  f7_return: string;
  source_return: string;
  source_status: string;
  period_start: string;
  period_end: string;
  draft: boolean;
  never_applied_automatically: boolean;
  boxes: F7ProposalBox[];
}

export function useF7Proposal(
  orgId: string | null | undefined,
  f7ReturnId: string | null | undefined
) {
  return useQuery({
    queryKey: [orgId, "gst", "f7-proposal", f7ReturnId],
    queryFn: () =>
      api.get<F7Proposal>(
        endpoints.gst(orgId as string).f7Proposal(f7ReturnId as string)
      ),
    enabled: Boolean(orgId && f7ReturnId),
  });
}

export function useGenerateGSTReturn(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (returnId: string) =>
      api.post(`${endpoints.gst(orgId).returnDetail(returnId)}?force=true`, {}),
    onSuccess: () => {
      toast({
        title: "GST return computed",
        description: "The F5 boxes have been recalculated from your documents.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Computation failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** POST /gst/returns/{id}/file/ — record the F5 filing (the myTax
 * transcription stays out of band — LedgerSG does not submit to IRAS). */
export function useFileGSTReturn(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      returnId: string;
      filing_reference?: string;
      // P326/Wave B (the P325/L-3 API lane's own UI half): the filer's
      // attestation for the zero-basis residual state — the typed 400's
      // remedy lane (residual input tax with NO attribution basis
      // refuses without it; with it the declaration carries the
      // attestation).
      residual_acknowledged?: boolean;
    }) => {
      const { returnId, ...body } = payload;
      return api.post(endpoints.gst(orgId).returnFile(returnId), body);
    },
    onSuccess: () => {
      toast({
        title: "GST return marked as filed",
        description:
          "Your F5 return has been marked as filed. Submit the figures in the myTax Portal and keep the acknowledgement with your records.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      // P175 (the cycle's NEW-E): the typed 403 step-up refusal is
      // the reports page's StepUpPrompt contract (the P174 allocate
      // hook's own skip), never a failure toast firing alongside it.
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        return;
      }
      // P177 (the five-surface batch): the enrolment flavour renders
      // the reports page's EnrolmentRequiredPanel — the panel IS the
      // feedback (the duplicate-feedback doctrine, extended).
      if (error instanceof ApiError && error.code === "mfa_enrolment_required") {
        return;
      }
      // P327 (the filing dialog's OWN refusal codes — the same
      // doctrine, the two rows the prior waves left on the toast
      // lane): both typed refusals surface IN the still-open dialog —
      // the P326 residual alert (residual_input_tax_unacknowledged —
      // the belt-and-braces server lane the dialog's own onError
      // handler renders) and the P154 segregation disclosure
      // (reviewer_filer_same — the in-dialog copy the P154 test header
      // itself says renders "instead of the generic failure toast").
      // The hook-level toast fired ALONGSIDE them on the real round
      // trip (both TanStack callbacks run on the same refusal) — the
      // duplicated feedback surface this skip closes.
      if (
        error instanceof ApiError &&
        (error.code === "residual_input_tax_unacknowledged" ||
          error.code === "reviewer_filer_same")
      ) {
        return;
      }
      toast({
        title: "Filing failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** POST /gst/returns/{id}/pay/ — P150/Leg B: record the settlement
 * evidence on the FILED statutory record (the P149 payment rung's web
 * surface; one-shot — the second payment is the backend's typed
 * refusal, the amendment path is the remedy). */
/** GET /gst/returns/{id}/settlement/ — P246: the settlement
 * position read (the P239 declared figures + the P245 cash arm —
 * the cash_state/linked_sum/unlinked_amount/unmatched_cash
 * disclosure) + the append-only allocation rows. */
export function useSettlementPosition(orgId: string, returnId: string | null) {
  return useQuery({
    queryKey: [orgId, "gst", returnId, "settlement"],
    queryFn: () =>
      api.get<{
        return_id: string;
        return_status: string;
        liability: string;
        payments_total: string;
        refunds_total: string;
        allocated: string;
        outstanding: string;
        credit: string;
        refund_outstanding: string;
        state: string;
        sub_sgbfive_disregard: boolean;
        legacy_payment_evidence: string | null;
        cash_state: string;
        linked_sum: string;
        unlinked_amount: string;
        unmatched_cash: string;
        allocations: Array<{
          id: string;
          allocation_type: string;
          amount: string;
          payment_date: string;
          payment_reference: string;
          status: string;
          reverses_allocation_id: string | null;
          linked_payment_id: string | null;
          linked_bank_transaction_id: string | null;
          linked_journal_entry_id: string | null;
          linked_at: string | null;
          linked_by: string | null;
        }>;
      }>(endpoints.gst(orgId).returnSettlement(returnId!)),
    enabled: !!returnId,
    staleTime: 15_000,
  });
}

/** POST /gst/returns/{rid}/allocations/{aid}/link-cash/ — P246: the
 * P245 link-cash endpoint's web surface (the payment picker + the
 * typed-refusal surfacing: the 409 duplicate-reuse conflict IS the
 * disclosure, never a generic failure toast). */
export function useLinkCashEvidence(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      returnId: string;
      allocationId: string;
      paymentId: string;
    }) => {
      const { returnId, allocationId, paymentId } = payload;
      return api.post(
        endpoints.gst(orgId).allocationLinkCash(returnId, allocationId),
        { payment_id: paymentId }
      );
    },
    onSuccess: () => {
      toast({
        title: "Cash evidence linked",
        description:
          "The allocation now carries its DB proof that money moved (the DECLARED_SETTLED vs CASH_RECONCILED posture updates on the next read).",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      // P328/Wave A (the P327 duplicate-feedback doctrine on the
      // settlement link lane): a TYPED refusal (any non-null code)
      // renders in the SettlementDialog's own alert surface — the
      // mapped REFUSAL_COPY copy for the five link codes, the fallback
      // line for any other typed code — so the hook-level toast
      // alongside it is the doubled feedback surface. A code-less
      // ApiError (an untyped 4xx/5xx — `code` is optional) and a
      // transport fault keep their toasts: the dialog renders nothing
      // for them, so the toast is the ONLY feedback (the P176
      // blast-radius lesson — every consumer of the removed surface
      // enumerated).
      if (error instanceof ApiError && error.code) {
        return;
      }
      if (error instanceof ApiError) {
        toast({
          title: "Link refused",
          description: error.message,
          variant: "error",
        });
        return;
      }
      toast({
        title: "Link failed",
        description:
          "The cash-evidence link could not be recorded — retry.",
        variant: "error",
      });
    },
  });
}

export function usePayGSTReturn(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      returnId: string;
      payment_date: string;
      payment_amount: string;
      payment_reference: string;
    }) => {
      const { returnId, ...body } = payload;
      return api.post(endpoints.gst(orgId).returnPay(returnId), body);
    },
    onSuccess: () => {
      toast({
        title: "GST payment recorded",
        description:
          "The settlement evidence is on the filed return (one payment per return — the statutory record itself is unchanged).",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      // P175 (the cycle's NEW-E): the typed 403 step-up refusal is
      // the reports page's StepUpPrompt contract (the P174 allocate
      // hook's own skip), never a failure toast firing alongside it.
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        return;
      }
      // P177 (the five-surface batch): the enrolment flavour renders
      // the reports page's EnrolmentRequiredPanel — the panel IS the
      // feedback.
      if (error instanceof ApiError && error.code === "mfa_enrolment_required") {
        return;
      }
      toast({
        title: "Recording the payment failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

// P10/H-3 — the full F5 lifecycle wiring: review (the previously-unrouted
// edge), amend (reason required by the backend), and the deadlines banner.

/**
 * POST /gst/returns/{id}/review/ — COMPUTED -> REVIEWED.
 *
 * P321/Wave A: the two lanes — the PLAIN string (the P10 one-click
 * review, posts the empty body — byte-identical) and the payload
 * object (the P319 review-figures capability's own UI lane: the
 * reviewer certifies the FINAL figures — {boxes, override_reason},
 * the changed-boxes-only delta payload the ReviewFiguresDialog
 * supplies).
 */
export function useReviewGSTReturn(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (
      payload:
        | string
        | {
            returnId: string;
            boxes?: Record<string, string>;
            override_reason?: string;
          }
    ) => {
      const returnId = typeof payload === "string" ? payload : payload.returnId;
      const body =
        typeof payload === "string"
          ? {}
          : {
              ...(payload.boxes !== undefined ? { boxes: payload.boxes } : {}),
              ...(payload.override_reason !== undefined
                ? { override_reason: payload.override_reason }
                : {}),
            };
      return api.post(endpoints.gst(orgId).returnReview(returnId), body);
    },
    onSuccess: (_data, payload) => {
      const certified =
        typeof payload !== "string" && payload.boxes !== undefined;
      toast({
        title: certified ? "Figures certified" : "GST return reviewed",
        description: certified
          ? "The certified figures ride the row — the filing files exactly what the reviewer saw."
          : "The return is marked as reviewed.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Review failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** POST /gst/returns/{id}/amend/ — FILED -> AMENDED (reason required). */
export function useAmendGSTReturn(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: { returnId: string; reason: string }) => {
      const { returnId, ...body } = payload;
      return api.post(endpoints.gst(orgId).returnAmend(returnId), body);
    },
    onSuccess: () => {
      toast({
        title: "Amendment submitted",
        description: "The filed return is marked for amendment.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      // P330/D2: the typed step-up + enrolment codes render at the
      // CALLSITE (the gst_amend prompt / the enrolment panel) — a
      // toast here would duplicate the surface (the P175/P177 doctrine)
      // P333/B: ONLY those two codes are the callsite's. The pre-P333
      // skip took ANY coded ApiError, but the amend callsite renders
      // nothing but the two MFA codes — so every other typed backend
      // refusal (the envelope always carries a non-empty code) rendered
      // NO feedback at all. The usePayGSTReturn pattern: each remaining
      // error toasts exactly once HERE, on both the first submit and the
      // step-up retry (the retry handler owns nothing but the two codes).
      if (
        error instanceof ApiError &&
        (error.code === "mfa_step_up_required" ||
          error.code === "mfa_enrolment_required")
      ) {
        return;
      }
      toast({
        title: "Amendment failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** GET /gst/returns/deadlines/ — upcoming filing deadlines. */
export function useGSTDeadlines(orgId: string | null | undefined) {
  return useQuery({
    queryKey: [orgId, "gst", "deadlines"],
    queryFn: async () =>
      api.get<{ results: GSTReturnRow[]; count: number }>(
        endpoints.gst(orgId as string).returnDeadlines
      ),
    enabled: !!orgId,
  });
}

// P319/D (r3's M-03, the UI-flow closure): the four backend seams that
// had NO frontend caller — the F7 request, the auditor-exception
// deadline extension, the F8 retained-asset schedule, and the F8
// declare-final declarations. Each mirrors the sibling family's own
// toast/invalidate pattern.

/** POST /gst/returns/{id}/request-f7/ — FILED -> the F7 error-disclosure
 * draft (P111/B; the reason is the evidence trail, >= 1 char). */
export function useRequestF7(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: { returnId: string; reason: string }) => {
      const { returnId, ...body } = payload;
      return api.post(endpoints.gst(orgId).returnRequestF7(returnId), body);
    },
    onSuccess: () => {
      toast({
        title: "F7 requested",
        description:
          "The F7 error-disclosure return is created as a DRAFT — compute the revised figures, review them, then file (the 14-day IRAS request window applies; the auditor extension has its own action).",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      // P336/E1 (the P334/G1 doctrine): the backend's request-f7 seam now
      // carries both halves of the filing gate — the two MFA flavours are
      // the reports page's StepUpPrompt / EnrolmentRequiredPanel contract,
      // and the prompt IS the feedback, never a failure toast alongside it.
      if (
        error instanceof ApiError &&
        (error.code === "mfa_step_up_required" ||
          error.code === "mfa_enrolment_required")
      ) {
        return;
      }
      toast({
        title: "Requesting the F7 failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** POST /gst/returns/{id}/extend-f7-deadline/ — the IRAS officer's
 * extended deadline (P231/LSG9-M03, the auditor exception to the
 * 14-day request window; the new deadline + the correspondence
 * evidence, >= 10 chars). */
export function useExtendF7Deadline(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      returnId: string;
      new_deadline: string;
      reason: string;
    }) => {
      const { returnId, ...body } = payload;
      return api.post(
        endpoints.gst(orgId).returnExtendF7Deadline(returnId),
        body
      );
    },
    onSuccess: () => {
      toast({
        title: "F7 deadline extended",
        description:
          "The IRAS officer's extended deadline is recorded on the F7 with its own evidence trail.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      // P334/G1 (the P174/P177 doctrine): the two MFA flavours are the
      // reports page's StepUpPrompt / EnrolmentRequiredPanel contract —
      // the prompt IS the feedback, never a failure toast alongside it.
      if (
        error instanceof ApiError &&
        (error.code === "mfa_step_up_required" ||
          error.code === "mfa_enrolment_required")
      ) {
        return;
      }
      toast({
        title: "Extending the deadline failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** One retained-asset row on the F8's schedule (P189/M-08, re-aimed
 * P195/H-06 — the add/delete pair; the list rides the return detail's
 * retained_asset_schedule). */
export interface RetainedAssetRow {
  id: string;
  description: string;
  open_market_value: string;
  input_tax_claimed: boolean;
  going_concern_transfer: boolean;
  acquired_as_going_concern: boolean;
  source_document_ref: string;
}

/** POST /gst/returns/{id}/retained-assets/ — add one row to the F8's
 * schedule (the open market value, the input-tax-claimed class, the
 * going-concern flags, the operator's own source reference). */
export function useAddRetainedAsset(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      returnId: string;
      description: string;
      open_market_value: string;
      input_tax_claimed: boolean;
      going_concern_transfer?: boolean;
      acquired_as_going_concern?: boolean;
      source_document_ref?: string;
    }) => {
      const { returnId, ...body } = payload;
      return api.post(
        endpoints.gst(orgId).returnRetainedAssets(returnId),
        body
      );
    },
    onSuccess: () => {
      toast({
        title: "Retained-asset row added",
        description:
          "The row is on the F8's schedule — the qualifying claimed-or-acquired OMV feeds the deemed-tax boxes at filing.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Adding the retained-asset row failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** DELETE /gst/returns/{id}/retained-assets/{assetId}/ — remove one row
 * (the service voids a stale declaration back to NULL — the
 * re-declare is the remedy, P232/LSG9-M04). */
export function useDeleteRetainedAsset(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: { returnId: string; assetId: string }) => {
      return api.delete(
        endpoints.gst(orgId).returnRetainedAssetRow(
          payload.returnId,
          payload.assetId
        )
      );
    },
    onSuccess: () => {
      toast({
        title: "Retained-asset row removed",
        description:
          "A declared final-return declaration was voided by the schedule change — re-declare before filing.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Removing the retained-asset row failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** POST /gst/returns/{id}/declare-final/ — the F8's three explicit
 * declarations (P189/M-08: the stated total OMV, the explicit ZERO, the
 * going-concern EXCEPTION; the service cross-checks the stated total
 * against the schedule). */
export function useDeclareFinal(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      returnId: string;
      retained_assets_total_omv: string;
      retained_assets_none: boolean;
      going_concern_exception: boolean;
    }) => {
      const { returnId, ...body } = payload;
      return api.post(
        endpoints.gst(orgId).returnDeclareFinal(returnId),
        body
      );
    },
    onSuccess: () => {
      toast({
        title: "Final-return declarations recorded",
        description:
          "The F8's retained-asset declarations are recorded — the filing gate reads them (the completeness evidence).",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "gst"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Declaring the final return failed",
        description: error.message,
        variant: "error",
      });
    },
  });
}

/** P155/M-07 (audit 2): the GST-registration turnover monitor — the
 * live status read; P182 (audit 2's H-02, ADR-P182): the STATUTORY
 * basis. The completed calendar year's taxable turnover
 * (capital-asset-excluded, the strict > S$1M IRAS retrospective test,
 * the 30-January application deadline) is the CRITICAL driver; the
 * operator's declared evidenced forecast (the P157 policy key
 * gst_registration_forecast) is the WARNING driver; the rolling
 * run-rate and the trailing annualisation are informational only (the
 * WATCH notify band's own drivers). `monitored` is false for a
 * GST-registered org — the monitor's target class is the unregistered
 * org; the banner renders for monitored orgs at WATCH and above. */
export interface TurnoverForecast {
  amount: string;
  pct: string;
  basis: string;
  declared_at: string;
  effective_from: string;
  effective_to: string;
}

export interface TurnoverStatus {
  as_of: string;
  statutory_basis: string;
  basis_year: number;
  statutory_cy_taxable: string;
  capital_assets_excluded: string;
  rolling_12m_taxable: string;
  rolling_pct: string;
  prospective_annualized: string;
  prospective_basis: string;
  threshold: string;
  retrospective_pct: string;
  prospective_pct: string;
  forecast: TurnoverForecast | null;
  alert_level: "NONE" | "WATCH" | "WARNING" | "CRITICAL";
  application_deadline: string | null;
  overdue: boolean;
  monitored: boolean;
  /**
   * P203 (the ADR-P202 execution contract): the org's own registration
   * class — the dispatch key. NONE answers the domestic monitor below
   * (the additive-first doctrine: every key above holds unchanged);
   * RC/OVR answer their own class monitors (the optional keys below).
   */
  registration_regime?: "NONE" | "DOMESTIC" | "RC" | "OVR";
  /** the RC class body — present when registration_regime === "RC" */
  imported_services_cy?: string;
  imported_services_rolling_12m?: string;
  declared_forecast?: TurnoverForecast | null;
  /** the OVR class body — present when registration_regime === "OVR" */
  b2c_remote_lvg_12m?: string;
  declared_global_turnover?: string | null;
  global_threshold?: string;
  b2c_pct?: string;
  global_pct?: string;
  latest_snapshot: {
    snapshot_date: string;
    rolling_12m_revenue: string;
    statutory_cy_revenue: string;
    forecast_amount: string | null;
    threshold_pct: string;
    alert_level: string;
  } | null;
}

export function useTurnoverStatus(orgId: string | null | undefined) {
  return useQuery({
    queryKey: [orgId, "gst", "turnover-status"],
    queryFn: async () =>
      api.get<TurnoverStatus>(endpoints.gst(orgId as string).turnoverStatus),
    enabled: !!orgId,
  });
}
