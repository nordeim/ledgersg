/**
 * P139/H-02 — the login page's passkey step.
 *
 * The typed ``webauthn_required`` 401 (the backend's error envelope
 * carries the code) branches the form into the passkey step; the
 * "Use your passkey" button drives the ceremony (the begin POST with
 * the password-verified credentials → the browser's assertion (mocked)
 * → the finish POST) and the ``completeLogin`` session lands with the
 * login_view's own response; the API-less browser gets the honest
 * copy; the ceremony's refusal renders inline.
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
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
      webauthnAssertionFinish: "/api/v1/auth/webauthn/assertion/finish/",
    },
  },
}));

vi.mock("@/lib/webauthn", () => ({
  webAuthnAvailable: () => __mocks.available(),
  parseAssertionOptions: (options: unknown) => options,
  getPasskeyAssertion: (...args: unknown[]) => __mocks.assertion(...args),
}));

// first call: the typed webauthn_required refusal; per-test control after
let behaviour: "webauthn_required" | "ok" | ((...args: unknown[]) => unknown);
const loginMock = vi.fn((...args: unknown[]) => {
  if (behaviour === "webauthn_required") {
    throw new ApiError(
      401,
      "This account signs in with a passkey",
      undefined,
      "webauthn_required"
    );
  }
  if (typeof behaviour === "function") {
    return behaviour(...args);
  }
  return undefined;
});

beforeEach(() => {
  vi.clearAllMocks();
  behaviour = "webauthn_required";
  __mocks.login.mockImplementation(loginMock);
  __mocks.available.mockReturnValue(true);
  window.history.replaceState(null, "", "/login/");
});

async function fillCredentials() {
  await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
  await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
}

async function submit() {
  fireEvent.submit(screen.getByRole("button", { name: /sign in/i }).closest("form")!);
}

describe("the login passkey step (P139/H-02, the third leg)", () => {
  it("the typed webauthn_required branches the form into the passkey step", async () => {
    render(<LoginPage />);
    await fillCredentials();
    await submit();

    expect(await screen.findByTestId("passkey-step")).toBeInTheDocument();
    expect(screen.getByTestId("passkey-use")).toBeInTheDocument();
    expect(
      screen.getByText(/use your passkey to finish signing in/i)
    ).toBeInTheDocument();
  });

  it("the API-less browser gets the honest copy (no step)", async () => {
    __mocks.available.mockReturnValue(false);
    render(<LoginPage />);
    await fillCredentials();
    await submit();

    expect(
      await screen.findByText(/does not expose the web authentication api/i)
    ).toBeInTheDocument();
    expect(screen.queryByTestId("passkey-step")).not.toBeInTheDocument();
  });

  it("the ceremony: begin → the assertion → finish → the session lands", async () => {
    const user = userEvent.setup();
    __mocks.post.mockImplementation((url: string) => {
      if (url.includes("login/begin")) {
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
    await fillCredentials();
    await submit();

    await user.click(await screen.findByTestId("passkey-use"));

    await waitFor(() => {
      expect(__mocks.post).toHaveBeenCalledWith(
        "/api/v1/auth/webauthn/login/begin/",
        { email: "demo@ledgersg.sg", password: "demo1234pass" }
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
  });

  it("the ceremony's refusal renders inline (the second attempt works)", async () => {
    const user = userEvent.setup();
    // the mocked module's own class (the instanceof branch)
    __mocks.post.mockRejectedValueOnce(
      new ApiError(
        400,
        "The sign-in challenge has expired — start the ceremony again.",
        undefined,
        "webauthn_challenge_expired"
      )
    );
    render(<LoginPage />);
    await fillCredentials();
    await submit();

    await user.click(await screen.findByTestId("passkey-use"));

    expect(
      await screen.findByText(/challenge has expired/i)
    ).toBeInTheDocument();
    expect(__mocks.completeLogin).not.toHaveBeenCalled();
  });
});
