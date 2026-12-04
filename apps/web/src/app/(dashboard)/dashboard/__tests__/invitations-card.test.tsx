/**
 * P88/T4 — the dashboard "Pending invitations" card: the invited
 * member's surface (the P87 auth-namespace endpoints' first consumer).
 * A PENDING member cannot reach org-scoped routes, so this card lives
 * on the dashboard's org-less branch AND the normal one — accept here,
 * the org appears in the switcher.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { InvitationsCard } from "../components/invitations-card";

const { __mocks } = vi.hoisted(() => ({
  __mocks: {
    invitationsQuery: vi.fn(),
    accept: vi.fn(),
  },
}));

vi.mock("@/hooks/use-members", () => ({
  useMyInvitations: () => __mocks.invitationsQuery(),
  useAcceptInvitation: () => ({
    mutateAsync: __mocks.accept,
    isPending: false,
  }),
}));

const INVITATION = {
  id: "22222222-2222-4222-8222-222222222222",
  org: {
    id: "11111111-1111-4111-8111-111111111111",
    name: "Invited Org",
    legal_name: "Invited Org Pte Ltd",
  },
  role: { id: "r2", name: "Viewer" },
  invited_at: "2026-12-01T00:00:00Z",
  invited_by: "44444444-4444-4444-8444-444444444444",
};

function setInvitations(rows: typeof INVITATION[] | null) {
  __mocks.invitationsQuery.mockReturnValue(
    rows === null
      ? { data: undefined, isLoading: true }
      : { data: { results: rows, count: rows.length }, isLoading: false }
  );
}

function renderCard() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <InvitationsCard />
    </QueryClientProvider>
  );
}

describe("InvitationsCard (P88/T4)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders nothing when there are no pending invitations", () => {
    setInvitations([]);
    const { container } = renderCard();
    expect(container.querySelector("[data-testid='invitations-card']")).toBeNull();
  });

  it("renders a row per pending invitation with the org, role, and accept affordance", () => {
    setInvitations([INVITATION]);
    renderCard();

    expect(screen.getByTestId("invitations-card")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: /pending invitations/i })).toBeInTheDocument();
    expect(screen.getByText(INVITATION.org.name)).toBeInTheDocument();
    expect(screen.getByText(/viewer/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /accept invitation/i })).toBeInTheDocument();
  });

  it("the accept happy path calls mutateAsync with the invitation id", async () => {
    const user = userEvent.setup();
    setInvitations([INVITATION]);
    renderCard();

    await user.click(screen.getByRole("button", { name: /accept invitation/i }));
    expect(__mocks.accept).toHaveBeenCalledWith(INVITATION.id);
  });

  it("renders a loading state while the invitations load", () => {
    setInvitations(null);
    renderCard();

    expect(screen.getByText(/loading invitations/i)).toBeInTheDocument();
  });

  it("renders nothing when the query has no data at all (idle)", () => {
    __mocks.invitationsQuery.mockReturnValue({ data: undefined, isLoading: false });
    const { container } = renderCard();
    expect(container.querySelector("[data-testid='invitations-card']")).toBeNull();
  });
});
