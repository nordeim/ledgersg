/**
 * P154 (audit 2's M-03) — the register page's verification-gated claim,
 * P197-re-aimed: the register mints NO session (the verified-email
 * login gate retired the register→auto-login chain), so the claim
 * fires from the ACCEPT panel — the AUTHENTICATED member re-opening
 * the invitation link. The panel must name the emailed verify step
 * (never the "invitation link is no longer valid" dead-end — the
 * invitation is NOT consumed by the refusal) and offer the retry; a
 * still-unverified retry surfaces the honest "still unverified"
 * copy; the verified retry claims and routes to the dashboard.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import React from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { RegisterForm } from "../register-form";
import { useAuth } from "@/providers/auth-provider";
import { ApiError } from "@/lib/api-client";

const { __mocks, __params } = vi.hoisted(() => ({
  __mocks: {
    register: vi.fn(),
    claim: vi.fn(),
    push: vi.fn(),
  },
  __params: {
    email: null as string | null,
    token: null as string | null,
  },
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: __mocks.push, replace: vi.fn(), back: vi.fn() }),
  useSearchParams: () => ({
    get: (key: string) =>
      key === "email" ? __params.email : key === "token" ? __params.token : null,
  }),
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: vi.fn(() => ({
    register: __mocks.register,
    user: null,
    refreshOrganisations: vi.fn(),
  })),
}));

vi.mock("@/hooks/use-members", () => ({
  useClaimInvitation: () => ({
    mutateAsync: __mocks.claim,
    isPending: false,
  }),
}));

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

function renderPage() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <RegisterForm />
    </QueryClientProvider>
  );
}

describe("RegisterForm (P154 — the verification-gated claim)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    __params.email = null;
    __params.token = null;
  });

  it("the email_not_verified refusal renders the verify panel (the invitation is NOT dead)", async () => {
    __params.email = "gated@example.com";
    __params.token = "the-outstanding-token";
    __mocks.claim.mockRejectedValue(
      new ApiError(
        400,
        "Verify your email address before accepting an invitation…",
        undefined,
        "email_not_verified"
      )
    );
    // P197: the ACCEPT-panel shape — the member already signed in
    vi.mocked(useAuth).mockReturnValue({
      register: __mocks.register,
      user: {
        id: "u1",
        email: "gated@example.com",
        full_name: "P154 Invitee",
      } as never,
      refreshOrganisations: vi.fn(),
    } as never);
    renderPage();

    const user = userEvent.setup();
    await user.click(
      screen.getByRole("button", { name: /i've verified — accept the invitation/i })
    );
    const panel = await screen.findByTestId("verify-then-claim-panel");
    expect(panel).toBeInTheDocument();
    expect(screen.getByText(/verify your email to accept the invitation/i)).toBeInTheDocument();
    expect(
      screen.getByText(/we sent a verification link to gated@example.com/i)
    ).toBeInTheDocument();
    // the OLD dead-end copy must NOT appear — the invitation is outstanding
    expect(
      screen.queryByText(/invitation link is no longer valid/i)
    ).not.toBeInTheDocument();
    expect(__mocks.push).not.toHaveBeenCalled();
  });

  it("the still-unverified retry surfaces the honest copy", async () => {
    __params.email = "gated@example.com";
    __params.token = "the-outstanding-token";
    __mocks.claim
      .mockRejectedValueOnce(
        new ApiError(400, "verify first", undefined, "email_not_verified")
      )
      .mockRejectedValueOnce(
        new ApiError(400, "verify first", undefined, "email_not_verified")
      );
    // P197: the ACCEPT-panel shape — the member already signed in
    vi.mocked(useAuth).mockReturnValue({
      register: __mocks.register,
      user: {
        id: "u1",
        email: "gated@example.com",
        full_name: "P154 Invitee",
      } as never,
      refreshOrganisations: vi.fn(),
    } as never);
    renderPage();

    const user = userEvent.setup();
    await user.click(
      screen.getByRole("button", { name: /i've verified — accept the invitation/i })
    );
    await screen.findByTestId("verify-then-claim-panel");
    await user.click(
      screen.getByRole("button", { name: /i've verified — accept the invitation/i })
    );
    expect(await screen.findByText(/still unverified/i)).toBeInTheDocument();
    expect(__mocks.push).not.toHaveBeenCalled();
  });

  it("the verified retry claims and routes to the dashboard", async () => {
    __params.email = "gated@example.com";
    __params.token = "the-outstanding-token";
    __mocks.claim
      .mockRejectedValueOnce(
        new ApiError(400, "verify first", undefined, "email_not_verified")
      )
      .mockResolvedValueOnce({
        message: "Invitation accepted",
        membership: { id: "m1", org: { id: "o1", name: "Invited Org" } },
      });
    // P197: the ACCEPT-panel shape — the member already signed in
    vi.mocked(useAuth).mockReturnValue({
      register: __mocks.register,
      user: {
        id: "u1",
        email: "gated@example.com",
        full_name: "P154 Invitee",
      } as never,
      refreshOrganisations: vi.fn(),
    } as never);
    renderPage();

    const user = userEvent.setup();
    await user.click(
      screen.getByRole("button", { name: /i've verified — accept the invitation/i })
    );
    await screen.findByTestId("verify-then-claim-panel");
    await user.click(
      screen.getByRole("button", { name: /i've verified — accept the invitation/i })
    );
    await waitFor(() => expect(__mocks.push).toHaveBeenCalledWith("/dashboard"));
    expect(__mocks.claim).toHaveBeenCalledTimes(2); // the gated first try + the verified retry
    expect(__mocks.claim).toHaveBeenLastCalledWith("the-outstanding-token");
  });

  it("a non-verification typed failure keeps the LEGACY copy (the scope pin)", async () => {
    __params.email = "expired@example.com";
    __params.token = "expired-token";
    __mocks.claim.mockRejectedValue(
      Object.assign(new Error("This invitation has expired."), { status: 400 })
    );
    vi.mocked(useAuth).mockReturnValue({
      register: __mocks.register,
      user: {
        id: "u1",
        email: "expired@example.com",
        full_name: "P154 Invitee",
      } as never,
      refreshOrganisations: vi.fn(),
    } as never);
    renderPage();

    const user = userEvent.setup();
    await user.click(
      screen.getByRole("button", { name: /i've verified — accept the invitation/i })
    );
    expect(await screen.findByText(/invitation has expired/i)).toBeInTheDocument();
    expect(
      screen.queryByTestId("verify-then-claim-panel")
    ).not.toBeInTheDocument();
  });
});
