/**
 * P104/A3 — the admin unlock console's web surface (the members card):
 * the roster carries the lock state (the Locked badge derived from
 * user_locked — the affordance is state-derived, never decorative),
 * and the can_manage_users actor gets the Unlock button + the honest
 * confirm dialog (the lockout IS the credential-stuffing defense).
 *
 * The unlock posts through useUnlockMember to
 * POST /orgs/{org}/members/{membership}/unlock/ and the roster
 * re-fetches (the badge leaves with the re-render).
 */

import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MembersCard } from "../components/members-card";
import type { MembershipRow } from "@/hooks/use-members";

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
  useInviteMember: () => ({ mutateAsync: __mocks.invite, isPending: false }),
  useChangeMemberRole: () => ({ mutateAsync: __mocks.changeRole, isPending: false }),
  useRevokeMember: () => ({ mutateAsync: __mocks.revoke, isPending: false }),
  useUnlockMember: () => ({ mutateAsync: __mocks.unlock, isPending: false }),
  useWithdrawInvitation: () => ({ mutateAsync: __mocks.withdrawInvitation, isPending: false }),
}));

vi.mock("@/components/ui/toast", () => ({
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  toast: (props: any) => <div data-testid="toast">{props.title}</div>,
}));

const ORG_ID = "11111111-1111-4111-8111-111111111111";

const UNLOCKED_ROW: MembershipRow = {
  id: "22222222-2222-4222-8222-222222222222",
  user_email: "free@ledgersg.sg",
  user_full_name: "Free Member",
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

const LOCKED_ROW: MembershipRow = {
  ...UNLOCKED_ROW,
  id: "33333333-3333-4333-8333-333333333333",
  user_email: "locked@ledgersg.sg",
  user_full_name: "Locked Member",
  user_locked: true,
  user_locked_until: "2026-12-06T14:00:00Z",
};

function setRoster(rows: MembershipRow[]) {
  __mocks.membersQuery.mockReturnValue({
    data: { results: rows, count: rows.length, pending_invitations: [] },
    isLoading: false,
    isError: false,
  });
  __mocks.rolesQuery.mockReturnValue({
    data: {
      results: [
        { id: "r1", name: "Owner", description: "", can_manage_users: true },
        { id: "r2", name: "Viewer", description: "", can_manage_users: false },
      ],
      count: 2,
    },
    isLoading: false,
    isError: false,
  });
}

function renderCard() {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <MembersCard orgId={ORG_ID} />
    </QueryClientProvider>
  );
}

beforeEach(() => {
  vi.clearAllMocks();
  __testHasPermission.mockReturnValue(true);
  setRoster([UNLOCKED_ROW, LOCKED_ROW]);
});

describe("the members card unlock surface (P104/A)", () => {
  it("renders the Locked badge only on the locked row", () => {
    renderCard();

    expect(
      screen.getByTestId(`locked-badge-${LOCKED_ROW.id}`)
    ).toHaveTextContent(/locked/i);
    expect(
      screen.queryByTestId(`locked-badge-${UNLOCKED_ROW.id}`)
    ).not.toBeInTheDocument();
  });

  it("renders the Unlock button only on the locked row (state-derived affordance)", () => {
    renderCard();

    expect(
      screen.getByTestId(`unlock-button-${LOCKED_ROW.id}`)
    ).toBeInTheDocument();
    expect(
      screen.queryByTestId(`unlock-button-${UNLOCKED_ROW.id}`)
    ).not.toBeInTheDocument();
  });

  it("the confirm dialog names the defense honestly before the unlock", async () => {
    const user = userEvent.setup();
    renderCard();

    await user.click(screen.getByTestId(`unlock-button-${LOCKED_ROW.id}`));

    const dialog = screen.getByRole("dialog");
    expect(within(dialog).getByText(/credential-stuffing/i)).toBeInTheDocument();
    expect(within(dialog).getByText(LOCKED_ROW.user_email)).toBeInTheDocument();
  });

  it("confirming posts the unlock and closes the dialog", async () => {
    const user = userEvent.setup();
    __mocks.unlock.mockResolvedValueOnce({
      user_email: LOCKED_ROW.user_email,
      was_locked: true,
    });
    renderCard();

    await user.click(screen.getByTestId(`unlock-button-${LOCKED_ROW.id}`));
    await user.click(within(screen.getByRole("dialog")).getByTestId("confirm-unlock"));

    expect(__mocks.unlock).toHaveBeenCalledWith(LOCKED_ROW.id);
    await vi.waitFor(() => {
      expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    });
  });

  it("a non-manager sees the badge but never the Unlock button", async () => {
    __testHasPermission.mockReturnValue(false);
    renderCard();

    expect(
      screen.getByTestId(`locked-badge-${LOCKED_ROW.id}`)
    ).toBeInTheDocument();
    expect(
      screen.queryByTestId(`unlock-button-${LOCKED_ROW.id}`)
    ).not.toBeInTheDocument();
  });
});
