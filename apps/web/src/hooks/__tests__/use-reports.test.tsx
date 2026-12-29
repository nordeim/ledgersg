/**
 * P8/R-7 + R-8: reports hooks — the real financial/aged/GST-returns
 * contracts. The pre-P8 page had zero data wiring (dead Generate buttons)
 * and two dormant hooks pointed at endpoints that do not exist
 * (/gst/f5-compute/, /audit-log/).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor, act } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import * as apiClient from "@/lib/api-client";
import { toast } from "@/hooks/use-toast";
import {
  useFinancialReport,
  useAgedReport,
  useGSTReturns,
  useGSTReturn,
  useCreateGSTReturnPeriods,
  useF7Proposal,
  useGenerateGSTReturn,
  useFileGSTReturn,
  usePayGSTReturn,
  useLinkCashEvidence,
} from "../use-reports";

vi.mock("@/lib/api-client", async (importOriginal) => {
  // P175: the REAL ApiError class must ride through the mock — the
  // file/pay hooks' onError branches on `error instanceof ApiError`
  // for the typed-403 skip (the P174 banking mock's own doctrine: a
  // stub module leaves ApiError undefined and the instanceof throws).
  const actual = await importOriginal<typeof import("@/lib/api-client")>();
  return {
    ...actual,
    api: {
      get: vi.fn(),
      post: vi.fn(),
    },
    endpoints: {
      reports: (orgId: string) => ({
        financial: `/api/v1/${orgId}/reports/financial/`,
        aged: `/api/v1/${orgId}/reports/aged/`,
      }),
      gst: (orgId: string) => ({
        returns: `/api/v1/${orgId}/gst/returns/`,
        returnDetail: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/`,
        returnFile: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/file/`,
        returnPay: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/pay/`,
        f7Proposal: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/f7-proposal/`,
        // P328/Wave A: the settlement link lane's own builder (the
        // allocation-link-cash endpoint the hook posts to)
        allocationLinkCash: (returnId: string, allocationId: string) =>
          `/api/v1/${orgId}/gst/returns/${returnId}/settlement/allocations/${allocationId}/link-cash/`,
      }),
    },
  };
});

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    );
  };
}

describe("use-reports (P8/R-7)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("useFinancialReport calls the financial endpoint with typed params", async () => {
    vi.mocked(apiClient.api.get).mockResolvedValue({
      report_type: "profit_loss",
      data: { sections: { revenue: [], expenses: [] }, revenue_total: "0.0000" },
    });

    const { result } = renderHook(
      () =>
        useFinancialReport("org-1", "profit_loss", {
          start_date: "2024-01-01",
          end_date: "2024-12-31",
        }),
      { wrapper: createWrapper() }
    );

    await waitFor(() => expect(result.current.data).toBeDefined());
    expect(apiClient.api.get).toHaveBeenCalledWith(
      "/api/v1/org-1/reports/financial/?report_type=profit_loss&start_date=2024-01-01&end_date=2024-12-31"
    );
  });

  it("useFinancialReport stays disabled without an org", () => {
    const { result } = renderHook(() => useFinancialReport(null, "profit_loss"), {
      wrapper: createWrapper(),
    });
    expect(result.current.data).toBeUndefined();
    expect(apiClient.api.get).not.toHaveBeenCalled();
  });

  it("useAgedReport calls the aged endpoint with type + as_at", async () => {
    vi.mocked(apiClient.api.get).mockResolvedValue({
      type: "receivables",
      results: [],
      totals: {},
    });

    const { result } = renderHook(
      () => useAgedReport("org-1", "payables", "2024-03-31"),
      { wrapper: createWrapper() }
    );

    await waitFor(() => expect(result.current.data).toBeDefined());
    expect(apiClient.api.get).toHaveBeenCalledWith(
      "/api/v1/org-1/reports/aged/?type=payables&as_at=2024-03-31"
    );
  });

  it("useGSTReturns lists returns for a year", async () => {
    vi.mocked(apiClient.api.get).mockResolvedValue({ results: [], count: 0 });

    const { result } = renderHook(() => useGSTReturns("org-1", 2024), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.data).toBeDefined());
    expect(apiClient.api.get).toHaveBeenCalledWith(
      "/api/v1/org-1/gst/returns/?year=2024"
    );
  });

  it("useGenerateGSTReturn posts to the detail endpoint with force", async () => {
    vi.mocked(apiClient.api.post).mockResolvedValue({
      message: "computed",
      return: { id: "r1", status: "COMPUTED" },
    });

    const { result } = renderHook(() => useGenerateGSTReturn("org-1"), {
      wrapper: createWrapper(),
    });
    result.current.mutate("r1");

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(apiClient.api.post).toHaveBeenCalledWith(
      "/api/v1/org-1/gst/returns/r1/?force=true",
      {}
    );
  });

  it("P326: the file hook rides the residual_acknowledged attestation through the POST body (the L-3 UI half)", async () => {
    // P326/Wave B (the P325/L-3 API lane's own UI half): the payload's
    // boolean rides the file endpoint's body verbatim — the dialog's
    // checkbox is the lane the typed 400's remedy copy names.
    vi.mocked(apiClient.api.post).mockResolvedValueOnce({} as never);

    const { result } = renderHook(() => useFileGSTReturn("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({
        returnId: "r1",
        filing_reference: "MTX-2026-000123",
        residual_acknowledged: true,
      });
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(apiClient.api.post).toHaveBeenCalledWith(
      "/api/v1/org-1/gst/returns/r1/file/",
      {
        filing_reference: "MTX-2026-000123",
        residual_acknowledged: true,
      }
    );
  });

  it("P175: the file hook's typed 403 step-up refusal is NOT a failure toast (the dialog's prompt contract)", async () => {
    // P175 (the cycle's NEW-E): the file/pay hooks follow the P174
    // allocate doctrine — a typed mfa_step_up_required refusal is the
    // consumer's StepUpPrompt contract, never a bare failure toast
    // firing alongside the prompt.
    const { ApiError } = await import("@/lib/api-client");
    const typed403 = new ApiError(
      403,
      "This action needs a fresh two-factor code — verify with an authenticator code.",
      undefined,
      "mfa_step_up_required",
      { ttl_seconds: 300, scope: "filing" }
    );

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(typed403);

    const { result } = renderHook(() => useFileGSTReturn("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({ returnId: "r1" });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Filing failed" })
    );
  });

  it("P175: the pay hook's typed 403 step-up refusal is NOT a failure toast (the dialog's prompt contract)", async () => {
    const { ApiError } = await import("@/lib/api-client");
    const typed403 = new ApiError(
      403,
      "This action needs a fresh two-factor code — verify with an authenticator code.",
      undefined,
      "mfa_step_up_required",
      { ttl_seconds: 300, scope: "gst_payment" }
    );

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(typed403);

    const { result } = renderHook(() => usePayGSTReturn("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({
        returnId: "r1",
        payment_date: "2026-03-01",
        payment_amount: "900.0000",
        payment_reference: "GIRO-1",
      });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Recording the payment failed" })
    );
  });

  it("P177: the file hook's typed mfa_enrolment_required refusal is NOT a failure toast (the panel's contract)", async () => {
    // P177 (forward item 5, the five-surface batch): the enrolment
    // flavour renders the persistent enrolment-required panel in the
    // reports client — the panel IS the feedback (the P175/P176
    // duplicate-feedback doctrine, extended to the enrolment code).
    const { ApiError } = await import("@/lib/api-client");
    const enrolment403 = new ApiError(
      403,
      "Your organisation requires two-factor authentication for your role.",
      undefined,
      "mfa_enrolment_required"
    );

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(enrolment403);

    const { result } = renderHook(() => useFileGSTReturn("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({ returnId: "r1" });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Filing failed" })
    );
  });

  it("P327: the file hook's typed residual_input_tax_unacknowledged refusal is NOT a failure toast (the dialog's inline alert is the feedback)", async () => {
    // P327 (the P326 residual-acknowledgment lane's own duplicate-
    // feedback residual): the typed 400 keeps the filing dialog OPEN
    // with the inline residual alert (reports-client's belt-and-braces
    // lane) — the P175/P177 doctrine extended to the filing dialog's
    // own refusal codes. The hook-level generic toast fired ALONGSIDE
    // it (both TanStack callbacks run on the same refusal), doubling
    // the feedback surface on the round trip the client gate could
    // not save.
    const { ApiError } = await import("@/lib/api-client");
    const typed400 = new ApiError(
      400,
        "Residual input tax S$135.0000 has no attribution basis this "
        + "period — acknowledge the un-attributed residual to file.",
      undefined,
      "residual_input_tax_unacknowledged"
    );

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(typed400);

    const { result } = renderHook(() => useFileGSTReturn("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({ returnId: "r1" });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Filing failed" })
    );
  });

  it("P327: the file hook's typed reviewer_filer_same refusal is NOT a failure toast (the dialog's segregation disclosure is the feedback)", async () => {
    // P327 (the P154 lane's own duplicate-feedback residual, the same
    // class): the segregation refusal's own test header says "instead
    // of the generic failure toast" — but the dialog-level handler and
    // the hook-level toast BOTH fired on the real round trip (the
    // dialog tests mock the hook, so only the hook-level rows can pin
    // the skip).
    const { ApiError } = await import("@/lib/api-client");
    const typed400 = new ApiError(
      400,
      "The reviewer and the filer must be different people — have "
      + "another member with filing rights file this return.",
      undefined,
      "reviewer_filer_same"
    );

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(typed400);

    const { result } = renderHook(() => useFileGSTReturn("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({ returnId: "r1" });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Filing failed" })
    );
  });

  it("P177: the pay hook's typed mfa_enrolment_required refusal is NOT a failure toast (the panel's contract)", async () => {
    const { ApiError } = await import("@/lib/api-client");
    const enrolment403 = new ApiError(
      403,
      "Your organisation requires two-factor authentication for your role.",
      undefined,
      "mfa_enrolment_required"
    );

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(enrolment403);

    const { result } = renderHook(() => usePayGSTReturn("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({
        returnId: "r1",
        payment_date: "2026-03-01",
        payment_amount: "900.0000",
        payment_reference: "GIRO-1",
      });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Recording the payment failed" })
    );
  });

  it("P199: the hook-level pagination contract — useGSTReturns sends the P196 page params", async () => {
    // P198 adopted the page params at the REPORTS PAGE level; this is
    // the HOOK-level pin (the P196 envelope's own contract surface).
    vi.mocked(apiClient.api.get).mockResolvedValue({ results: [], count: 0 });

    const { result } = renderHook(
      () => useGSTReturns("org-1", 2024, { limit: 20, offset: 40 }),
      { wrapper: createWrapper() }
    );

    await waitFor(() => expect(result.current.data).toBeDefined());
    expect(apiClient.api.get).toHaveBeenCalledWith(
      "/api/v1/org-1/gst/returns/?year=2024&limit=20&offset=40"
    );
  });

  it("P199: useGSTReturn fetches the detail endpoint", async () => {
    vi.mocked(apiClient.api.get).mockResolvedValue({
      id: "r1",
      return_type: "F5",
      status: "COMPUTED",
      boxes: {},
      filing_amounts: {},
    });

    const { result } = renderHook(() => useGSTReturn("org-1", "r1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.data).toBeDefined());
    expect(apiClient.api.get).toHaveBeenCalledWith(
      "/api/v1/org-1/gst/returns/r1/"
    );
  });

  it("P199: useGSTReturn stays disabled without a return id", () => {
    const { result } = renderHook(() => useGSTReturn("org-1", null), {
      wrapper: createWrapper(),
    });
    expect(result.current.data).toBeUndefined();
    expect(apiClient.api.get).not.toHaveBeenCalled();
  });

  it("P199: useCreateGSTReturnPeriods posts the period shell payload + the invalidation", async () => {
    vi.mocked(apiClient.api.post).mockResolvedValue({
      created: [{ id: "r1", status: "DRAFT" }],
    });
    const { QueryClient } = await import("@tanstack/react-query");
    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");
    const wrapper = function Wrapper({ children }: { children: ReactNode }) {
      return (
        <QueryClientProvider client={queryClient}>
          {children}
        </QueryClientProvider>
      );
    };

    const { result } = renderHook(() => useCreateGSTReturnPeriods("org-1"), {
      wrapper,
    });
    await act(async () => {
      result.current.mutate({
        filing_frequency: "MONTHLY",
        start_date: "2026-01-01",
        periods: 3,
      });
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(apiClient.api.post).toHaveBeenCalledWith(
      "/api/v1/org-1/gst/returns/",
      { filing_frequency: "MONTHLY", start_date: "2026-01-01", periods: 3 }
    );
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({ title: "Return periods created" })
    );
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["org-1", "gst", "returns"],
    });
  });

  it("P199: useCreateGSTReturnPeriods toasts the typed failure copy", async () => {
    vi.mocked(apiClient.api.post).mockRejectedValueOnce(
      new Error("Overlapping period")
    );

    const { result } = renderHook(() => useCreateGSTReturnPeriods("org-1"), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate({
        filing_frequency: "QUARTERLY",
        start_date: "2026-01-01",
      });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        title: "Failed to create return periods",
        description: "Overlapping period",
      })
    );
  });

  it("P199: useF7Proposal reads the assistance view endpoint", async () => {
    vi.mocked(apiClient.api.get).mockResolvedValue({
      f7_return: "f7-1",
      source_return: "r1",
      source_status: "FILED",
      period_start: "2026-01-01",
      period_end: "2026-03-31",
      draft: true,
      never_applied_automatically: true,
      boxes: [],
    });

    const { result } = renderHook(() => useF7Proposal("org-1", "f7-1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.data).toBeDefined());
    expect(apiClient.api.get).toHaveBeenCalledWith(
      "/api/v1/org-1/gst/returns/f7-1/f7-proposal/"
    );
  });

  it("P199: useF7Proposal stays disabled without an F7 return id", () => {
    const { result } = renderHook(() => useF7Proposal("org-1", null), {
      wrapper: createWrapper(),
    });
    expect(result.current.data).toBeUndefined();
    expect(apiClient.api.get).not.toHaveBeenCalled();
  });
});

describe("P328 — the settlement link lane's duplicate-feedback closure (the P327 class's remaining member)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("a typed link refusal (the mapped cash_evidence_already_linked code) is NOT a toast — the settlement dialog's REFUSAL_COPY alert is the feedback", async () => {
    // P328/Wave A: the SettlementDialog renders the typed refusal
    // in-dialog (REFUSAL_COPY[linkErrorCode] with role="alert" — the
    // callsite feeds it error.code for every ApiError), so the
    // hook-level "Link refused" toast firing alongside it is the
    // doubled feedback surface the P175/P177/P327 doctrine polices.
    const { ApiError } = await import("@/lib/api-client");
    const typed409 = new ApiError(
      409,
      "This payment already backs a live allocation — one cash object backs at most one live allocation.",
      undefined,
      "cash_evidence_already_linked"
    );

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(typed409);

    const { result } = renderHook(() => useLinkCashEvidence("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({
        returnId: "r1",
        allocationId: "alloc-1",
        paymentId: "pay-1",
      });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Link refused" })
    );
  });

  it("an unmapped-but-typed code is NOT a toast either — the dialog's fallback line renders for every non-null code", async () => {
    // P328/Wave A: the dialog's surface is REFUSAL_COPY[code] ??
    // "The link was refused — check the evidence and retry." — ANY
    // non-null code renders in-dialog (the mapped copy or the
    // fallback), so the skip covers the unmapped codes too.
    const { ApiError } = await import("@/lib/api-client");
    const typed400 = new ApiError(
      400,
      "The cash-evidence link was refused.",
      undefined,
      "some_future_unmapped_code"
    );

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(typed400);

    const { result } = renderHook(() => useLinkCashEvidence("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({
        returnId: "r1",
        allocationId: "alloc-1",
        paymentId: "pay-1",
      });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).not.toHaveBeenCalledWith(
      expect.objectContaining({ title: "Link refused" })
    );
  });

  it("a code-less ApiError KEEPS the toast — the dialog renders nothing for it (the only-feedback control)", async () => {
    // P328/Wave A: ApiError.code is optional (`code?: string`); a
    // code-less ApiError (an untyped 4xx/5xx) sets linkErrorCode null
    // at the callsite — the dialog renders NO alert for it, so the
    // hook toast is the ONLY feedback (the P176 blast-radius lesson:
    // enumerate every consumer of a removed surface before removing
    // it — this is the consumer that keeps the toast).
    const { ApiError } = await import("@/lib/api-client");
    const untyped = new ApiError(500, "Internal error");

    vi.mocked(apiClient.api.post).mockRejectedValueOnce(untyped);

    const { result } = renderHook(() => useLinkCashEvidence("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({
        returnId: "r1",
        allocationId: "alloc-1",
        paymentId: "pay-1",
      });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({ title: "Link refused" })
    );
  });

  it("a transport fault KEEPS the 'Link failed' toast (the unchanged control)", async () => {
    // P328/Wave A: a non-ApiError (network down) renders nothing in
    // the dialog either — the generic toast stays its only feedback.
    vi.mocked(apiClient.api.post).mockRejectedValueOnce(
      new Error("Network unreachable")
    );

    const { result } = renderHook(() => useLinkCashEvidence("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({
        returnId: "r1",
        allocationId: "alloc-1",
        paymentId: "pay-1",
      });
    });

    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({ title: "Link failed" })
    );
  });
});
