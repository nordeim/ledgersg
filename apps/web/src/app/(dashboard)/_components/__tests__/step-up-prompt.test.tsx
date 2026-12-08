/**
 * P137/H-02 (the second leg) — the shared step-up prompt component.
 *
 * The typed-403 surface: rendered by the sensitive flows when the
 * backend answers ``mfa_step_up_required`` (the refusal IS the
 * disclosure — the body carries the TTL + the scope). The prompt
 * renders the scope-named copy, the 6-digit input, the Verify button
 * (POST /auth/mfa/step-up/ → onVerified → the host re-fires its
 * mutation), and the Cancel; the ``invalid_totp`` refusal renders
 * inline (the refusalMessage seam).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { StepUpPrompt } from "../step-up-prompt";
import { ApiError } from "@/lib/api-client";

const postMock = vi.fn();

vi.mock("@/lib/api-client", () => ({
  api: { post: (...args: unknown[]) => postMock(...args) },
  ApiError: class extends Error {
    constructor(
      public status: number,
      message: string,
      public errors?: Record<string, string[]>,
      public code?: string
    ) {
      super(message);
    }
  },
  endpoints: { auth: { mfaStepUp: "/api/v1/auth/mfa/step-up/" } },
}));

describe("StepUpPrompt (P137/H-02, the second leg)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders the scope-named copy from a typed-403-shaped state", () => {
    render(<StepUpPrompt scope="payments" onVerified={vi.fn()} onCancel={vi.fn()} />);

    expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    expect(screen.getByText(/payments action needs a fresh/i)).toBeInTheDocument();
    expect(screen.getByText(/5-minute window/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/two-factor code/i)).toBeInTheDocument();
  });

  it("verify posts the code and fires onVerified", async () => {
    const onVerified = vi.fn();
    postMock.mockResolvedValueOnce({ step_up_expires_at: "2026-12-08T12:00:00Z" });
    const user = userEvent.setup();
    render(<StepUpPrompt scope="filing" onVerified={onVerified} onCancel={vi.fn()} />);

    await user.type(screen.getByTestId("step-up-code"), "123456");
    await user.click(screen.getByTestId("step-up-verify"));

    await waitFor(() => {
      expect(postMock).toHaveBeenCalledWith("/api/v1/auth/mfa/step-up/", {
        totp_code: "123456",
      });
    });
    expect(onVerified).toHaveBeenCalledTimes(1);
  });

  it("a wrong-length code is refused inline (never posted)", async () => {
    postMock.mockClear();
    const user = userEvent.setup();
    render(<StepUpPrompt scope="exports" onVerified={vi.fn()} onCancel={vi.fn()} />);

    await user.type(screen.getByTestId("step-up-code"), "12345");
    await user.click(screen.getByTestId("step-up-verify"));

    expect(postMock).not.toHaveBeenCalled();
    expect(screen.getByTestId("step-up-error")).toHaveTextContent(/6-digit code/i);
  });

  it("the invalid_totp refusal renders inline (the refusalMessage seam)", async () => {
    postMock.mockRejectedValueOnce(
      new ApiError(400, "Invalid two-factor code.", undefined, "invalid_totp")
    );
    const user = userEvent.setup();
    render(<StepUpPrompt scope="role_grants" onVerified={vi.fn()} onCancel={vi.fn()} />);

    await user.type(screen.getByTestId("step-up-code"), "654321");
    await user.click(screen.getByTestId("step-up-verify"));

    await waitFor(() => {
      expect(screen.getByTestId("step-up-error")).toHaveTextContent(
        /Invalid two-factor code/i
      );
    });
  });

  it("a technical failure keeps the honest generic fallback", async () => {
    postMock.mockRejectedValueOnce(new Error("Network is down"));
    const user = userEvent.setup();
    render(<StepUpPrompt scope="payments" onVerified={vi.fn()} onCancel={vi.fn()} />);

    await user.type(screen.getByTestId("step-up-code"), "111111");
    await user.click(screen.getByTestId("step-up-verify"));

    await waitFor(() => {
      expect(screen.getByTestId("step-up-error")).toHaveTextContent(
        /verification request failed/i
      );
    });
  });

  it("cancel dismisses (the caller clears its state)", async () => {
    const onCancel = vi.fn();
    const user = userEvent.setup();
    render(<StepUpPrompt scope="filing" onVerified={vi.fn()} onCancel={onCancel} />);

    await user.click(screen.getByTestId("step-up-cancel"));
    expect(onCancel).toHaveBeenCalledTimes(1);
  });

  it("Enter submits the code (the one-time-code field's keyboard path)", async () => {
    const onVerified = vi.fn();
    postMock.mockResolvedValueOnce({});
    const user = userEvent.setup();
    render(<StepUpPrompt scope="payments" onVerified={onVerified} onCancel={vi.fn()} />);

    const field = screen.getByTestId("step-up-code");
    await user.click(field);
    await user.keyboard("999999");
    await user.keyboard("{Enter}");

    await waitFor(() => expect(onVerified).toHaveBeenCalledTimes(1));
  });
});
