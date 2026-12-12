/**
 * P136/H-02 — the settings page's MFA card.
 *
 * The opt-in TOTP console: the disabled status + the begin button; the
 * enrollment envelope renders the secret + the provisioning URI (shown
 * ONCE); the confirm step passes the code; the recovery codes reveal
 * (ONCE, with the warning); the deactivation requires the password
 * re-auth (a stolen access token alone cannot strip the factor).
 */
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MfaCard } from "../components/mfa-card";

const { __mocks } = vi.hoisted(() => ({
  __mocks: {
    get: vi.fn(),
    begin: vi.fn(),
    confirm: vi.fn(),
    deactivate: vi.fn(),
  },
}));

vi.mock("@/lib/webauthn", () => ({
  getPasskeyAssertion: vi.fn(),
  parseAssertionOptions: vi.fn(),
}));

vi.mock("@/lib/api-client", () => ({
  api: {
    get: (...args: unknown[]) => __mocks.get(...args),
    post: (...args: unknown[]) => {
      const url = String(args[0]);
      if (url.includes("confirm")) {
        return __mocks.confirm(...args);
      }
      if (url.includes("deactivate")) {
        return __mocks.deactivate(...args);
      }
      return __mocks.begin(...args);
    },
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
      mfa: "/api/v1/auth/mfa/",
      mfaConfirm: "/api/v1/auth/mfa/confirm/",
      mfaDeactivate: "/api/v1/auth/mfa/deactivate/",
    },
  },
}));

beforeEach(() => {
  vi.clearAllMocks();
  __mocks.get.mockResolvedValue({ enabled: false, pending: false });
});

/** P190: the window-less rejection, built from the MOCKED module's
 * ApiError (the card's catch reads `instanceof ApiError` — a plain
 * Error subclass would fall to the generic branch). */
async function stepUpRefusal(): Promise<never> {
  const { ApiError } = await import("@/lib/api-client");
  throw new (ApiError as unknown as new (
    status: number,
    message: string,
    code?: string,
    details?: Record<string, unknown>
  ) => Error)(
    403,
    "A fresh verification is required to disable two-factor authentication.",
    "mfa_step_up_required",
    { scope: "mfa_deactivate", ttl_seconds: 300, factor: "totp" }
  );
}

describe("the MFA card (P136/H-02)", () => {
  it("renders the disabled status with the begin affordance", async () => {
    render(<MfaCard />);
    expect(
      await screen.findByText(/two-factor authentication is off/i)
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /enable two-factor/i })
    ).toBeInTheDocument();
  });

  it("the begin flow reveals the secret + the provisioning URI", async () => {
    __mocks.begin.mockResolvedValue({
      secret: "JBSWY3DPEHPK3PXPTESTSECRET1234",
      provisioning_uri:
        "otpauth://totp/LedgerSG:demo%40ledgersg.sg?secret=JBSWY3DPEHPK3PXPTESTSECRET1234&issuer=LedgerSG",
    });
    render(<MfaCard />);
    // P147 (F-02): the enroll re-auth — the password rides the begin
    await userEvent.type(
      await screen.findByLabelText(/password \(re-auth\)/i),
      "demo1234pass"
    );
    await userEvent.click(await screen.findByRole("button", { name: /enable two-factor/i }));
    expect(await screen.findByText(/JBSWY3DPEHPK3PXPTESTSECRET1234/)).toBeInTheDocument();
    expect(
      screen.getByText(/otpauth:\/\/totp\/LedgerSG:demo%40ledgersg.sg\?secret=JBSWY3DPEHPK3PXPTESTSECRET1234&issuer=LedgerSG/)
    ).toBeInTheDocument();
  });

  it("the confirm step passes the code and reveals the recovery set once", async () => {
    __mocks.begin.mockResolvedValue({
      secret: "JBSWY3DPEHPK3PXPTESTSECRET1234",
      provisioning_uri: "otpauth://totp/LedgerSG:x",
    });
    __mocks.confirm.mockResolvedValue({
      recovery_codes: ["aa11bb22cc", "dd33ee44ff"],
    });
    render(<MfaCard />);
    // P147 (F-02): the enroll re-auth — the password rides the begin
    await userEvent.type(
      await screen.findByLabelText(/password \(re-auth\)/i),
      "demo1234pass"
    );
    await userEvent.click(await screen.findByRole("button", { name: /enable two-factor/i }));
    await waitFor(() =>
      expect(screen.getByLabelText(/verification code/i)).toBeInTheDocument()
    );
    await userEvent.type(screen.getByLabelText(/verification code/i), "123456");
    await userEvent.click(screen.getByRole("button", { name: /confirm/i }));
    expect(
      await screen.findByText(/recovery codes are shown only once/i)
    ).toBeInTheDocument();
    expect(screen.getByText(/aa11bb22cc/)).toBeInTheDocument();
    expect(screen.getByText(/dd33ee44ff/)).toBeInTheDocument();
  });

  it("a wrong confirm code renders the typed inline error", async () => {
    __mocks.begin.mockResolvedValue({
      secret: "JBSWY3DPEHPK3PXPTESTSECRET1234",
      provisioning_uri: "otpauth://totp/LedgerSG:x",
    });
    __mocks.confirm.mockRejectedValue(
      Object.assign(new Error("Invalid two-factor code."), {
        status: 400,
        code: "invalid_totp", // P201: the unified TOTP refusal word
      })
    );
    render(<MfaCard />);
    // P147 (F-02): the enroll re-auth — the password rides the begin
    await userEvent.type(
      await screen.findByLabelText(/password \(re-auth\)/i),
      "demo1234pass"
    );
    await userEvent.click(await screen.findByRole("button", { name: /enable two-factor/i }));
    await waitFor(() =>
      expect(screen.getByLabelText(/verification code/i)).toBeInTheDocument()
    );
    await userEvent.type(screen.getByLabelText(/verification code/i), "000000");
    await userEvent.click(screen.getByRole("button", { name: /confirm/i }));
    expect(await screen.findByText(/invalid two-factor code/i)).toBeInTheDocument();
  });

  it("the enabled status offers the deactivate flow with the password re-auth", async () => {
    __mocks.get.mockResolvedValue({ enabled: true, pending: false });
    __mocks.deactivate.mockResolvedValue({ message: "disabled" });
    render(<MfaCard />);
    expect(
      await screen.findByText(/two-factor authentication is on/i)
    ).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /disable two-factor/i }));
    await waitFor(() =>
      expect(screen.getByLabelText(/password/i)).toBeInTheDocument()
    );
    await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
    await userEvent.click(screen.getByRole("button", { name: /confirm disable/i }));
    await waitFor(() => expect(__mocks.deactivate).toHaveBeenCalled());
    expect(
      __mocks.deactivate.mock.calls[0][1]
    ).toMatchObject({ password: "demo1234pass" });
  });

  it("a wrong deactivate password renders the typed inline error", async () => {
    __mocks.get.mockResolvedValue({ enabled: true, pending: false });
    __mocks.deactivate.mockRejectedValue(
      Object.assign(new Error("Invalid password."), {
        status: 400,
        code: "invalid_credentials",
      })
    );
    render(<MfaCard />);
    await screen.findByText(/two-factor authentication is on/i);
    await userEvent.click(screen.getByRole("button", { name: /disable two-factor/i }));
    await waitFor(() =>
      expect(screen.getByLabelText(/password/i)).toBeInTheDocument()
    );
    await userEvent.type(screen.getByLabelText(/password/i), "wrong");
    await userEvent.click(screen.getByRole("button", { name: /confirm disable/i }));
    expect(await screen.findByText(/invalid password/i)).toBeInTheDocument();
  });

  // P190 (audit 1's AUD-08): the disable seam joins the step-up-gated
  // family — the window-less refusal renders the shared ceremony, and
  // the verified re-fire re-posts the same mutation.
  it("a window-less disable renders the step-up prompt (the 403 branch)", async () => {
    __mocks.get.mockResolvedValue({ enabled: true, pending: false });
    __mocks.deactivate.mockImplementation(stepUpRefusal);
    render(<MfaCard />);
    await screen.findByText(/two-factor authentication is on/i);
    await userEvent.click(screen.getByRole("button", { name: /disable two-factor/i }));
    await userEvent.type(await screen.findByLabelText(/password/i), "demo1234pass");
    await userEvent.click(screen.getByRole("button", { name: /confirm disable/i }));
    // the 403 branch: the ceremony renders (the shared prompt), not the
    // generic error text
    expect(
      await screen.findByTestId("step-up-prompt")
    ).toBeInTheDocument();
  });

  it("the verified ceremony re-fires the disable mutation unchanged", async () => {
    __mocks.get.mockResolvedValue({ enabled: true, pending: false });
    const calls: unknown[][] = [];
    __mocks.deactivate.mockImplementationOnce((...args: unknown[]) => {
      calls.push(args);
      return stepUpRefusal();
    }).mockImplementationOnce((...args: unknown[]) => {
      calls.push(args);
      return Promise.resolve({ message: "disabled" });
    });
    render(<MfaCard />);
    await screen.findByText(/two-factor authentication is on/i);
    await userEvent.click(screen.getByRole("button", { name: /disable two-factor/i }));
    await userEvent.type(await screen.findByLabelText(/password/i), "demo1234pass");
    await userEvent.click(screen.getByRole("button", { name: /confirm disable/i }));
    await screen.findByTestId("step-up-prompt");
    // the ceremony: type the code + verify (the window opens)
    await userEvent.type(screen.getByTestId("step-up-code"), "123456");
    await userEvent.click(screen.getByTestId("step-up-verify"));
    // the re-fire: the same {password} mutation posts again
    await waitFor(() => expect(calls.length).toBe(2));
    expect(calls[1][1]).toMatchObject({ password: "demo1234pass" });
    // the disabled MESSAGE (the status line may render its own copy)
    expect(
      await screen.findByText(/sign-in no longer asks for a code/i)
    ).toBeInTheDocument();
  });

  it("the cancel path closes the ceremony without a re-fire", async () => {
    __mocks.get.mockResolvedValue({ enabled: true, pending: false });
    __mocks.deactivate.mockImplementation(stepUpRefusal);
    render(<MfaCard />);
    await screen.findByText(/two-factor authentication is on/i);
    await userEvent.click(screen.getByRole("button", { name: /disable two-factor/i }));
    await userEvent.type(await screen.findByLabelText(/password/i), "demo1234pass");
    await userEvent.click(screen.getByRole("button", { name: /confirm disable/i }));
    await screen.findByTestId("step-up-prompt");
    await userEvent.click(screen.getByTestId("step-up-cancel"));
    await waitFor(() =>
      expect(
        screen.queryByTestId("step-up-prompt")
      ).not.toBeInTheDocument()
    );
    expect(__mocks.deactivate).toHaveBeenCalledTimes(1);
  });
});
