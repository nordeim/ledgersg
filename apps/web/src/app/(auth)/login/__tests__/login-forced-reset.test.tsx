/**
 * P141/register-row-1 — the login page's breach-alert forced-reset branch.
 *
 * The typed ``password_reset_required`` 401 (the backend's error
 * envelope carries the code) renders the escalation copy — calm,
 * actionable, routing to the forgot-password flow whose link the page
 * already carries; NEVER masked as the generic wrong-password (the
 * P101 account_locked precedent: an actionable notice masked as
 * "invalid password" keeps the user failing). A plain 401 keeps the
 * normalized no-leak copy.
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginPage from "../page";
import { ApiError } from "@/lib/api-client";

const push = vi.fn();

// first call: the typed password_reset_required refusal; then the
// caller controls subsequent behaviour per-test
let behaviour: "forced" | "plain" | ((...args: unknown[]) => unknown);
const loginMock = vi.fn((...args: unknown[]) => {
  if (behaviour === "forced") {
    throw new ApiError(
      401,
      "Your email address appeared in a known data breach and a password reset is required before you can sign in.",
      undefined,
      "password_reset_required",
    );
  }
  if (behaviour === "plain") {
    throw new ApiError(401, "Invalid credentials", undefined, undefined);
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
  behaviour = "forced";
  window.history.replaceState(null, "", "/login/");
});

async function fillCredentials() {
  await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
  await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
}

async function submit() {
  fireEvent.submit(screen.getByRole("button", { name: /sign in/i }).closest("form")!);
}

describe("login forced-reset branch (P141/register-row-1)", () => {
  it("the typed refusal renders the escalation copy, not the generic wrong-password", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent(/data breach/i);
    expect(alert).toHaveTextContent(/password reset is required/i);
    // the account_locked doctrine: never masked as the generic copy
    expect(alert).not.toHaveTextContent(/Invalid email or password/i);
  });

  it("the page keeps its forgot-password affordance (the escalation's own route)", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    await screen.findByRole("alert");
    expect(screen.getByRole("link", { name: /forgot password/i })).toHaveAttribute(
      "href",
      "/forgot-password",
    );
  });

  it("a plain 401 keeps the no-leak copy (the regression pin)", async () => {
    behaviour = "plain";
    render(<LoginPage />);
    await fillCredentials();
    await submit();
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent(/Invalid email or password/i);
    expect(alert).not.toHaveTextContent(/data breach/i);
    await waitFor(() => {
      expect(push).not.toHaveBeenCalled();
    });
  });
});
