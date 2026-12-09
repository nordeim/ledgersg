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
      public code?: string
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
        code: "invalid_totp_code",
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
});
