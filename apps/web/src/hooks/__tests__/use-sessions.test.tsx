/**
 * Sessions Hooks Tests (P181 / session 373 — Leg F)
 *
 * The account-security console (P105/C) — the "where am I signed in"
 * surface. Pins:
 * - the auth-namespace, self-scoped GET (the HttpOnly-cookie-derived
 *   is_current marker rides the rows)
 * - the single-session revoke: the DELETE URL's jti path segment and
 *   the ["auth", "sessions"] invalidation
 */
import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor, act } from "@/__tests__/utils";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import React from "react";
import { useSessions, useRevokeSession, SessionRow } from "../use-sessions";
import * as apiClient from "@/lib/api-client";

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
      auth: {
        sessions: "/api/v1/auth/sessions/",
        sessionRevoke: (jti: string) => `/api/v1/auth/sessions/${jti}/`,
      },
    },
  };
});

const mockedGet = vi.mocked(apiClient.api.get);
const mockedDelete = vi.mocked(apiClient.api.delete);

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

describe("useSessions", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("reads the caller's active sessions (self-scoped, newest first)", async () => {
    const rows: SessionRow[] = [
      {
        jti: "jti-current",
        created_at: "2026-12-11T02:00:00Z",
        expires_at: "2026-12-18T02:00:00Z",
        is_current: true,
      },
      {
        jti: "jti-stale",
        created_at: "2026-12-01T02:00:00Z",
        expires_at: "2026-12-22T02:00:00Z",
        is_current: false,
      },
    ];
    mockedGet.mockResolvedValueOnce({ results: rows, count: 2 });

    const { result } = renderHook(() => useSessions(), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/auth/sessions/");
    expect(result.current.data?.results).toHaveLength(2);
    expect(result.current.data?.results[0]).toMatchObject({
      jti: "jti-current",
      is_current: true,
    });
    expect(result.current.data?.count).toBe(2);
  });
});

describe("useRevokeSession", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("DELETEs the one session and invalidates the console's list", async () => {
    mockedDelete.mockResolvedValueOnce({
      message: "session revoked",
      jti: "jti-stale",
    });

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useRevokeSession(), {
      wrapper: createWrapper(queryClient),
    });

    await act(async () => {
      result.current.mutate("jti-stale");
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedDelete).toHaveBeenCalledWith("/api/v1/auth/sessions/jti-stale/");
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["auth", "sessions"],
    });
  });
});
