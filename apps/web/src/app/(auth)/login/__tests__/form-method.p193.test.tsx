import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import LoginPage from "../page";
import { RegisterForm } from "../../register/register-form";
import { ResetPasswordForm } from "../../reset-password/reset-password-form";

// Mock auth provider (established pattern — see login-a11y.test.tsx)
vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    login: vi.fn().mockResolvedValue(undefined),
    register: vi.fn().mockResolvedValue(undefined),
    resetPassword: vi.fn().mockResolvedValue(undefined),
    isAuthenticated: false,
    isLoading: false,
    user: null,
    organisations: [],
    currentOrg: null,
    switchOrg: vi.fn(),
    logout: vi.fn(),
    refreshOrganisations: vi.fn(),
  }),
}));

// Mock next/navigation router
vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push: vi.fn(),
    replace: vi.fn(),
    prefetch: vi.fn(),
  }),
  useSearchParams: () => ({
    get: vi.fn().mockReturnValue(null),
  }),
}));

// P89: the register form's claim-invitation hook (inert without a token
// — the register-page test's own mock shape)
vi.mock("@/hooks/use-members", () => ({
  useClaimInvitation: vi.fn().mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
}));

beforeEach(() => {
  vi.clearAllMocks();
});

/**
 * P193 (report 2's H-01) — every credential-bearing form carries
 * method="post".
 *
 * The audit's live evidence: with JavaScript disabled, the real login
 * form submitted a GET carrying both email and password in the URL
 * (`/login/?email=…&password=…`) — a React `onSubmit` handler with no
 * HTML `method` attribute leaves native submission at the GET default,
 * so the credentials land in browser history, proxy/tunnel logs,
 * analytics and referrer-derived systems BEFORE hydration (or for
 * every no-JS user, forever).
 *
 * The fix: `method="post"` on every credential-bearing form — the
 * native fallback can never serialize the password into the URL. The
 * hydrated path is unchanged (the handler calls preventDefault); these
 * rows pin the attribute against regression for all three forms the
 * audit named.
 */
describe("credential forms never leak passwords into URLs (P193/H-01)", () => {
  it("the login form carries method=post", () => {
    render(<LoginPage />);

    const form = screen
      .getByRole("button", { name: /sign in/i })
      .closest("form");
    expect(form).not.toBeNull();
    expect(form?.getAttribute("method")).toBe("post");
  });

  it("the register form carries method=post", () => {
    render(<RegisterForm />);

    const form = screen
      .getByRole("button", { name: /create account|register|sign up/i })
      .closest("form");
    expect(form).not.toBeNull();
    expect(form?.getAttribute("method")).toBe("post");
  });

  it("the reset-password form carries method=post", () => {
    render(<ResetPasswordForm />);

    const form = screen
      .getByRole("button", { name: /reset|confirm|update/i })
      .closest("form");
    expect(form).not.toBeNull();
    expect(form?.getAttribute("method")).toBe("post");
  });
});
