/**
 * P88 — use-members hooks (the members-management UI's data layer).
 *
 * RED suite: the roster query contract, the invite/role-change/revoke
 * mutations' URLs + payloads + invalidations, and the auth-surface
 * invitations pair (the accept must refresh the org list so the new
 * org appears in the switcher without a reload).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor, act } from "@testing-library/react";
import React from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  useMembers,
  useRoles,
  useInviteMember,
  useChangeMemberRole,
  useRevokeMember,
  useMyInvitations,
  useAcceptInvitation,
} from "@/hooks/use-members";
import { api } from "@/lib/api-client";

vi.mock("@/lib/api-client", () => ({
  api: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
  },
  endpoints: {
    members: {
      list: (orgId: string) => `/api/v1/${orgId}/members/`,
      detail: (orgId: string, id: string) => `/api/v1/${orgId}/members/${id}/`,
    },
    roles: {
      list: (orgId: string) => `/api/v1/${orgId}/roles/`,
    },
    invitations: {
      list: "/api/v1/auth/invitations/",
      accept: (id: string) => `/api/v1/auth/invitations/${id}/accept/`,
    },
  },
}));

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

// P88/T4: the invitations hooks read the auth provider's user (the
// enabled gate) and the accept hook refreshes the org list — shared
// spies so every test in this file sees them by default.
const __testRefreshOrganisations = vi.fn();
const __testUser = { id: "u1", email: "me@example.com", full_name: "Me" };
vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    user: __testUser,
    refreshOrganisations: __testRefreshOrganisations,
  }),
}));

const ORG_ID = "11111111-1111-4111-8111-111111111111";

const MEMBER = {
  id: "22222222-2222-4222-8222-222222222222",
  user_email: "member@example.com",
  user_full_name: "A Member",
  role: {
    id: "33333333-3333-4333-8333-333333333333",
    name: "Viewer",
    description: "",
    can_manage_users: false,
  },
  is_default: false,
  invited_at: "2026-12-01T00:00:00Z",
  invited_by: "44444444-4444-4444-8444-444444444444",
  accepted_at: "2026-12-02T00:00:00Z",
  is_active: true,
  created_at: "2026-12-01T00:00:00Z",
};

const ROLE = {
  id: "33333333-3333-4333-8333-333333333333",
  name: "Viewer",
  description: "",
  can_manage_org: false,
  can_manage_users: false,
  can_manage_coa: false,
  can_create_invoices: false,
  can_approve_invoices: false,
  can_void_invoices: false,
  can_create_journals: false,
  can_manage_banking: false,
  can_file_gst: false,
  can_view_reports: true,
  can_export_data: false,
  is_system: true,
  created_at: "2026-12-01T00:00:00Z",
  updated_at: "2026-12-01T00:00:00Z",
};

const INVITATION = {
  id: "22222222-2222-4222-8222-222222222222",
  org: {
    id: ORG_ID,
    name: "Invited Org",
    legal_name: "Invited Org Pte Ltd",
  },
  role: { id: "33333333-3333-4333-8333-333333333333", name: "Viewer" },
  invited_at: "2026-12-01T00:00:00Z",
  invited_by: "44444444-4444-4444-8444-444444444444",
};

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  const Wrapper = ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
  return Wrapper;
}

describe("useMembers", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.get).mockResolvedValue({ results: [MEMBER], count: 1 });
  });

  it("fetches the roster through the org-scoped members URL", async () => {
    const { result } = renderHook(() => useMembers(ORG_ID), {
      wrapper: createWrapper(),
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(api.get).toHaveBeenCalledWith(`/api/v1/${ORG_ID}/members/`);
    expect(result.current.data).toEqual({ results: [MEMBER], count: 1 });
  });

  it("stays idle without an org id (the enabled gate)", async () => {
    const { result } = renderHook(() => useMembers(null), {
      wrapper: createWrapper(),
    });
    expect(result.current.isEnabled).toBe(false);
    expect(api.get).not.toHaveBeenCalled();
  });
});

describe("useRoles", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.get).mockResolvedValue({ results: [ROLE], count: 1 });
  });

  it("fetches the merged role list through the roles URL", async () => {
    const { result } = renderHook(() => useRoles(ORG_ID), {
      wrapper: createWrapper(),
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(api.get).toHaveBeenCalledWith(`/api/v1/${ORG_ID}/roles/`);
    expect(result.current.data).toEqual({ results: [ROLE], count: 1 });
  });
});

describe("useInviteMember", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.post).mockResolvedValue(MEMBER);
  });

  it("posts the email + role_id to the members URL", async () => {
    const { result } = renderHook(() => useInviteMember(ORG_ID), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      await result.current.mutateAsync({
        email: "member@example.com",
        role_id: ROLE.id,
      });
    });
    expect(api.post).toHaveBeenCalledWith(
      `/api/v1/${ORG_ID}/members/`,
      { email: "member@example.com", role_id: ROLE.id }
    );
  });

  it("propagates the typed ApiError to the caller (the UI surfaces it inline)", async () => {
    const apiError = Object.assign(new Error("No user with that email."), {
      status: 404,
    });
    vi.mocked(api.post).mockRejectedValueOnce(apiError);
    const { result } = renderHook(() => useInviteMember(ORG_ID), {
      wrapper: createWrapper(),
    });
    let caught: unknown = null;
    await act(async () => {
      try {
        await result.current.mutateAsync({
          email: "ghost@example.com",
          role_id: ROLE.id,
        });
      } catch (e) {
        caught = e;
      }
    });
    expect(caught).toBe(apiError);

  });
});

describe("useChangeMemberRole", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.patch).mockResolvedValue(MEMBER);
  });

  it("patches the role_id on the member detail URL", async () => {
    const { result } = renderHook(() => useChangeMemberRole(ORG_ID), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      await result.current.mutateAsync({
        membershipId: MEMBER.id,
        roleId: ROLE.id,
      });
    });
    expect(api.patch).toHaveBeenCalledWith(
      `/api/v1/${ORG_ID}/members/${MEMBER.id}/`,
      { role_id: ROLE.id }
    );
  });
});

describe("useRevokeMember", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.delete).mockResolvedValue(undefined);
  });

  it("deletes the member detail URL", async () => {
    const { result } = renderHook(() => useRevokeMember(ORG_ID), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      await result.current.mutateAsync(MEMBER.id);
    });
    expect(api.delete).toHaveBeenCalledWith(
      `/api/v1/${ORG_ID}/members/${MEMBER.id}/`
    );
  });
});

describe("useMyInvitations", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.get).mockResolvedValue({ results: [INVITATION], count: 1 });
  });

  it("fetches the auth-surface invitations list", async () => {
    const { result } = renderHook(() => useMyInvitations(), {
      wrapper: createWrapper(),
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(api.get).toHaveBeenCalledWith("/api/v1/auth/invitations/");
    expect(result.current.data).toEqual({ results: [INVITATION], count: 1 });
  });
});

describe("useAcceptInvitation", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.post).mockResolvedValue({
      message: "Invitation accepted",
      membership: { id: MEMBER.id, org: { id: ORG_ID, name: "Invited Org" } },
    });
  });

  it("posts the accept and refreshes the auth org list (the switcher picks up the org)", async () => {
    const { result } = renderHook(() => useAcceptInvitation(), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      await result.current.mutateAsync(INVITATION.id);
    });
    expect(api.post).toHaveBeenCalledWith(
      `/api/v1/auth/invitations/${INVITATION.id}/accept/`
    );
    expect(__testRefreshOrganisations).toHaveBeenCalled();
  });
});
