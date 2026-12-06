import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import ForgotPasswordPage from "../page";
import { ApiError } from "@/lib/api-client";

// P101/A14 — the password-reset request page: the always-calm flow (the
// same 200 for registered and unregistered emails) and the form's own
// semantics. The api.post call is mocked at the module boundary.

const { postMock } = vi.hoisted(() => ({
  postMock: vi.fn().mockResolvedValue({
    message: "If that email is registered, a password reset link has been sent",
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

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), replace: vi.fn(), prefetch: vi.fn() }),
  useSearchParams: () => ({ get: () => null }),
}));

beforeEach(() => {
  vi.clearAllMocks();
});

describe("ForgotPasswordPage semantics", () => {
  it("renders its content inside a main landmark with one h1", () => {
    render(<ForgotPasswordPage />);

    expect(screen.getByRole("main")).toBeInTheDocument();
    const h1s = screen.getAllByRole("heading", { level: 1 });
    expect(h1s).toHaveLength(1);
    expect(h1s[0]).toHaveTextContent(/LEDGERSG/);
  });

  it("shows the labelled email field", () => {
    render(<ForgotPasswordPage />);

    expect(screen.getByLabelText(/email/i)).toBeInTheDocument();
  });
});

describe("ForgotPasswordPage flow", () => {
  it("posts the email to the reset endpoint and shows the calm copy", async () => {
    render(<ForgotPasswordPage />);

    await userEvent.type(screen.getByLabelText(/email/i), "user@company.sg");
    await userEvent.click(screen.getByRole("button", { name: /send reset link/i }));

    await waitFor(() =>
      expect(postMock).toHaveBeenCalledWith(
        expect.stringContaining("/api/v1/auth/password-reset/"),
        { email: "user@company.sg" }
      )
    );
    // the calm copy — identical for a registered and an unregistered email
    expect(
      screen.getByText(/If that email is registered, a password reset link/i)
    ).toBeInTheDocument();
  });

  it("surfaces a 429 as the wait-and-retry message (no detail leak)", async () => {
    postMock.mockRejectedValueOnce(
      new ApiError(429, "Request was throttled")
    );
    render(<ForgotPasswordPage />);

    await userEvent.type(screen.getByLabelText(/email/i), "user@company.sg");
    await userEvent.click(screen.getByRole("button", { name: /send reset link/i }));

    await waitFor(() =>
      expect(screen.getByRole("alert")).toHaveTextContent(
        /Too many reset requests/i
      )
    );
  });

  it("surfaces a connection failure as the unable-to-connect message", async () => {
    postMock.mockRejectedValueOnce(new Error("network down"));
    render(<ForgotPasswordPage />);

    await userEvent.type(screen.getByLabelText(/email/i), "user@company.sg");
    await userEvent.click(screen.getByRole("button", { name: /send reset link/i }));

    await waitFor(() =>
      expect(screen.getByRole("alert")).toHaveTextContent(
        /Unable to connect to server/i
      )
    );
  });
});
