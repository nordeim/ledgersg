import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import RegisterPage from "../page";
import LoginPage from "../../login/page";
import { ApiError } from "@/lib/api-client";

// P10/H-2: the registration page — the login page's "Create account" link
// was href="#" (dead) while POST /api/v1/auth/register/ existed with zero
// consumers. A brand-new self-serve user could not enter the product.

const registerMock = vi.fn().mockResolvedValue(undefined);

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    register: registerMock,
    login: vi.fn().mockResolvedValue(undefined),
    isAuthenticated: false,
    isLoading: false,
  }),
}));

const pushMock = vi.fn();

vi.mock("@/hooks/use-members", () => ({
  // P89: the claim mutation (no invite token in these tests — inert)
  useClaimInvitation: vi.fn().mockReturnValue({
    mutateAsync: vi.fn(),
    isPending: false,
  }),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push: pushMock,
    replace: vi.fn(),
    prefetch: vi.fn(),
  }),
  // P89: the register form reads the invite link's ?email=&token= params
  // (the email-token claim journey — register-claim.test.tsx covers it)
  useSearchParams: () => ({
    get: () => null,
  }),
}));

beforeEach(() => {
  vi.clearAllMocks();
  // The org-less fresh-registration state (the P10/H-2 routing case).
  registerMock.mockResolvedValue([]);
});

describe("RegisterPage rendering", () => {
  it("renders its content inside a main landmark with one level-1 heading", () => {
    render(<RegisterPage />);

    expect(screen.getByRole("main")).toBeInTheDocument();
    const h1s = screen.getAllByRole("heading", { level: 1 });
    expect(h1s).toHaveLength(1);
    expect(h1s[0]).toHaveTextContent(/LEDGERSG/);
  });

  it("renders the register fields with the backend's 12-char password floor", () => {
    render(<RegisterPage />);

    expect(screen.getByLabelText(/full name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument();
    const password = screen.getByLabelText(/^password/i) as HTMLInputElement;
    expect(password.minLength).toBe(12);
    expect(screen.getByLabelText(/confirm password/i)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /create account/i })
    ).toBeInTheDocument();
  });

  it("links back to the login page", () => {
    render(<RegisterPage />);

    const back = screen.getByRole("link", { name: /sign in/i });
    expect(back).toHaveAttribute("href", "/login");
  });
});

describe("RegisterPage submit", () => {
  it("registers then answers the verify-then-sign-in copy (P197: no session, no auto-login)", async () => {
    const user = userEvent.setup();
    render(<RegisterPage />);

    await user.type(screen.getByLabelText(/full name/i), "Tan Ah Kow");
    await user.type(screen.getByLabelText(/email/i), "tan@example.sg");
    await user.type(screen.getByLabelText(/^password/i), "correct-horse-battery");
    await user.type(screen.getByLabelText(/confirm password/i), "correct-horse-battery");
    await user.click(screen.getByRole("button", { name: /create account/i }));

    await waitFor(() => {
      expect(registerMock).toHaveBeenCalledWith(
        "tan@example.sg",
        "correct-horse-battery",
        "Tan Ah Kow"
      );
    });
    // P197 (the verified-email gates): the register mints NO session —
    // the page answers the verify-then-sign-in panel (the emailed link
    // is the user's path; the routing happens AFTER the sign-in).
    expect(
      await screen.findByText(/we sent a verification link to/i)
    ).toBeInTheDocument();
    expect(
      screen.getByText(/follow it to verify your address, then sign in/i)
    ).toBeInTheDocument();
    expect(pushMock).not.toHaveBeenCalled();
  });

  it("blocks submit when the passwords do not match", async () => {
    const user = userEvent.setup();
    render(<RegisterPage />);

    await user.type(screen.getByLabelText(/full name/i), "Tan Ah Kow");
    await user.type(screen.getByLabelText(/email/i), "tan@example.sg");
    await user.type(screen.getByLabelText(/^password/i), "correct-horse-battery");
    await user.type(screen.getByLabelText(/confirm password/i), "different-password-x");
    await user.click(screen.getByRole("button", { name: /create account/i }));

    expect(registerMock).not.toHaveBeenCalled();
    expect(
      await screen.findByText(/passwords do not match/i)
    ).toBeInTheDocument();
  });

  it("surfaces the register's own error copy (audit 1's L-1: the register is the only call — no sign-in half)", async () => {
    // P197: the register→auto-login chain is RETIRED — the form's only
    // remote call is the register itself, so its error surfaces verbatim
    // (the taken-address case is INVISIBLE by design: the calm 201).
    registerMock.mockRejectedValueOnce(
      new ApiError(401, "Invalid email or password.")
    );
    const user = userEvent.setup();
    render(<RegisterPage />);

    await user.type(screen.getByLabelText(/full name/i), "Tan Ah Kow");
    await user.type(screen.getByLabelText(/email/i), "taken@example.sg");
    await user.type(screen.getByLabelText(/^password/i), "correct-horse-battery");
    await user.type(screen.getByLabelText(/confirm password/i), "correct-horse-battery");
    await user.click(screen.getByRole("button", { name: /create account/i }));

    expect(
      await screen.findByText(/invalid email or password/i)
    ).toBeInTheDocument();
    expect(pushMock).not.toHaveBeenCalled();
  });

  it("surfaces the backend error envelope's own message (the shape-layer 400)", async () => {
    registerMock.mockRejectedValueOnce(
      new ApiError(400, "The password is too common.")
    );
    const user = userEvent.setup();
    render(<RegisterPage />);

    await user.type(screen.getByLabelText(/full name/i), "Tan Ah Kow");
    await user.type(screen.getByLabelText(/email/i), "tan@example.sg");
    await user.type(screen.getByLabelText(/^password/i), "correct-horse-battery");
    await user.type(screen.getByLabelText(/confirm password/i), "correct-horse-battery");
    await user.click(screen.getByRole("button", { name: /create account/i }));

    expect(await screen.findByText(/the password is too common/i)).toBeInTheDocument();
    expect(pushMock).not.toHaveBeenCalled();
  });
});

describe("LoginPage link truth (P10/H-2, updated P101/A14)", () => {
  it("links Create account to the register route", () => {
    render(<LoginPage />);

    const create = screen.getByRole("link", { name: /create account/i });
    expect(create).toHaveAttribute("href", "/register");
  });

  it("renders the RESTORED Forgot password link (P101 shipped the reset flow)", () => {
    render(<LoginPage />);

    // The pin-share: P10/H-2 removed the link truthfully while no reset
    // endpoint existed; the P101 account-security batch ships the flow
    // (always-calm request + single-use confirm), so the link returns —
    // the same fixture's truthfulness intent, the new truth.
    const forgot = screen.getByRole("link", { name: /forgot password\?/i });
    expect(forgot).toHaveAttribute("href", "/forgot-password");
  });
});
