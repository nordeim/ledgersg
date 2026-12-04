/**
 * P89/T7 — the register page's invite-link claim journey (RED suite).
 *
 * The email-token invitation's recipient journey: the invitation email's
 * link lands on /register?email=…&token=… — the email prefills, and after
 * a successful registration the token is CLAIMED (the accept of the
 * invitation) before routing: a successful claim routes to the dashboard
 * (the claimed org is in the switcher); a typed claim failure surfaces
 * the error inline and falls back to the standard org-creation route (the
 * account exists either way).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import React from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { RegisterForm } from "../register-form";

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
  useAuth: () => ({
    register: __mocks.register,
    user: null,
    refreshOrganisations: vi.fn(),
  }),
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

  it("a plain registration (no token) routes to the org-creation page", async () => {
    __mocks.register.mockResolvedValue([]); // org-less fresh account
    renderPage();

    await submitForm();
    await waitFor(() =>
      expect(__mocks.push).toHaveBeenCalledWith("/settings/organisations/new")
    );
    expect(__mocks.claim).not.toHaveBeenCalled();
  });

  it("the claim journey: register → claim(token) → the dashboard", async () => {
    __params.email = "invited.person@example.com";
    __params.token = "the-token-from-the-email";
    __mocks.register.mockResolvedValue([]); // org-less BEFORE the claim
    __mocks.claim.mockResolvedValue({
      message: "Invitation accepted",
      membership: {
        id: "m1",
        org: { id: "o1", name: "Invited Org" },
      },
    });
    renderPage();

    await submitForm();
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
    __mocks.register.mockResolvedValue([]);
    __mocks.claim.mockRejectedValue(
      Object.assign(new Error("This invitation has expired."), { status: 400 })
    );
    renderPage();

    await submitForm();
    expect(await screen.findByText(/invitation has expired/i)).toBeInTheDocument();
    // the page STAYS — routing away would unmount the error before it
    // can be read; the user's next step (sign in — the account exists)
    // rides the error message itself
    expect(__mocks.push).not.toHaveBeenCalled();
  });
});
