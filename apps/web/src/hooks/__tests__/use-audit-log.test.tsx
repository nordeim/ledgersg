/**
 * Audit-log Hooks Tests (P181 / session 373 — Leg B)
 *
 * The governance console's trail read — the FIRST web reader of
 * audit.event_log (P105/B). Pins:
 * - the org-scoped bare URL when no filters ride the read
 * - the param set's own insertion order (action / entity_table / limit /
 *   offset — only the set members appear)
 * - the enabled gate (null orgId → idle, no fetch)
 * - the P24 envelope ({results, count, next, previous,
 *   field_level_deltas_from}) passing through as the query data
 */
import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor } from "@/__tests__/utils";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import React from "react";
import { useAuditLog, AuditEventRow } from "../use-audit-log";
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
      auditLog: (orgId: string) => ({
        log: `/api/v1/${orgId}/audit-log/`,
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

const sampleRow: AuditEventRow = {
  id: 42,
  action: "LOGIN",
  entity_schema: "core",
  entity_table: "app_user",
  entity_id: "user-1",
  actor_email: "demo@ledgersg.sg",
  changed_fields: null,
  ip_address: "127.0.0.1",
  user_agent: "vitest",
  request_path: "/api/v1/auth/login/",
  old_data: null,
  new_data: null,
  created_at: "2026-12-11T00:00:00Z",
};

describe("useAuditLog", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("reads the bare trail URL when no filters are given", async () => {
    mockedGet.mockResolvedValueOnce({
      results: [sampleRow],
      count: 1,
      next: null,
      previous: null,
      field_level_deltas_from: null,
    });

    const { result } = renderHook(() => useAuditLog("org-1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/audit-log/");
    expect(result.current.data?.results[0]).toMatchObject({
      action: "LOGIN",
      entity_table: "app_user",
    });
    expect(result.current.data?.count).toBe(1);
    // P127/H-05: the disclosure window rides BOTH envelope shapes — null
    // means full coverage (no disclosure).
    expect(result.current.data?.field_level_deltas_from).toBeNull();
  });

  it("builds the full filter set in the params' own insertion order", async () => {
    mockedGet.mockResolvedValueOnce({ results: [], count: 0, next: null, previous: null });

    const { result } = renderHook(
      () =>
        useAuditLog("org-1", {
          action: "LOGIN",
          entityTable: "coa.account",
          limit: 10,
          offset: 20,
        }),
      { wrapper: createWrapper() }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith(
      "/api/v1/org-1/audit-log/?action=LOGIN&entity_table=coa.account&limit=10&offset=20"
    );
  });

  it("a single filter rides alone (limit-only pagination window)", async () => {
    mockedGet.mockResolvedValueOnce({ results: [], count: 0, next: null, previous: null });

    const { result } = renderHook(() => useAuditLog("org-1", { limit: 25 }), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/audit-log/?limit=25");
  });

  it("an explicit offset=0 renders as 0 (the first page pin)", async () => {
    mockedGet.mockResolvedValueOnce({ results: [], count: 0, next: null, previous: null });

    const { result } = renderHook(() => useAuditLog("org-1", { offset: 0 }), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/audit-log/?offset=0");
  });

  it("stays idle without an org (the enabled gate)", () => {
    const { result } = renderHook(() => useAuditLog(null), {
      wrapper: createWrapper(),
    });

    expect(result.current.fetchStatus).toBe("idle");
    expect(mockedGet).not.toHaveBeenCalled();
  });
});
