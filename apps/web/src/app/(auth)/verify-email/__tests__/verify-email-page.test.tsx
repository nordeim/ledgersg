import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import VerifyEmailPage from "../page";
import { ApiError } from "@/lib/api-client";

// P101/A14 — the email-verification landing page: the emailed link's
// token confirms ON landing (the link IS the user's action); the typed
// failures (expired / used / superseded) surface with the backend's
// message; an incomplete link says so plainly.

const { postMock } = vi.hoisted(() => ({
  postMock: vi.fn().mockResolvedValue({
    message: "Email verified successfully",
    email: "user@company.sg",
  }),
}));

vi.mock("@/lib/api-client", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api-client")>();
  return {
    ...actual,
    api: { ...actual.api, post: postMock },
    endpoints: actual.endpoints,
  };
});

const token = "verification-token-0123456789abcdef";
let withToken = true;

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), replace: vi.fn(), prefetch: vi.fn() }),
  useSearchParams: () => ({ get: (key: string) => (key === "token" && withToken ? token : null) }),
}));

beforeEach(() => {
  vi.clearAllMocks();
  withToken = true;
});

describe("VerifyEmailPage flow", () => {
  it("confirms the token on landing and renders the verified state", async () => {
    render(<VerifyEmailPage />);

    await waitFor(() =>
      expect(postMock).toHaveBeenCalledWith(
        expect.stringContaining("/api/v1/auth/verify-email/confirm/"),
        { token }
      )
    );
    await waitFor(() =>
      expect(screen.getByText(/Your email address is confirmed/i)).toBeInTheDocument()
    );
    expect(screen.getByRole("link", { name: /sign in/i })).toHaveAttribute(
      "href",
      "/login"
    );
  });

  it("surfaces a typed failure (expired) with the backend's message", async () => {
    postMock.mockRejectedValueOnce(
      new ApiError(400, "This verification link has expired")
    );
    render(<VerifyEmailPage />);

    await waitFor(() =>
      expect(screen.getByRole("alert")).toHaveTextContent(
        /This verification link has expired/i
      )
    );
  });

  it("names the incomplete-link case plainly without a request", async () => {
    withToken = false;
    render(<VerifyEmailPage />);

    await waitFor(() =>
      expect(screen.getByRole("alert")).toHaveTextContent(
        /This verification link is incomplete/i
      )
    );
    expect(postMock).not.toHaveBeenCalled();
  });
});
