/**
 * P88/T3 — the Settings "Members" card (the P87 endpoints' first
 * frontend consumer): the roster table, the permission-gated invite
 * form + role-change + revoke controls, and the explicit
 * loading/error/empty states.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, within, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MembersCard } from "../components/members-card";
import type { MembershipRow } from "@/hooks/use-members";
import { ApiError } from "@/lib/api-client";

const { __testHasPermission, __mocks } = vi.hoisted(() => ({
  __testHasPermission: vi.fn(() => true),
  __mocks: {
    invite: vi.fn(),
    changeRole: vi.fn(),
    revoke: vi.fn(),
    unlock: vi.fn(),
    withdrawInvitation: vi.fn(),
    membersQuery: vi.fn(),
    rolesQuery: vi.fn(),
  },
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({ hasPermission: __testHasPermission }),
}));

vi.mock("@/hooks/use-members", () => ({
  useMembers: () => __mocks.membersQuery(),
  useRoles: () => __mocks.rolesQuery(),
  useInviteMember: () => ({
    mutateAsync: __mocks.invite,
    isPending: false,
  }),
  useChangeMemberRole: () => ({
    mutateAsync: __mocks.changeRole,
    isPending: false,
  }),
  useRevokeMember: () => ({
    mutateAsync: __mocks.revoke,
    isPending: false,
  }),
  // P104/A — the admin unlock console's hook (no unlock flows run in
  // this legacy suite; the unlock surface has its own test file)
  useUnlockMember: () => ({
    mutateAsync: __mocks.unlock,
    isPending: false,
  }),
  useWithdrawInvitation: () => ({
    mutateAsync: __mocks.withdrawInvitation,
    isPending: false,
  }),
}));

const ORG_ID = "11111111-1111-4111-8111-111111111111";

const OWNER_ROW: MembershipRow = {
  id: "22222222-2222-4222-8222-222222222222",
  user_email: "demo@ledgersg.sg",
  user_full_name: "Demo Owner",
  user_locked: false,
  user_locked_until: null,
  role: { id: "r1", name: "Owner", description: "", can_manage_users: true },
  is_default: true,
  invited_at: "2026-11-01T00:00:00Z",
  invited_by: null,
  accepted_at: "2026-11-01T00:00:00Z",
  is_active: true,
  created_at: "2026-11-01T00:00:00Z",
};

const PENDING_ROW: MembershipRow = {
  ...OWNER_ROW,
  id: "33333333-3333-4333-8333-333333333333",
  user_email: "invitee@example.com",
  user_full_name: "Pending Invitee",
  role: { id: "r2", name: "Viewer", description: "", can_manage_users: false },
  is_default: false,
  accepted_at: null,
  is_active: false,
};

const ROLES = {
  results: [
    {
      id: "r1",
      name: "Owner",
      description: "",
      can_manage_org: true,
      can_manage_users: true,
      can_manage_coa: true,
      can_create_invoices: true,
      can_approve_invoices: true,
      can_void_invoices: true,
      can_create_journals: true,
      can_manage_banking: true,
      can_file_gst: true,
      can_view_reports: true,
      can_export_data: true,
      is_system: false,
      created_at: "2026-11-01T00:00:00Z",
      updated_at: "2026-11-01T00:00:00Z",
    },
    {
      id: "r2",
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
      created_at: "2026-11-01T00:00:00Z",
      updated_at: "2026-11-01T00:00:00Z",
    },
  ],
  count: 2,
};

const EMAIL_INVITATION_ROW = {
  id: "44444444-4444-4444-8444-444444444444",
  email: "p89-newcomer@example.com",
  role: { id: "r2", name: "Viewer", description: "", can_manage_users: false },
  invited_at: "2026-12-04T00:00:00Z",
  invited_by: "55555555-5555-4555-8555-555555555555",
  expires_at: "2026-12-11T00:00:00Z",
  created_at: "2026-12-04T00:00:00Z",
};

function setRoster(
  rows: MembershipRow[],
  opts: Record<string, unknown> = {},
  pendingInvitations: unknown[] = []
) {
  __mocks.membersQuery.mockReturnValue({
    data: {
      results: rows,
      count: rows.length,
      pending_invitations: pendingInvitations,
    },
    isLoading: false,
    isError: false,
    ...opts,
  });
  __mocks.rolesQuery.mockReturnValue({
    data: ROLES,
    isLoading: false,
    isError: false,
  });
}

function renderCard() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MembersCard orgId={ORG_ID} />
    </QueryClientProvider>
  );
}

describe("MembersCard (P88/T3)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    __testHasPermission.mockReturnValue(true);
  });

  it("renders the roster table with the caption, headers, and rows", () => {
    setRoster([OWNER_ROW, PENDING_ROW]);
    renderCard();

    expect(screen.getByRole("table", { name: /organisation members/i })).toBeInTheDocument();
    const table = screen.getByRole("table", { name: /organisation members/i });
    for (const header of ["Email", "Name", "Role", "State"]) {
      expect(within(table).getByRole("columnheader", { name: header })).toBeInTheDocument();
    }
    expect(within(table).getByText(OWNER_ROW.user_email)).toBeInTheDocument();
    expect(within(table).getByText(OWNER_ROW.user_full_name)).toBeInTheDocument();
  });

  it("renders the Active state for an accepted membership and Pending for an unaccepted one", () => {
    setRoster([OWNER_ROW, PENDING_ROW]);
    renderCard();

    const table = screen.getByRole("table", { name: /organisation members/i });
    expect(within(table).getAllByText(/active/i).length).toBeGreaterThanOrEqual(1);
    expect(within(table).getAllByText(/pending/i).length).toBeGreaterThanOrEqual(1);
  });

  it("hides every management control when the user cannot manage users", () => {
    __testHasPermission.mockReturnValue(false);
    setRoster([OWNER_ROW]);
    renderCard();

    expect(screen.queryByRole("button", { name: /send invitation/i })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /^remove$/i })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /change role/i })).not.toBeInTheDocument();
  });

  it("shows the invite form when the user can manage users", () => {
    setRoster([OWNER_ROW]);
    renderCard();

    expect(screen.getByLabelText(/invitee email/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/role to assign/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /send invitation/i })).toBeInTheDocument();
  });

  it("the invite happy path calls mutateAsync with the email and role id", async () => {
    const user = userEvent.setup();
    setRoster([OWNER_ROW]);
    renderCard();

    await user.type(screen.getByLabelText(/invitee email/i), "new.member@example.com");
    await user.selectOptions(screen.getByLabelText(/role to assign/i), "r2");
    await user.click(screen.getByRole("button", { name: /send invitation/i }));

    expect(__mocks.invite).toHaveBeenCalledWith({
      email: "new.member@example.com",
      role_id: "r2",
    });
  });

  it("the typed invite error surfaces inline (the 409 already-invited contract)", async () => {
    const user = userEvent.setup();
    __mocks.invite.mockRejectedValueOnce(
      Object.assign(
        new Error("An invitation for new.member@example.com is already outstanding for this organisation."),
        { status: 409 }
      )
    );
    setRoster([OWNER_ROW]);
    renderCard();

    await user.type(screen.getByLabelText(/invitee email/i), "ghost@example.com");
    await user.selectOptions(screen.getByLabelText(/role to assign/i), "r2");
    await user.click(screen.getByRole("button", { name: /send invitation/i }));

    expect(await screen.findByText(/already outstanding/i)).toBeInTheDocument();
  });

  it("the role-change flow opens the dialog, picks the role, and applies", async () => {
    const user = userEvent.setup();
    setRoster([OWNER_ROW]);
    renderCard();

    await user.click(screen.getAllByRole("button", { name: /change role/i })[0]);
    const dialog = screen.getByRole("dialog", { name: /change role/i });
    await user.selectOptions(within(dialog).getByLabelText(/new role/i), "r2");
    await user.click(within(dialog).getByRole("button", { name: /save role/i }));

    expect(__mocks.changeRole).toHaveBeenCalledWith({
      membershipId: OWNER_ROW.id,
      roleId: "r2",
    });
  });

  it("P175: a second typed 403 on the verified role-change retry re-opens the prompt (the re-arm)", async () => {
    const typed403 = new ApiError(
      403,
      "This action needs a fresh two-factor code — verify with an authenticator code.",
      undefined,
      "mfa_step_up_required",
      { ttl_seconds: 300, scope: "role_grants", factor: "totp" }
    );
    let call = 0;
    __mocks.changeRole.mockImplementation(async () => {
      call += 1;
      throw typed403;
    });

    const user = userEvent.setup();
    setRoster([OWNER_ROW]);
    renderCard();

    await user.click(screen.getAllByRole("button", { name: /change role/i })[0]);
    const dialog = screen.getByRole("dialog", { name: /change role/i });
    await user.selectOptions(within(dialog).getByLabelText(/new role/i), "r2");
    await user.click(within(dialog).getByRole("button", { name: /save role/i }));

    // the first typed 403 renders the prompt (the P137 wiring)
    await waitFor(() => {
      expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    });

    await user.type(screen.getByTestId("step-up-code"), "123456");
    const apiMod = await import("@/lib/api-client");
    const postSpy = vi
      .spyOn(apiMod.api, "post")
      .mockResolvedValueOnce({} as never);
    try {
      await user.click(screen.getByTestId("step-up-verify"));
      // the retry ALSO refuses (the window expired mid-retry) — the
      // P174 banking-forms doctrine: the prompt re-opens with the
      // dialog state retained, never the generic toast's dead end.
      await waitFor(() => {
        expect(call).toBe(2);
      });
      await waitFor(() => {
        expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
      });
    } finally {
      postSpy.mockRestore();
    }
  });

  it("P177: the role-change enrolment refusal renders the enrolment-required panel", async () => {
    // The registered forward item (the five-surface batch): the typed
    // 403 mfa_enrolment_required refusal — an MFA-policy-gated org
    // whose actor has NO device — renders the persistent enrolment
    // panel (the login-page P157 copy class). Today: only the
    // transient generic toast fires; nothing persistent renders.
    const enrolment403 = new ApiError(
      403,
      "Your organisation requires two-factor authentication for your " +
        "role. Enable it within your enrolment window; past it, ask your " +
        "organisation manager to re-save the MFA policy to re-issue the " +
        "window.",
      undefined,
      "mfa_enrolment_required"
    );
    __mocks.changeRole.mockImplementation(async () => {
      throw enrolment403;
    });

    const user = userEvent.setup();
    setRoster([OWNER_ROW]);
    renderCard();

    await user.click(screen.getAllByRole("button", { name: /change role/i })[0]);
    const dialog = screen.getByRole("dialog", { name: /change role/i });
    await user.selectOptions(within(dialog).getByLabelText(/new role/i), "r2");
    await user.click(within(dialog).getByRole("button", { name: /save role/i }));

    await waitFor(() => {
      expect(
        screen.getByTestId("mfa-enrolment-required")
      ).toBeInTheDocument();
    });
    expect(
      screen.getByText(/within your enrolment window/i)
    ).toBeInTheDocument();
    expect(
      screen.getByText(/organisation manager to re-save the MFA policy/i)
    ).toBeInTheDocument();
    // no code prompt for a member with no factor
    expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
  });

  it("the revoke flow opens the confirm dialog and removes the member", async () => {
    const user = userEvent.setup();
    setRoster([PENDING_ROW]);
    renderCard();

    // a pending membership's affordance is "Withdraw" (an active one reads "Remove")
    await user.click(screen.getAllByRole("button", { name: /^withdraw$/i })[0]);
    const dialog = screen.getByRole("dialog", { name: /remove member/i });
    expect(within(dialog).getByText(PENDING_ROW.user_email)).toBeInTheDocument();
    await user.click(within(dialog).getByRole("button", { name: /^remove member$/i }));

    expect(__mocks.revoke).toHaveBeenCalledWith(PENDING_ROW.id);
  });

  it("renders a loading state while the roster loads", () => {
    setRoster([], { data: undefined, isLoading: true });
    renderCard();

    expect(screen.getByText(/loading members/i)).toBeInTheDocument();
  });

  it("renders an error state when the roster fails to load", () => {
    setRoster([], { data: undefined, isLoading: false, isError: true });
    renderCard();

    expect(screen.getByText(/could not load the members/i)).toBeInTheDocument();
  });

  it("renders the empty roster state", () => {
    setRoster([]);
    renderCard();

    expect(screen.getByText(/no members yet/i)).toBeInTheDocument();
  });

  it("the role dropdown is fed from the roles query (every role option)", () => {
    setRoster([OWNER_ROW]);
    renderCard();

    const select = screen.getByLabelText(/role to assign/i) as HTMLSelectElement;
    const options = Array.from(select.options).map((o) => o.textContent ?? "");
    expect(options).toContain("Owner");
    expect(options).toContain("Viewer");
  });
});

// ---------------------------------------------------------------------------
// P89 — the email-token invitation rows (the roster's Emailed surface)
// ---------------------------------------------------------------------------

describe("MembersCard (P89 — the emailed invitations)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    __testHasPermission.mockReturnValue(true);
  });

  it("renders the outstanding email invitation row with its email, role, and Emailed state", () => {
    setRoster([OWNER_ROW], {}, [EMAIL_INVITATION_ROW]);
    renderCard();

    const table = screen.getByRole("table", { name: /organisation members/i });
    expect(within(table).getByText("p89-newcomer@example.com")).toBeInTheDocument();
    expect(within(table).getByText(/emailed/i)).toBeInTheDocument();
    expect(within(table).getByText(/expires 2026-12-11/i)).toBeInTheDocument();
  });

  it("renders NO invitation rows when the envelope carries none (zero noise)", () => {
    setRoster([OWNER_ROW]);
    renderCard();

    const table = screen.getByRole("table", { name: /organisation members/i });
    expect(within(table).queryByText(/emailed/i)).not.toBeInTheDocument();
  });

  it("the withdraw flow opens the confirm dialog and withdraws the invitation", async () => {
    const user = userEvent.setup();
    setRoster([OWNER_ROW], {}, [EMAIL_INVITATION_ROW]);
    renderCard();

    await user.click(
      screen.getByRole("button", { name: /^withdraw invitation$/i })
    );
    expect(
      screen.getByRole("dialog", { name: /withdraw invitation/i })
    ).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /^withdraw invitation$/i }));

    expect(__mocks.withdrawInvitation).toHaveBeenCalledWith(
      EMAIL_INVITATION_ROW.id
    );
  });

  it("hides the withdraw affordance when the user cannot manage users", () => {
    __testHasPermission.mockReturnValue(false);
    setRoster([OWNER_ROW], {}, [EMAIL_INVITATION_ROW]);
    renderCard();

    expect(
      screen.queryByRole("button", { name: /^withdraw invitation$/i })
    ).not.toBeInTheDocument();
  });
});
