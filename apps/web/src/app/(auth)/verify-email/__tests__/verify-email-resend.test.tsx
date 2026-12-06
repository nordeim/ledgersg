import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import VerifyEmailPage from "../page";
import { ApiError } from "@/lib/api-client";

/**
 * P104/C — the re-send surface on the verification landing page: the
 * failed state's false affordance ("request one from your profile" —
 * the profile has no such control) is retired for the honest inline
 * form. The calm contract is the feature under test: the identical
 * 200 copy renders whether or not the address is registered — no
 * registered/unregistered distinction leaks in ANY state (success,
 * typed error, network error).
 */

const { postMock } = vi.hoisted(() => ({
  postMock: vi.fn(),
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
  useSearchParams: () => ({ get: (key: string) => (key === "token" ? "dead-token-123456" : null) }),
}));

const CALM_COPY =
  "If that email is registered and unverified, a verification link has been sent";

beforeEach(() => {
  vi.clearAllMocks();
  // the confirm POST fails on landing (a dead/expired link) so the page
  // lands in the failed state the re-send form lives on
  postMock.mockRejectedValueOnce(
    new ApiError(400, "This verification link has expired")
  );
});

async function landOnFailedState() {
  render(<VerifyEmailPage />);
  await waitFor(() =>
    expect(screen.getByRole("alert")).toHaveTextContent(
      /This verification link has expired/i
    )
  );
}

describe("the verify-email re-send surface (P104/C)", () => {
  it("renders the re-send form on the failed state (no false profile affordance)", async () => {
    await landOnFailedState();

    expect(screen.getByLabelText(/need a fresh link/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /re-send verification link/i })).toBeInTheDocument();
    // the false affordance is RETIRED — the copy no longer claims a
    // profile-side control that does not exist
    expect(
      screen.queryByText(/request one from your profile/i)
    ).not.toBeInTheDocument();
  });

  it("the disabled state: an empty email keeps the button inert", async () => {
    await landOnFailedState();

    const button = screen.getByRole("button", {
      name: /re-send verification link/i,
    });
    expect(button).toBeDisabled();
    expect(screen.getByLabelText(/need a fresh link/i)).toBeInTheDocument();
  });

  it("submits the email to the re-send endpoint and renders the calm copy verbatim", async () => {
    await landOnFailedState();
    postMock.mockResolvedValueOnce({ message: CALM_COPY });

    fireEvent.change(screen.getByLabelText(/need a fresh link/i), {
      target: { value: "member@company.sg" },
    });
    fireEvent.click(screen.getByRole("button", { name: /re-send verification link/i }));

    await waitFor(() =>
      expect(postMock).toHaveBeenCalledWith(
        expect.stringContaining("/api/v1/auth/verify-email/"),
        { email: "member@company.sg" }
      )
    );
    await waitFor(() =>
      expect(screen.getByTestId("resend-sent")).toHaveTextContent(CALM_COPY)
    );
  });

  it("a typed ApiError renders the backend's message without a registered/unregistered distinction", async () => {
    await landOnFailedState();
    postMock.mockRejectedValueOnce(
      new ApiError(429, "Too many verification emails requested from this network")
    );

    fireEvent.change(screen.getByLabelText(/need a fresh link/i), {
      target: { value: "stranger@example.com" },
    });
    fireEvent.click(screen.getByRole("button", { name: /re-send verification link/i }));

    await waitFor(() =>
      expect(screen.getByTestId("resend-error")).toHaveTextContent(
        /Too many verification emails requested/i
      )
    );
    // the calm shape: NO copy admits whether the address was found
    expect(screen.queryByText(/registered and unverified/i)).not.toBeInTheDocument();
  });

  it("a network error renders the connection copy (the same calm class)", async () => {
    await landOnFailedState();
    postMock.mockRejectedValueOnce(new Error("fetch failed"));

    fireEvent.change(screen.getByLabelText(/need a fresh link/i), {
      target: { value: "member@company.sg" },
    });
    fireEvent.click(screen.getByRole("button", { name: /re-send verification link/i }));

    await waitFor(() =>
      expect(screen.getByTestId("resend-error")).toHaveTextContent(
        /Unable to connect to server/i
      )
    );
  });
});
