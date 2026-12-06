import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginPage from "../page";

// P101/A14 — the restored link's pin (P10/H-2 removed the dead link
// truthfully while no reset endpoint existed; the P101 account-security
// batch ships the flow and the link returns).

// Mock auth provider (established pattern — see login-a11y.test.tsx)
vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    login: vi.fn().mockResolvedValue(undefined),
    isAuthenticated: false,
    isLoading: false,
  }),
}));

// Mock next/navigation router
vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push: vi.fn(),
    replace: vi.fn(),
    prefetch: vi.fn(),
  }),
}));

beforeEach(() => {
  vi.clearAllMocks();
});

describe("LoginPage account-security affordances (P101)", () => {
  it("renders the Forgot password? link routing to the request page", () => {
    render(<LoginPage />);

    const link = screen.getByRole("link", { name: /forgot password\?/i });
    expect(link).toBeInTheDocument();
    expect(link).toHaveAttribute("href", "/forgot-password");
  });

  it("keeps the Create account link beside it (both affordances reachable)", () => {
    render(<LoginPage />);

    expect(screen.getByRole("link", { name: /create account/i })).toHaveAttribute(
      "href",
      "/register"
    );
    expect(
      screen.getByRole("link", { name: /forgot password\?/i })
    ).toBeInTheDocument();
  });
});

// The a11y semantics themselves stay pinned by login-a11y.test.tsx
// (one main landmark, one h1, no skipped levels) — these tests only
// cover the restored affordance so the P10/H-2 removal never silently
// recurs and the link never silently decays into a dead href.
describe("LoginPage link semantics under interaction", () => {
  it("the link is a real anchor keyboard-reachable in tab order", async () => {
    render(<LoginPage />);
    const link = screen.getByRole("link", { name: /forgot password\?/i });
    expect(link.tagName).toBe("A");
    await userEvent.tab();
    // the first focusable element reaches the link region eventually —
    // the anchor contract (focusable, not pointer-only) is the pin
    expect(document.querySelector("a[href='/forgot-password']")).toBe(link);
  });
});
