/**
 * P333 / item B — the amend lane's refusal feedback (the two layers made
 * complementary: no gap, no overlap).
 *
 * The defect (validated at source): `useAmendGSTReturn`'s onError
 * skipped ANY coded ApiError (`error.code` truthy) on the doctrine that
 * "the callsite renders it" — but the amend callsite (the first-submit
 * handler AND the step-up retry handler) renders only the two MFA
 * codes. Every OTHER typed backend refusal (the backend always sends a
 * non-empty `code`: `f7_correction_window_expired`, a 403/404/429/500
 * envelope) therefore rendered NO feedback at all — the filer pressed
 * "Submit Amendment" and nothing happened. The retry handler's two
 * catch-alls, meanwhile, toasted the code-less / non-ApiError faults
 * the hook STILL toasts — the doubled feedback surface.
 *
 * The fix (the `usePayGSTReturn` pattern): the hook skips ONLY
 * `mfa_step_up_required` + `mfa_enrolment_required` and toasts every
 * other error once; the retry handler handles exactly those two codes.
 *
 * These rows run the REAL hook through the REAL ReportsClient — only
 * the transport (`api.post`) and the page's data reads are stubbed —
 * so TanStack fires the hook-level onError AND the callsite onError on
 * the same refusal, exactly as the real round trip does. A hook mock
 * (the P330 idiom) cannot see the overlap this file pins.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { act, cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "@/app/(dashboard)/reports/reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";
import * as apiClient from "@/lib/api-client";
import { toast } from "@/hooks/use-toast";
import { ApiError } from "@/lib/api-client";

vi.mock("@/providers/auth-provider", () => ({
  useAuth: vi.fn(),
}));

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

// the transport ONLY: the real ApiError class + the real endpoints
// ride through (importOriginal), so the real hook's `api.post` is the
// one and only stubbed seam of the amend round trip.
vi.mock("@/lib/api-client", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api-client")>();
  return {
    ...actual,
    api: {
      ...actual.api,
      get: vi.fn().mockResolvedValue({ results: [], count: 0 }),
      post: vi.fn(),
    },
  };
});

// the page's data reads keep the P330 fixtures; every MUTATION hook
// (useAmendGSTReturn above all) stays real.
vi.mock("@/hooks/use-reports", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/hooks/use-reports")>();
  return {
    ...actual,
    useFinancialReport: vi.fn(),
    useAgedReport: vi.fn(),
    useGSTReturns: vi.fn(),
    useGSTReturn: vi.fn(),
    useGSTDeadlines: vi.fn(),
    useTurnoverStatus: vi.fn(),
    useSettlementPosition: vi.fn(),
  };
});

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

/* eslint-disable @typescript-eslint/no-explicit-any -- test mocks */
function mockQuery(overrides: Record<string, unknown>): any {
  return { data: undefined, isLoading: false, isError: false, error: null, ...overrides };
}

const ORG = { id: "org-1", name: "P333 Org", gst_registered: true };
const AMEND_URL = "/api/v1/org-1/gst/returns/ret-1/amend/";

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

const STEP_UP_403 = () =>
  new ApiError(
    403,
    "This action needs a fresh two-factor code — verify with an authenticator code.",
    undefined,
    "mfa_step_up_required",
    { ttl_seconds: 300, scope: "gst_amend" }
  );

/** The backend's typed refusal — a non-empty `code` on a 400 envelope. */
const CORRECTION_WINDOW_REFUSAL = () =>
  new ApiError(
    400,
    "The correction window for this return has closed — request an F7 error-disclosure return instead.",
    undefined,
    "f7_correction_window_expired"
  );

function renderPage() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <ReportsClient />
    </QueryClientProvider>
  );
}

/** Open the amend dialog, type the reason, submit. The transport
 * answer for the FIRST post is armed by the caller beforehand. */
async function submitAmendment() {
  renderPage();
  await userEvent.click(await screen.findByRole("tab", { name: /gst f5/i }));
  await userEvent.click(await screen.findByRole("button", { name: /^amend/i }));
  const dialog = await screen.findByRole("dialog");
  await userEvent.type(within(dialog).getByLabelText(/reason/i), "P333 the correction");
  await userEvent.click(
    within(dialog).getByRole("button", { name: /submit amendment/i })
  );
}

/** Let the real mutation settle: the transport answer, then TanStack's
 * hook-level onError, then the callsite's — the whole chain is
 * microtask-driven behind the mocked transport. */
async function settle(expectedPosts: number) {
  await waitFor(() => expect(apiClient.api.post).toHaveBeenCalledTimes(expectedPosts));
  await act(async () => {
    await new Promise((resolve) => setTimeout(resolve, 0));
  });
}

describe("P333 B — the amend lane's refusal feedback (real hook + real page)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(apiClient.api.get).mockResolvedValue({ results: [], count: 0 } as never);
    vi.mocked(apiClient.api.post).mockReset();
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: ORG,
      isLoading: false,
      hasPermission: (permission: string) =>
        permission === "can_file_gst" || permission === "can_view_reports",
    } as unknown as ReturnType<typeof authModule.useAuth>);
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.mocked(reportHooks.useTurnoverStatus).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useSettlementPosition).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [filedRow()], count: 1 } })
    );
  });
  afterEach(() => cleanup());

  it("a typed non-MFA refusal on the first submit toasts exactly once and the dialog stays open (the pay lane's shape)", async () => {
    vi.mocked(apiClient.api.post).mockRejectedValueOnce(CORRECTION_WINDOW_REFUSAL());
    await submitAmendment();
    await settle(1);

    // the REAL hook ran the round trip
    expect(apiClient.api.post).toHaveBeenCalledWith(AMEND_URL, {
      reason: "P333 the correction",
    });
    // exactly ONE error toast, carrying the backend's own message
    expect(toast).toHaveBeenCalledTimes(1);
    expect(toast).toHaveBeenCalledWith({
      title: "Amendment failed",
      description:
        "The correction window for this return has closed — request an F7 error-disclosure return instead.",
      variant: "error",
    });
    // the reason dialog yields only to the two MFA surfaces — it stays
    // open for any other refusal (the pay lane's own first-submit shape)
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.queryByTestId("step-up-verify-mock")).not.toBeInTheDocument();
  });

  it("the MFA step-up refusal on the first submit opens the prompt and toasts nothing (the pin)", async () => {
    vi.mocked(apiClient.api.post).mockRejectedValueOnce(STEP_UP_403());
    await submitAmendment();
    await settle(1);

    const verifyButton = await screen.findByTestId("step-up-verify-mock");
    expect(verifyButton.getAttribute("data-scope")).toBe("gst_amend");
    // the prompt IS the feedback — no toast alongside it
    expect(toast).not.toHaveBeenCalled();
    // the dialog yielded to the prompt (the captured reason re-fires)
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("a transport fault on the first submit toasts exactly once (the pin)", async () => {
    vi.mocked(apiClient.api.post).mockRejectedValueOnce(new Error("Network request failed"));
    await submitAmendment();
    await settle(1);

    expect(toast).toHaveBeenCalledTimes(1);
    expect(toast).toHaveBeenCalledWith({
      title: "Amendment failed",
      description: "Network request failed",
      variant: "error",
    });
  });

  /** Drive the step-up cycle on the REAL hook: the first post answers
   * the typed 403, the mocked prompt's verify click re-fires the
   * captured payload, the second post answers `retryAnswer`. */
  async function driveRetry(retryAnswer: Error) {
    vi.mocked(apiClient.api.post).mockRejectedValueOnce(STEP_UP_403());
    await submitAmendment();
    await settle(1);

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(retryAnswer);
    await userEvent.click(await screen.findByTestId("step-up-verify-mock"));
    await settle(2);
    expect(apiClient.api.post).toHaveBeenLastCalledWith(AMEND_URL, {
      reason: "P333 the correction",
    });
  }

  it("a transport fault on the retry toasts exactly once (the doubled catch-all removed)", async () => {
    await driveRetry(new Error("Network request failed"));
    expect(toast).toHaveBeenCalledTimes(1);
    expect(toast).toHaveBeenCalledWith({
      title: "Amendment failed",
      description: "Network request failed",
      variant: "error",
    });
  });

  it("a code-less ApiError on the retry toasts exactly once (the twin row)", async () => {
    await driveRetry(new ApiError(502, "Bad gateway"));
    expect(toast).toHaveBeenCalledTimes(1);
    expect(toast).toHaveBeenCalledWith({
      title: "Amendment failed",
      description: "Bad gateway",
      variant: "error",
    });
  });

  it("a typed non-MFA refusal on the retry toasts exactly once — the hook owns it, the callsite does not echo", async () => {
    await driveRetry(CORRECTION_WINDOW_REFUSAL());
    expect(toast).toHaveBeenCalledTimes(1);
    expect(toast).toHaveBeenCalledWith({
      title: "Amendment failed",
      description:
        "The correction window for this return has closed — request an F7 error-disclosure return instead.",
      variant: "error",
    });
  });

  it("the retry's mfa_enrolment_required renders the enrolment panel and toasts nothing (the complementary branch)", async () => {
    await driveRetry(
      new ApiError(
        403,
        "Your organisation requires two-factor authentication for your role.",
        undefined,
        "mfa_enrolment_required"
      )
    );
    expect(await screen.findByTestId("mfa-enrolment-required")).toBeInTheDocument();
    expect(toast).not.toHaveBeenCalled();
  });
});
