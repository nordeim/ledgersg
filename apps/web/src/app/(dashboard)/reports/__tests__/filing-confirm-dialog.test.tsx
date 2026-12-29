/**
 * P145 (audit 1's H-02/H-03): the filing-confirmation dialog — the
 * one-click FILED transition is gone. The dialog discloses the period
 * lock + the myTax transcription boundary (LedgerSG does not submit to
 * IRAS) and collects the optional acknowledgement; the File button is
 * gated to COMPUTED/REVIEWED (mirroring the service-side gate triplet).
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, cleanup } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ReportsClient } from "../reports-client";
import * as reportHooks from "@/hooks/use-reports";
import * as authModule from "@/providers/auth-provider";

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
  // P150/Leg B: the payment mutation (the dialog's own)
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

describe("P145 — the filing-confirmation dialog (audit 1's H-02/H-03)", () => {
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

  it("opens the disclosure dialog from the File click (never a one-click mutation)", async () => {
    mockReturns("COMPUTED");
    renderPage();
    await openF5Tab();
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "File" }));
    expect(
      await screen.findByText(/does not submit to IRAS/i)
    ).toBeInTheDocument();
    expect(screen.getByText(/locks the period/i)).toBeInTheDocument();
    expect(fileMutateMock).not.toHaveBeenCalled();
  });

  it("rides the optional acknowledgement through the mutation", async () => {
    mockReturns("COMPUTED");
    renderPage();
    await openF5Tab();
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "File" }));
    const input = await screen.findByLabelText(/mytax acknowledgement/i);
    await user.type(input, "MTX-2026-000123");
    await user.click(await screen.findByRole("button", { name: /mark as filed/i }));
    expect(fileMutateMock).toHaveBeenCalledWith(
      { returnId: "ret-1", filing_reference: "MTX-2026-000123" },
      expect.objectContaining({ onSuccess: expect.any(Function) })
    );
  });

  it("gates the File button to COMPUTED/REVIEWED rows", async () => {
    mockReturns("DRAFT");
    renderPage();
    await openF5Tab();
    const button = await screen.findByRole("button", { name: "File" });
    expect(button).toBeDisabled();
    expect(
      screen.getByTitle(/Only COMPUTED or REVIEWED returns can be filed/i)
    ).toBeDisabled();
  });

  it("cancels without mutating", async () => {
    mockReturns("COMPUTED");
    renderPage();
    await openF5Tab();
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "File" }));
    await user.click(await screen.findByRole("button", { name: "Cancel" }));
    expect(fileMutateMock).not.toHaveBeenCalled();
  });
});

// ---------------------------------------------------------------------------
// P176 / Leg D (audit 1's H-03 residual) — the filing reference is
// REQUIRED: IRAS e-filing always yields an acknowledgement reference;
// recording it is the statutory evidence the P151 declaration promised.
// The API boundary refuses a missing/blank reference (a 400 naming the
// field); the dialog gates it client-side first (never a wasted round
// trip), and the label stops saying "(optional)".
// ---------------------------------------------------------------------------

describe("P176 — the filing reference is required (the H-03 residual)", () => {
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

  it("an empty reference refuses to file (the client-side gate, never a wasted round trip)", async () => {
    mockReturns("COMPUTED");
    renderPage();
    await openF5Tab();
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "File" }));
    // the input is present but EMPTY — the submit must refuse
    await user.click(await screen.findByRole("button", { name: /mark as filed/i }));
    expect(fileMutateMock).not.toHaveBeenCalled();
    expect(
      await screen.findByTestId("filing-reference-required")
    ).toBeInTheDocument();
  });

  it("a whitespace-only reference refuses to file too", async () => {
    mockReturns("COMPUTED");
    renderPage();
    await openF5Tab();
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "File" }));
    const input = await screen.findByLabelText(/mytax acknowledgement/i);
    await user.type(input, "   ");
    await user.click(await screen.findByRole("button", { name: /mark as filed/i }));
    expect(fileMutateMock).not.toHaveBeenCalled();
  });

  it("the label no longer says optional (the product surface stopped instructing the evidence is disposable)", async () => {
    mockReturns("COMPUTED");
    renderPage();
    await openF5Tab();
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "File" }));
    const label = await screen.findByText(/mytax acknowledgement/i, {
      selector: "label",
    });
    expect(label.textContent?.toLowerCase()).not.toContain("optional");
  });
});
