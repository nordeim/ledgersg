/**
 * P154 (audit 1's M-07): the segregation refusal's in-dialog surface —
 * the typed `reviewer_filer_same` 400 keeps the filing dialog OPEN and
 * renders the actionable copy (another member with filing rights must
 * file the return) instead of the generic failure toast. The dialog
 * still closes on success or cancel; the copy re-arms on a fresh
 * submit attempt.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, cleanup } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "../reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";
import { ApiError } from "@/lib/api-client";

vi.mock("@/providers/auth-provider", () => ({
  useAuth: vi.fn(),
}));

const fileMutateMock = vi.fn();

vi.mock("@/hooks/use-reports", () => ({
  useFinancialReport: vi.fn(),
  useAgedReport: vi.fn(),
  useGSTReturns: vi.fn(),
  useGenerateGSTReturn: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useFileGSTReturn: vi.fn(() => ({ mutate: fileMutateMock, isPending: false })),
  // P326/Wave B: the filing dialog's own detail read — the default
  // shape keeps the pre-existing rows' cache quiet (the dialog is
  // closed there; the zero-basis lane mocks its own detail).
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
  // P319/D: the four new flows' own hooks (the reports-client
  // imports them — the partial mock must carry them too)
  useRequestF7: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useExtendF7Deadline: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useAddRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeleteRetainedAsset: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useDeclareFinal: vi.fn(() => ({ mutate: vi.fn(), isPending: false })),
  useTurnoverStatus: vi.fn(() => ({ data: undefined, isLoading: false }))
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

const ORG = { id: "org-1", name: "Reports Org", gst_registered: true };

function gstRow(status: string) {
  return {
    id: "ret-1",
    period_start: "2026-01-01",
    period_end: "2026-01-31",
    filing_due_date: "2026-02-28",
    status,
    box4_total_supplies: "1090.0000",
    net_gst: "90.0000",
  };
}

function mockReturns(status: string) {
  vi.mocked(reportHooks.useGSTReturns).mockReturnValue(
    mockQuery({ data: { results: [gstRow(status)], count: 1 } })
  );
}

async function openF5Tab() {
  const user = userEvent.setup();
  await user.click(await screen.findByRole("tab", { name: /gst f5/i }));
}

async function openFilingDialog() {
  const user = userEvent.setup();
  await user.click(await screen.findByRole("button", { name: "File" }));
  return user;
}

describe("P154 — the segregation refusal in the filing dialog (audit 1's M-07)", () => {
  beforeEach(() => {
    vi.mocked(reportHooks.useGSTDeadlines).mockReturnValue(
      mockQuery({ data: { results: [], count: 0 } })
    );
    vi.clearAllMocks();
    vi.mocked(authModule.useAuth).mockReturnValue({
      currentOrg: ORG,
      isLoading: false,
      hasPermission: (permission: string) => permission === "can_file_gst",
    } as unknown as ReturnType<typeof authModule.useAuth>);
    vi.mocked(reportHooks.useFinancialReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
    vi.mocked(reportHooks.useAgedReport).mockReturnValue(
      mockQuery({ data: undefined })
    );
  });

  afterEach(() => cleanup());

  it("renders the actionable copy and stays open on the typed refusal", async () => {
    mockReturns("REVIEWED");
    renderPage();
    await openF5Tab();
    const user = await openFilingDialog();

    // P176 in-step: the filing reference is REQUIRED now — the compliant
    // payload shape (the segregation refusal fires only past the gate)
    await user.type(
      await screen.findByLabelText(/mytax acknowledgement/i),
      "P154-SEG-1"
    );

    fileMutateMock.mockImplementation(
      (_payload: unknown, opts: { onError: (e: Error) => void }) => {
        opts.onError(
          new ApiError(400, "The reviewer and the filer must be different people…", undefined, "reviewer_filer_same")
        );
      }
    );

    await user.click(await screen.findByRole("button", { name: /mark as filed/i }));

    const refusal = await screen.findByTestId("segregation-refusal");
    expect(refusal).toBeInTheDocument();
    expect(refusal.textContent).toMatch(/segregation of duties/i);
    expect(refusal.textContent).toMatch(/another member/i);
    // P248 in-step: the generic flavour never renders the
    // sole-filer break-glass line (the flavour pin)
    expect(
      screen.queryByTestId("segregation-sole-filer")
    ).not.toBeInTheDocument();
    // the dialog stays open (no success close on a refused filing)
    expect(screen.getByRole("button", { name: /mark as filed/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Cancel" })).toBeInTheDocument();
  });

  it("P248 — the sole-filer four-eyes flavour links the break-glass settings card", async () => {
    mockReturns("REVIEWED");
    renderPage();
    await openF5Tab();
    const user = await openFilingDialog();

    await user.type(
      await screen.findByLabelText(/mytax acknowledgement/i),
      "P248-BG-1"
    );

    fileMutateMock.mockImplementation(
      (_payload: unknown, opts: { onError: (e: Error) => void }) => {
        // the backend's own sole-filer flavour — the remedy copy
        // names the break-glass record (four-eyes ENFORCED, census 1)
        opts.onError(
          new ApiError(
            400,
            "The reviewer and the filer must be different people (four-eyes filing is ENFORCED for this organisation — the sole filer must record the explicit sole-filer break-glass…)",
            undefined,
            "reviewer_filer_same"
          )
        );
      }
    );

    await user.click(await screen.findByRole("button", { name: /mark as filed/i }));

    const soleFiler = await screen.findByTestId("segregation-sole-filer");
    expect(soleFiler.textContent).toMatch(/sole-filer four-eyes/i);
    // the settings link — the BreakGlassCard's own path
    const link = screen.getByRole("link", { name: "Settings" });
    expect(link).toHaveAttribute("href", "/settings");
    // the generic segregation copy still stands (both lines)
    expect(screen.getByTestId("segregation-refusal")).toBeInTheDocument();
  });

  it("re-arms: a fresh submit attempt clears the previous refusal", async () => {
    mockReturns("REVIEWED");
    renderPage();
    await openF5Tab();
    const user = await openFilingDialog();

    // P176 in-step: the compliant payload shape (the reference is required)
    await user.type(
      await screen.findByLabelText(/mytax acknowledgement/i),
      "P154-SEG-2"
    );

    fileMutateMock
      .mockImplementationOnce(
        (_payload: unknown, opts: { onError: (e: Error) => void }) => {
          opts.onError(
            new ApiError(400, "segregation refusal", undefined, "reviewer_filer_same")
          );
        }
      )
      .mockImplementationOnce(
        (_payload: unknown, opts: { onSuccess: () => void }) => {
          opts.onSuccess();
        }
      );

    await user.click(await screen.findByRole("button", { name: /mark as filed/i }));
    expect(await screen.findByTestId("segregation-refusal")).toBeInTheDocument();

    await user.click(await screen.findByRole("button", { name: /mark as filed/i }));
    // the success closes the dialog — the refusal state is cleared
    // with it (no stale copy on the next filing dialog)
    expect(
      screen.queryByTestId("segregation-refusal")
    ).not.toBeInTheDocument();
  });

  it("a non-typed filing error renders NO segregation copy (the scope pin)", async () => {
    mockReturns("REVIEWED");
    renderPage();
    await openF5Tab();
    const user = await openFilingDialog();

    // P176 in-step: the compliant payload shape (the mutation must
    // genuinely fire for this row to keep discriminating power)
    await user.type(
      await screen.findByLabelText(/mytax acknowledgement/i),
      "P154-SEG-3"
    );

    fileMutateMock.mockImplementation(
      (_payload: unknown, opts: { onError: (e: Error) => void }) => {
        opts.onError(new Error("Some other failure"));
      }
    );

    await user.click(await screen.findByRole("button", { name: /mark as filed/i }));

    // the mutation fired (the scope pin keeps its discriminating power)
    expect(fileMutateMock).toHaveBeenCalledTimes(1);
    expect(
      screen.queryByTestId("segregation-refusal")
    ).not.toBeInTheDocument();
  });

  it("cancelling dismisses the refusal with the dialog", async () => {
    mockReturns("REVIEWED");
    renderPage();
    await openF5Tab();
    const user = await openFilingDialog();

    // P176 in-step: the compliant payload shape (the reference is required)
    await user.type(
      await screen.findByLabelText(/mytax acknowledgement/i),
      "P154-SEG-4"
    );

    fileMutateMock.mockImplementation(
      (_payload: unknown, opts: { onError: (e: Error) => void }) => {
        opts.onError(
          new ApiError(400, "segregation refusal", undefined, "reviewer_filer_same")
        );
      }
    );

    await user.click(await screen.findByRole("button", { name: /mark as filed/i }));
    expect(await screen.findByTestId("segregation-refusal")).toBeInTheDocument();

    await user.click(await screen.findByRole("button", { name: "Cancel" }));
    expect(
      screen.queryByTestId("segregation-refusal")
    ).not.toBeInTheDocument();
  });
});
