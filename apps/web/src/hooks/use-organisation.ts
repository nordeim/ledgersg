/**
 * Organisation Hooks - LedgerSG Frontend
 *
 * P6/C-5: the settings page contract — organisation detail, allowlisted
 * updates, and GST registration/deregistration.
 */

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { api, ApiError, endpoints } from "@/lib/api-client";
import { useAuth } from "@/providers/auth-provider";
import { toast } from "@/hooks/use-toast";

/** The backend OrganisationSerializer contract. */
export interface OrganisationDetail {
  id: string;
  name: string;
  legal_name: string;
  uen: string;
  entity_type: string;
  gst_registered: boolean;
  /** P203 (the ADR-P202 execution contract): the org's own
   * registration class — the four-word vocabulary (the banner
   * dispatches its monitor on this key). */
  gst_registration_regime: "NONE" | "DOMESTIC" | "RC" | "OVR";
  gst_reg_number: string;
  gst_reg_date: string | null;
  peppol_participant_id: string;
  invoicenow_enabled: boolean;
  fy_start_month: number;
  base_currency: string;
  is_active: boolean;
  address_line_1: string;
  address_line_2: string;
  city: string;
  postal_code: string;
  country: string;
  contact_email: string;
  contact_phone: string;
  created_at: string;
  updated_at: string;
}

export type OrganisationUpdate = Partial<
  Pick<
    OrganisationDetail,
    | "name"
    | "legal_name"
    | "uen"
    | "entity_type"
    | "address_line_1"
    | "address_line_2"
    | "city"
    | "postal_code"
    | "country"
    | "contact_email"
    | "contact_phone"
    | "base_currency"
    | "peppol_participant_id"
    | "invoicenow_enabled"
  >
>;

export interface GstRegistrationInput {
  gst_reg_number: string;
  gst_reg_date: string;
}

/** P203 (the ADR-P202 execution contract): the registration-class
 * PATCH's payload — the typed allowlist the backend's settings
 * serializer owns (the four-word vocabulary; the choice renders in the
 * RegistrationClassCard). The regime is step-up-gated server-side
 * (the GST-critical subset) — the mutation skips the toast on the
 * typed 403 exactly like the GST toggle does (the P175 skip). */
export interface OrganisationSettingsPatch {
  gst_registration_regime?: "NONE" | "DOMESTIC" | "RC" | "OVR";
}


/** P250: the GST InvoiceNow coverage position (the P249 backend's
 * honest read — the computed-at-read statuses, the never-submitted
 * gap, the activation honesty). */
export interface CoveragePosition {
  return: {
    id: string;
    /** P273: the return's own status — the declaration form gates on
     * the immutable family (FILED/AMENDED/EXPIRED) the POST refuses
     * with coverage_period_filed, disclosed BEFORE the operator
     * types. */
    status: string;
    period_start: string;
    period_end: string;
    filing_due_date: string;
  };
  totals: {
    submitted: number;
    /** P271: the P263 vocabulary's fifth status joins the P249-born
     * totals — a submitted_at without evidence_ref (the operator's
     * assertion of intent, never a statutory submission). */
    declared: number;
    pending: number;
    overdue: number;
    excluded: number;
    never_submitted: number;
    /** P281: the review rows' OWN bucket — the P280 marker's counter
     * (a row whose classification is under review never counts toward
     * the compliant/overdue denominators until resolved). */
    review_required: number;
    /** P285/B2 (surfaced P286/E2): the additive disclosure counters —
     * LATE_SUBMITTED/TIMING_UNKNOWN rows count inside `submitted`
     * (an evidenced submission is a submission); these counters are
     * the honesty layer the dialog renders as a muted line, never
     * hidden buckets. */
    late_submitted?: number;
    timing_unknown?: number;
  };
  activation: {
    ap_configured: boolean;
    c5_activation_verified: boolean;
    note: string;
    /** P274 (the false-all-clear family): the view's either-of-three
     * reconciliation flag — a stale/over/under ledger never reads a
     * clean all-clear beside it. */
    ledger_stale?: boolean;
  };
  /** P274: the three reconciliation counts the GET already returns —
   * the green all-clear is gated on the COMPLETE ledger (never
   * `never_submitted + declared === 0` alone). */
  missing_source_rows?: number;
  extra_source_rows?: number;
  stale_source_rows?: number;
  rows: Array<{
    id: string;
    direction: string;
    channel: string;
    document_type: string;
    document_ref: string;
    document_date: string;
    counterparty_name: string;
    counterparty_uen: string | null;
    supply_type: string;
    net_amount: string;
    gst_amount: string;
    deadline: string | null;
    /** P285/A3 (reports 4 F-M05, 6 M01): the effective deadline —
     * the date the timeliness assessment actually used (the
     * early-filing projection the backend returns beside the stored
     * deadline). Renders in place of `deadline` when present. */
    effective_deadline?: string | null;
    submitted_at: string | null;
    evidence_ref: string | null;
    exclusion_reason: string | null;
    /** P281: the component composition (the review row's own
     * resolution evidence — the per-family amounts list). */
    components: Array<{
      family: string;
      net: string;
      gst: string;
    }>;
    submission_status: string;
  }>;
}

export function useUpdateOrgSettings(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (updates: OrganisationSettingsPatch) => {
      const response = await api.patch<OrganisationDetail>(
        endpoints.organisations.settings(orgId),
        updates
      );
      return response;
    },
    onSuccess: () => {
      toast({
        title: "Registration class saved",
        description:
          "The organisation's registration class has been updated.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "organisation"] });
    },
    onError: (error: Error) => {
      // the P194/M-08 skip, verbatim: the regime PATCH is step-up
      // gated (the GST-critical subset) — the typed 403 IS the
      // StepUpPrompt contract, never a failure toast alongside it
      if (error instanceof ApiError) {
        if (error.code === "mfa_step_up_required") return;
        if (error.code === "mfa_enrolment_required") return;
      }
      toast({
        title: "Failed to save the registration class",
        description: error.message || "An error occurred while saving.",
        variant: "error",
      });
    },
  });
}

/** GET /{org_id}/uen-claim/ — P247: the UEN claim position's
 * member surface (the P240/P241 lifecycle's honest state read —
 * the computed effective state, never a GET-path write; the
 * lifecycle actions ride the operator shell). */
export function useUenClaimPosition(orgId: string) {
  return useQuery({
    queryKey: [orgId, "organisation", "uen-claim"],
    queryFn: () =>
      api.get<{
        uen_claim: {
          claim_id: string | null;
          claim_status: string;
          uen: string | null;
          claim_uen: string | null;
          entity_name: string | null;
          claimed_at: string | null;
          expires_at: string | null;
          days_remaining: number | null;
          evidence_reference: string | null;
          verified_at: string | null;
          released_at: string | null;
          window_days: number | null;
          legacy_reservation: boolean;
        };
      }>(endpoints.organisations.uenClaim(orgId)),
    staleTime: 30_000,
  });
}

/** GET /{org_id}/filing-break-glass/ — P248: the sole-filer
 * break-glass record's member surface (the P241 family's honest
 * state read; the review/revocation ride the operator shell). */
export function useBreakGlassPosition(orgId: string) {
  return useQuery({
    queryKey: [orgId, "organisation", "filing-break-glass"],
    queryFn: () =>
      api.get<{
        filing_break_glass: {
          record_id: string | null;
          record_status: string;
          reason: string | null;
          created_by: string | null;
          expires_at: string | null;
          days_remaining: number | null;
          reviewed_by: string | null;
          reviewed_at: string | null;
          review_note: string | null;
          revoked_at: string | null;
          window_days: number | null;
        };
      }>(endpoints.organisations.filingBreakGlass(orgId)),
    staleTime: 30_000,
  });
}

/** POST /{org_id}/filing-break-glass/ — P248: record the explicit
 * emergency (the filer's own deliberate act — the filing step-up
 * window rides the backend; the typed 400 refusals surface through
 * the ApiError family to the card's inline band). */
export function useRecordBreakGlass(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: { reason: string }) => {
      return api.post(
        endpoints.organisations.filingBreakGlass(orgId),
        payload
      );
    },
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: [orgId, "organisation", "filing-break-glass"],
      });
    },
  });
}


/** GET /{org_id}/peppol/invoice-now-coverage/ — P250: the GST
 * InvoiceNow coverage ledger's member surface (the P249 backend's
 * honest position read: the computed statuses, the never-submitted
 * gap, the activation honesty). */
export function useCoveragePosition(orgId: string, returnId?: string) {
  return useQuery({
    queryKey: [orgId, "peppol", "invoice-now-coverage", returnId ?? "open"],
    queryFn: () =>
      api.get<CoveragePosition>(
        endpoints.peppol(orgId).invoiceNowCoverage(returnId)
      ),
    staleTime: 30_000,
  });
}

/** POST /{org_id}/peppol/invoice-now-coverage/ — P250: declare a
 * manual coverage document (the INWARD purchases / the non-Peppol
 * OUTWARD evidence / the honest exclusions — the filer's own act;
 * the typed 400 refusals surface through the ApiError family). */
export function useDeclareCoverageDocument(orgId: string, returnId?: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: Record<string, unknown>) => {
      return api.post(
        endpoints.peppol(orgId).invoiceNowCoverage(returnId),
        payload
      );
    },
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: [orgId, "peppol", "invoice-now-coverage"],
      });
    },
  });
}

/** POST /{org_id}/peppol/invoice-now-coverage/evidence/ — P276 Wave A:
 * the manual-evidence UPGRADE seam's web arm (the P275 backend's
 * one-shot fill: a DECLARED row gains its IRAS submission evidence
 * exactly once; the typed 400 refusals surface through the ApiError
 * family). */
export function useSubmitCoverageEvidence(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: Record<string, unknown>) => {
      return api.post(
        endpoints.peppol(orgId).invoiceNowCoverageEvidence(),
        payload
      );
    },
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: [orgId, "peppol", "invoice-now-coverage"],
      });
    },
  });
}

export function useOrganisation(orgId: string | null | undefined) {
  return useQuery({
    queryKey: [orgId, "organisation"],
    queryFn: async () => {
      const response = await api.get<OrganisationDetail>(
        endpoints.organisations.detail(orgId as string)
      );
      return response;
    },
    enabled: !!orgId,
  });
}

export function useUpdateOrganisation(orgId: string) {
  const queryClient = useQueryClient();
  const { refreshOrganisations } = useAuth();

  return useMutation({
    mutationFn: async (updates: OrganisationUpdate) => {
      const response = await api.patch<OrganisationDetail>(
        endpoints.organisations.detail(orgId),
        updates
      );
      return response;
    },
    onSuccess: () => {
      toast({
        title: "Settings saved",
        description: "Organisation details have been updated.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "organisation"] });
      // P8/S-2: the sidebar org name reads provider state — refresh it so
      // a rename propagates without a reload.
      refreshOrganisations();
    },
    onError: (error: Error) => {
      toast({
        title: "Failed to save settings",
        description: error.message || "An error occurred while saving.",
        variant: "error",
      });
    },
  });
}

export function useGstRegistration(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: GstRegistrationInput) => {
      const response = await api.post<OrganisationDetail>(
        endpoints.organisations.gst(orgId),
        data
      );
      return response;
    },
    onSuccess: () => {
      toast({
        title: "GST registration saved",
        description:
          "The organisation is now GST-registered and the GST control accounts are seeded.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "organisation"] });
    },
    onError: (error: Error) => {
      // P194 (audit 2's M-08): the toggle is step-up-gated — the typed
      // 403 is the settings page's StepUpPrompt contract (the P175
      // skip), never a failure toast firing alongside it; the
      // enrolment flavour renders the EnrolmentRequiredPanel.
      if (error instanceof ApiError) {
        if (error.code === "mfa_step_up_required") return;
        if (error.code === "mfa_enrolment_required") return;
      }
      toast({
        title: "Failed to register for GST",
        description: error.message || "An error occurred while registering.",
        variant: "error",
      });
    },
  });
}

export function useGstDeregistration(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {
      const response = await api.delete<OrganisationDetail>(
        endpoints.organisations.gst(orgId)
      );
      return response;
    },
    onSuccess: () => {
      toast({
        title: "GST deregistered",
        description: "The organisation is no longer GST-registered.",
        variant: "warning",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "organisation"] });
    },
    onError: (error: Error) => {
      // P194 (audit 2's M-08): the same skip as the registration arm —
      // the prompt/panel is the feedback, never a duplicate toast
      if (error instanceof ApiError) {
        if (error.code === "mfa_step_up_required") return;
        if (error.code === "mfa_enrolment_required") return;
      }
      toast({
        title: "Failed to deregister",
        description: error.message || "An error occurred while deregistering.",
        variant: "error",
      });
    },
  });
}

// ---------------------------------------------------------------------------
// Organisation creation (P9/O-1)
// ---------------------------------------------------------------------------

/** Payload for POST /api/v1/organisations/ (OrganisationCreateSerializer).
 * `gst_registered: true` requires `gst_reg_number` (the backend's
 * validate() enforces the same rule — the client mirrors it). */
export interface OrganisationCreateInput {
  name: string;
  legal_name: string;
  uen: string;
  entity_type: string;
  gst_registered: boolean;
  gst_reg_number: string;
  base_currency: string;
  fy_start_month: number;
}

/** Create an organisation, then land the user in it: the org list is
 * refreshed (the creator becomes its Owner), the new org is selected, and
 * the user is routed home. This closes the onboarding dead end — the
 * dashboard's "Create Organisation" CTA finally goes somewhere. */
export function useCreateOrganisation() {
  const { refreshOrganisations, selectOrgById } = useAuth();
  const router = useRouter();

  return useMutation({
    mutationFn: async (input: OrganisationCreateInput) => {
      const org = await api.post<OrganisationDetail>(
        endpoints.organisations.create,
        input
      );
      return org;
    },
    onSuccess: async (org) => {
      toast({
        title: "Organisation created",
        description: `${org.name} is ready — its chart of accounts and first fiscal year are set up.`,
        variant: "success",
      });
      await refreshOrganisations();
      // P16/FE-H2: the list-state-free selection — switchOrg read the
      // PRE-creation organisations list from this closure (empty for a
      // fresh registrant) and silently skipped the selection.
      selectOrgById(org.id);
      router.push("/dashboard");
    },
    onError: (error: Error) => {
      toast({
        title: "Could not create the organisation",
        description: error.message || "An error occurred while creating it.",
        variant: "error",
      });
    },
  });
}
