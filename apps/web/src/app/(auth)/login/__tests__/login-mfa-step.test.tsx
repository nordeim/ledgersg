/**
 * P136/H-02 — the login page's second-factor step.
 *
 * The typed ``mfa_required`` 401 (the backend's error envelope carries
 * the code) branches the form into the code step; the resubmit carries
 * the ``totp_code``; the ``invalid_totp`` / ``mfa_locked`` codes render
 * their actionable copy (the P101 account_locked precedent: an
 * actionable notice is never masked as a generic wrong-password); a
 * plain 401 stays the no-leak copy.
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginPage from "../page";
import { ApiError } from "@/lib/api-client";

const push = vi.fn();

// first call: the typed mfa_required refusal; then the caller controls
// subsequent behaviour per-test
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
  // P265 (the act-hygiene wave): fireEvent.submit is synchronous —
  // the form's async handler fired outside any awaited act scope and
  // every subsequent state update warned ("not wrapped in act").
  // userEvent.click awaits the act scope around the whole submit
  // (the userEvent 14 idiom) — same button, awaited semantics.
  await userEvent.click(screen.getByRole("button", { name: /sign in/i }));
}

describe("login MFA second step (P136/H-02)", () => {
  it("the typed mfa_required refusal reveals the code field", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    expect(
      await screen.findByLabelText(/two-factor code/i)
    ).toBeInTheDocument();
  });

  it("the resubmit carries the totp code", async () => {
    behaviour = "mfa_required";
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    expect(await screen.findByLabelText(/two-factor code/i)).toBeInTheDocument();
    behaviour = "ok";
    await userEvent.type(screen.getByLabelText(/two-factor code/i), "123456");
    await submit();
    await waitFor(() =>
      expect(loginMock).toHaveBeenLastCalledWith(
        "demo@ledgersg.sg",
        "demo1234pass",
        "123456"
      )
    );
  });

  it("the invalid_totp refusal renders the actionable copy on the code step", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    expect(await screen.findByLabelText(/two-factor code/i)).toBeInTheDocument();
    behaviour = () => {
      throw new ApiError(401, "Invalid two-factor code.", undefined, "invalid_totp");
    };
    await userEvent.type(screen.getByLabelText(/two-factor code/i), "000000");
    await submit();
    expect(await screen.findByText(/invalid two-factor code/i)).toBeInTheDocument();
    // the code step STAYS (the second attempt)
    expect(screen.getByLabelText(/two-factor code/i)).toBeInTheDocument();
  });

  it("the mfa_locked refusal renders the lockout notice with the minutes", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    expect(await screen.findByLabelText(/two-factor code/i)).toBeInTheDocument();
    behaviour = () => {
      throw new ApiError(
        401,
        "Two-factor is locked. Try again in 15 minutes.",
        undefined,
        "mfa_locked"
      );
    };
    await userEvent.type(screen.getByLabelText(/two-factor code/i), "123456");
    await submit();
    expect(await screen.findByText(/two-factor is locked/i)).toBeInTheDocument();
    expect(screen.getByText(/15 minutes/i)).toBeInTheDocument();
  });

  it("the recovery-code fallback is enterable — the input accepts the 10-char code and the resubmit carries it (P140)", async () => {
    // the backend contract (P136): a recovery code consumed in the
    // code field passes ONCE — the login UI must be able to DELIVER
    // one. The pre-P140 input carried maxLength=6 + pattern=[0-9]{6},
    // which physically blocked the 10-char fallback code: a user who
    // lost the authenticator could not sign in through the web app
    // even though the backend supported it.
    behaviour = "mfa_required";
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    expect(await screen.findByLabelText(/two-factor code/i)).toBeInTheDocument();
    behaviour = "ok";
    const codeInput = screen.getByLabelText(/two-factor code/i);
    await userEvent.type(codeInput, "a1b2c3d4e5");
    await submit();
    await waitFor(() =>
      expect(loginMock).toHaveBeenLastCalledWith(
        "demo@ledgersg.sg",
        "demo1234pass",
        "a1b2c3d4e5"
      )
    );
  });

  it("a GROUPED recovery code is deliverable — the input no longer truncates at the 32 hex chars (P331)", async () => {
    // r4's I-01 (P331/Wave B3): the 128-bit recovery code is 32 hex
    // chars; the backend normalises spaces and dashes (the "grouped
    // entry" doctrine — mfa_service._consume_recovery_code), but the
    // input's maxLength={32} physically truncated a grouped entry
    // before it could reach the resubmit. The pre-P331 input capped a
    // user who read the code off a grouped display out of the one
    // fallback lane they had left.
    behaviour = "mfa_required";
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    expect(await screen.findByLabelText(/two-factor code/i)).toBeInTheDocument();
    behaviour = "ok";
    const codeInput = screen.getByLabelText(/two-factor code/i);
    const grouped = "a1b2c3d4 e5f60718 293a4b5c 6d7e8f90";
    expect(grouped.length).toBeGreaterThan(32);
    await userEvent.type(codeInput, grouped);
    expect(codeInput).toHaveValue(grouped);
    await submit();
    await waitFor(() =>
      expect(loginMock).toHaveBeenLastCalledWith(
        "demo@ledgersg.sg",
        "demo1234pass",
        grouped
      )
    );
  });

  it("a plain 401 stays the no-leak copy with no code field", async () => {
    behaviour = () => {
      throw new ApiError(401, "Invalid email or password.", undefined, "invalid_credentials");
    };
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    expect(await screen.findByText(/invalid email or password/i)).toBeInTheDocument();
    expect(screen.queryByLabelText(/two-factor code/i)).not.toBeInTheDocument();
  });
});
