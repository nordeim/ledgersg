/**
 * P330 / Wave D — the MFA lanes the 2026-12-29 audit report 4 named
 * (M-02 and M-03), validated at source this session.
 *
 * D1 — the web login's passkey-lockout branch: report 4 claimed the
 * page masked `webauthn_locked` (the passkey arm's typed 400) as a
 * generic wrong-password copy. Measured RED-first this session: the
 * page's default branch ALREADY renders the typed message with its
 * minutes — the finding does not reproduce at HEAD; the row below is
 * the characterization PIN (the explicit branch lands anyway so the
 * notice never depends on the default arm).
 *
 * D2 — the `gst_amend` step-up: the backend requires the
 * `mfa_step_up_required` window at the amend seam (return_service's
 * `require_step_up(scope="gst_amend")`), but the reports page
 * submitted the amendment with no StepUpPrompt — an MFA-enrolled
 * filer answered a 403 with only an error toast. The closure follows
 * the P328/P329 doctrine: the hook skips the typed code, the
 * callsite captures the reason, renders the prompt, re-fires on
 * verify, and handles the enrolment code at the retry.
 */
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import LoginPage from "@/app/(auth)/login/page";
import { ReportsClient } from "@/app/(dashboard)/reports/reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";
import { ApiError } from "@/lib/api-client";

const push = vi.fn();

vi.mock("@/providers/auth-provider", () => ({
  useAuth: vi.fn(),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push, replace: vi.fn(), prefetch: vi.fn() }),
}));

vi.mock("@/hooks/use-toast", () => ({ toast: vi.fn() }));

vi.mock("@/app/(dashboard)/_components/step-up-prompt", () => ({
  StepUpPrompt: (props: { onVerified: () => void; scope: string }) => (
    <button
      data-testid="step-up-verify-mock"
      data-scope={props.scope}
      onClick={() => props.onVerified()}
    >
      verify
    </button>
  ),
}));

const amendMutateMock = vi.fn();

vi.mock("@/hooks/use-reports", () => ({
  useFinancialReport: vi.fn(),
  useAgedReport: vi.fn(),
  useGSTReturns: vi.fn(),
  useGenerateGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useFileGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useGSTReturn: vi.fn(() => ({ data: undefined, isLoading: false })),
  useReviewGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAmendGSTReturn: vi.fn(() => ({ mutate: amendMutateMock, isPending: false })),
  usePayGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useSettlementPosition: vi.fn(() => ({ data: undefined, isLoading: false })),
  useLinkCashEvidence: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useCreateGSTReturnPeriods: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useGSTDeadlines: vi.fn(),
  useRequestF7: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useExtendF7Deadline: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAddRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeleteRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeclareFinal: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useTurnoverStatus: vi.fn(() => ({ data: undefined, isLoading: false })),
}));

/* eslint-disable @typescript-eslint/no-explicit-any -- test mocks */
function mockQuery(overrides: Record<string, unknown>): any {
  return { data: undefined, isLoading: false, isError: false, error: null, ...overrides };
}

describe("P330 D1 — the login page's webauthn_locked notice (the pin)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    window.history.replaceState(null, "", "/login/");
    vi.mocked(authModule.useAuth).mockReturnValue({
      login: vi.fn(() => {
        throw new ApiError(
          400,
          "Your passkeys are locked. Try again in 15 minutes.",
          undefined,
          "webauthn_locked",
        );
      }),
      isAuthenticated: false,
      isLoading: false,
    } as unknown as ReturnType<typeof authModule.useAuth>);
  });
  afterEach(() => cleanup());

  it("renders the passkey-lockout notice with its minutes, never a generic copy", async () => {
    render(<LoginPage />);
    await userEvent.type(screen.getByLabelText(/email/i), "demo@ledgersg.sg");
    await userEvent.type(screen.getByLabelText(/password/i), "demo1234pass");
    fireEvent.submit(screen.getByRole("button", { name: /sign in/i }).closest("form")!);
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent(/passkeys are locked/i);
    expect(alert).toHaveTextContent(/15 minutes/i);
    expect(alert).not.toHaveTextContent(/invalid email or password/i);
  });
});

describe("P330 D2 — the gst_amend step-up on the reports page", () => {
  const ORG = { id: "org-1", name: "P330 Org", gst_registered: true };

  function filedRow() {
    return {
      id: "ret-1",
      return_type: "F5",
      period_start: "2026-04-01",
      period_end: "2026-06-30",
      filing_due_date: "2026-07-31",
      status: "FILED",
      box4_total_supplies: "113000.0000",
      net_gst: "900.0000",
    };
  }

  async function openF5Tab() {
    const user = userEvent.setup();
    await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
  }

  /** Drive the amend cycle: Amend → type the reason → submit → the
   * step-up refusal → verify → the retry fires. Returns the retry's
   * callsite callbacks. */
  async function driveAmendStepUp() {
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={queryClient}>
        <ReportsClient />
      </QueryClientProvider>
    );
    await openF5Tab();
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: /^amend/i }));
    const dialog = await screen.findByRole("dialog");
    await user.type(within(dialog).getByLabelText(/reason/i), "P330 the correction");
    await user.click(within(dialog).getByRole("button", { name: /submit amendment/i }));
    const first = amendMutateMock.mock.calls[0];
    act(() => {
      (first[1] as { onError: (e: Error) => void }).onError(
        new ApiError(
          403,
          "This action needs a fresh two-factor code — verify with an authenticator code.",
          undefined,
          "mfa_step_up_required",
          { ttl_seconds: 300, scope: "gst_amend" }
        )
      );
    });
    const verifyButton = await screen.findByTestId("step-up-verify-mock");
    expect(verifyButton.getAttribute("data-scope")).toBe("gst_amend");
    await userEvent.click(verifyButton);
    return amendMutateMock.mock.calls[1][1] as {
      onSuccess?: () => void;
      onError: (e: Error) => void;
    };
  }

  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: ORG,
      isLoading: false,
      hasPermission: (permission: string) =>
        permission === "can_file_gst" || permission === "can_view_reports",
    } as unknown as ReturnType<typeof authModule.useAuth>);
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [filedRow()], count: 1 } })
    );
  });
  afterEach(() => cleanup());

  it("the step-up refusal renders the gst_amend prompt and the verify re-fires the amendment", async () => {
    const retry = await driveAmendStepUp();
    expect(amendMutateMock).toHaveBeenCalledTimes(2);
    expect(amendMutateMock.mock.calls[1][0]).toEqual({
      returnId: "ret-1",
      reason: "P330 the correction",
    });
    act(() => retry.onSuccess?.());
  });

  it("the retry's mfa_enrolment_required renders the enrolment panel (the P329 twin)", async () => {
    const retry = await driveAmendStepUp();
    act(() => {
      retry.onError(
        new ApiError(
          403,
          "Your organisation requires two-factor authentication for your role.",
          undefined,
          "mfa_enrolment_required"
        )
      );
    });
    const panel = await screen.findByTestId("mfa-enrolment-required");
    expect(panel).toBeInTheDocument();
  });

  it("the retry's other typed refusal is left to the hook — the callsite toasts nothing", async () => {
    const retry = await driveAmendStepUp();
    const { toast } = await import("@/hooks/use-toast");
    act(() => {
      retry.onError(new ApiError(400, "The return is not in a fileable state.", undefined, "invalid_state"));
    });
    // P333/B: with the hook stubbed out, the page must NOT echo a typed
    // refusal at the callsite — the real hook owns that toast (pinned,
    // as exactly one toast, by amend-refusal-feedback-p333.test.tsx).
    expect(toast).not.toHaveBeenCalled();
  });
});
