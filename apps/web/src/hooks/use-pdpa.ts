import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, endpoints } from "@/lib/api-client";

/**
 * P102/M-03 — the PDPA hooks (the subject-rights surface).
 *
 * The consent lifecycle (list / grant / withdraw — a withdrawal is a
 * record, never a delete), the DNC marketing-clearance probe, the
 * retention-floor-aware erasure, and the subject-access export (the
 * access + portability copy). The hooks mirror the use-contacts
 * conventions (org-scoped seams, invalidate-on-success).
 */

export type ConsentChannel = "EMAIL" | "SMS" | "PHONE";

export interface ConsentRecordRow {
  id: string;
  purpose: string;
  channel: ConsentChannel;
  granted_at: string;
  source: string;
  withdrawn_at: string | null;
  withdrawn_reason: string;
  superseded_at: string | null;
  is_live: boolean;
}

export interface ConsentListResponse {
  results: ConsentRecordRow[];
  count: number;
}

export interface SubjectAccessReport {
  email: string;
  generated_at: string;
  count: number;
  subjects: Array<{
    contact: Record<string, unknown>;
    consents: ConsentRecordRow[];
    documents: Array<Record<string, unknown>>;
    payments: Array<Record<string, unknown>>;
  }>;
  /** P103/M-07b: the tamper-evidence anchor — the SHA-256 digest of the
   * canonical JSON of the subjects list (the same digest is anchored in
   * the append-only DATA_EXPORT audit row). */
  integrity: {
    algorithm: "sha256";
    digest: string;
    payload: "subjects";
  };
}

/** P152/H-03: the marketing clearance probe — the registry channel's
 * evidence state (the DNC-check attestation the SMS/PHONE clearance
 * requires; EMAIL is not registry-checkable). */
export interface MarketingClearanceResponse {
  contact_id: string;
  channel: string;
  cleared: boolean;
  reasons: string[];
  consent_granted: boolean;
  do_not_contact: boolean;
  attestation_required: boolean;
  dnc_attestation: {
    source: string;
    ticket: string;
    checked_at: string;
    age_days: number;
  } | null;
}

/** The marketing clearance probe for one channel. */
export function useMarketingClearance(orgId: string, contactId: string, channel: string) {
  return useQuery({
    queryKey: ["pdpa", "clearance", orgId, contactId, channel],
    queryFn: () =>
      api.get<MarketingClearanceResponse>(
        endpoints.contacts(orgId).marketingClearance(contactId, channel)
      ),
    enabled: Boolean(orgId && contactId),
  });
}

/** P152/H-03: record the operator's statutory DNC-registry check —
 * the evidence (source + ticket) the registry channels' clearance
 * requires (can_manage_org-gated server-side). */
export function useRecordDncCheck(orgId: string, contactId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: { source: string; ticket: string }) =>
      api.post<Record<string, string>>(
        endpoints.contacts(orgId).dncCheck(contactId),
        payload
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["pdpa", "clearance", orgId, contactId],
      });
    },
  });
}

/** The consent history for a contact (live first, then closed). */
export function useConsents(orgId: string, contactId: string) {
  return useQuery({
    queryKey: ["pdpa", "consents", orgId, contactId],
    queryFn: () =>
      api.get<ConsentListResponse>(endpoints.contacts(orgId).consents(contactId)),
    enabled: Boolean(orgId && contactId),
  });
}

/** Grant a live MARKETING consent for a channel (a fresh grant supersedes). */
export function useGrantConsent(orgId: string, contactId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (channel: ConsentChannel) =>
      api.post<ConsentRecordRow>(endpoints.contacts(orgId).consents(contactId), {
        purpose: "MARKETING",
        channel,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["pdpa", "consents", orgId, contactId] });
    },
  });
}

/** Withdraw a live consent (a record, never a delete). */
export function useWithdrawConsent(orgId: string, contactId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (consentId: string) =>
      api.post<ConsentRecordRow>(
        endpoints.contacts(orgId).consentWithdraw(contactId, consentId),
        { reason: "withdrawn from the contacts page" }
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["pdpa", "consents", orgId, contactId] });
    },
  });
}

/** The retention-floor-aware erasure (can_manage_org-gated; idempotent-calm). */
export function useEraseContact(orgId: string, contactId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
      api.post<{ message: string; contact: { id: string; name: string; is_active: boolean } }>(
        endpoints.contacts(orgId).erase(contactId),
        {}
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["contacts", orgId] });
      queryClient.invalidateQueries({ queryKey: ["pdpa", "consents", orgId, contactId] });
    },
  });
}

/** The subject-access export (can_export_data-gated, always-calm). */
export function useSubjectAccess(orgId: string) {
  return useMutation({
    mutationFn: (email: string) =>
      api.post<SubjectAccessReport>(endpoints.pdpa(orgId).subjectAccess, { email }),
  });
}

// ═══════════════════════════════════════════════════════════════════════════
// P105-A — the PDPA s26 breach-log console (the DPO web surface — the
// P104/B backend's first web consumer: the list read, the OPEN-record log,
// the s26B assessment PATCH)
// ═══════════════════════════════════════════════════════════════════════════

export type BreachClass =
  | "UNAUTHORISED_ACCESS"
  | "UNAUTHORISED_DISCLOSURE"
  | "LOSS"
  | "ALTERATION"
  | "DESTRUCTION";

export type BreachOutcome =
  | "NOT_NOTIFIABLE"
  | "NOTIFIABLE_PDPC"
  | "NOTIFIABLE_PDPC_INDIVIDUALS";

export interface BreachLogRow {
  id: string;
  reported_by_email: string;
  discovered_at: string;
  breach_class: BreachClass;
  affected_count: number;
  is_significant_scale: boolean;
  description: string;
  containment_action: string;
  assessment_outcome: BreachOutcome | null;
  pdpc_notified_at: string | null;
  individuals_notified_at: string | null;
  // P107 — the s26D notification clock (the backend derives both)
  assessed_notifiable_at: string | null;
  pdpc_due_at: string | null;
  clock_status: string;
  status: "OPEN" | "ASSESSED" | "CLOSED";
  created_at: string;
  updated_at: string;
}

export interface BreachLogListResponse {
  results: BreachLogRow[];
  count: number;
}

/** The org's breach records (the member read — newest first). */
export function useBreachLog(orgId: string) {
  return useQuery({
    queryKey: ["pdpa", "breach-log", orgId],
    queryFn: () => api.get<BreachLogListResponse>(endpoints.pdpa(orgId).breachLog),
    enabled: Boolean(orgId),
  });
}

export interface BreachLogInput {
  discovered_at: string;
  breach_class: BreachClass;
  affected_count: number;
  description: string;
  containment_action?: string;
}

/** Log a suspected breach (the OPEN record — can_manage_org-gated). */
export function useLogBreach(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: BreachLogInput) =>
      api.post<BreachLogRow>(endpoints.pdpa(orgId).breachLog, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["pdpa", "breach-log", orgId] });
    },
  });
}

export interface BreachAssessmentInput {
  assessment_outcome: BreachOutcome;
  pdpc_notified_at?: string | null;
  individuals_notified_at?: string | null;
}

/** The s26B assessment (the PATCH — a CHANGED outcome supersedes and
 * re-audits; the record is KEPT either way). */
export function useAssessBreach(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, ...payload }: BreachAssessmentInput & { id: string }) =>
      api.patch<BreachLogRow>(endpoints.pdpa(orgId).breachLogDetail(id), payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["pdpa", "breach-log", orgId] });
    },
  });
}
