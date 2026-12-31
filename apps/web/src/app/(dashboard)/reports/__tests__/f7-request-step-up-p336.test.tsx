/**
 * P336 / E1 (REG-01's web half + the 2026-12-30 audit's WEB I-3) — the F7
 * REQUEST lane's step-up.
 *
 * The backend half (P336/B1): POST /gst/returns/{id}/request-f7/ is a
 * statutory submission and now carries BOTH halves of the filing gate —
 * the ``filing``-scope step-up window for a factor-holding actor (the
 * typed 403 ``mfa_step_up_required``, details {ttl_seconds, scope:
 * "filing", factor}) and the strict ``mfa_enrolment_required`` refusal
 * for a factor-less privileged actor. The web request lane had NO
 * handling for either: an MFA-enabled filer met the 403 with a raw
 * "Requesting the F7 failed" toast and no way to open the window.
 *
 * The P334/P335 sibling lanes' pattern (amend / extend-deadline), carried
 * to the request lane: the hook skips the two MFA flavours (the prompt /
 * the panel IS the feedback — the P174/P177 duplicate-feedback doctrine);
 * the callsite captures the request payload, renders ``StepUpPrompt
 * scope="filing"`` on the 403 (the dialog yields to the prompt), re-fires
 * the SAME payload on verify, surfaces the backend's remedy copy on a
 * second 403, routes the enrolment flavour to the persistent panel, and
 * the render-time org-switch reset clears the lane.
 *
 * WEB I-3: the reports page's step-up prompts shared ONE test id, so a
 * test could not tell which lane's prompt was open. The request lane's
 * prompt carries a DISTINCT id (``f7-request-step-up-prompt``). Unlike the
 * sibling files' button stub, this file renders the REAL StepUpPrompt so
 * the id — and the verify round trip — are asserted against the real DOM.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { act, cleanup, render, renderHook, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "@/app/(dashboard)/reports/reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";
import * as apiModule from "@/lib/api-client";
import { ApiError } from "@/lib/api-client";
import { toast } from "@/hooks/use-toast";

const push = vi.fn();

vi.mock("@/providers/auth-provider", () => ({ useAuth: vi.fn() }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ push, replace: vi.fn(), prefetch: vi.fn() }),
}));
vi.mock("@/hooks/use-toast", () => ({ toast: vi.fn() }));

// the passkey ceremony's browser half — the real StepUpPrompt's webauthn
// factor runs it; the row below pins only that the factor renders
vi.mock("@/lib/webauthn", () => ({
  parseAssertionOptions: (options: unknown) => options,
  getPasskeyAssertion: vi.fn(),
}));

const requestF7MutateMock = vi.fn();

// the mock-export law: the full hook surface ReportsClient imports
vi.mock("@/hooks/use-reports", () => ({
  useFinancialReport: vi.fn(),
  useAgedReport: vi.fn(),
  useGSTReturns: vi.fn(),
  useGenerateGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useFileGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useGSTReturn: vi.fn(() => ({ data: undefined, isLoading: false })),
  useReviewGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAmendGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  usePayGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useSettlementPosition: vi.fn(() => ({ data: undefined, isLoading: false })),
  useLinkCashEvidence: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useCreateGSTReturnPeriods: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useGSTDeadlines: vi.fn(),
  useRequestF7: vi.fn(() => ({ mutate: requestF7MutateMock, isPending: false })),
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

const F5_FILED = {
  id: "f5bbbbbb-2222-4222-8222-222222222222",
  return_type: "F5",
  status: "FILED",
  period_start: "2026-10-01",
  period_end: "2026-10-31",
  filing_due_date: "2026-11-30",
};

const F7_DRAFT = {
  id: "f7aaaaaa-1111-4111-8111-111111111111",
  return_type: "F7",
  status: "DRAFT",
  period_start: "2026-10-01",
  period_end: "2026-10-31",
  filing_due_date: "2026-11-14",
  source_return: F5_FILED.id,
};

const REASON = "Box 5 mis-stated the quarter's purchases";

/** the P336/B1 envelope: the typed 403's own disclosure */
const STEP_UP_403 = (
  message = "This action needs a fresh two-factor code — verify with an authenticator code.",
  factor: "totp" | "webauthn" = "totp"
) =>
  new ApiError(403, message, undefined, "mfa_step_up_required", {
    ttl_seconds: 300,
    scope: "filing",
    factor,
  });

const ENROLMENT_403 = new ApiError(
  403,
  "Multi-factor authentication is required before you request an F7 — enrol a second factor first.",
  undefined,
  "mfa_enrolment_required"
);

/** the lane's DISTINCT prompt id (WEB I-3) */
const LANE_PROMPT = "f7-request-step-up-prompt";

let currentOrg: { id: string; name: string } = { id: "org1", name: "Org One" };

let qc: QueryClient;
const tree = () => (
  <QueryClientProvider client={qc}>
    <ReportsClient />
  </QueryClientProvider>
);

let view: ReturnType<typeof render>;

/** ONE mounted tree: `view.rerender(tree())` is the org switch (the page
 * mounts `<ReportsClient />` without a key — the real-world shape). */
function renderClient() {
  qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  view = render(tree());
  return view;
}

/** mount the page and land on the GST F5 tab */
async function openGstTab() {
  renderClient();
  const user = userEvent.setup();
  await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
  return user;
}

/** the FILED row's Request F7 → the reason → submit */
async function requestF7(user: ReturnType<typeof userEvent.setup>, reason = REASON) {
  await user.click(screen.getByRole("button", { name: "Request F7" }));
  const dialog = await screen.findByRole("dialog", { name: /request an f7/i });
  await user.type(within(dialog).getByTestId("f7-request-reason"), reason);
  await user.click(within(dialog).getByTestId("f7-request-submit"));
}

type Callbacks = { onSuccess?: () => void; onError: (e: Error) => void };
const callbacksOf = (call: unknown[]): Callbacks => call[1] as Callbacks;

describe("P336 E1 — the F7 request lane's step-up", () => {
  let postSpy: ReturnType<typeof vi.spyOn>;

  beforeEach(() => {
    vi.clearAllMocks();
    window.history.replaceState(null, "", "/reports/");
    currentOrg = { id: "org1", name: "Org One" };
    vi.mocked(authModule.useAuth).mockImplementation(
      () =>
        ({
          user: { id: "u1", email: "filer@ledgersg.sg", full_name: "Filer" },
          organisations: [{ id: "org1", org: { id: "org1", name: "Org One" } }],
          currentOrg,
          isAuthenticated: true,
          isLoading: false,
          hasPermission: () => true,
          switchOrg: vi.fn(),
          logout: vi.fn(),
        }) as unknown as ReturnType<typeof authModule.useAuth>
    );
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [F5_FILED, F7_DRAFT], count: 2 } })
    );
    // the REAL StepUpPrompt posts the step-up here — the happy path
    postSpy = vi.spyOn(apiModule.api, "post").mockResolvedValue({
      step_up_expires_at: "2026-12-31T12:05:00Z",
    });
  });
  afterEach(() => {
    postSpy.mockRestore();
    cleanup();
  });

  it("the typed 403 opens THIS lane's prompt under its DISTINCT id (WEB I-3), scope filing, and the dialog yields", async () => {
    const user = await openGstTab();
    await requestF7(user);
    expect(requestF7MutateMock).toHaveBeenCalledTimes(1);
    expect(requestF7MutateMock.mock.calls[0][0]).toEqual({
      returnId: F5_FILED.id,
      reason: REASON,
    });

    act(() => callbacksOf(requestF7MutateMock.mock.calls[0]).onError(STEP_UP_403()));

    // the lane's own id — and NOT the generic id the file / extend / pay /
    // amend prompts still carry: a test can tell this lane's prompt apart
    const prompt = await screen.findByTestId(LANE_PROMPT);
    expect(within(prompt).getByText(/filing action needs a fresh/i)).toBeInTheDocument();
    expect(within(prompt).getByTestId("step-up-code")).toBeInTheDocument();
    expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
    // the reason dialog yields to the prompt (the modal overlay never stacks)
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    // the refusal's own copy rides the prompt (the P335/L4 note)
    expect(within(prompt).getByTestId("step-up-note")).toHaveTextContent(
      "This action needs a fresh two-factor code"
    );
  });

  it("the 403's webauthn factor renders the passkey ceremony on this lane's prompt", async () => {
    const user = await openGstTab();
    await requestF7(user);
    act(() =>
      callbacksOf(requestF7MutateMock.mock.calls[0]).onError(
        STEP_UP_403("Use your passkey.", "webauthn")
      )
    );
    const prompt = await screen.findByTestId(LANE_PROMPT);
    expect(within(prompt).getByTestId("step-up-passkey-verify")).toBeInTheDocument();
    expect(within(prompt).queryByTestId("step-up-code")).not.toBeInTheDocument();
  });

  it("a successful step-up retries the request-f7 call with the SAME payload and the flow proceeds", async () => {
    const user = await openGstTab();
    await requestF7(user);
    act(() => callbacksOf(requestF7MutateMock.mock.calls[0]).onError(STEP_UP_403()));
    const prompt = await screen.findByTestId(LANE_PROMPT);

    await user.type(within(prompt).getByTestId("step-up-code"), "123456");
    await user.click(within(prompt).getByTestId("step-up-verify"));

    // the window is opened for the FILING scope (the crown-jewels stamp)
    await waitFor(() =>
      expect(postSpy).toHaveBeenCalledWith("/api/v1/auth/mfa/step-up/", {
        totp_code: "123456",
        scope: "filing",
      })
    );
    // the request re-fires unchanged — the captured payload, not a fresh form read
    await waitFor(() => expect(requestF7MutateMock).toHaveBeenCalledTimes(2));
    expect(requestF7MutateMock.mock.calls[1][0]).toEqual(requestF7MutateMock.mock.calls[0][0]);
    // the prompt closed at verify; the lane proceeds to the hook's success
    expect(screen.queryByTestId(LANE_PROMPT)).not.toBeInTheDocument();
    act(() => callbacksOf(requestF7MutateMock.mock.calls[1]).onSuccess?.());
    expect(screen.queryByTestId(LANE_PROMPT)).not.toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("a second 403 after verify shows the backend's remedy message in the prompt", async () => {
    const user = await openGstTab();
    await requestF7(user);
    act(() => callbacksOf(requestF7MutateMock.mock.calls[0]).onError(STEP_UP_403()));
    const prompt = await screen.findByTestId(LANE_PROMPT);
    await user.type(within(prompt).getByTestId("step-up-code"), "123456");
    await user.click(within(prompt).getByTestId("step-up-verify"));
    await waitFor(() => expect(requestF7MutateMock).toHaveBeenCalledTimes(2));

    act(() => {
      callbacksOf(requestF7MutateMock.mock.calls[1]).onError(
        STEP_UP_403("Your session lineage changed — re-login is the remedy.")
      );
    });

    const reopened = await screen.findByTestId(LANE_PROMPT);
    expect(within(reopened).getByTestId("step-up-note")).toHaveTextContent(
      "Your session lineage changed — re-login is the remedy."
    );
  });

  it("the retry's enrolment flavour routes to the persistent panel", async () => {
    const user = await openGstTab();
    await requestF7(user);
    act(() => callbacksOf(requestF7MutateMock.mock.calls[0]).onError(STEP_UP_403()));
    const prompt = await screen.findByTestId(LANE_PROMPT);
    await user.type(within(prompt).getByTestId("step-up-code"), "123456");
    await user.click(within(prompt).getByTestId("step-up-verify"));
    await waitFor(() => expect(requestF7MutateMock).toHaveBeenCalledTimes(2));

    act(() => callbacksOf(requestF7MutateMock.mock.calls[1]).onError(ENROLMENT_403));

    expect(screen.queryByTestId(LANE_PROMPT)).not.toBeInTheDocument();
    expect(await screen.findByTestId("mfa-enrolment-required")).toBeInTheDocument();
  });

  it("the first submit's enrolment flavour routes to the persistent panel (no prompt)", async () => {
    const user = await openGstTab();
    await requestF7(user);
    act(() => callbacksOf(requestF7MutateMock.mock.calls[0]).onError(ENROLMENT_403));
    expect(screen.queryByTestId(LANE_PROMPT)).not.toBeInTheDocument();
    expect(await screen.findByTestId("mfa-enrolment-required")).toBeInTheDocument();
  });

  it("an org switch closes and resets the lane", async () => {
    const user = await openGstTab();
    await requestF7(user);
    act(() => callbacksOf(requestF7MutateMock.mock.calls[0]).onError(STEP_UP_403()));
    expect(await screen.findByTestId(LANE_PROMPT)).toBeInTheDocument();

    currentOrg = { id: "org2", name: "Org Two" };
    view.rerender(tree()); // the SAME mounted tree, a different org

    expect(screen.queryByTestId(LANE_PROMPT)).not.toBeInTheDocument();
    expect(screen.queryByTestId("step-up-prompt")).not.toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("the hook itself skips the two MFA flavours and toasts every other failure once", async () => {
    // this file mocks the hooks module for the page rows — the REAL hook
    // is pulled through importActual for the hook-level contract
    const actual =
      await vi.importActual<typeof import("@/hooks/use-reports")>("@/hooks/use-reports");
    const { result } = renderHook(() => actual.useRequestF7("org1"), {
      wrapper: ({ children }: { children: React.ReactNode }) => (
        <QueryClientProvider client={new QueryClient()}>{children}</QueryClientProvider>
      ),
    });
    postSpy.mockRejectedValueOnce(STEP_UP_403());
    await act(async () => {
      await result.current.mutateAsync({ returnId: "r1", reason: "x" }).catch(() => undefined);
    });
    expect(toast).not.toHaveBeenCalled();

    postSpy.mockRejectedValueOnce(ENROLMENT_403);
    await act(async () => {
      await result.current.mutateAsync({ returnId: "r1", reason: "x" }).catch(() => undefined);
    });
    expect(toast).not.toHaveBeenCalled();

    postSpy.mockRejectedValueOnce(
      new ApiError(400, "Cannot request an F7 for status 'DRAFT'.", undefined, "invalid_status")
    );
    await act(async () => {
      await result.current.mutateAsync({ returnId: "r1", reason: "x" }).catch(() => undefined);
    });
    expect(toast).toHaveBeenCalledTimes(1);
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({ variant: "error", title: "Requesting the F7 failed" })
    );
  });
});
