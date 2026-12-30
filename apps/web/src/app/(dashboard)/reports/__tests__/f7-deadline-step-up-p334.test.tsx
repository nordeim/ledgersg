/**
 * P334 / Wave G1 (web) — the F7 deadline extension rides the ``filing``
 * step-up prompt (report 4's L-09; the backend half is
 * tests/gst/test_f7_deadline_step_up_p334.py).
 *
 * The P330 D2 pattern carried to the last statutory seam: the hook skips
 * the two MFA-flavoured typed refusals (the prompt is the feedback — the
 * P174 duplicate-feedback doctrine), and the callsite captures the
 * extension payload, renders ``StepUpPrompt scope="filing"`` on the 403,
 * re-fires the SAME payload on verify, and routes the enrolment flavour
 * to the persistent panel.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { act, cleanup, fireEvent, render, renderHook, screen, within } from "@testing-library/react";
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

const extendMutateMock = vi.fn();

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
  useRequestF7: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useExtendF7Deadline: vi.fn(() => ({ mutate: extendMutateMock, isPending: false })),
  useAddRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeleteRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeclareFinal: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useTurnoverStatus: vi.fn(() => ({ data: undefined, isLoading: false })),
}));

/* eslint-disable @typescript-eslint/no-explicit-any -- test mocks */
function mockQuery(overrides: Record<string, unknown>): any {
  return { data: undefined, isLoading: false, isError: false, error: null, ...overrides };
}

const F7_ROW = {
  id: "f7aaaaaa-1111-4111-8111-111111111111",
  return_type: "F7",
  status: "DRAFT",
  period_start: "2026-11-01",
  period_end: "2026-11-30",
  filing_due_date: "2027-01-15",
  source_return: "f5bbbbbb-2222-4222-8222-222222222222",
};

const STEP_UP_403 = new ApiError(
  403,
  "This action needs a fresh two-factor code — verify with an authenticator code.",
  undefined,
  "mfa_step_up_required",
  { ttl_seconds: 300, scope: "filing" }
);

describe("P334 G1 — the F7 deadline extension's step-up lane", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    window.history.replaceState(null, "", "/reports/");
    vi.mocked(authModule.useAuth).mockReturnValue({
      user: { id: "u1", email: "filer@ledgersg.sg", full_name: "Filer" },
      organisations: [{ id: "org1", org: { id: "org1", name: "Org" } }],
      currentOrg: { id: "org1", name: "Org" },
      isAuthenticated: true,
      isLoading: false,
      hasPermission: () => true,
      switchOrg: vi.fn(),
      logout: vi.fn(),
    } as unknown as ReturnType<typeof authModule.useAuth>);
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(mockQuery({ data: undefined }));
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [F7_ROW], count: 1 } })
    );
  });
  afterEach(cleanup);

  async function renderAndOpenExtension() {
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={queryClient}>
        <ReportsClient />
      </QueryClientProvider>
    );
    const user = userEvent.setup();
    await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
    await user.click(await screen.findByRole("button", { name: /extend deadline/i }));
    const dialog = await screen.findByRole("dialog", { name: /extend the f7 deadline/i });
    const date = within(dialog).getByLabelText(/new deadline/i);
    fireEvent.change(date, { target: { value: "2027-02-20" } });
    await user.type(
      within(dialog).getByLabelText(/correspondence evidence/i),
      "IRAS officer Tan, case 2026-F7-0042"
    );
    await user.click(within(dialog).getByTestId("f7-deadline-submit"));
    return dialog;
  }

  it("the filing step-up refusal renders the prompt and verify re-fires the same payload", async () => {
    await renderAndOpenExtension();
    expect(extendMutateMock).toHaveBeenCalledTimes(1);
    const first = extendMutateMock.mock.calls[0];
    expect(first[0]).toMatchObject({
      returnId: F7_ROW.id,
      new_deadline: "2027-02-20",
      reason: "IRAS officer Tan, case 2026-F7-0042",
    });

    act(() => {
      (first[1] as { onError: (e: Error) => void }).onError(STEP_UP_403);
    });
    const verifyButton = await screen.findByTestId("step-up-verify-mock");
    expect(verifyButton.getAttribute("data-scope")).toBe("filing");
    expect(screen.queryByRole("dialog", { name: /extend the f7 deadline/i })).not.toBeInTheDocument();

    await userEvent.click(verifyButton);
    expect(extendMutateMock).toHaveBeenCalledTimes(2);
    expect(extendMutateMock.mock.calls[1][0]).toEqual(first[0]);
  });

  it("the retry's enrolment flavour routes to the persistent panel", async () => {
    await renderAndOpenExtension();
    const first = extendMutateMock.mock.calls[0];
    act(() => {
      (first[1] as { onError: (e: Error) => void }).onError(STEP_UP_403);
    });
    const verifyButton = await screen.findByTestId("step-up-verify-mock");
    await userEvent.click(verifyButton);
    const retry = extendMutateMock.mock.calls[1][1] as { onError: (e: Error) => void };
    act(() => {
      retry.onError(new ApiError(403, "Enrol first.", undefined, "mfa_enrolment_required"));
    });
    expect(screen.queryByTestId("step-up-verify-mock")).not.toBeInTheDocument();
    // P335/C2: the P334 row stopped here — true before the fix too (the
    // prompt was already gone and the hooks module is mocked, so no
    // toast could ever fire). The behaviour IS the persistent panel.
    expect(await screen.findByTestId("mfa-enrolment-required")).toBeInTheDocument();
    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ variant: "error", title: "Extending the deadline failed" })
    );
  });

  it("the hook itself skips the two MFA flavours and toasts every other failure once", async () => {
    const post = vi.spyOn(apiModule.api, "post");
    const wrapper = ({ children }: { children: React.ReactNode }) => (
      <QueryClientProvider client={new QueryClient()}>{children}</QueryClientProvider>
    );
    post.mockRejectedValueOnce(STEP_UP_403);
    // this file mocks the hooks module for the page rows — the REAL hook
    // is pulled through importActual for the hook-level contract
    const actual =
      await vi.importActual<typeof import("@/hooks/use-reports")>("@/hooks/use-reports");
    const { result } = renderHook(() => actual.useExtendF7Deadline("org1"), { wrapper });
    await act(async () => {
      await result.current
        .mutateAsync({ returnId: "r1", new_deadline: "2027-02-20", reason: "x" })
        .catch(() => undefined);
    });
    expect(toast).not.toHaveBeenCalled();

    post.mockRejectedValueOnce(
      new ApiError(400, "The new deadline is in the past.", undefined, "invalid_deadline")
    );
    await act(async () => {
      await result.current
        .mutateAsync({ returnId: "r1", new_deadline: "2020-01-01", reason: "x" })
        .catch(() => undefined);
    });
    expect(toast).toHaveBeenCalledTimes(1);
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({ variant: "error", title: "Extending the deadline failed" })
    );
    post.mockRestore();
  });
});
