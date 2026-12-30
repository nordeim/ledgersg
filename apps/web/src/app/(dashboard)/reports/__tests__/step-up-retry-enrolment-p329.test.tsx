/**
 * P329 — the step-up retry's enrolment lane (the P328 Wave B closure's
 * own missing third code, closed).
 *
 * The two reports-page step-up retry handlers leave the enrolment code
 * unhandled while their hooks skip it: `handleFilingStepUpVerified`
 * (the P328 Wave B closure) handles the MFA re-prompt + the two
 * P327-skipped codes but NOT `mfa_enrolment_required`, and
 * `handlePayStepUpVerified` handles only the MFA re-prompt — while
 * `useFileGSTReturn` and `usePayGSTReturn` both SKIP the enrolment
 * code at hook level (the P177 row: "the panel IS the feedback").
 * At the RETRY the panel does NOT render — `setEnrolmentRequired` is
 * set only by the first-submit dialog branches, which do not run on
 * the retry path — so a retry meeting the typed 403 has NO feedback
 * surface at all: the filer/payer verified their MFA code and nothing
 * happened. The banking forms carry the branch already
 * (`receive-payment-form.tsx:221-228` — its own comment names the
 * doctrine: "every retry path handles the typed refusals it can meet",
 * the P176 pattern doctrine); the reports page is the lane the
 * doctrine never reached.
 *
 * The fix's rows: both retry handlers' `mfa_enrolment_required` branch
 * renders the persistent EnrolmentRequiredPanel
 * (`data-testid="mfa-enrolment-required"`) — the enrolment-window story
 * + the manager-rescue remedy — and clears the captured pending
 * payload (a later verify never re-fires it).
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { act, render, screen, cleanup, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "../reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";
import { ApiError } from "@/lib/api-client";

vi.mock("@/providers/auth-provider", () => ({
  useAuth: vi.fn(),
}));

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

// the prompt's mock: a verify button whose click drives the REAL
// onVerified wiring — the component's own retry handler fires without
// re-implementing the ceremony here (the P328 family's own idiom).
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
const payMutateMock = vi.fn();

vi.mock("@/hooks/use-reports", () => ({
  useFinancialReport: vi.fn(),
  useAgedReport: vi.fn(),
  useGSTReturns: vi.fn(),
  useGenerateGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useFileGSTReturn: vi.fn(() => ({ mutate: fileMutateMock, isPending: false })),
  useGSTReturn: vi.fn(() => ({ data: undefined, isLoading: false })),
  useReviewGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAmendGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  usePayGSTReturn: vi.fn(() => ({ mutate: payMutateMock, isPending: false })),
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

const ORG = { id: "org-1", name: "P329 Org", gst_registered: true };

function gstRow(overrides: Record<string, unknown> = {}) {
  return {
    id: "ret-1",
    return_type: "F5",
    period_start: "2026-04-01",
    period_end: "2026-06-30",
    filing_due_date: "2026-07-31",
    status: "COMPUTED",
    box4_total_supplies: "113000.0000",
    net_gst: "900.0000",
    ...overrides,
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

const STEP_UP_403 = () =>
  new ApiError(
    403,
    "This action needs a fresh two-factor code — verify with an authenticator code.",
    undefined,
    "mfa_step_up_required",
    { ttl_seconds: 300, scope: "filing" }
  );

const ENROLMENT_403 = () =>
  new ApiError(
    403,
    "Your organisation requires two-factor authentication for your role.",
    undefined,
    "mfa_enrolment_required"
  );

/** Drive the filing step-up cycle: submit → step-up refusal → verify
 * click → the retry fires; the retry's refusal is handed to the retry's
 * own onError. */
async function driveFilingRetry(retryRefusal: ApiError) {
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
  const first = fileMutateMock.mock.calls[0];
  // P330/E3: the manual callback drives ride act()
  act(() => {
    (first[1] as { onError: (e: Error) => void }).onError(STEP_UP_403());
  });

  const verifyButton = await screen.findByTestId("step-up-verify-mock");
  await userEvent.click(verifyButton);

  const retry = fileMutateMock.mock.calls[1];
  act(() => {
    (retry[1] as { onError: (e: Error) => void }).onError(retryRefusal);
  });
}

/** Drive the pay step-up cycle: Record payment → submit → step-up
 * refusal → verify click → the retry fires; the retry's refusal is
 * handed to the retry's own onError. The Record payment button rides
 * the FILED row (its own gating). */
async function drivePayRetry(retryRefusal: ApiError) {
  vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
    mockQuery({
      data: { results: [gstRow({ status: "FILED", net_gst: "900.0000" })], count: 1 },
    })
  );
  renderPage();
  await openF5Tab();
  const user = userEvent.setup();
  await user.click(await screen.findByRole("button", { name: "Record payment" }));
  const dialog = await screen.findByRole("dialog");
  const reference = await within(dialog).findByLabelText(/reference/i);
  await user.type(reference, "GIRO-2026-01");
  await user.click(
    await within(dialog).findByRole("button", { name: /^record payment$/i })
  );
  const first = payMutateMock.mock.calls[0];
  act(() => {
    (first[1] as { onError: (e: Error) => void }).onError(
      new ApiError(
        403,
        "This action needs a fresh two-factor code — verify with an authenticator code.",
        undefined,
        "mfa_step_up_required",
        { ttl_seconds: 300, scope: "gst_payment" }
      )
    );
  });

  const verifyButton = await screen.findByTestId("step-up-verify-mock");
  await userEvent.click(verifyButton);

  const retry = payMutateMock.mock.calls[1];
  act(() => {
    (retry[1] as { onError: (e: Error) => void }).onError(retryRefusal);
  });
}

describe("P329 — the step-up retry's enrolment lane (the P328 closure's missing third code)", () => {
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

  it("the FILING retry's mfa_enrolment_required renders the enrolment panel (never the silent dead end)", async () => {
    await driveFilingRetry(ENROLMENT_403());

    // the persistent EnrolmentRequiredPanel must render — the
    // enrolment-window story + the manager-rescue remedy (currently
    // NOTHING renders at the retry: the hook skips the code, the
    // callsite has no branch, the panel state is never set)
    const panel = await screen.findByTestId("mfa-enrolment-required");
    expect(panel).toBeInTheDocument();
    expect(
      await within(panel).findByText(/enrolment window/i)
    ).toBeInTheDocument();
  });

  it("the PAY retry's mfa_enrolment_required renders the same panel (the twin row)", async () => {
    await drivePayRetry(ENROLMENT_403());

    const panel = await screen.findByTestId("mfa-enrolment-required");
    expect(panel).toBeInTheDocument();
    expect(
      await within(panel).findByText(/enrolment window/i)
    ).toBeInTheDocument();
  });
});
