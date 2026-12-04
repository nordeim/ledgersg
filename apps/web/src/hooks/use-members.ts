/**
 * Members Hooks - LedgerSG Frontend
 *
 * P88: the membership-management UI's data layer — the P87 endpoints'
 * first frontend consumer. The org-scoped surface (roster / invite /
 * role-change / revoke) and the member's own auth-surface invitations
 * pair (the P87 design constraint: a PENDING member cannot reach
 * org-scoped routes, so accept lives on the auth namespace).
 */

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, endpoints } from "@/lib/api-client";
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

/** The backend MembershipSerializer contract (the roster rows). */
export interface MembershipRow {
  id: string;
  user_email: string;
  user_full_name: string;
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

interface ListEnvelope<T> {
  results: T[];
  count: number;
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
      const response = await api.post<MembershipRow>(
        endpoints.members.list(orgId),
        input
      );
      return response;
    },
    onSuccess: (membership) => {
      toast({
        title: "Invitation sent",
        description: `${membership.user_email} was invited as ${membership.role.name}. They can accept it from their dashboard.`,
        variant: "success",
      });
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
