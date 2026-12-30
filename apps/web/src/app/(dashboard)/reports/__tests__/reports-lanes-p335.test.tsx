/**
 * P335 / Waves C2 + C4 — the reports step-up lanes under fresh eyes.
 *
 *  - C2b the amend lane's captured-payload retry had no test at all: this
 *    row pins the observable half of the P334 E3 change — the dialog
 *    yields to the prompt, Verify re-fires the SAME payload, and the
 *    success closes the lane. (The E3 "clear on success" itself is
 *    UNOBSERVABLE by construction — a mutation that drops the clear
 *    stays green, because the prompt is already closed at verify and
 *    every re-arm sets a fresh payload. Recorded, not pretended.)
 *  - L2 the extend/amend step-up state survived an ORG SWITCH (the
 *    render-time reset at the org boundary cleared only the pagination
 *    offset): a prompt armed for org A stayed up, and Verify re-fired
 *    A's payload against B — a confusing 400 after a successful
 *    verification;
 *  - L3 the extend retry's `onSuccess` closed WHICHEVER dialog was open —
 *    a user who opened a second extension while the retry was in flight
 *    lost it under the success toast;
 *  - L4 a second 403 after verify re-rendered a bare prompt: the
 *    backend's remedy copy ("re-login is the remedy") never reached the
 *    screen;
 *  - L5 / L5b (found by the mutation pass over L3) the same success also
 *    cleared the captured payload AND the note UNCONDITIONALLY: a later
 *    arm's prompt — armed while the retry was in flight — lost its own
 *    payload, and its Verify became a silent no-op. The success now
 *    clears only ITS OWN payload; the note is never cleared there (it was
 *    cleared at verify, so a non-null note can only be a later arm's).
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "@/app/(dashboard)/reports/reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";
import { ApiError } from "@/lib/api-client";

const push = vi.fn();

vi.mock("@/providers/auth-provider", () => ({ useAuth: vi.fn() }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ push, replace: vi.fn(), prefetch: vi.fn() }),
}));
vi.mock("@/hooks/use-toast", () => ({ toast: vi.fn() }));
vi.mock("@/app/(dashboard)/_components/step-up-prompt", () => ({
  StepUpPrompt: (props: {
    onVerified: () => void;
    scope: string;
    note?: string;
  }) => (
    <button
      data-testid="step-up-verify-mock"
      data-scope={props.scope}
      data-note={props.note ?? ""}
      onClick={() => props.onVerified()}
    >
      verify
    </button>
  ),
}));

const extendMutateMock = vi.fn();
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

const F5_FILED = {
  id: "f5bbbbbb-2222-4222-8222-222222222222",
  return_type: "F5",
  status: "FILED",
  period_start: "2026-10-01",
  period_end: "2026-10-31",
  filing_due_date: "2026-11-30",
};

const F7_A = {
  id: "f7aaaaaa-1111-4111-8111-111111111111",
  return_type: "F7",
  status: "DRAFT",
  period_start: "2026-11-01",
  period_end: "2026-11-30",
  filing_due_date: "2027-01-15",
  source_return: F5_FILED.id,
};

const F7_B = { ...F7_A, id: "f7cccccc-3333-4333-8333-333333333333" };

const STEP_UP_403 = (message: string, scope = "filing") =>
  new ApiError(403, message, undefined, "mfa_step_up_required", {
    ttl_seconds: 300,
    scope,
  });

let currentOrg: { id: string; name: string } = { id: "org1", name: "Org One" };

let qc: QueryClient;
const tree = () => (
  <QueryClientProvider client={qc}>
    <ReportsClient />
  </QueryClientProvider>
);

/** ONE mounted tree: `rerender(tree())` is the org switch (the page
 * mounts `<ReportsClient />` without a key — the real-world shape). */
function renderClient() {
  qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(tree());
}

async function openGstTab() {
  const user = userEvent.setup();
  await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
  return user;
}

const extendButtons = () => screen.getAllByRole("button", { name: /extend deadline/i });

/** rows render in list order: A then B */
async function submitExtension(user: ReturnType<typeof userEvent.setup>, row: "A" | "B", reason: string) {
  await user.click(extendButtons()[row === "A" ? 0 : 1]);
  const dialog = await screen.findByRole("dialog", { name: /extend the f7 deadline/i });
  fireEvent.change(within(dialog).getByLabelText(/new deadline/i), {
    target: { value: "2027-02-20" },
  });
  await user.type(within(dialog).getByLabelText(/correspondence evidence/i), reason);
  await user.click(within(dialog).getByTestId("f7-deadline-submit"));
}

type Callbacks = { onSuccess?: () => void; onError: (e: Error) => void };
const callbacksOf = (call: unknown[]): Callbacks => call[1] as Callbacks;

describe("P335 C2 + C4 — the reports step-up lanes", () => {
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
      mockQuery({ data: { results: [F5_FILED, F7_A, F7_B], count: 3 } })
    );
  });
  afterEach(cleanup);

  it("C2b: the amend lane yields to the prompt and re-fires the SAME payload on verify (the observable half of P334 E3)", async () => {
    renderClient();
    const user = await openGstTab();
    await user.click(screen.getByRole("button", { name: "Amend" }));
    const dialog = await screen.findByRole("dialog");
    await user.type(within(dialog).getByLabelText(/reason/i), "Box 1 included an exempt supply");
    await user.click(within(dialog).getByRole("button", { name: /submit amendment/i }));

    expect(amendMutateMock).toHaveBeenCalledTimes(1);
    const first = amendMutateMock.mock.calls[0];
    expect(first[0]).toEqual({ returnId: F5_FILED.id, reason: "Box 1 included an exempt supply" });
    act(() => callbacksOf(first).onError(STEP_UP_403("Fresh code needed.", "gst_amend")));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    const verify = await screen.findByTestId("step-up-verify-mock");
    expect(verify.getAttribute("data-scope")).toBe("gst_amend");

    await user.click(verify);
    expect(amendMutateMock).toHaveBeenCalledTimes(2);
    expect(amendMutateMock.mock.calls[1][0]).toEqual(first[0]);
    act(() => callbacksOf(amendMutateMock.mock.calls[1]).onSuccess?.());
    expect(screen.queryByTestId("step-up-verify-mock")).not.toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("L2: an org switch clears the armed extend lane", async () => {
    const { rerender } = renderClient();
    const user = await openGstTab();
    await submitExtension(user, "A", "IRAS officer Tan, case 2026-F7-0042");
    act(() => callbacksOf(extendMutateMock.mock.calls[0]).onError(STEP_UP_403("Fresh code needed.")));
    expect(await screen.findByTestId("step-up-verify-mock")).toBeInTheDocument();

    currentOrg = { id: "org2", name: "Org Two" };
    rerender(tree()); // the SAME mounted tree, a different org
    expect(screen.queryByTestId("step-up-verify-mock")).not.toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("L3: the retry's success closes only ITS OWN dialog, not one opened since", async () => {
    renderClient();
    const user = await openGstTab();
    await submitExtension(user, "A", "IRAS officer Tan, case 2026-F7-0042");
    act(() => callbacksOf(extendMutateMock.mock.calls[0]).onError(STEP_UP_403("Fresh code needed.")));
    await user.click(await screen.findByTestId("step-up-verify-mock"));
    expect(extendMutateMock).toHaveBeenCalledTimes(2); // the retry is in flight

    // meanwhile the operator opens ANOTHER extension (row B)
    await user.click(extendButtons()[1]);
    // let the dialog mount (Radix renders the title on the next tick)
    await waitFor(() =>
      expect(screen.getByRole("dialog", { name: /extend the f7 deadline/i })).toBeInTheDocument()
    );

    act(() => callbacksOf(extendMutateMock.mock.calls[1]).onSuccess?.());
    expect(
      screen.getByRole("dialog", { name: /extend the f7 deadline/i })
    ).toBeInTheDocument();
  });

  it("L4: a second 403 after verify surfaces the backend's remedy copy in the prompt", async () => {
    renderClient();
    const user = await openGstTab();
    await submitExtension(user, "A", "IRAS officer Tan, case 2026-F7-0042");
    act(() => callbacksOf(extendMutateMock.mock.calls[0]).onError(STEP_UP_403("Fresh code needed.")));
    await user.click(await screen.findByTestId("step-up-verify-mock"));

    act(() => {
      callbacksOf(extendMutateMock.mock.calls[1]).onError(
        STEP_UP_403("Your session lineage changed — re-login is the remedy.")
      );
    });
    const prompt = await screen.findByTestId("step-up-verify-mock");
    expect(prompt.getAttribute("data-note")).toBe(
      "Your session lineage changed — re-login is the remedy."
    );
  });

  it("L5: the extend retry's success spares a LATER arm's captured payload (the L3 sibling)", async () => {
    renderClient();
    const user = await openGstTab();
    await submitExtension(user, "A", "IRAS officer Tan, case 2026-F7-0042");
    act(() => callbacksOf(extendMutateMock.mock.calls[0]).onError(STEP_UP_403("Fresh code needed.")));
    await user.click(await screen.findByTestId("step-up-verify-mock"));
    expect(extendMutateMock).toHaveBeenCalledTimes(2); // A's retry is in flight

    // meanwhile the operator arms a SECOND extension (row B)
    await submitExtension(user, "B", "IRAS officer Lim, case 2026-F7-0051");
    act(() => callbacksOf(extendMutateMock.mock.calls[2]).onError(STEP_UP_403("Fresh code again.")));
    expect(await screen.findByTestId("step-up-verify-mock")).toBeInTheDocument();

    // A's retry lands while B's prompt is up
    act(() => callbacksOf(extendMutateMock.mock.calls[1]).onSuccess?.());

    // B's prompt still carries B's payload AND its note: Verify re-fires B, and only B
    expect(screen.getByTestId("step-up-verify-mock").getAttribute("data-note")).toBe("Fresh code again.");
    await user.click(screen.getByTestId("step-up-verify-mock"));
    expect(extendMutateMock).toHaveBeenCalledTimes(4);
    expect(extendMutateMock.mock.calls[3][0]).toEqual(extendMutateMock.mock.calls[2][0]);
    expect(extendMutateMock.mock.calls[3][0].reason).toBe("IRAS officer Lim, case 2026-F7-0051");
  });

  it("L5b: the amend retry's success spares a LATER arm's captured payload", async () => {
    renderClient();
    const user = await openGstTab();
    await user.click(screen.getByRole("button", { name: "Amend" }));
    let dialog = await screen.findByRole("dialog");
    await user.type(within(dialog).getByLabelText(/reason/i), "First reason");
    await user.click(within(dialog).getByRole("button", { name: /submit amendment/i }));
    act(() => callbacksOf(amendMutateMock.mock.calls[0]).onError(STEP_UP_403("Fresh code needed.", "gst_amend")));
    await user.click(await screen.findByTestId("step-up-verify-mock"));
    expect(amendMutateMock).toHaveBeenCalledTimes(2); // A's retry is in flight

    // a second amendment is armed meanwhile
    await user.click(screen.getByRole("button", { name: "Amend" }));
    dialog = await screen.findByRole("dialog");
    await user.type(within(dialog).getByLabelText(/reason/i), "Second reason");
    await user.click(within(dialog).getByRole("button", { name: /submit amendment/i }));
    act(() => callbacksOf(amendMutateMock.mock.calls[2]).onError(STEP_UP_403("Fresh code again.", "gst_amend")));
    expect(await screen.findByTestId("step-up-verify-mock")).toBeInTheDocument();

    act(() => callbacksOf(amendMutateMock.mock.calls[1]).onSuccess?.());

    await user.click(screen.getByTestId("step-up-verify-mock"));
    expect(amendMutateMock).toHaveBeenCalledTimes(4);
    expect(amendMutateMock.mock.calls[3][0]).toEqual({ returnId: F5_FILED.id, reason: "Second reason" });
  });
});
