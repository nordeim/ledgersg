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
import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "@/lib/api-client";
import LoginPage from "../page";

// the (...args: unknown[]) rest shape the page's own login seam takes;
// typed as the login-mfa-step suite's own convention
const loginMock = vi.fn((_email: string, _password: string, _code?: string) => {
  throw new ApiError(
    401,
    "Multi-factor authentication is required",
    undefined,
    "mfa_required",
  );
});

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
  fireEvent.submit(screen.getByRole("button", { name: /sign in/i }).closest("form")!);
}

describe("P161/L-02 — the TOTP validity-window copy", () => {
  it("the MFA step states the ~90 s validity window", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();

    const copy = await screen.findByTestId("totp-validity-copy");
    expect(copy).toHaveTextContent(/about 90 seconds/i);
    expect(copy).toHaveTextContent(/wait for the next/i);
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
