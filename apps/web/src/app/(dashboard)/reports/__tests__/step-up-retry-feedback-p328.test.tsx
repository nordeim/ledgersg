/**
 * P328/Wave B — the file step-up retry's feedback lane (the P327
 * skip's own blast radius, closed).
 *
 * The P327 skip removed the hook-level toast for
 * `residual_input_tax_unacknowledged` and `reviewer_filer_same` on
 * the grounds that the filing dialog's in-dialog surface IS the
 * feedback — but the STEP-UP RETRY path consumed that toast as its
 * own only feedback: the backend's gate ordering (the step-up gate
 * before the segregation gate) means an MFA-enabled filer's first
 * submit answers `mfa_step_up_required` WITHOUT the segregation gate
 * ever running; the verified retry then runs the downstream gates for
 * the FIRST time — with the filing dialog CLOSED (it yielded to the
 * prompt), the retry callsite handling only the MFA code, and the
 * hook now skipping the code: no feedback surface fired at all (the
 * filer verified their MFA code and nothing happened).
 *
 * The fix's rows: the retry hitting either skipped code toasts the
 * refusal's own message AT THE CALLSITE (the retry path's explicit
 * branch — the P176 blast-radius doctrine: every consumer of a removed
 * surface gets either the new surface or an explicit branch).
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { act, render, screen, cleanup, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "../reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";
import { toast } from "@/hooks/use-toast";
import { ApiError } from "@/lib/api-client";

vi.mock("@/providers/auth-provider", () => ({
  useAuth: vi.fn(),
}));

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

// the prompt's mock: a verify button whose click drives the REAL
// onVerified wiring — the component's own retry handler fires without
// re-implementing the ceremony here.
vi.mock("@/app/(dashboard)/_components/step-up-prompt", () => ({
  StepUpPrompt: (props: { onVerified: () => void }) => (
    <button
      data-testid="step-up-verify-mock"
      onClick={() => props.onVerified()}
    >
      verify
    </button>
  ),
}));

const fileMutateMock = vi.fn();

vi.mock("@/hooks/use-reports", () => ({
  useFinancialReport: vi.fn(),
  useAgedReport: vi.fn(),
  useGSTReturns: vi.fn(),
  useGenerateGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useFileGSTReturn: vi.fn(() => ({ mutate: fileMutateMock, isPending: false })),
  useGSTReturn: vi.fn(() => ({ data: undefined, isLoading: false })),
  useReviewGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAmendGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  usePayGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useSettlementPosition: vi.fn(() => ({
    data: undefined,
    isLoading: false,
  })),
  useLinkCashEvidence: vi.fn(() => ({
    mutate: vi.fn(),
    isPending: false,
  })),
  useCreateGSTReturnPeriods: vi.fn(() => ({
    mutate: vi.fn(),
    isPending: false,
  })),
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
  return {
    data: undefined,
    isLoading: false,
    isError: false,
    error: null,
    ...overrides,
  };
}

const ORG = { id: "org-1", name: "P328 Org", gst_registered: true };

function gstRow() {
  return {
    id: "ret-1",
    return_type: "F5",
    period_start: "2026-04-01",
    period_end: "2026-06-30",
    filing_due_date: "2026-07-31",
    status: "COMPUTED",
    box4_total_supplies: "113000.0000",
    net_gst: "0.0000",
  };
}

function renderPage() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <ReportsClient />
    </QueryClientProvider>
  );
}

async function openF5Tab() {
  const user = userEvent.setup();
  await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
}

async function openFilingDialogAndSubmit() {
  renderPage();
  await openF5Tab();
  const user = userEvent.setup();
  await user.click(await screen.findByRole("button", { name: "File" }));
  const dialog = await screen.findByRole("dialog");
  const reference = await within(dialog).findByLabelText(
    /mytax acknowledgement/i
  );
  await user.type(reference, "MTX-2026-000123");
  await user.click(
    await within(dialog).findByRole("button", { name: /mark as filed/i })
  );
  return dialog;
}

/** Drive the full step-up cycle: the first refusal captures the pending
 * payload, the mocked prompt's verify click re-fires the retry. */
async function driveStepUpRetry(retryRefusal: ApiError) {
  const dialog = await openFilingDialogAndSubmit();
  // the first refusal: the typed 403 step-up demand (the gate ordering
  // — the segregation/residual gates have NOT run yet on this path)
  const first = fileMutateMock.mock.calls[0];
  const stepUp403 = new ApiError(
    403,
    "This action needs a fresh two-factor code — verify with an authenticator code.",
    undefined,
    "mfa_step_up_required",
    { ttl_seconds: 300, scope: "filing" }
  );
  // P330/E3: the manual callback drives ride act() — the state
  // update a mutation callback triggers is a React update under test
  act(() => {
    (first[1] as { onError: (e: Error) => void }).onError(stepUp403);
  });

  // the prompt now renders (the dialog yielded) — the mock's verify
  // click drives the REAL onVerified wiring: the retry re-fires the
  // mutation with the captured payload
  const verifyButton = await screen.findByTestId("step-up-verify-mock");
  await userEvent.click(verifyButton);

  // the retry's refusal — the downstream gates running for the first
  // time on this path
  const retry = fileMutateMock.mock.calls[1];
  act(() => {
    (retry[1] as { onError: (e: Error) => void }).onError(retryRefusal);
  });
  return dialog;
}

describe("P328 — the file step-up retry's feedback lane (the P327 skip's blast radius)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: ORG,
      isLoading: false,
      hasPermission: (permission: string) =>
        permission === "can_file_gst" || permission === "can_view_reports",
    } as unknown as ReturnType<typeof authModule.useAuth>);
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
      mockQuery({ data: { results: [gstRow()], count: 1 } })
    );
  });

  afterEach(() => cleanup());

  it("the retry's reviewer_filer_same refusal toasts the refusal at the callsite (never the silent dead end)", async () => {
    // the reviewer==filer state is stable across both attempts — it
    // simply never got evaluated before the MFA gate; the retry is
    // where it surfaces, the filing dialog is CLOSED there, and the
    // P327 hook-level skip silenced the only remaining surface.
    const refusal = new ApiError(
      400,
      "The reviewer and the filer must be different people — have another member with filing rights file this return.",
      undefined,
      "reviewer_filer_same"
    );
    await driveStepUpRetry(refusal);

    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        title: expect.stringMatching(/filing refused/i),
        description: expect.stringMatching(/reviewer and the filer/i),
        variant: "error",
      })
    );
  });

  it("the retry's residual_input_tax_unacknowledged refusal toasts the same lane (the twin row)", async () => {
    // the residual gate cannot normally hit at the retry (the captured
    // payload carries the attestation) — but a stale-captured payload
    // or a raw-API re-fire can reach it; the twin row pins the branch
    // so the code never rides a silent lane in ANY shape.
    const refusal = new ApiError(
      400,
      "Residual input tax S$450.00 has no attribution basis this period — acknowledge the un-attributed residual to file.",
      undefined,
      "residual_input_tax_unacknowledged"
    );
    await driveStepUpRetry(refusal);

    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        title: expect.stringMatching(/filing refused/i),
        description: expect.stringMatching(/no attribution basis/i),
        variant: "error",
      })
    );
  });
});
