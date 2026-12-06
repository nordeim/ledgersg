/**
 * P105-C — the sessions card's web surface: the active sessions render
 * with the current device's marker, the current device carries no
 * revoke affordance (the Sign out button owns that flow), the revoke
 * confirm dialog posts through useRevokeSession, and the typed
 * current_session_refused (a stale race) surfaces inline.
 */

import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { SessionsCard } from "../components/sessions-card";
import type { SessionRow } from "@/hooks/use-sessions";

const { __mocks } = vi.hoisted(() => ({
  __mocks: {
    list: vi.fn(),
    revoke: vi.fn(),
    toast: vi.fn(),
  },
}));

vi.mock("@/hooks/use-sessions", () => ({
  useSessions: () => __mocks.list(),
  useRevokeSession: () => ({ mutateAsync: __mocks.revoke, isPending: false }),
}));

vi.mock("@/components/ui/toast", () => ({
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  toast: (props: any) => <div data-testid="toast">{props.title}</div>,
}));

const CURRENT: SessionRow = {
  jti: "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  created_at: "2026-12-01T08:00:00Z",
  expires_at: "2026-12-08T08:00:00Z",
  is_current: true,
};

const OTHER: SessionRow = {
  jti: "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  created_at: "2026-11-28T10:00:00Z",
  expires_at: "2026-12-05T10:00:00Z",
  is_current: false,
};

const renderCard = () => {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <SessionsCard />
    </QueryClientProvider>
  );
};

beforeEach(() => {
  vi.clearAllMocks();
  __mocks.list.mockReturnValue({
    data: { results: [CURRENT, OTHER], count: 2 },
    isLoading: false,
    isError: false,
  });
});

describe("P105-C: the sessions card (the where-am-I-signed-in console)", () => {
  it("renders the active sessions with the current device marked", () => {
    renderCard();

    expect(screen.getByText(/Sessions/)).toBeInTheDocument();
    expect(screen.getByText(/This device/)).toBeInTheDocument();
    expect(screen.getByText(/signed in 12\/1\/2026/i)).toBeInTheDocument();
    expect(screen.getByText(/expires 12\/8\/2026/i)).toBeInTheDocument();
  });

  it("the current device carries NO revoke affordance (Sign out owns it)", () => {
    renderCard();

    // one revoke button for exactly one row: the OTHER session
    const revokeButtons = screen.getAllByLabelText("Sign out this session");
    expect(revokeButtons).toHaveLength(1);
  });

  it("revokes a stale session through the confirm dialog", async () => {
    __mocks.revoke.mockResolvedValue({ message: "Session signed out", jti: OTHER.jti });
    renderCard();
    const user = userEvent.setup();

    await user.click(screen.getByLabelText("Sign out this session"));
    expect(screen.getByText(/Sign out this session\?/)).toBeInTheDocument();
    expect(screen.getByText(/blacklisted immediately/i)).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Sign out session" }));
    expect(__mocks.revoke).toHaveBeenCalledWith(OTHER.jti);
  });

  it("surfaces the typed current_session_refused inline (the stale race)", async () => {
    __mocks.revoke.mockRejectedValue(
      new Error(
        "This is the session you are signed in with — use Sign out instead."
      )
    );
    renderCard();
    const user = userEvent.setup();

    await user.click(screen.getByLabelText("Sign out this session"));
    await user.click(screen.getByRole("button", { name: "Sign out session" }));

    expect(screen.getByRole("alert")).toHaveTextContent(/use Sign out instead/i);
  });

  it("renders the calm empty state when nothing is active", () => {
    __mocks.list.mockReturnValue({
      data: { results: [], count: 0 },
      isLoading: false,
      isError: false,
    });
    renderCard();

    expect(screen.getByLabelText("the empty state")).toHaveTextContent(
      /No active sessions/i
    );
  });
});
