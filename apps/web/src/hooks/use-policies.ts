import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, endpoints } from "@/lib/api-client";
import { toast } from "@/hooks/use-toast";

/**
 * P157 (audit 1's M-12 + the reg-34 rider) — the organisation policy
 * hooks: the FIRST web consumer of the `core.organisation_setting`
 * surface (GET /settings/policies/ lists the rows member-readable;
 * PUT /settings/policies/{key}/ upserts one key — CanManageOrg-gated
 * on the backend, the save affordance gated client-side).
 *
 * The two registered keys:
 * - `require_mfa_for_roles` — the org's own MFA policy (the roles whose
 *   members must carry a confirmed second factor; the save stamps the
 *   14-day enrolment windows — the response's stamped count is the
 *   coverage notice the card renders).
 * - `gst_org_classification` — the reg-34 classification (DISCLOSURE-
 *   ONLY: drives the apportionment workings' caveat; the REVIEWED
 *   box-override path stays the remedy).
 */

const MFA_POLICY_KEY = "require_mfa_for_roles";
const CLASSIFICATION_KEY = "gst_org_classification";

export interface OrgPolicyRow {
  setting_key: string;
  setting_value: Record<string, unknown>;
  updated_at: string;
}

interface PolicyListEnvelope {
  results: OrgPolicyRow[];
  count: number;
}

export interface SavePolicyResponse {
  setting_key: string;
  setting_value: Record<string, unknown>;
  description: string;
  updated_at: string;
  stamped_enrolment_windows: number;
}

export function useOrgPolicies(orgId: string | null | undefined) {
  return useQuery({
    queryKey: [orgId, "org-policies"],
    queryFn: async () => {
      const response = await api.get<PolicyListEnvelope>(
        endpoints.organisations.policies(orgId as string)
      );
      return response;
    },
    enabled: !!orgId,
  });
}

/** The stored roles list for the MFA knob (empty when never saved). */
export function mfaRolesOf(policies: OrgPolicyRow[] | undefined): string[] {
  const row = policies?.find((r) => r.setting_key === MFA_POLICY_KEY);
  const roles = row?.setting_value?.["roles"];
  return Array.isArray(roles) ? roles.filter((r): r is string => typeof r === "string") : [];
}

/** The stored classification ("standard" when never saved). */
export function classificationOf(policies: OrgPolicyRow[] | undefined): string {
  const row = policies?.find((r) => r.setting_key === CLASSIFICATION_KEY);
  const value = row?.setting_value?.["classification"];
  return value === "regulation_34_business" ? "regulation_34_business" : "standard";
}

export function useSaveMfaPolicy(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (roles: string[]) => {
      const response = await api.put<SavePolicyResponse>(
        endpoints.organisations.policy(orgId, MFA_POLICY_KEY),
        { roles }
      );
      return response;
    },
    onSuccess: (saved) => {
      const stamped = saved.stamped_enrolment_windows;
      toast({
        title: "MFA policy saved",
        description:
          stamped > 0
            ? `Members in the listed roles now have ${stamped === 1 ? "a fresh" : `${stamped} fresh`} ` +
              `${stamped === 1 ? "enrolment window" : "enrolment windows"} ` +
              "(14 days to enable two-factor authentication)."
            : "No new enrolment windows were needed (already-enrolled or windowed members).",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "org-policies"] });
    },
  });
}

export function useSaveClassification(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (classification: string) => {
      const response = await api.put<SavePolicyResponse>(
        endpoints.organisations.policy(orgId, CLASSIFICATION_KEY),
        { classification }
      );
      return response;
    },
    onSuccess: (saved) => {
      toast({
        title: "GST classification saved",
        description:
          saved.setting_value["classification"] === "regulation_34_business"
            ? "Apportionment workings now carry the regulation 34 notice (the box-override path stays the remedy)."
            : "Apportionment workings carry the standard caveat.",
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "org-policies"] });
    },
  });
}
