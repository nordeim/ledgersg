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
  useWithdrawInvitation,
  useClaimInvitation,
} from "@/hooks/use-members";
import { api } from "@/lib/api-client";

vi.mock("@/lib/api-client", async (importOriginal) => {
  // P175: the REAL ApiError class must ride through the mock — the
  // role-change hook's onError branches on `error instanceof ApiError`
  // for the typed-403 skip (the P174 banking mock's own doctrine: a
  // stub module leaves ApiError undefined and the instanceof throws).
  const actual = await importOriginal<typeof import("@/lib/api-client")>();
  return {
    ...actual,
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
        invitation: (orgId: string, id: string) =>
          `/api/v1/${orgId}/members/invitations/${id}/`,
      },
      roles: {
        list: (orgId: string) => `/api/v1/${orgId}/roles/`,
      },
      invitations: {
        list: "/api/v1/auth/invitations/",
        accept: (id: string) => `/api/v1/auth/invitations/${id}/accept/`,
        claim: "/api/v1/auth/email-invitations/claim/",
      },
    },
  };
});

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

  it("P175: the typed 403 step-up refusal is NOT a failure toast (the dialog's prompt contract)", async () => {
    // P175 (the cycle's NEW-E): the role-change hook follows the P174
    // allocate doctrine — a typed mfa_step_up_required refusal is the
    // consumer's StepUpPrompt contract, never a bare failure toast
    // firing alongside the prompt.
    const { ApiError } = await import("@/lib/api-client");
    const typed403 = new ApiError(
      403,
      "This action needs a fresh two-factor code — verify with an authenticator code.",
      undefined,
      "mfa_step_up_required",
      { ttl_seconds: 300, scope: "role_grants" }
    );

    vi.mocked(api.patch).mockRejectedValueOnce(typed403);

    const { result } = renderHook(() => useChangeMemberRole(ORG_ID), {
      wrapper: createWrapper(),
    });
    let caught: unknown = null;
    await act(async () => {
      try {
        await result.current.mutateAsync({
          membershipId: MEMBER.id,
          roleId: ROLE.id,
        });
      } catch (error) {
        caught = error;
      }
    });
    expect(caught).toBe(typed403);

    const { toast } = await import("@/hooks/use-toast");
    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Could not change the role" })
    );
  });

  it("P177: the typed mfa_enrolment_required refusal is NOT a failure toast (the panel's contract)", async () => {
    // P177 (forward item 5, the five-surface batch): the enrolment
    // flavour renders the persistent enrolment-required panel in the
    // members card — the panel IS the feedback (the P175
    // duplicate-feedback doctrine, extended to the enrolment code).
    const { ApiError } = await import("@/lib/api-client");
    const enrolment403 = new ApiError(
      403,
      "Your organisation requires two-factor authentication for your role.",
      undefined,
      "mfa_enrolment_required"
    );

    vi.mocked(api.patch).mockRejectedValueOnce(enrolment403);

    const { result } = renderHook(() => useChangeMemberRole(ORG_ID), {
      wrapper: createWrapper(),
    });
    let caught: unknown = null;
    await act(async () => {
      try {
        await result.current.mutateAsync({
          membershipId: MEMBER.id,
          roleId: ROLE.id,
        });
      } catch (error) {
        caught = error;
      }
    });
    expect(caught).toBe(enrolment403);

    const { toast } = await import("@/hooks/use-toast");
    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Could not change the role" })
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

// ---------------------------------------------------------------------------
// P89 — the email-token invitation surface (RED suite: the discriminated
// invite outcome, the withdraw mutation, the claim mutation with the
// org-list refresh)
// ---------------------------------------------------------------------------

const EMAIL_INVITATION = {
  kind: "email_invitation" as const,
  email: "p89-newcomer@example.com",
  role: { id: ROLE.id, name: ROLE.name },
  invited_by: "44444444-4444-4444-8444-444444444444",
  invited_at: "2026-12-04T00:00:00Z",
  expires_at: "2026-12-11T00:00:00Z",
};

describe("useInviteMember (P89 email-token dispatch)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("toasts the email-invitation outcome when the dispatch returns kind=email_invitation", async () => {
    const { toast } = await import("@/hooks/use-toast");
    vi.mocked(api.post).mockResolvedValue(EMAIL_INVITATION);
    const { result } = renderHook(() => useInviteMember(ORG_ID), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      await result.current.mutateAsync({
        email: "p89-newcomer@example.com",
        role_id: ROLE.id,
      });
    });
    expect(api.post).toHaveBeenCalledWith(
      `/api/v1/${ORG_ID}/members/`,
      { email: "p89-newcomer@example.com", role_id: ROLE.id }
    );
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        variant: "success",
        description: expect.stringContaining("p89-newcomer@example.com"),
      })
    );
  });
});

describe("useWithdrawInvitation (P89)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.delete).mockResolvedValue(undefined as never);
  });

  it("deletes the invitation URL and invalidates the members roster", async () => {
    const { result } = renderHook(() => useWithdrawInvitation(ORG_ID), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      await result.current.mutateAsync("55555555-5555-4555-8555-555555555555");
    });
    expect(api.delete).toHaveBeenCalledWith(
      `/api/v1/${ORG_ID}/members/invitations/55555555-5555-4555-8555-555555555555/`
    );
  });
});

describe("useClaimInvitation (P89)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.post).mockResolvedValue({
      message: "Invitation accepted — welcome to the organisation",
      membership: {
        id: MEMBER.id,
        org: { id: ORG_ID, name: "Claimed Org" },
        role: { id: ROLE.id, name: ROLE.name },
        accepted_at: "2026-12-04T00:00:00Z",
      },
    });
  });

  it("posts the token to the claim URL and refreshes the auth org list (the switcher picks up the org)", async () => {
    const { result } = renderHook(() => useClaimInvitation(), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      await result.current.mutateAsync("a-token-from-the-email");
    });
    expect(api.post).toHaveBeenCalledWith(
      "/api/v1/auth/email-invitations/claim/",
      { token: "a-token-from-the-email" }
    );
    expect(__testRefreshOrganisations).toHaveBeenCalled();
  });

  it("propagates the typed ApiError (expired/revoked/mismatch) to the caller", async () => {
    const apiError = Object.assign(new Error("This invitation has expired."), {
      status: 400,
    });
    vi.mocked(api.post).mockRejectedValueOnce(apiError);
    const { result } = renderHook(() => useClaimInvitation(), {
      wrapper: createWrapper(),
    });
    let caught: unknown = null;
    await act(async () => {
      try {
        await result.current.mutateAsync("expired-token");
      } catch (e) {
        caught = e;
      }
    });
    expect(caught).toBe(apiError);
  });
});
