/**
 * P337 — the recovery-code REGENERATION's web half (the audit reports'
 * L-02, the backend seam P336/C6 landed).
 *
 * The backend contract (apps/backend/apps/core/views/auth.py,
 * ``mfa_regenerate_recovery_codes_view``):
 *   POST /api/v1/auth/mfa/regenerate-recovery-codes/  (no body)
 *   → 200 {"recovery_codes": ["<32-hex>" × 8], "remaining": 8}
 *   → 403 {"error": {"code": "mfa_step_up_required", "details": {"scope":
 *        "recovery_codes", "ttl_seconds": 300, "factor": "totp"|"webauthn"}}}
 *        without a fresh ``recovery_codes``-scope step-up window
 *   → 429 {"error": {"code": "rate_limit_exceeded", …}} past the
 *        per-user budget (5/minute in the base settings)
 * and the status surface carries the standing count:
 *   GET /api/v1/auth/mfa/ → {"enabled", "pending", "recovery_codes_remaining"}
 *
 * The lane mirrors the reports page's F7 request lane (P336/E1): the
 * mutation fires first, the typed 403 renders the SHARED StepUpPrompt
 * with the refusal's own copy as the note and a lane-specific test id,
 * Verify re-fires the SAME bodyless mutation, a second 403 re-opens the
 * prompt with the backend's remedy copy, and the typed 403 never reaches
 * the generic error line (the card has no toast layer — the prompt IS the
 * feedback, the P174/P177 doctrine). The fresh codes are shown ONCE in a
 * labelled, focused region with Copy all / Download, and the remaining
 * figure refreshes from the status surface.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { act, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MfaCard } from "../components/mfa-card";
import { api, ApiError, endpoints } from "@/lib/api-client";

// the real StepUpPrompt imports the webauthn helpers at module load —
// the passkey ceremony itself is never run here (the sibling mfa-card
// test's stub)
vi.mock("@/lib/webauthn", () => ({
  getPasskeyAssertion: vi.fn(),
  parseAssertionOptions: vi.fn(),
}));

/** The mint's own shape: eight 32-hex codes (``secrets.token_hex(16)``). */
const NEW_CODES = [
  "0a1b2c3d4e5f60718293a4b5c6d7e8f9",
  "1b2c3d4e5f60718293a4b5c6d7e8f90a",
  "2c3d4e5f60718293a4b5c6d7e8f90a1b",
  "3d4e5f60718293a4b5c6d7e8f90a1b2c",
  "4e5f60718293a4b5c6d7e8f90a1b2c3d",
  "5f60718293a4b5c6d7e8f90a1b2c3d4e",
  "60718293a4b5c6d7e8f90a1b2c3d4e5f",
  "718293a4b5c6d7e8f90a1b2c3d4e5f60",
];

const REGENERATE_URL = "/api/v1/auth/mfa/regenerate-recovery-codes/";
const STEP_UP_URL = "/api/v1/auth/mfa/step-up/";

/** The typed 403 — the refusal IS the disclosure (details carry the
 * scope + the TTL + the factor). */
function stepUpRefusal(
  message = "This action needs a fresh two-factor code — verify with an authenticator code.",
  factor: "totp" | "webauthn" = "totp"
): ApiError {
  return new ApiError(403, message, undefined, "mfa_step_up_required", {
    ttl_seconds: 300,
    scope: "recovery_codes",
    factor,
  });
}

/** The rate-limit envelope common/exceptions.rate_limit_exceeded_view
 * renders (status 429). */
const RATE_LIMIT_429 = new ApiError(
  429,
  "Rate limit exceeded. Please try again later.",
  undefined,
  "rate_limit_exceeded",
  { retry_after: 60 }
);

/** The typed wrong-code refusal the step-up view answers. */
const INVALID_TOTP = new ApiError(
  400,
  "Invalid two-factor code.",
  undefined,
  "invalid_totp"
);

const ENABLED_STATUS = {
  enabled: true,
  pending: false,
  recovery_codes_remaining: 3,
};

const FRESH_STATUS = { ...ENABLED_STATUS, recovery_codes_remaining: 8 };

let getSpy: ReturnType<typeof vi.spyOn>;
let postSpy: ReturnType<typeof vi.spyOn>;

/** Route the POSTs by URL. The regeneration's outcomes are an ORDERED
 * queue — one entry per POST, by position — so a row states exactly
 * what the first fire and the verified re-fire each answer; anything
 * beyond the queue (or any other URL) is a test bug and fails loudly. */
function mockPost(
  regenerate: Array<() => Promise<unknown>>,
  stepUp: () => Promise<unknown> = () =>
    Promise.resolve({ step_up_expires_at: "x" })
): void {
  const queue = [...regenerate];
  postSpy.mockImplementation(((endpoint: string) => {
    if (endpoint === REGENERATE_URL) {
      const next = queue.shift();
      if (!next) {
        return Promise.reject(new Error("unexpected extra regenerate POST"));
      }
      return next();
    }
    if (endpoint === STEP_UP_URL) return stepUp();
    return Promise.reject(new Error(`unexpected POST ${endpoint}`));
    // the spy's declared signature is generic (<T>); the router answers
    // per URL, so it is narrowed to the concrete shape at the boundary
  }) as unknown as typeof api.post);
}

/** One recorded POST: the URL, then the body (absent for the bodyless
 * re-mint — the rows assert the argument list's length for exactly that). */
type PostCall = [endpoint: string, ...rest: unknown[]];

const regenerateCalls = (): PostCall[] =>
  postSpy.mock.calls.filter(
    ([endpoint]: PostCall) => endpoint === REGENERATE_URL
  );

const stepUpCalls = (): PostCall[] =>
  postSpy.mock.calls.filter(
    ([endpoint]: PostCall) => endpoint === STEP_UP_URL
  );

/** Open the card on an enabled device and reach the inline confirmation. */
async function openConfirmation(user: ReturnType<typeof userEvent.setup>) {
  render(<MfaCard />);
  await screen.findByText(/two-factor authentication is on/i);
  await user.click(
    screen.getByRole("button", { name: "Regenerate recovery codes" })
  );
  return screen.findByText(/stop working immediately/i);
}

/** Confirm → the window-less 403 → the shared prompt is up. */
async function armStepUp(user: ReturnType<typeof userEvent.setup>) {
  await openConfirmation(user);
  await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
  return screen.findByTestId("mfa-regenerate-step-up-prompt");
}

beforeEach(() => {
  getSpy = vi.spyOn(api, "get").mockResolvedValue(ENABLED_STATUS);
  postSpy = vi.spyOn(api, "post");
});

afterEach(() => {
  getSpy.mockRestore();
  postSpy.mockRestore();
  Reflect.deleteProperty(URL, "createObjectURL");
  Reflect.deleteProperty(URL, "revokeObjectURL");
  Reflect.deleteProperty(navigator, "clipboard");
});

describe("the recovery-code regeneration (P337)", () => {
  it("an enabled device shows the remaining figure and the regenerate action", async () => {
    render(<MfaCard />);
    expect(
      await screen.findByText(/recovery codes remaining: 3/i)
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Regenerate recovery codes" })
    ).toBeInTheDocument();
    expect(getSpy).toHaveBeenCalledWith(endpoints.auth.mfa);
  });

  it("a device without two-factor offers no regenerate action", async () => {
    getSpy.mockResolvedValue({ enabled: false, pending: false, recovery_codes_remaining: 0 });
    render(<MfaCard />);
    await screen.findByText(/two-factor authentication is off/i);
    expect(
      screen.queryByRole("button", { name: "Regenerate recovery codes" })
    ).not.toBeInTheDocument();
  });

  it("the action opens an inline confirmation that says the standing codes stop working immediately", async () => {
    const user = userEvent.setup();
    const warning = await openConfirmation(user);
    expect(warning).toHaveTextContent(
      /all of your existing recovery codes stop working immediately/i
    );
    // nothing fires before the confirmation
    expect(postSpy).not.toHaveBeenCalled();
    expect(
      screen.getByRole("button", { name: "Regenerate codes" })
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Cancel" })).toBeInTheDocument();
    // the action row yields to the confirmation
    expect(
      screen.queryByRole("button", { name: "Disable two-factor" })
    ).not.toBeInTheDocument();
  });

  it("the confirmation's cancel closes it without a request", async () => {
    const user = userEvent.setup();
    await openConfirmation(user);
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    await waitFor(() =>
      expect(
        screen.queryByText(/stop working immediately/i)
      ).not.toBeInTheDocument()
    );
    expect(postSpy).not.toHaveBeenCalled();
    expect(
      screen.getByRole("button", { name: "Regenerate recovery codes" })
    ).toBeInTheDocument();
  });

  it("the happy path end to end: the 403 prompt, the verified re-fire, the one-time panel, the refreshed figure", async () => {
    const user = userEvent.setup();
    mockPost([
      () => Promise.reject(stepUpRefusal()),
      () => Promise.resolve({ recovery_codes: NEW_CODES, remaining: 8 }),
    ]);
    getSpy.mockResolvedValueOnce(ENABLED_STATUS).mockResolvedValue(FRESH_STATUS);

    const prompt = await armStepUp(user);
    // the refusal's own copy rides the prompt (P335/L4)
    expect(
      await within(prompt).findByTestId("step-up-note")
    ).toHaveTextContent(/fresh two-factor code/i);
    expect(
      within(prompt).queryByTestId("step-up-passkey-verify")
    ).not.toBeInTheDocument();

    // the ceremony: the scope rides the step-up POST
    await user.type(within(prompt).getByTestId("step-up-code"), "123456");
    await user.click(within(prompt).getByTestId("step-up-verify"));
    await waitFor(() => expect(stepUpCalls()).toHaveLength(1));
    expect(stepUpCalls()[0][1]).toEqual({
      totp_code: "123456",
      scope: "recovery_codes",
    });

    // the verified retry: the SAME bodyless mutation re-fires
    const panel = await screen.findByRole("region", {
      name: /new recovery codes/i,
    });
    expect(regenerateCalls()).toHaveLength(2);
    expect(regenerateCalls()[0]).toHaveLength(1);
    expect(regenerateCalls()[1]).toHaveLength(1);

    // the eight fresh codes, shown ONCE, with the standing warning
    for (const code of NEW_CODES) {
      expect(within(panel).getByText(code)).toBeInTheDocument();
    }
    expect(panel).toHaveTextContent(/will not be shown again/i);
    expect(
      within(panel).getByRole("button", { name: "Copy all" })
    ).toBeInTheDocument();
    expect(
      within(panel).getByRole("button", { name: "Download" })
    ).toBeInTheDocument();
    // focus moved to the panel when the codes arrived
    expect(panel).toHaveFocus();

    // the confirmation is gone; the figure refreshed from the status
    // surface (a second GET) and reads the fresh count
    expect(screen.queryByText(/stop working immediately/i)).not.toBeInTheDocument();
    expect(screen.queryByTestId("mfa-regenerate-step-up-prompt")).not.toBeInTheDocument();
    await waitFor(() => expect(getSpy).toHaveBeenCalledTimes(2));
    expect(
      await screen.findByText(/recovery codes remaining: 8/i)
    ).toBeInTheDocument();
    // the refresh re-rendered the branch that hosts the panel — the
    // one-time reveal is still there
    expect(panel).toBeInTheDocument();
    expect(within(panel).getAllByRole("listitem")).toHaveLength(8);
  });

  it("an open window regenerates straight away — no ceremony", async () => {
    const user = userEvent.setup();
    mockPost([() => Promise.resolve({ recovery_codes: NEW_CODES, remaining: 8 })]);
    await openConfirmation(user);
    await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
    expect(
      await screen.findByRole("region", { name: /new recovery codes/i })
    ).toBeInTheDocument();
    expect(screen.queryByTestId("mfa-regenerate-step-up-prompt")).not.toBeInTheDocument();
    expect(stepUpCalls()).toHaveLength(0);
  });

  it("a refused step-up keeps the confirmation open with the API's message and never re-fires", async () => {
    const user = userEvent.setup();
    mockPost([() => Promise.reject(stepUpRefusal())], () =>
      Promise.reject(INVALID_TOTP)
    );
    const prompt = await armStepUp(user);
    await user.type(within(prompt).getByTestId("step-up-code"), "000000");
    await user.click(within(prompt).getByTestId("step-up-verify"));
    expect(
      await within(prompt).findByTestId("step-up-error")
    ).toHaveTextContent(/invalid two-factor code/i);
    // the ceremony stays up and the confirmation beneath it stays open
    expect(prompt).toBeInTheDocument();
    expect(screen.getByText(/stop working immediately/i)).toBeInTheDocument();
    expect(regenerateCalls()).toHaveLength(1);
    expect(
      screen.queryByRole("region", { name: /new recovery codes/i })
    ).not.toBeInTheDocument();
  });

  it("the prompt's cancel returns to the open confirmation without a re-fire", async () => {
    const user = userEvent.setup();
    mockPost([() => Promise.reject(stepUpRefusal())]);
    const prompt = await armStepUp(user);
    await user.click(within(prompt).getByTestId("step-up-cancel"));
    await waitFor(() =>
      expect(
        screen.queryByTestId("mfa-regenerate-step-up-prompt")
      ).not.toBeInTheDocument()
    );
    expect(screen.getByText(/stop working immediately/i)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Regenerate codes" })
    ).toBeEnabled();
    expect(regenerateCalls()).toHaveLength(1);
  });

  it("a second 403 after a successful verify re-opens the prompt with the backend's remedy copy", async () => {
    const user = userEvent.setup();
    const REMEDY =
      "Your session changed — re-login is the remedy, then verify again.";
    mockPost([
      () => Promise.reject(stepUpRefusal()),
      () => Promise.reject(stepUpRefusal(REMEDY)),
    ]);
    const prompt = await armStepUp(user);
    await user.type(within(prompt).getByTestId("step-up-code"), "123456");
    await user.click(within(prompt).getByTestId("step-up-verify"));
    await waitFor(() => expect(regenerateCalls()).toHaveLength(2));
    // the prompt is back, and the note now carries the remedy — the
    // only place it reaches the operator (no generic error line)
    const reopened = await screen.findByTestId("mfa-regenerate-step-up-prompt");
    expect(
      await within(reopened).findByTestId("step-up-note")
    ).toHaveTextContent(/re-login is the remedy/i);
    // the prompt (an Alert — itself role="alert") is the ONLY alert: the
    // typed 403 never reaches the generic error line
    expect(screen.getAllByRole("alert")).toEqual([reopened]);
    expect(screen.queryByText(/could not be regenerated/i)).not.toBeInTheDocument();
    expect(
      screen.queryByRole("region", { name: /new recovery codes/i })
    ).not.toBeInTheDocument();
  });

  it("a passkey-holding actor gets the passkey ceremony, not the code input", async () => {
    const user = userEvent.setup();
    mockPost([() => Promise.reject(stepUpRefusal(undefined, "webauthn"))]);
    const prompt = await armStepUp(user);
    expect(
      within(prompt).getByTestId("step-up-passkey-verify")
    ).toBeInTheDocument();
    expect(
      within(prompt).queryByTestId("step-up-code")
    ).not.toBeInTheDocument();
  });

  it("a 429 shows the try-again-in-a-minute message and keeps the confirmation open", async () => {
    const user = userEvent.setup();
    mockPost([() => Promise.reject(RATE_LIMIT_429)]);
    await openConfirmation(user);
    await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
    expect(
      await screen.findByRole("alert")
    ).toHaveTextContent(/try again in a minute/i);
    expect(screen.getByText(/stop working immediately/i)).toBeInTheDocument();
    expect(screen.queryByTestId("mfa-regenerate-step-up-prompt")).not.toBeInTheDocument();
    expect(
      await screen.findByRole("button", { name: "Regenerate codes" })
    ).toBeEnabled();
  });

  it("any other error shows the typed envelope's own message", async () => {
    const user = userEvent.setup();
    mockPost([() =>
      Promise.reject(
        new ApiError(
          400,
          "Multi-factor authentication is not enabled on this account — there is no recovery-code set to regenerate.",
          undefined,
          "mfa_not_enabled"
        )
      )
    ]);
    await openConfirmation(user);
    await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
    expect(
      await screen.findByRole("alert")
    ).toHaveTextContent(/no recovery-code set to regenerate/i);
    expect(screen.getByText(/stop working immediately/i)).toBeInTheDocument();
  });

  it("a network failure falls back to the generic line (never a stack-y string)", async () => {
    const user = userEvent.setup();
    mockPost([() => Promise.reject(new TypeError("Failed to fetch"))]);
    await openConfirmation(user);
    await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
    expect(
      await screen.findByRole("alert")
    ).toHaveTextContent(/could not be regenerated/i);
    expect(screen.queryByText(/failed to fetch/i)).not.toBeInTheDocument();
  });

  it("the buttons are disabled while the request is in flight", async () => {
    const user = userEvent.setup();
    let release: (value: { recovery_codes: string[]; remaining: number }) => void =
      () => {};
    mockPost([
      () =>
        new Promise((resolve) => {
          release = resolve;
        }),
    ]);
    await openConfirmation(user);
    const confirm = screen.getByRole("button", { name: "Regenerate codes" });
    const cancel = screen.getByRole("button", { name: "Cancel" });
    await user.click(confirm);
    await waitFor(() => expect(confirm).toBeDisabled());
    expect(cancel).toBeDisabled();
    // the in-flight confirm keeps its accessible name
    expect(confirm).toHaveAccessibleName(/regenerating/i);
    expect(regenerateCalls()).toHaveLength(1);
    await act(async () => {
      release({ recovery_codes: NEW_CODES, remaining: 8 });
    });
    expect(
      await screen.findByRole("region", { name: /new recovery codes/i })
    ).toBeInTheDocument();
  });

  it("the codes are shown once: dismissing the panel clears them and a later re-render never brings them back", async () => {
    const user = userEvent.setup();
    mockPost([() => Promise.resolve({ recovery_codes: NEW_CODES, remaining: 8 })]);
    await openConfirmation(user);
    await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
    const panel = await screen.findByRole("region", {
      name: /new recovery codes/i,
    });
    await user.click(within(panel).getByRole("button", { name: "I have saved my codes" }));
    expect(
      screen.queryByRole("region", { name: /new recovery codes/i })
    ).not.toBeInTheDocument();
    for (const code of NEW_CODES) {
      expect(screen.queryByText(code)).not.toBeInTheDocument();
    }
    // a re-render through another of the card's state changes (the
    // disable confirmation opened and closed) — the codes stay gone,
    // and nothing re-fetches them (there is no surface that could)
    await user.click(screen.getByRole("button", { name: "Disable two-factor" }));
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    expect(screen.queryByText(NEW_CODES[0])).not.toBeInTheDocument();
    expect(regenerateCalls()).toHaveLength(1);
    expect(getSpy).toHaveBeenCalledTimes(2);
  });

  it("leaving the section clears them: a fresh mount shows no codes and re-posts nothing", async () => {
    const user = userEvent.setup();
    mockPost([() => Promise.resolve({ recovery_codes: NEW_CODES, remaining: 8 })]);
    const first = render(<MfaCard />);
    await screen.findByText(/two-factor authentication is on/i);
    await user.click(screen.getByRole("button", { name: "Regenerate recovery codes" }));
    await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
    await screen.findByRole("region", { name: /new recovery codes/i });
    first.unmount();

    render(<MfaCard />);
    await screen.findByText(/two-factor authentication is on/i);
    expect(
      screen.queryByRole("region", { name: /new recovery codes/i })
    ).not.toBeInTheDocument();
    for (const code of NEW_CODES) {
      expect(screen.queryByText(code)).not.toBeInTheDocument();
    }
    // the fresh mounts only re-read the status (the first mount, the
    // post-mint refresh, the remount); the mint is never re-run
    expect(regenerateCalls()).toHaveLength(1);
    expect(getSpy).toHaveBeenCalledTimes(3);
  });

  it("a failed status refresh after a successful mint keeps the codes on screen and the figure at the response's count", async () => {
    const user = userEvent.setup();
    mockPost([() => Promise.resolve({ recovery_codes: NEW_CODES, remaining: 8 })]);
    getSpy.mockResolvedValueOnce(ENABLED_STATUS).mockRejectedValue(new TypeError("Failed to fetch"));
    await openConfirmation(user);
    await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
    expect(
      await screen.findByRole("region", { name: /new recovery codes/i })
    ).toBeInTheDocument();
    await waitFor(() => expect(getSpy).toHaveBeenCalledTimes(2));
    expect(
      await screen.findByText(/recovery codes remaining: 8/i)
    ).toBeInTheDocument();
    // the one-time reveal is never hidden behind a status error
    expect(screen.queryByText(/status could not be loaded/i)).not.toBeInTheDocument();
  });

  it("Copy all puts every code on the clipboard and the button announces Copied", async () => {
    const user = userEvent.setup();
    const writeText = vi.fn<(text: string) => Promise<void>>().mockResolvedValue(undefined);
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText },
    });
    mockPost([() => Promise.resolve({ recovery_codes: NEW_CODES, remaining: 8 })]);
    await openConfirmation(user);
    await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
    const panel = await screen.findByRole("region", {
      name: /new recovery codes/i,
    });
    const copy = within(panel).getByRole("button", { name: "Copy all" });
    expect(copy).toHaveAttribute("aria-live", "polite");
    await user.click(copy);
    expect(await within(panel).findByRole("button", { name: "Copied" })).toHaveAttribute(
      "aria-live",
      "polite"
    );
    expect(writeText).toHaveBeenCalledTimes(1);
    expect(writeText).toHaveBeenCalledWith(NEW_CODES.join("\n"));
  });

  it("a failed copy says so instead of pretending", async () => {
    const user = userEvent.setup();
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: {
        writeText: vi.fn<(text: string) => Promise<void>>().mockRejectedValue(
          new DOMException("NotAllowedError")
        ),
      },
    });
    mockPost([() => Promise.resolve({ recovery_codes: NEW_CODES, remaining: 8 })]);
    await openConfirmation(user);
    await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
    const panel = await screen.findByRole("region", {
      name: /new recovery codes/i,
    });
    await user.click(within(panel).getByRole("button", { name: "Copy all" }));
    expect(
      await within(panel).findByRole("alert")
    ).toHaveTextContent(/could not be copied/i);
    expect(
      within(panel).getByRole("button", { name: "Copy all" })
    ).toBeInTheDocument();
  });

  it("Download writes a .txt of the codes via a Blob and releases the object URL", async () => {
    const user = userEvent.setup();
    const createObjectURL = vi.fn<(blob: Blob) => string>(() => "blob:recovery-codes");
    const revokeObjectURL = vi.fn<(url: string) => void>();
    Object.defineProperty(URL, "createObjectURL", { configurable: true, value: createObjectURL });
    Object.defineProperty(URL, "revokeObjectURL", { configurable: true, value: revokeObjectURL });
    const anchors: HTMLAnchorElement[] = [];
    const clickSpy = vi
      .spyOn(HTMLAnchorElement.prototype, "click")
      .mockImplementation(function (this: HTMLAnchorElement) {
        anchors.push(this);
      });

    try {
      mockPost([() => Promise.resolve({ recovery_codes: NEW_CODES, remaining: 8 })]);
      await openConfirmation(user);
      await user.click(screen.getByRole("button", { name: "Regenerate codes" }));
      const panel = await screen.findByRole("region", {
        name: /new recovery codes/i,
      });
      await user.click(within(panel).getByRole("button", { name: "Download" }));
      expect(createObjectURL).toHaveBeenCalledTimes(1);
      const [blob] = createObjectURL.mock.calls[0];
      expect(blob.type).toBe("text/plain");
      await expect(blob.text()).resolves.toBe(`${NEW_CODES.join("\n")}\n`);
      expect(clickSpy).toHaveBeenCalledTimes(1);
      expect(anchors[0].download).toBe("ledgersg-recovery-codes.txt");
      expect(anchors[0].href).toBe("blob:recovery-codes");
      // the anchor is detached again and the URL released
      expect(anchors[0].isConnected).toBe(false);
      expect(revokeObjectURL).toHaveBeenCalledWith("blob:recovery-codes");
    } finally {
      clickSpy.mockRestore();
    }
  });
});
