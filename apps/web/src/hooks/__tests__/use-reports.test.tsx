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
  useGenerateGSTReturn,
  useFileGSTReturn,
  usePayGSTReturn,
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
});
