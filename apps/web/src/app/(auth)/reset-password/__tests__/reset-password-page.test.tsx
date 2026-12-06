import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import ResetPasswordPage from "../page";
import { ApiError } from "@/lib/api-client";

// P101/A14 — the password-reset confirm page: the emailed link's token
// flows from the query string to the confirm endpoint, the mismatch is
// caught client-side, and the typed token errors (expired / used /
// superseded) surface with the backend's own message.

const { postMock } = vi.hoisted(() => ({
  postMock: vi.fn().mockResolvedValue({
    message: "Password reset successfully",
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

const token = "single-use-token-0123456789abcdef";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), replace: vi.fn(), prefetch: vi.fn() }),
  useSearchParams: () => ({ get: (key: string) => (key === "token" ? token : null) }),
}));

beforeEach(() => {
  vi.clearAllMocks();
});

describe("ResetPasswordPage semantics", () => {
  it("renders its content inside a main landmark with one h1", () => {
    render(<ResetPasswordPage />);

    expect(screen.getByRole("main")).toBeInTheDocument();
    const h1s = screen.getAllByRole("heading", { level: 1 });
    expect(h1s).toHaveLength(1);
    expect(h1s[0]).toHaveTextContent(/LEDGERSG/);
  });

  it("labels both password fields", () => {
    render(<ResetPasswordPage />);

    expect(screen.getByLabelText("New password")).toBeInTheDocument();
    expect(screen.getByLabelText(/confirm new password/i)).toBeInTheDocument();
  });
});

describe("ResetPasswordPage flow", () => {
  it("posts the token + new password and shows the signed-out-everywhere copy", async () => {
    render(<ResetPasswordPage />);

    await userEvent.type(screen.getByLabelText("New password"), "New-Password-456");
    await userEvent.type(
      screen.getByLabelText(/confirm new password/i),
      "New-Password-456"
    );
    await userEvent.click(screen.getByRole("button", { name: /reset password/i }));

    await waitFor(() =>
      expect(postMock).toHaveBeenCalledWith(
        expect.stringContaining("/api/v1/auth/password-reset/confirm/"),
        { token, new_password: "New-Password-456" }
      )
    );
    expect(
      screen.getByText(/Every other session on the account was signed out/i)
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /sign in/i })).toHaveAttribute(
      "href",
      "/login"
    );
  });

  it("catches the password mismatch client-side (no request leaves)", async () => {
    render(<ResetPasswordPage />);

    await userEvent.type(screen.getByLabelText("New password"), "New-Password-456");
    await userEvent.type(
      screen.getByLabelText(/confirm new password/i),
      "Different-Password-789"
    );
    await userEvent.click(screen.getByRole("button", { name: /reset password/i }));

    expect(screen.getByRole("alert")).toHaveTextContent(/Passwords do not match/i);
    expect(postMock).not.toHaveBeenCalled();
  });

  it("surfaces the backend's typed token error with its own message", async () => {
    postMock.mockRejectedValueOnce(
      new ApiError(400, "This reset link has expired")
    );
    render(<ResetPasswordPage />);

    await userEvent.type(screen.getByLabelText("New password"), "New-Password-456");
    await userEvent.type(
      screen.getByLabelText(/confirm new password/i),
      "New-Password-456"
    );
    await userEvent.click(screen.getByRole("button", { name: /reset password/i }));

    await waitFor(() =>
      expect(screen.getByRole("alert")).toHaveTextContent(
        /This reset link has expired/i
      )
    );
  });
});
