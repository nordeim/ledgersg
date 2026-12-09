/**
 * P157 (audit 1's M-12) — the login page's org-MFA enrolment gate.
 *
 * The typed ``mfa_enrolment_required`` refusal (a factor-less member of
 * a role the org's MFA policy lists, past their enrolment window)
 * renders the enrolment-window copy with the manager-rescue remedy —
 * the password_reset_required copy class: terminal for the form, no
 * TOTP step revealed (the member has no factor yet — the code step
 * would be a dead end), never masked as a generic wrong-password.
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginPage from "../page";
import { ApiError } from "@/lib/api-client";

const push = vi.fn();

const loginMock = vi.fn((...args: unknown[]) => {
    void args; // the spread-shape pin (the P136 suite's own contract)
    throw new ApiError(
    401,
    "Your organisation requires two-factor authentication for your role " +
      "(Bookkeeper at Acme Pte Ltd). Enable it via POST /api/v1/auth/mfa/enroll/ " +
      "within your enrolment window; past it, ask your organisation manager to " +
      "re-save the MFA policy to re-issue the window.",
    undefined,
    "mfa_enrolment_required"
  );
});

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    login: (...args: unknown[]) => loginMock(...args),
    isAuthenticated: false,
    isLoading: false,
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push,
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

describe("the mfa_enrolment_required login branch", () => {
  it("renders the typed refusal copy with the rescue remedy", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    await waitFor(() => {
      expect(
        screen.getByText(/requires two-factor authentication/i)
      ).toBeInTheDocument();
    });
    expect(screen.getByText(/re-save the MFA policy/i)).toBeInTheDocument();
    expect(screen.getByText(/Acme Pte Ltd/)).toBeInTheDocument();
  });

  it("stays on the password step — the TOTP input is never revealed", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    await waitFor(() => {
      expect(screen.getByText(/requires two-factor authentication/i)).toBeInTheDocument();
    });
    expect(screen.queryByLabelText(/authenticator/i)).toBeNull();
    expect(push).not.toHaveBeenCalled();
  });
});
