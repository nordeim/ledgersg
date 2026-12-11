/**
 * Fiscal Hooks Tests (P181 / session 373 — Leg C)
 *
 * The fiscal open/close console (P10/M-8) — the invoice-approval error's
 * own action surface. Pins:
 * - the years/periods list reads (the {results, count} envelope, the
 *   enabled gates)
 * - the three mutations through the shared useFiscalMutation seam: the
 *   exact POST URLs (open / close / close-year), the success toasts'
 *   titles, and BOTH invalidation keys (fiscal-periods + fiscal-years)
 * - the onError arm: the error-title toast + the message description,
 *   with the "Please try again." fallback for the empty message
 */
import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor, act } from "@/__tests__/utils";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import React from "react";
import {
  useFiscalYears,
  useFiscalPeriods,
  useOpenFiscalPeriod,
  useCloseFiscalPeriod,
  useCloseFiscalYear,
  FiscalYearRow,
  FiscalPeriodRow,
} from "../use-fiscal";
import * as apiClient from "@/lib/api-client";
import { toast } from "@/hooks/use-toast";

vi.mock("@/lib/api-client", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api-client")>();
  return {
    ...actual,
    api: {
      get: vi.fn(),
      post: vi.fn(),
      patch: vi.fn(),
      delete: vi.fn(),
    },
    endpoints: {
      fiscal: (orgId: string) => ({
        years: `/api/v1/${orgId}/fiscal-years/`,
        periods: `/api/v1/${orgId}/fiscal-periods/`,
        closeYear: (id: string) => `/api/v1/${orgId}/fiscal-years/${id}/close/`,
        closePeriod: (id: string) => `/api/v1/${orgId}/fiscal-periods/${id}/close/`,
        openPeriod: (id: string) => `/api/v1/${orgId}/fiscal-periods/${id}/open/`,
      }),
    },
  };
});

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

const mockedGet = vi.mocked(apiClient.api.get);
const mockedPost = vi.mocked(apiClient.api.post);
const mockedToast = vi.mocked(toast);

function createWrapper(queryClient?: QueryClient) {
  const client =
    queryClient ??
    new QueryClient({
      defaultOptions: {
        queries: { retry: false },
        mutations: { retry: false },
      },
    });
  const Wrapper = ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={client}>{children}</QueryClientProvider>
  );
  return Wrapper;
}

describe("useFiscalYears", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("reads the org's fiscal years (the results envelope)", async () => {
    const year: FiscalYearRow = {
      id: "fy-1",
      label: "FY2026",
      start_date: "2026-01-01",
      end_date: "2026-12-31",
      is_closed: false,
      closed_at: null,
      created_at: "2026-01-01T00:00:00Z",
    };
    mockedGet.mockResolvedValueOnce({ results: [year], count: 1 });

    const { result } = renderHook(() => useFiscalYears("org-1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/fiscal-years/");
    expect(result.current.data?.results[0]).toMatchObject({
      label: "FY2026",
      is_closed: false,
    });
  });

  it("stays idle without an org (the enabled gate)", () => {
    const { result } = renderHook(() => useFiscalYears(null), {
      wrapper: createWrapper(),
    });

    expect(result.current.fetchStatus).toBe("idle");
    expect(mockedGet).not.toHaveBeenCalled();
  });
});

describe("useFiscalPeriods", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("reads the org's fiscal periods (the results envelope)", async () => {
    const period: FiscalPeriodRow = {
      id: "fp-1",
      name: "2026-12",
      start_date: "2026-12-01",
      end_date: "2026-12-31",
      status: "OPEN",
      fiscal_year_id: "fy-1",
    };
    mockedGet.mockResolvedValueOnce({ results: [period], count: 1 });

    const { result } = renderHook(() => useFiscalPeriods("org-1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/fiscal-periods/");
    expect(result.current.data?.results[0]).toMatchObject({
      name: "2026-12",
      status: "OPEN",
    });
  });

  it("stays idle without an org", () => {
    const { result } = renderHook(() => useFiscalPeriods(null), {
      wrapper: createWrapper(),
    });

    expect(result.current.fetchStatus).toBe("idle");
    expect(mockedGet).not.toHaveBeenCalled();
  });
});

describe("useOpenFiscalPeriod", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("POSTs the open act, toasts, and invalidates BOTH fiscal keys", async () => {
    mockedPost.mockResolvedValueOnce({});

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useOpenFiscalPeriod("org-1"), {
      wrapper: createWrapper(queryClient),
    });

    await act(async () => {
      result.current.mutate("fp-1");
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/v1/org-1/fiscal-periods/fp-1/open/"
    );
    expect(mockedToast).toHaveBeenCalledWith({
      title: "Fiscal period opened",
      variant: "success",
    });
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["org-1", "fiscal-periods"],
    });
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["org-1", "fiscal-years"],
    });
  });
});

describe("useCloseFiscalPeriod", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("POSTs the close act with its own toast title", async () => {
    mockedPost.mockResolvedValueOnce({});

    const { result } = renderHook(() => useCloseFiscalPeriod("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate("fp-1");
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/v1/org-1/fiscal-periods/fp-1/close/"
    );
    expect(mockedToast).toHaveBeenCalledWith({
      title: "Fiscal period closed",
      variant: "success",
    });
  });
});

describe("useCloseFiscalYear", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("POSTs the year-close act (the 400's open-period message rides the toast)", async () => {
    mockedPost.mockResolvedValueOnce({});

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useCloseFiscalYear("org-1"), {
      wrapper: createWrapper(queryClient),
    });

    await act(async () => {
      result.current.mutate("fy-1");
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/v1/org-1/fiscal-years/fy-1/close/"
    );
    expect(mockedToast).toHaveBeenCalledWith({
      title: "Fiscal year closed",
      variant: "success",
    });
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["org-1", "fiscal-years"],
    });
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["org-1", "fiscal-periods"],
    });
  });

  it("the error arm surfaces the backend's message in the toast", async () => {
    mockedPost.mockRejectedValueOnce(
      new Error("Cannot close year: periods 2026-01..2026-11 are still open")
    );

    const { result } = renderHook(() => useCloseFiscalYear("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate("fy-1");
    });
    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(mockedToast).toHaveBeenCalledWith({
      title: "Failed to close fiscal year",
      description: "Cannot close year: periods 2026-01..2026-11 are still open",
      variant: "error",
    });
  });

  it("an empty error message falls back to the try-again copy", async () => {
    mockedPost.mockRejectedValueOnce(new Error(""));

    const { result } = renderHook(() => useCloseFiscalYear("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate("fy-1");
    });
    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(mockedToast).toHaveBeenCalledWith({
      title: "Failed to close fiscal year",
      description: "Please try again.",
      variant: "error",
    });
  });
});
