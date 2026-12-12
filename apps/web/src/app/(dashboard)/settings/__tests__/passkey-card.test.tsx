/**
 * P139/H-02 — the settings page's passkey card.
 *
 * The browser-credential console: the empty list + the Add affordance;
 * the add flow (begin's options JSON → the browser ceremony (mocked
 * navigator) → the finish POST → the list reloads); the typed refusal
 * renders inline; the removal requires the password re-auth (a stolen
 * access token alone cannot strip the factor) and its typed
 * invalid_credentials refusal; the Web Authentication API-less browser
 * gets the honest copy instead of a dead button.
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { PasskeyCard } from "../components/passkey-card";

const { __mocks, __ceremony } = vi.hoisted(() => ({
  __mocks: {
    get: vi.fn(),
    begin: vi.fn(),
    finish: vi.fn(),
    remove: vi.fn(),
    stepUp: vi.fn(),
  },
  __ceremony: {
    create: vi.fn(),
    available: vi.fn(),
    getAssertion: vi.fn(),
  },
}));

vi.mock("@/lib/api-client", () => ({
  api: {
    get: (...args: unknown[]) => __mocks.get(...args),
    post: (...args: unknown[]) => {
      const url = String(args[0]);
      if (url.includes("step-up")) {
        return __mocks.stepUp(...args);
      }
      if (url.includes("finish")) {
        return __mocks.finish(...args);
      }
      return __mocks.begin(...args);
    },
    delete: (...args: unknown[]) => __mocks.remove(...args),
  },
  ApiError: class ApiError extends Error {
    constructor(
      public status: number,
      message: string,
      public code?: string,
      public details?: Record<string, unknown>
    ) {
      super(message);
    }
  },
  endpoints: {
    auth: {
      webauthn: "/api/v1/auth/webauthn/",
      webauthnRegisterBegin: "/api/v1/auth/webauthn/register/begin/",
      webauthnRegisterFinish: "/api/v1/auth/webauthn/register/finish/",
      webauthnRemove: (id: string) => `/api/v1/auth/webauthn/${id}/`,
      mfaStepUp: "/api/v1/auth/mfa/step-up/",
    },
  },
}));

vi.mock("@/lib/webauthn", () => ({
  createPasskey: (...args: unknown[]) => __ceremony.create(...args),
  parseRegistrationOptions: (options: unknown) => options,
  webAuthnAvailable: () => __ceremony.available(),
  // P194 (audit 2's M-08): the StepUpPrompt's own ceremony pair
  getPasskeyAssertion: (...args: unknown[]) =>
    __ceremony.getAssertion(...args),
  parseAssertionOptions: (options: unknown) => options,
}));

const SAMPLE_ROW = {
  id: "ABCDEF1234567890",
  created_at: "2026-12-08T10:00:00Z",
  last_used_at: null,
  transports: ["internal"],
};

beforeEach(() => {
  vi.clearAllMocks();
  __mocks.get.mockResolvedValue({ credentials: [] });
  __ceremony.available.mockReturnValue(true);
});

/** P194 (M-08): the removal's typed 403, built from the MOCKED module's
 * ApiError (the card's catch reads `instanceof ApiError` — a plain Error
 * subclass would fall to the generic branch; the cast bridges the mocked
 * 3-arg shape to the real class the type-checker reads). */
function passkeyStepUpRefusal(): Promise<never> {
  return import("@/lib/api-client").then(({ ApiError }) => {
    throw new (ApiError as unknown as new (
      status: number,
      message: string,
      code?: string,
      details?: Record<string, unknown>
    ) => Error)(
      403,
      "A fresh verification is required.",
      "mfa_step_up_required",
      { factor: "webauthn", scope: "passkey_removal", ttl_seconds: 300 }
    );
  });
}

describe("the passkey card (P139/H-02, the third leg)", () => {
  it("renders the empty list with the add affordance", async () => {
    render(<PasskeyCard />);
    expect(await screen.findByTestId("passkey-empty")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /add passkey/i })
    ).toBeInTheDocument();
  });

  it("the add flow: begin → the browser ceremony → finish → the row lands", async () => {
    const user = userEvent.setup();
    __mocks.begin.mockResolvedValueOnce({
      public_key: { challenge: "challenge", rp: { id: "localhost" } },
    });
    __ceremony.create.mockResolvedValueOnce({
      id: "new-credential",
      rawId: "new-credential",
      type: "public-key",
      response: {},
    });
    __mocks.finish.mockResolvedValueOnce({});
    __mocks.get
      .mockResolvedValueOnce({ credentials: [] })
      .mockResolvedValueOnce({ credentials: [SAMPLE_ROW] });
    render(<PasskeyCard />);

    // P147 (F-02): the register re-auth — the password rides the begin
    // and the finish
    await user.type(
      await screen.findByLabelText(/password \(re-auth\)/i),
      "demo1234pass"
    );
    await user.click(await screen.findByRole("button", { name: /add passkey/i }));

    await waitFor(() => {
      expect(__mocks.begin).toHaveBeenCalledTimes(1);
      expect(__ceremony.create).toHaveBeenCalledTimes(1);
      expect(__mocks.finish).toHaveBeenCalledWith(
        "/api/v1/auth/webauthn/register/finish/",
        expect.objectContaining({ id: "new-credential" })
      );
    });
    expect(
      await screen.findByText(/passkey added — sign-in can now use it/i)
    ).toBeInTheDocument();
    expect(await screen.findByTestId("passkey-row")).toBeInTheDocument();
  });

  it("the add refusal renders inline (the typed envelope)", async () => {
    const user = userEvent.setup();
    __mocks.begin.mockRejectedValueOnce(
      new (class extends Error {
        code = "webauthn_challenge_expired";
      })("The sign-in challenge has expired — start the ceremony again.")
    );
    render(<PasskeyCard />);

    // P147 (F-02): the register re-auth — the password rides the begin
    // and the finish
    await user.type(
      await screen.findByLabelText(/password \(re-auth\)/i),
      "demo1234pass"
    );
    await user.click(await screen.findByRole("button", { name: /add passkey/i }));

    expect(
      await screen.findByText(/challenge has expired/i)
    ).toBeInTheDocument();
  });

  it("the removal requires the password re-auth", async () => {
    const user = userEvent.setup();
    __mocks.get.mockResolvedValue({ credentials: [SAMPLE_ROW] });
    render(<PasskeyCard />);

    await user.click(await screen.findByRole("button", { name: /remove/i }));

    // the dialog asks for the password before the delete fires
    expect(__mocks.remove).not.toHaveBeenCalled();
    await user.type(screen.getByLabelText(/password \(re-auth/i), "wrong-pass");
    await user.click(screen.getByTestId("passkey-remove-confirm"));

    await waitFor(() => {
      expect(__mocks.remove).toHaveBeenCalledWith(
        "/api/v1/auth/webauthn/ABCDEF1234567890/",
        { password: "wrong-pass" }
      );
    });
  });

  it("the removal's typed refusal renders inline", async () => {
    const user = userEvent.setup();
    __mocks.get.mockResolvedValue({ credentials: [SAMPLE_ROW] });
    __mocks.remove.mockRejectedValueOnce(
      new (class extends Error {
        code = "invalid_credentials";
      })("Invalid password — the password re-auth is required to remove a passkey.")
    );
    render(<PasskeyCard />);

    await user.click(await screen.findByRole("button", { name: /remove/i }));
    await user.type(screen.getByLabelText(/password \(re-auth/i), "wrong-pass");
    await user.click(screen.getByTestId("passkey-remove-confirm"));

    expect(
      await screen.findByText(/invalid password/i)
    ).toBeInTheDocument();
  });

  it("the Web Authentication API-less browser gets the honest copy", async () => {
    __ceremony.available.mockReturnValue(false);
    render(<PasskeyCard />);
    expect(
      await screen.findByText(/does not expose the web authentication api/i)
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: /add passkey/i })
    ).not.toBeInTheDocument();
  });

  // P194 (audit 2's M-08): the removal is step-up-gated — the typed 403
  // renders the shared prompt (the TOTP disarm's parity); the verified
  // re-fire runs the same {password} mutation
  it("P194: the removal's typed 403 renders the shared step-up prompt", async () => {
    const user = userEvent.setup();
    __mocks.get.mockResolvedValue({ credentials: [SAMPLE_ROW] });
    __mocks.remove.mockImplementationOnce(passkeyStepUpRefusal);
    render(<PasskeyCard />);

    await user.click(await screen.findByRole("button", { name: /remove/i }));
    await user.type(screen.getByLabelText(/password \(re-auth/i), "demo1234pass");
    await user.click(screen.getByTestId("passkey-remove-confirm"));

    // the typed 403 IS the disclosure — the shared prompt renders with
    // the passkey factor's own ceremony button
    expect(await screen.findByTestId("step-up-prompt")).toBeInTheDocument();
    expect(
      screen.getByTestId("step-up-passkey-verify")
    ).toBeInTheDocument();
  });

  it("P194: the verified step-up re-fire completes the removal", async () => {
    const user = userEvent.setup();
    __mocks.get.mockResolvedValue({ credentials: [SAMPLE_ROW] });
    __mocks.remove
      .mockImplementationOnce(passkeyStepUpRefusal)
      .mockResolvedValueOnce({});
    // the passkey ceremony's own pair: the assertion begin (the
    // step_up-kind challenge) → the browser assertion → the finish
    // (the window stamps) → the host re-fires the removal
    __mocks.begin.mockResolvedValue({ public_key: { challenge: "c" } });
    __ceremony.getAssertion.mockResolvedValueOnce({ id: "assert", response: {} });
    __mocks.finish.mockResolvedValue({});
    render(<PasskeyCard />);

    await user.click(await screen.findByRole("button", { name: /remove/i }));
    await user.type(screen.getByLabelText(/password \(re-auth/i), "demo1234pass");
    await user.click(screen.getByTestId("passkey-remove-confirm"));

    // the ceremony → the verify → the SAME {password} DELETE re-fires
    await user.click(await screen.findByTestId("step-up-passkey-verify"));
    expect(await screen.findByText(/passkey removed/i)).toBeInTheDocument();
    expect(__mocks.remove).toHaveBeenCalledTimes(2);
    expect(__mocks.remove).toHaveBeenLastCalledWith(
      "/api/v1/auth/webauthn/ABCDEF1234567890/",
      { password: "demo1234pass" }
    );
  });
});
