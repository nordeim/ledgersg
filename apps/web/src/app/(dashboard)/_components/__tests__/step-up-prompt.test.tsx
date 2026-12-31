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
import { render, screen, waitFor, within } from "@testing-library/react";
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
  endpoints: {
    auth: {
      mfaStepUp: "/api/v1/auth/mfa/step-up/",
      webauthnAssertionBegin: "/api/v1/auth/webauthn/assertion/begin/",
      webauthnAssertionFinish: "/api/v1/auth/webauthn/assertion/finish/",
    },
  },
}));

const assertionMock = vi.fn();

vi.mock("@/lib/webauthn", () => ({
  parseAssertionOptions: (options: unknown) => options,
  getPasskeyAssertion: (...args: unknown[]) => assertionMock(...args),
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

  it("P336/E1 (WEB I-3): a lane-specific testId names THIS lane's prompt; the generic root id yields", () => {
    // Three scope="filing" prompts share this component (file, extend the
    // F7 deadline, request an F7) under ONE root id — a test could not
    // tell which lane's prompt was open. A lane passes its own id: the
    // generic id is REPLACED on that instance (one data-testid per
    // element), while the inner controls keep theirs — a query scoped to
    // the lane's root still reaches them.
    const { unmount } = render(
      <StepUpPrompt
        scope="filing"
        testId="f7-request-step-up-prompt"
        onVerified={vi.fn()}
        onCancel={vi.fn()}
      />
    );
    expect(screen.getByTestId("f7-request-step-up-prompt")).toBeInTheDocument();
    expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
    expect(
      within(screen.getByTestId("f7-request-step-up-prompt")).getByTestId("step-up-code")
    ).toBeInTheDocument();

    // the default is unchanged — every lane that passes no id keeps the
    // generic root (the e2e and vitest contracts of the other lanes)
    unmount();
    render(<StepUpPrompt scope="filing" onVerified={vi.fn()} onCancel={vi.fn()} />);
    expect(screen.getByTestId("step-up-prompt")).toBeInTheDocument();
    expect(screen.queryByTestId("f7-request-step-up-prompt")).not.toBeInTheDocument();
  });

  it("verify posts the code and fires onVerified", async () => {
    const onVerified = vi.fn();
    postMock.mockResolvedValueOnce({ step_up_expires_at: "2026-12-08T12:00:00Z" });
    const user = userEvent.setup();
    render(<StepUpPrompt scope="filing" onVerified={onVerified} onCancel={vi.fn()} />);

    await user.type(screen.getByTestId("step-up-code"), "123456");
    await user.click(screen.getByTestId("step-up-verify"));

    await waitFor(() => {
      // P202 (the R5-I2 stamp): the scope rides the POST — the crown
      // jewels demand a window stamped for themselves.
      expect(postMock).toHaveBeenCalledWith("/api/v1/auth/mfa/step-up/", {
        totp_code: "123456",
        scope: "filing",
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

describe("StepUpPrompt's webauthn mode (P139/H-02, the third leg)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("the webauthn factor renders the passkey copy (no code input)", () => {
    render(
      <StepUpPrompt
        scope="payments"
        factor="webauthn"
        onVerified={vi.fn()}
        onCancel={vi.fn()}
      />
    );
    expect(screen.getByTestId("step-up-passkey-verify")).toBeInTheDocument();
    expect(screen.getByText(/use your passkey — verification/i)).toBeInTheDocument();
    expect(screen.queryByTestId("step-up-code")).not.toBeInTheDocument();
  });

  it("the passkey ceremony: begin → assertion → finish → onVerified", async () => {
    const onVerified = vi.fn();
    const user = userEvent.setup();
    postMock.mockImplementation((url: string) => {
      if (url.includes("assertion/begin")) {
        return Promise.resolve({ public_key: { challenge: "challenge" } });
      }
      return Promise.resolve({ step_up_expires_at: "soon" });
    });
    assertionMock.mockResolvedValueOnce({
      id: "cred",
      rawId: "cred",
      type: "public-key",
      response: {},
    });
    render(
      <StepUpPrompt
        scope="filing"
        factor="webauthn"
        onVerified={onVerified}
        onCancel={vi.fn()}
      />
    );

    await user.click(screen.getByTestId("step-up-passkey-verify"));

    await waitFor(() => {
      expect(postMock).toHaveBeenCalledWith(
        "/api/v1/auth/webauthn/assertion/begin/"
      );
      expect(assertionMock).toHaveBeenCalledTimes(1);
      // P202 (the R5-I2 stamp): the scope rides the finish POST too
      // — the crown jewels demand their own stamped window.
      expect(postMock).toHaveBeenCalledWith(
        "/api/v1/auth/webauthn/assertion/finish/",
        expect.objectContaining({ id: "cred", scope: "filing" })
      );
    });
    expect(onVerified).toHaveBeenCalledTimes(1);
  });

  it("the ceremony's refusal renders inline", async () => {
    const user = userEvent.setup();
    postMock.mockRejectedValueOnce(
      new (class extends Error {
        code = "webauthn_challenge_expired";
      })("The sign-in challenge has expired — start the ceremony again.")
    );
    render(
      <StepUpPrompt
        scope="exports"
        factor="webauthn"
        onVerified={vi.fn()}
        onCancel={vi.fn()}
      />
    );

    await user.click(screen.getByTestId("step-up-passkey-verify"));

    expect(await screen.findByText(/challenge has expired/i)).toBeInTheDocument();
  });

  it("P178/F-7: the sid-less refusal's re-login remedy renders inline", async () => {
    // the typed 400 step_up_sid_missing (the F-7 closure: the passkey
    // step-up finish mirrors the TOTP arm — a sid-less token is
    // refused, never a 200 with a window the gate cannot honor). The
    // prompt's inline step-up-error surface carries the backend's own
    // message (the refusalMessage seam — the re-login remedy is the
    // copy the operator needs)
    const user = userEvent.setup();
    postMock.mockRejectedValueOnce(
      new (class extends Error {
        code = "step_up_sid_missing";
      })(
        "This session's token carries no sid claim — re-login to mint the session lineage, then step up (the step-up window is bound to the session, never the user)."
      )
    );
    render(
      <StepUpPrompt
        scope="payments"
        factor="webauthn"
        onVerified={vi.fn()}
        onCancel={vi.fn()}
      />
    );

    await user.click(screen.getByTestId("step-up-passkey-verify"));

    expect(await screen.findByText(/re-login to mint the session lineage/i)).toBeInTheDocument();
    expect(screen.getByTestId("step-up-error")).toBeInTheDocument();
  });

  it("the totp default is unchanged (the P137 surface holds)", () => {
    render(<StepUpPrompt scope="exports" onVerified={vi.fn()} onCancel={vi.fn()} />);
    expect(screen.getByTestId("step-up-code")).toBeInTheDocument();
    expect(screen.queryByTestId("step-up-passkey-verify")).not.toBeInTheDocument();
  });
});
