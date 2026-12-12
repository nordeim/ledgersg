/**
 * P89/T7 — the register page's invite-link claim journey (RED suite).
 *
 * P197 (the verified-email gates) re-aim: the register mints NO session
 * and the login ceremony is verified-gated, so the claim journey is
 * the ACCEPT panel — the AUTHENTICATED member re-opening the
 * invitation link. The recipient journey: the invitation email's link
 * lands on /register?email=…&token=… → register → the verify-then-
 * sign-in panel → the emailed link → sign in → re-open the invitation
 * link → the ACCEPT panel claims the token → the dashboard.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import React from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { RegisterForm } from "../register-form";
import { useAuth } from "@/providers/auth-provider";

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

const FILLER = {
  name: "P89 Invitee",
  password: "E2eMember!2026x1",
};

async function submitForm() {
  const user = userEvent.setup();
  await user.type(screen.getByLabelText(/full name/i), FILLER.name);
  const emailField = screen.getByLabelText(/^email$/i) as HTMLInputElement;
  if (!emailField.value) {
    await user.clear(emailField);
    await user.type(emailField, "fresh@example.com");
  }
  await user.type(screen.getByLabelText(/^password$/i), FILLER.password);
  await user.type(screen.getByLabelText(/confirm password/i), FILLER.password);
  await user.click(screen.getByRole("button", { name: /create account/i }));
}

describe("RegisterPage (P89 — the invite-link claim journey)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    __params.email = null;
    __params.token = null;
  });

  it("prefills the email input from the ?email= query param", () => {
    __params.email = "invited.person@example.com";
    renderPage();

    const emailField = screen.getByLabelText(/^email$/i) as HTMLInputElement;
    expect(emailField.value).toBe("invited.person@example.com");
  });

  it("a plain registration (no token) answers the verify-then-sign-in panel", async () => {
    __mocks.register.mockResolvedValue(undefined); // the calm 201 — no session
    renderPage();

    await submitForm();
    expect(
      await screen.findByText(/we sent a verification link to/i)
    ).toBeInTheDocument();
    // P197: NO routing at register time (no session exists); the claim
    // never fires for a plain registration.
    expect(__mocks.push).not.toHaveBeenCalled();
    expect(__mocks.claim).not.toHaveBeenCalled();
  });

  it("the invited registration keeps the invitation open with the re-open-the-link copy", async () => {
    __params.email = "invited.person@example.com";
    __params.token = "the-token-from-the-email";
    __mocks.register.mockResolvedValue(undefined);
    renderPage();

    await submitForm();
    expect(
      await screen.findByText(/we sent a verification link to/i)
    ).toBeInTheDocument();
    expect(
      screen.getByText(/your invitation stays open — after signing in, re-open the invitation link/i)
    ).toBeInTheDocument();
    // P197: the claim does NOT fire at register time (no session — the
    // register mints nothing); the invitation stays outstanding for
    // the post-sign-in accept panel.
    expect(__mocks.claim).not.toHaveBeenCalled();
    expect(__mocks.push).not.toHaveBeenCalled();
  });

  it("the claim journey: the AUTHENTICATED member re-opens the link → the accept panel claims → the dashboard", async () => {
    __params.email = "invited.person@example.com";
    __params.token = "the-token-from-the-email";
    // P197: the ACCEPT panel shape — the member already signed in
    // (register → verify → sign in → re-open the link).
    vi.mocked(useAuth).mockReturnValue({
      register: __mocks.register,
      user: {
        id: "u1",
        email: "invited.person@example.com",
        full_name: "Invited Person",
      } as never,
      refreshOrganisations: vi.fn(),
    } as never);
    __mocks.claim.mockResolvedValue({
      message: "Invitation accepted",
      membership: {
        id: "m1",
        org: { id: "o1", name: "Invited Org" },
      },
    });
    renderPage();

    expect(
      await screen.findByText(/accept the invitation to join/i)
    ).toBeInTheDocument();
    const user = userEvent.setup();
    await user.click(
      screen.getByRole("button", { name: /i've verified — accept the invitation/i })
    );
    await waitFor(() =>
      expect(__mocks.claim).toHaveBeenCalledWith("the-token-from-the-email")
    );
    await waitFor(() =>
      expect(__mocks.push).toHaveBeenCalledWith("/dashboard")
    );
  });

  it("a typed claim failure surfaces the error and the page STAYS (routing would unmount it)", async () => {
    __params.email = "invited.person@example.com";
    __params.token = "expired-token";
    vi.mocked(useAuth).mockReturnValue({
      register: __mocks.register,
      user: {
        id: "u1",
        email: "invited.person@example.com",
        full_name: "Invited Person",
      } as never,
      refreshOrganisations: vi.fn(),
    } as never);
    __mocks.claim.mockRejectedValue(
      Object.assign(new Error("This invitation has expired."), { status: 400 })
    );
    renderPage();

    const user = userEvent.setup();
    await user.click(
      screen.getByRole("button", { name: /i've verified — accept the invitation/i })
    );
    expect(await screen.findByText(/invitation has expired/i)).toBeInTheDocument();
    // the page STAYS — routing away would unmount the error before it
    // can be read; the member's next step rides the error message itself
    expect(__mocks.push).not.toHaveBeenCalled();
  });

  it("P200: a signed-in user with a DIFFERENT email keeps the register form (the mirror's flip guard)", async () => {
    // The z-sandbox mirror's third app bug (start_log_3): the accept
    // panel keyed on ANY live session, so the e2e owner's cookies
    // riding the same browser context flipped the register form to the
    // accept panel mid-fill — stranding a real second registrant the
    // same way. The e0bd9436 fix keys the panel on the INVITEE's
    // identity; this row is its native pin (revert the fix and this
    // row goes red).
    __params.email = "invited.person@example.com";
    __params.token = "the-token-from-the-email";
    vi.mocked(useAuth).mockReturnValue({
      register: __mocks.register,
      user: {
        id: "u-other",
        email: "someone.else@example.com",
        full_name: "Someone Else",
      } as never,
      refreshOrganisations: vi.fn(),
    } as never);
    renderPage();

    // the accept panel does NOT render for a foreign session
    expect(
      screen.queryByText(/accept the invitation to join/i)
    ).not.toBeInTheDocument();
    // the register form stays — the second registrant can complete it
    expect(screen.getByLabelText(/full name/i)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /create account/i })
    ).toBeInTheDocument();
  });
});
