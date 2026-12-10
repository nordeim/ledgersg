/**
 * Members Hooks - LedgerSG Frontend
 *
 * P88: the membership-management UI's data layer — the P87 endpoints'
 * first frontend consumer. The org-scoped surface (roster / invite /
 * role-change / revoke) and the member's own auth-surface invitations
 * pair (the P87 design constraint: a PENDING member cannot reach
 * org-scoped routes, so accept lives on the auth namespace).
 *
 * P89: the email-token invitation surface — the roster envelope's
 * pending_invitations array, the withdraw mutation, and the claim pair
 * (the token from the delivered email, claimed by the registered
 * recipient — the claim refreshes the org list so the switcher picks
 * the org up).
 */

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, endpoints, ApiError } from "@/lib/api-client";
import { useAuth } from "@/providers/auth-provider";
import { toast } from "@/hooks/use-toast";

/** The backend RoleSerializer contract (the P88 roles list rows). */
export interface RoleRow {
  id: string;
  name: string;
  description: string;
  can_manage_org: boolean;
  can_manage_users: boolean;
  can_manage_coa: boolean;
  can_create_invoices: boolean;
  can_approve_invoices: boolean;
  can_void_invoices: boolean;
  can_create_journals: boolean;
  can_manage_banking: boolean;
  can_file_gst: boolean;
  can_view_reports: boolean;
  can_export_data: boolean;
  is_system: boolean;
  created_at: string;
  updated_at: string;
}

/** The backend MembershipSerializer contract (the roster rows). P104/A
 * adds the account-security state: the lock pair derived from the
 * member user row (the unlock affordance is state-derived). */
export interface MembershipRow {
  id: string;
  user_email: string;
  user_full_name: string;
  user_locked: boolean;
  user_locked_until: string | null;
  role: {
    id: string;
    name: string;
    description: string;
    can_manage_users: boolean;
  };
  is_default: boolean;
  invited_at: string | null;
  invited_by: string | null;
  accepted_at: string | null;
  is_active: boolean;
  created_at: string;
}

/** The member's own pending-invitation row (the auth surface). */
export interface InvitationRow {
  id: string;
  org: { id: string; name: string; legal_name: string };
  role: { id: string; name: string };
  invited_at: string | null;
  invited_by: string | null;
}

/** P89: the outstanding email-token invitation row (the roster envelope's
 * pending_invitations array — an unregistered email the inviter invited). */
export interface EmailInvitationRow {
  id: string;
  email: string;
  role: { id: string; name: string; description: string; can_manage_users: boolean };
  invited_at: string;
  invited_by: string | null;
  expires_at: string;
  created_at: string;
}

/** P89: the discriminated invite outcome — the P87 membership row for an
 * existing user, the email-invitation summary for an unregistered email
 * (the raw token is NEVER here: it is delivered by email only). */
export type InviteOutcome =
  | MembershipRow
  | {
      kind: "email_invitation";
      email: string;
      role: { id: string; name: string };
      invited_by: string | null;
      invited_at: string;
      expires_at: string;
    };

/** P89: the invite-dispatch discriminator (a type predicate — the union's
 * MembershipRow arm carries no `kind` key, so the `in`-operator narrowing
 * cannot exclude it in the else branch on its own). */
function isEmailInvitation(
  outcome: InviteOutcome
): outcome is Extract<InviteOutcome, { kind: "email_invitation" }> {
  return (outcome as { kind?: string }).kind === "email_invitation";
}

interface ListEnvelope<T> {
  results: T[];
  count: number;
  /** P89: the org's outstanding email-token invitations (additive). */
  pending_invitations?: EmailInvitationRow[];
}

export function useMembers(orgId: string | null | undefined) {
  return useQuery({
    queryKey: [orgId, "members"],
    queryFn: async () => {
      const response = await api.get<ListEnvelope<MembershipRow>>(
        endpoints.members.list(orgId as string)
      );
      return response;
    },
    enabled: !!orgId,
  });
}

export function useRoles(orgId: string | null | undefined) {
  return useQuery({
    queryKey: [orgId, "roles"],
    queryFn: async () => {
      const response = await api.get<ListEnvelope<RoleRow>>(
        endpoints.roles.list(orgId as string)
      );
      return response;
    },
    enabled: !!orgId,
  });
}

export interface InviteMemberInput {
  email: string;
  role_id: string;
}

export function useInviteMember(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (input: InviteMemberInput) => {
      // P89: the dispatch's discriminated outcome — the P87 membership
      // row OR the email-token invitation summary for an unregistered email
      const response = await api.post<InviteOutcome>(
        endpoints.members.list(orgId),
        input
      );
      return response;
    },
    onSuccess: (outcome) => {
      if (isEmailInvitation(outcome)) {
        toast({
          title: "Invitation email sent",
          description: `${outcome.email} has no account yet — they received a single-use registration link by email (expires ${new Date(outcome.expires_at).toLocaleDateString()}).`,
          variant: "success",
        });
      } else {
        toast({
          title: "Invitation sent",
          description: `${outcome.user_email} was invited as ${outcome.role.name}. They can accept it from their dashboard.`,
          variant: "success",
        });
      }
      queryClient.invalidateQueries({ queryKey: [orgId, "members"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Could not send the invitation",
        description: error.message || "An error occurred while inviting.",
        variant: "error",
      });
    },
  });
}

export interface ChangeMemberRoleInput {
  membershipId: string;
  roleId: string;
}

export function useChangeMemberRole(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ membershipId, roleId }: ChangeMemberRoleInput) => {
      const response = await api.patch<MembershipRow>(
        endpoints.members.detail(orgId, membershipId),
        { role_id: roleId }
      );
      return response;
    },
    onSuccess: (membership) => {
      toast({
        title: "Role updated",
        description: `${membership.user_email} is now ${membership.role.name}.`,
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "members"] });
    },
    onError: (error: Error) => {
      // P175 (the cycle's NEW-E): the typed 403 step-up refusal is
      // the members card's StepUpPrompt contract (the P174 allocate
      // hook's own skip), never a failure toast firing alongside it.
      if (error instanceof ApiError && error.code === "mfa_step_up_required") {
        return;
      }
      // P177 (the five-surface batch): the enrolment flavour renders
      // the members card's EnrolmentRequiredPanel — the panel IS the
      // feedback (the duplicate-feedback doctrine, extended).
      if (error instanceof ApiError && error.code === "mfa_enrolment_required") {
        return;
      }
      toast({
        title: "Could not change the role",
        description: error.message || "An error occurred while updating.",
        variant: "error",
      });
    },
  });
}

export function useRevokeMember(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (membershipId: string) => {
      await api.delete(endpoints.members.detail(orgId, membershipId));
    },
    onSuccess: () => {
      toast({
        title: "Member removed",
        description: "The membership was revoked and their access ended.",
        variant: "warning",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "members"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Could not remove the member",
        description: error.message || "An error occurred while removing.",
        variant: "error",
      });
    },
  });
}

/** P104/A — the admin unlock console's frontend seam: clears the member's
 * P101 lockout state (a LIVE or EXPIRED lock — idempotent-calm) through
 * POST /orgs/{org}/members/{membership}/unlock/ (can_manage_users-gated
 * server-side; the ACCOUNT_UNLOCKED audit row lands there). */
export function useUnlockMember(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (membershipId: string) => {
      const response = await api.post<{ user_email: string; was_locked: boolean }>(
        endpoints.members.unlock(orgId, membershipId),
        {}
      );
      return response;
    },
    onSuccess: (result) => {
      toast({
        title: "Account unlocked",
        description: `${result.user_email} can sign in again (the failure counter is reset).`,
        variant: "success",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "members"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Could not unlock the account",
        description: error.message || "An error occurred while unlocking.",
        variant: "error",
      });
    },
  });
}

export function useMyInvitations() {
  const { user } = useAuth();

  return useQuery({
    queryKey: ["invitations"],
    queryFn: async () => {
      const response = await api.get<ListEnvelope<InvitationRow>>(
        endpoints.invitations.list
      );
      return response;
    },
    enabled: !!user,
  });
}

/** P89: withdraw an outstanding email-token invitation (the inviter's
 * affordance — the roster's Emailed rows). */
export function useWithdrawInvitation(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (invitationId: string) => {
      await api.delete(endpoints.members.invitation(orgId, invitationId));
    },
    onSuccess: () => {
      toast({
        title: "Invitation withdrawn",
        description: "The emailed invitation was withdrawn — its link no longer works.",
        variant: "warning",
      });
      queryClient.invalidateQueries({ queryKey: [orgId, "members"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Could not withdraw the invitation",
        description: error.message || "An error occurred while withdrawing.",
        variant: "error",
      });
    },
  });
}

/** P89: claim an email-token invitation — the recipient's registration
 * journey. The token comes from the delivered email; the claim creates
 * the ACCEPTED membership, so the org list is refreshed (the switcher
 * picks the org up without a reload — the P88 accept convention). */
export function useClaimInvitation() {
  const queryClient = useQueryClient();
  const { refreshOrganisations } = useAuth();

  return useMutation({
    mutationFn: async (token: string) => {
      const response = await api.post<{
        message: string;
        membership: { id: string; org: { id: string; name: string } };
      }>(endpoints.invitations.claim, { token });
      return response;
    },
    onSuccess: (result) => {
      toast({
        title: "Invitation accepted",
        description: `You can now access ${result.membership.org.name}.`,
        variant: "success",
      });
      refreshOrganisations();
      queryClient.invalidateQueries({ queryKey: ["invitations"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Could not accept the invitation",
        description: error.message || "An error occurred while accepting.",
        variant: "error",
      });
    },
  });
}

export function useAcceptInvitation() {
  const queryClient = useQueryClient();
  const { refreshOrganisations } = useAuth();

  return useMutation({
    mutationFn: async (invitationId: string) => {
      const response = await api.post<{
        message: string;
        membership: { id: string; org: { id: string; name: string } };
      }>(endpoints.invitations.accept(invitationId));
      return response;
    },
    onSuccess: (result) => {
      toast({
        title: "Invitation accepted",
        description: `You can now access ${result.membership.org.name}.`,
        variant: "success",
      });
      // the org list is refreshed so the switcher lists the new org
      // without a reload; the invitations list re-renders empty
      refreshOrganisations();
      queryClient.invalidateQueries({ queryKey: ["invitations"] });
    },
    onError: (error: Error) => {
      toast({
        title: "Could not accept the invitation",
        description: error.message || "An error occurred while accepting.",
        variant: "error",
      });
    },
  });
}
