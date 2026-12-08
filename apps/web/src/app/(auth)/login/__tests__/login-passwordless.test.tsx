/**
 * P142 (the register's head) — the login page's PASSWORDLESS path.
 *
 * The "Sign in with a passkey" alternate submit: the email field is
 * shared, the password is bypassed — the begin POST carries ONLY the
 * email (the no-enumeration doctrine's synthesized options make the
 * decoy begins die client-side), the browser's assertion (mocked),
 * the finish POST, and the session lands through the same
 * ``completeLogin`` the plain login takes. The typed refusals
 * (``account_locked`` / ``password_reset_required``) render the
 * backend's actionable copy — never masked as a generic failure; the
 * API-less browser gets the honest copy BEFORE any POST.
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginPage from "../page";
import { ApiError } from "@/lib/api-client";

const { __mocks } = vi.hoisted(() => ({
  __mocks: {
    login: vi.fn(),
    completeLogin: vi.fn(),
    post: vi.fn(),
    available: vi.fn(),
    assertion: vi.fn(),
    push: vi.fn(),
  },
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    login: (...args: unknown[]) => __mocks.login(...args),
    completeLogin: (...args: unknown[]) => __mocks.completeLogin(...args),
    isAuthenticated: false,
    isLoading: false,
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push: __mocks.push,
    replace: vi.fn(),
    prefetch: vi.fn(),
  }),
  useSearchParams: () => new URLSearchParams(),
}));

vi.mock("@/lib/api-client", () => ({
  api: { post: (...args: unknown[]) => __mocks.post(...args) },
  ApiError: class ApiError extends Error {
    constructor(
      public status: number,
      message: string,
      errors?: Record<string, string[]>,
      public code?: string
    ) {
      super(message);
    }
  },
  endpoints: {
    auth: {
      login: "/api/v1/auth/login/",
      webauthnLoginBegin: "/api/v1/auth/webauthn/login/begin/",
      webauthnPasswordlessBegin: "/api/v1/auth/webauthn/passwordless/begin/",
      webauthnAssertionFinish: "/api/v1/auth/webauthn/assertion/finish/",
    },
  },
}));

vi.mock("@/lib/webauthn", () => ({
  webAuthnAvailable: () => __mocks.available(),
  parseAssertionOptions: (options: unknown) => options,
  getPasskeyAssertion: (...args: unknown[]) => __mocks.assertion(...args),
}));

beforeEach(() => {
  vi.clearAllMocks();
  __mocks.login.mockResolvedValue(undefined);
  __mocks.available.mockReturnValue(true);
  window.history.replaceState(null, "", "/login/");
});

async function fillEmailOnly() {
  await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
}

async function clickPasswordless() {
  const user = userEvent.setup();
  await user.click(await screen.findByTestId("passwordless-use"));
}

describe("the login page's passwordless path (P142, the register's head)", () => {
  it("the alternate submit renders beside the primary Sign In button", async () => {
    render(<LoginPage />);
    expect(
      screen.getByRole("button", { name: /use a passkey instead/i })
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /^sign in$/i })).toBeInTheDocument();
  });

  it("the flow: email only → passwordless begin → assertion → finish → the session lands", async () => {
    __mocks.post.mockImplementation((url: string) => {
      if (url.includes("passwordless/begin")) {
        return Promise.resolve({ public_key: { challenge: "challenge" } });
      }
      if (url.includes("assertion/finish")) {
        return Promise.resolve({
          user: { email: "demo@ledgersg.sg" },
          tokens: { access: "a", refresh: "r", access_expires: "e" },
        });
      }
      return Promise.resolve({});
    });
    __mocks.assertion.mockResolvedValueOnce({
      id: "cred",
      rawId: "cred",
      type: "public-key",
      response: {},
    });
    render(<LoginPage />);
    await fillEmailOnly();

    await clickPasswordless();

    await waitFor(() => {
      expect(__mocks.post).toHaveBeenCalledWith(
        "/api/v1/auth/webauthn/passwordless/begin/",
        { email: "demo@ledgersg.sg" }
      );
      expect(__mocks.assertion).toHaveBeenCalledTimes(1);
      expect(__mocks.post).toHaveBeenCalledWith(
        "/api/v1/auth/webauthn/assertion/finish/",
        expect.objectContaining({ id: "cred" })
      );
      expect(__mocks.completeLogin).toHaveBeenCalledWith(
        expect.objectContaining({
          tokens: expect.objectContaining({ access: "a" }),
        })
      );
    });
    expect(__mocks.push).toHaveBeenCalledWith("/dashboard");
    // the PASSWORD path never fired — the password field was never read
    expect(__mocks.login).not.toHaveBeenCalled();
  });

  it("the typed account_locked refusal renders the backend's actionable copy", async () => {
    __mocks.post.mockRejectedValueOnce(
      new ApiError(
        401,
        "Account locked. Try again in 9 minutes.",
        undefined,
        "account_locked"
      )
    );
    render(<LoginPage />);
    await fillEmailOnly();

    await clickPasswordless();

    expect(
      await screen.findByText(/account locked. try again in 9 minutes/i)
    ).toBeInTheDocument();
    expect(__mocks.completeLogin).not.toHaveBeenCalled();
    expect(__mocks.assertion).not.toHaveBeenCalled();
  });

  it("the API-less browser gets the honest copy BEFORE any POST", async () => {
    __mocks.available.mockReturnValue(false);
    render(<LoginPage />);
    await fillEmailOnly();

    await clickPasswordless();

    expect(
      await screen.findByText(/does not expose the web authentication api/i)
    ).toBeInTheDocument();
    expect(__mocks.post).not.toHaveBeenCalled();
  });

  it("the ceremony's generic failure renders the retry copy (never a crash)", async () => {
    __mocks.post.mockImplementation((url: string) => {
      if (url.includes("passwordless/begin")) {
        return Promise.resolve({ public_key: { challenge: "challenge" } });
      }
      return Promise.resolve({});
    });
    __mocks.assertion.mockRejectedValueOnce(
      new DOMException("The operation is not allowed.", "NotAllowedError")
    );
    render(<LoginPage />);
    await fillEmailOnly();

    await clickPasswordless();

    expect(
      await screen.findByText(/passkey sign-in failed/i)
    ).toBeInTheDocument();
    expect(__mocks.completeLogin).not.toHaveBeenCalled();
  });
});
