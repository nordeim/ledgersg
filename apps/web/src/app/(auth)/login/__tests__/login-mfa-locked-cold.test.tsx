/**
 * P236/V6 — the COLD-login mfa_locked truth row.
 *
 * The 2026-12-17 audit report 4's LSG15-M01 (Verified live + source):
 * a login against an MFA-LOCKED device answers the typed 401
 * ``mfa_locked`` FIRST — the backend's no-code path gates the lock
 * BEFORE ``mfa_required`` (auth_service.py's ``_gate_locked`` call
 * precedes the challenge mint). The login form handled
 * ``mfa_locked`` only when ``mfaStep`` was already true — the cold
 * form fell through to the generic "Invalid email or password."
 * (the exact masking class the P101 account_locked precedent
 * condemns: a locked user who sees "invalid password" keeps failing
 * and stays locked).
 *
 * The fix (B4): the ``mfa_locked`` branch drops the ``mfaStep &&``
 * gate — the backend's lockout message renders on the cold form too.
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginPage from "../page";
import { ApiError } from "@/lib/api-client";

const push = vi.fn();

// the COLD login shape: the very first submit answers mfa_locked
// (no mfa_required ever rides first — the locked-device gate order)
let behaviour: "mfa_locked" | "ok" | ((...args: unknown[]) => unknown);
const loginMock = vi.fn((...args: unknown[]) => {
  if (behaviour === "mfa_locked") {
    throw new ApiError(
      401,
      "Two-factor is locked. Try again in 15 minutes.",
      undefined,
      "mfa_locked",
    );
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
  behaviour = "mfa_locked";
  window.history.replaceState(null, "", "/login/");
});

async function fillCredentials() {
  await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
  await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
}

async function submit() {
  fireEvent.submit(screen.getByRole("button", { name: /sign in/i }).closest("form")!);
}

describe("login cold-form mfa_locked (P236/V6)", () => {
  it("the cold login renders the lockout notice, never the generic wrong-password copy", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();

    // the backend's own lockout message renders on the COLD form
    expect(
      await screen.findByText(/two-factor is locked/i),
    ).toBeInTheDocument();

    // the generic no-leak copy must NOT mask the lock
    expect(
      screen.queryByText(/invalid email or password/i),
    ).not.toBeInTheDocument();
  });

  it("the code step is not revealed by a locked-device refusal", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();

    await screen.findByText(/two-factor is locked/i);
    // mfa_locked is terminal for the cold form — the TOTP field stays
    // hidden (the challenge was never minted for a locked device)
    expect(
      screen.queryByLabelText(/two-factor code/i),
    ).not.toBeInTheDocument();
  });
});
