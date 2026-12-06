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
