/**
 * P326/Wave B — the filing dialog's residual-acknowledgment affordance
 * (the P325/L-3 API lane's own UI half).
 *
 * The P325 closure wired `residual_acknowledged` through the API (the
 * serializer boolean + the view tender + the service's typed 400
 * `residual_input_tax_unacknowledged` + the declaration attestation),
 * but the FRONTEND file lane never learned it: `useFileGSTReturn`'s
 * payload carried only the myTax reference, and a web filer on the
 * zero-basis residual state (residual input tax > 0 with NO
 * attribution basis — `recovery_rate` null) hit the typed 400 whose
 * remedy copy names a flag the UI provided no control to send.
 *
 * The fix's rows: the checkbox renders ONLY on the zero-basis state
 * (the quiet controls stay quiet); the unacknowledged submit never
 * reaches the mutation (the P176 required-reference gate's own
 * convention); the acknowledged submit's payload carries the flag; and
 * the typed 400 surfaces inline in the dialog (the belt-and-braces
 * server lane).
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, cleanup, within } from "@testing-library/react";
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
  useGSTReturn: vi.fn(),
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

const ORG = { id: "org-1", name: "P326 Org", gst_registered: true };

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

function apportionment(overrides: Record<string, unknown> = {}) {
  return {
    residual_input_tax: "450.00",
    taxable_supplies: "100000.00",
    total_supplies: "113000.00",
    recovery_rate: 97,
    apportioned_input_tax: "436.50",
    de_minimis_satisfied: false,
    ...overrides,
  };
}

function detailData(overrides: Record<string, unknown> = {}) {
  return {
    id: "ret-1",
    return_type: "F5",
    status: "COMPUTED",
    period_start: "2026-04-01",
    period_end: "2026-06-30",
    boxes: {},
    filing_amounts: {},
    apportionment: apportionment(),
    legacy_fallback_rows: 0,
    warnings: [],
    computed_at: "2026-07-01T00:00:00Z",
    filed_at: null,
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

async function openFilingDialog() {
  renderPage();
  await openF5Tab();
  const user = userEvent.setup();
  await user.click(await screen.findByRole("button", { name: "File" }));
  return screen.findByRole("dialog");
}

describe("P326 — the filing dialog's residual-acknowledgment affordance", () => {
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

  it("renders the acknowledgment checkbox on the zero-basis residual state (residual > 0, no rate)", async () => {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          apportionment: apportionment({
            residual_input_tax: "450.00",
            recovery_rate: null,
          }),
        }),
      })
    );
    const dialog = await openFilingDialog();
    const checkbox = await within(dialog).findByTestId(
      "residual-acknowledgment"
    );
    expect(checkbox).toBeInTheDocument();
    expect(
      await within(dialog).findByText(/no attribution basis this period/i)
    ).toBeInTheDocument();
  });

  it("stays quiet when a real attribution basis exists (the recovery_rate control)", async () => {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          apportionment: apportionment({
            residual_input_tax: "450.00",
            recovery_rate: 97,
          }),
        }),
      })
    );
    const dialog = await openFilingDialog();
    expect(
      within(dialog).queryByTestId("residual-acknowledgment")
    ).toBeNull();
  });

  it("stays quiet when the residual is zero (the zero-residual control)", async () => {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          apportionment: apportionment({
            residual_input_tax: "0.00",
            recovery_rate: null,
          }),
        }),
      })
    );
    const dialog = await openFilingDialog();
    expect(
      within(dialog).queryByTestId("residual-acknowledgment")
    ).toBeNull();
  });

  it("gates the submit client-side: the unacknowledged zero-basis state never reaches the mutation", async () => {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          apportionment: apportionment({
            residual_input_tax: "450.00",
            recovery_rate: null,
          }),
        }),
      })
    );
    const dialog = await openFilingDialog();
    const user = userEvent.setup();
    const reference = await within(dialog).findByLabelText(
      /mytax acknowledgement/i
    );
    await user.type(reference, "MTX-2026-000123");
    await user.click(await within(dialog).findByRole("button", { name: /mark as filed/i }));
    expect(fileMutateMock).not.toHaveBeenCalled();
    expect(
      await within(dialog).findByTestId("residual-unacknowledged-alert")
    ).toBeInTheDocument();
  });

  it("rides the acknowledgment through the mutation payload when checked", async () => {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          apportionment: apportionment({
            residual_input_tax: "450.00",
            recovery_rate: null,
          }),
        }),
      })
    );
    const dialog = await openFilingDialog();
    const user = userEvent.setup();
    const reference = await within(dialog).findByLabelText(
      /mytax acknowledgement/i
    );
    await user.type(reference, "MTX-2026-000123");
    const checkbox = await within(dialog).findByTestId(
      "residual-acknowledgment"
    );
    await user.click(checkbox);
    await user.click(await within(dialog).findByRole("button", { name: /mark as filed/i }));
    expect(fileMutateMock).toHaveBeenCalledWith(
      {
        returnId: "ret-1",
        filing_reference: "MTX-2026-000123",
        residual_acknowledged: true,
      },
      expect.objectContaining({ onSuccess: expect.any(Function) })
    );
  });

  it("surfaces the typed residual_input_tax_unacknowledged 400 inline (the server lane's belt and braces)", async () => {
    vi.mocked(reportHooks.useGSTReturn).mockReturnValue(
      mockQuery({
        data: detailData({
          apportionment: apportionment({
            residual_input_tax: "450.00",
            recovery_rate: null,
          }),
        }),
      })
    );
    // the dialog's submit is gated client-side — exercise the server
    // lane the way a stale-UI or raw-API caller would: the typed 400
    // keeps the dialog OPEN with the actionable copy
    fileMutateMock.mockImplementation(
      (
        _payload: unknown,
        opts: { onError: (e: Error) => void }
      ) => {
        opts.onError(
          new ApiError(
            400,
            "Residual input tax S$450.00 has no attribution basis this period…",
            undefined,
            "residual_input_tax_unacknowledged"
          )
        );
      }
    );
    const dialog = await openFilingDialog();
    const user = userEvent.setup();
    const checkbox = await within(dialog).findByTestId(
      "residual-acknowledgment"
    );
    // the checked path is the one that reaches the mutation (the gate
    // passes) — the server refusal then lands on the inline alert
    await user.click(checkbox);
    const reference = await within(dialog).findByLabelText(
      /mytax acknowledgement/i
    );
    await user.type(reference, "MTX-2026-000123");
    await user.click(await within(dialog).findByRole("button", { name: /mark as filed/i }));
    expect(
      await within(dialog).findByTestId("residual-unacknowledged-alert")
    ).toBeInTheDocument();
    // the dialog stays open on the typed refusal (the P154 doctrine)
    expect(screen.getByRole("dialog")).toBeInTheDocument();
  });
});
