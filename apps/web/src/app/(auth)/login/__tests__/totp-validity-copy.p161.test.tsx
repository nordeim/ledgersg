/**
 * P161 / Leg A (audit 2's L-02) — the TOTP validity-window user copy.
 *
 * The audit's own text: "The login help text should state that codes
 * remain valid ~90 s to reduce support load." The ±1-step window is
 * the P136-tested domain rule; this leg is the USER-FACING copy that
 * says so — a quiet <p> under the MFA input, no layout change.
 *
 * The driving convention: the login-mfa-step suite's own shape (the
 * mocked auth provider throwing the typed mfa_required refusal
 * reveals the step; the copy renders INSIDE the step).
 */
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "@/lib/api-client";
import LoginPage from "../page";

// the login seam's own three-slot shape carries the type (P193/L-03-r2:
// the bare-throw impl takes no params — a 0-param impl is assignable
// to the typed seam, the typed ARGS are asserted at the call site
// below, and no param is left unused for the lint gate)
const loginMock = vi.fn<(email: string, password: string, code?: string) => never>(
  () => {
    throw new ApiError(
      401,
      "Multi-factor authentication is required",
      undefined,
      "mfa_required",
    );
  },
);

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    login: (email: string, password: string, code?: string) =>
      loginMock(email, password, code),
    isAuthenticated: false,
    isLoading: false,
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push: vi.fn(),
    replace: vi.fn(),
    prefetch: vi.fn(),
  }),
}));

beforeEach(() => {
  vi.clearAllMocks();
  window.history.replaceState(null, "", "/login/");
});

async function fillCredentials() {
  await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
  await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
}

async function submit() {
  // P265 (the act-hygiene wave): the awaited userEvent click (the
  // fireEvent.submit shape fired the async handler outside act).
  await userEvent.click(screen.getByRole("button", { name: /sign in/i }));
}

describe("P161/L-02 — the TOTP validity-window copy", () => {
  it("the MFA step states the ~90 s validity window", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();

    const copy = await screen.findByTestId("totp-validity-copy");
    expect(copy).toHaveTextContent(/about 90 seconds/i);
    expect(copy).toHaveTextContent(/wait for the next/i);
    // P193/L-03-r2: the typed credentials reached the login seam — the
    // mock's call contract pinned (the step renders only AFTER the
    // typed pair fired the mfa_required refusal)
    expect(loginMock).toHaveBeenCalledWith(
      "demo@ledgersg.sg",
      "demo1234pass",
      undefined,
    );
  });

  it("the copy names the recovery-code single-use semantics", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();

    const rider = await screen.findByTestId("recovery-single-use-copy");
    expect(rider).toHaveTextContent(/single-use/i);
  });

  it("the copy stays inside the step (absent at rest)", () => {
    render(<LoginPage />);
    expect(screen.queryByTestId("totp-validity-copy")).toBeNull();
  });
});
