/**
 * P333 / item C1 — the login page's `mfa_state_changed` branch.
 *
 * The backend answers the typed 401 ``mfa_state_changed`` from
 * ``verify_login_code`` when the account's confirmed MFA device vanished
 * between the password verdict and the code submit (a concurrent
 * deactivate/revoke racing the login — mfa_service.py's fail-CLOSED
 * gate, P274). The page had no branch for the code: it fell through to
 * the ``case 401`` arm, whose only passthrough is ``/account locked/i``,
 * so the filer saw "Invalid email or password. Please try again." — a
 * wrong-password masking of a "start the sign-in again" notice (the
 * P101 account_locked precedent's own condemned class).
 *
 * The fix: ``err.code === "mfa_state_changed"`` renders the backend's
 * own message (the ``mfa_locked`` / ``webauthn_locked`` branch's shape).
 */

import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginPage from "../page";
import { ApiError } from "@/lib/api-client";

const push = vi.fn();

// the backend's own envelope (mfa_service.verify_login_code): the
// auth view wraps the ValidationError as a 401 carrying code + message
const MFA_STATE_CHANGED_MESSAGE =
  "Your two-factor setup changed during sign-in — start the sign-in " +
  "again (the account's factor state changed mid-flight; a fresh login " +
  "re-reads it).";

// first call: the typed mfa_required refusal (reveals the code step);
// then the caller controls the behaviour per-test
let behaviour: "mfa_required" | "ok" | ((...args: unknown[]) => unknown);
const loginMock = vi.fn((...args: unknown[]) => {
  if (behaviour === "mfa_required") {
    throw new ApiError(401, "Multi-factor authentication is required", undefined, "mfa_required");
  }
  if (typeof behaviour === "function") {
    return behaviour(...args);
  }
  return undefined;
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
  behaviour = "mfa_required";
  window.history.replaceState(null, "", "/login/");
});

async function fillCredentials() {
  await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
  await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
}

async function submit() {
  // the P265 act-hygiene idiom: userEvent.click awaits the act scope
  // around the whole async submit
  await userEvent.click(screen.getByRole("button", { name: /sign in/i }));
}

/** Drive the real path the code rides: password → mfa_required → the
 * code step → the code submit answers mfa_state_changed. */
async function reachStateChangedOnCodeStep() {
  render(<LoginPage />);
  await fillCredentials();
  await submit();
  expect(await screen.findByLabelText(/two-factor code/i)).toBeInTheDocument();
  behaviour = () => {
    throw new ApiError(401, MFA_STATE_CHANGED_MESSAGE, undefined, "mfa_state_changed");
  };
  await userEvent.type(screen.getByLabelText(/two-factor code/i), "123456");
  await submit();
}

describe("login mfa_state_changed (P333/C1)", () => {
  it("the code step's mfa_state_changed refusal renders the backend's message", async () => {
    await reachStateChangedOnCodeStep();

    expect(
      await screen.findByText(/two-factor setup changed during sign-in/i),
    ).toBeInTheDocument();
    // the actionable remedy rides the backend copy verbatim
    expect(screen.getByText(/start the sign-in again/i)).toBeInTheDocument();
  });

  it("the generic wrong-password copy never masks the mfa_state_changed notice", async () => {
    await reachStateChangedOnCodeStep();

    await screen.findByText(/two-factor setup changed during sign-in/i);
    expect(
      screen.queryByText(/invalid email or password/i),
    ).not.toBeInTheDocument();
  });

  it("the resubmit that met the refusal carried the totp code (the real path, not a cold probe)", async () => {
    await reachStateChangedOnCodeStep();

    await screen.findByText(/two-factor setup changed during sign-in/i);
    expect(loginMock).toHaveBeenLastCalledWith(
      "demo@ledgersg.sg",
      "demo1234pass",
      "123456",
    );
  });
});
