/**
 * P334 / Wave E2 — the `mfa_state_changed` branch returns the form to
 * the password step (the P333 C1 follow-through).
 *
 * P333 taught the login page to show the backend's "start the sign-in
 * again" message for the typed 401 ``mfa_state_changed`` — but left
 * ``mfaStep`` true, so the two-factor code input (``required``) stayed
 * on screen and the user could not resubmit without typing a code the
 * backend no longer wants. The remedy copy could not be followed
 * literally. Fix: the branch also calls ``setMfaStep(false)``; if the
 * account was re-enrolled meanwhile the next submit answers
 * ``mfa_required`` and the step reappears (the backend re-reads the
 * factor state on every request).
 */

import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginPage from "../page";
import { ApiError } from "@/lib/api-client";

const push = vi.fn();
const MFA_STATE_CHANGED_MESSAGE =
  "Your two-factor setup changed during sign-in — start the sign-in again.";

let behaviour: "mfa_required" | "ok" | ((...args: unknown[]) => unknown);
const loginMock = vi.fn(async (...args: unknown[]) => {
  if (behaviour === "mfa_required") {
    throw new ApiError(401, "Multi-factor authentication is required", undefined, "mfa_required");
  }
  if (typeof behaviour === "function") return behaviour(...args);
  return { ok: true };
});

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    login: (...args: unknown[]) => loginMock(...args),
    isAuthenticated: false,
    isLoading: false,
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push, replace: vi.fn(), prefetch: vi.fn() }),
}));

beforeEach(() => {
  vi.clearAllMocks();
  behaviour = "mfa_required";
  window.history.replaceState(null, "", "/login/");
});

async function submit() {
  await userEvent.click(screen.getByRole("button", { name: /sign in/i }));
}

describe("login mfa_state_changed returns to the password step (P334/E2)", () => {
  it("the two-factor code input leaves the screen so the sign-in can restart", async () => {
    render(<LoginPage />);
    await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
    await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
    await submit();
    expect(await screen.findByLabelText(/two-factor code/i)).toBeInTheDocument();

    behaviour = () => {
      throw new ApiError(401, MFA_STATE_CHANGED_MESSAGE, undefined, "mfa_state_changed");
    };
    await userEvent.type(screen.getByLabelText(/two-factor code/i), "123456");
    await submit();

    expect(await screen.findByText(/start the sign-in again/i)).toBeInTheDocument();
    expect(screen.queryByLabelText(/two-factor code/i)).not.toBeInTheDocument();

    // the remedy is followable: a resubmit now sends the password again
    behaviour = "ok";
    await submit();
    // login(email, password, totpCode?) is positional — the third
    // argument is the code, and it must be ABSENT on the restart
    const lastCall = loginMock.mock.calls.at(-1);
    expect(lastCall?.[0]).toBe("demo@ledgersg.sg");
    expect(lastCall?.[2]).toBeUndefined();
  });

  // P335/L6: the code input unmounting dropped focus to <body> — the
  // alert announced the remedy but the next Tab started at Email; the
  // restart is a password resubmit, so focus belongs on the password.
  it("focus lands on the password field when the code step unmounts (P335/L6)", async () => {
    render(<LoginPage />);
    await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
    await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
    await submit();
    expect(await screen.findByLabelText(/two-factor code/i)).toBeInTheDocument();

    behaviour = () => {
      throw new ApiError(401, MFA_STATE_CHANGED_MESSAGE, undefined, "mfa_state_changed");
    };
    await userEvent.type(screen.getByLabelText(/two-factor code/i), "123456");
    await submit();

    await waitFor(() => expect(screen.getByLabelText(/password/i)).toHaveFocus());
  });

  // P335 (r4 M-02 follow-through): the P330 D1 branch that handles the
  // typed webauthn_locked on the cold password submit had no dedicated row.
  it("the typed webauthn_locked refusal renders the backend's lockout copy (P335)", async () => {
    render(<LoginPage />);
    behaviour = () => {
      throw new ApiError(
        401,
        "All passkeys are temporarily locked. Try again in 15 minutes.",
        undefined,
        "webauthn_locked",
      );
    };
    await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
    await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
    await submit();

    expect(
      await screen.findByText(/All passkeys are temporarily locked/i),
    ).toBeInTheDocument();
    expect(screen.queryByLabelText(/two-factor code/i)).not.toBeInTheDocument();
  });
});

