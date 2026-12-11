/**
 * Accounts Hooks Tests (P181 / session 373 — Leg A)
 *
 * The chart-of-accounts feed for the invoice form's per-line posting-account
 * select and the bank-account dialog's GL picker (the seeded 1100 series).
 * Pins:
 * - the org-scoped list URL + the {results, count} envelope unwrap
 * - the filters → URLSearchParams building (the undefined-entry filtering,
 *   the insertion order, the is_bank GL-picker variant)
 * - the enabled gate (null orgId → idle, no fetch)
 * - useRevenueAccounts' composed REVENUE + active-only filter
 */
import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor } from "@/__tests__/utils";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import React from "react";
import { useAccounts, useRevenueAccounts, AccountOption } from "../use-accounts";
import * as apiClient from "@/lib/api-client";

const mockedGet = vi.mocked(apiClient.api.get);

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
      accounts: (orgId: string) => ({
        list: `/api/v1/${orgId}/accounts/`,
      }),
    },
  };
});

function createWrapper(queryClient?: QueryClient) {
  const client =
    queryClient ??
    new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });
  const Wrapper = ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={client}>{children}</QueryClientProvider>
  );
  return Wrapper;
}

describe("useAccounts", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("fetches the org's chart-of-accounts rows and unwraps the envelope", async () => {
    const rows: AccountOption[] = [
      {
        id: "acc-1",
        code: "4000",
        name: "Sales Revenue",
        account_type: "REVENUE",
        is_active: true,
        is_bank: false,
      },
      {
        id: "acc-2",
        code: "1100",
        name: "DBS Operating Account",
        account_type: "ASSET",
        is_active: true,
        is_bank: true,
      },
    ];
    mockedGet.mockResolvedValueOnce({ results: rows, count: 2 });

    const { result } = renderHook(() => useAccounts("org-1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/accounts/");
    expect(result.current.data).toEqual(rows);
  });

  it("builds the multi-param filter querystring in insertion order", async () => {
    mockedGet.mockResolvedValueOnce({ results: [], count: 0 });

    const { result } = renderHook(
      () => useAccounts("org-1", { account_type: "REVENUE", is_active: true }),
      { wrapper: createWrapper() }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith(
      "/api/v1/org-1/accounts/?account_type=REVENUE&is_active=true"
    );
  });

  it("drops undefined filter entries (only the defined keys ride the URL)", async () => {
    mockedGet.mockResolvedValueOnce({ results: [], count: 0 });

    const { result } = renderHook(
      () => useAccounts("org-1", { account_type: undefined, is_bank: true }),
      { wrapper: createWrapper() }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/accounts/?is_bank=true");
  });

  it("an empty filters object yields the bare list URL (no ?)", async () => {
    mockedGet.mockResolvedValueOnce({ results: [], count: 0 });

    const { result } = renderHook(() => useAccounts("org-1", {}), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/accounts/");
  });

  it("stays idle without an org (the enabled gate)", () => {
    const { result } = renderHook(() => useAccounts(null), {
      wrapper: createWrapper(),
    });

    expect(result.current.fetchStatus).toBe("idle");
    expect(mockedGet).not.toHaveBeenCalled();
  });
});

describe("useRevenueAccounts", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("composes the REVENUE + active-only filter (the invoice-line picker)", async () => {
    mockedGet.mockResolvedValueOnce({
      results: [
        {
          id: "acc-1",
          code: "4000",
          name: "Sales Revenue",
          account_type: "REVENUE",
          is_active: true,
          is_bank: false,
        },
      ],
      count: 1,
    });

    const { result } = renderHook(() => useRevenueAccounts("org-1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith(
      "/api/v1/org-1/accounts/?account_type=REVENUE&is_active=true"
    );
    expect(result.current.data?.[0]).toMatchObject({
      account_type: "REVENUE",
      is_active: true,
    });
  });

  it("stays idle without an org", () => {
    const { result } = renderHook(() => useRevenueAccounts(null), {
      wrapper: createWrapper(),
    });

    expect(result.current.fetchStatus).toBe("idle");
    expect(mockedGet).not.toHaveBeenCalled();
  });
});
