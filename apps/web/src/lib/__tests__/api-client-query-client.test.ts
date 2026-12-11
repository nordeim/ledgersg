/**
 * P180 / Leg C(b) — the queryClient default-options callbacks (the F-2
 * dilution map: the retry predicate, the retryDelay curve and the
 * mutations onError sat uncovered — the config object's own callbacks
 * only execute when invoked). The retry-policy family pinned the SHAPE;
 * these rows execute the BEHAVIOUR of each callback.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError, queryClient } from "../api-client";

describe("the queries retry predicate", () => {
  const retry = queryClient.getDefaultOptions().queries?.retry as (
    failureCount: number,
    error: unknown
  ) => boolean;

  it("refuses to retry a 401 ApiError", () => {
    expect(retry(0, new ApiError(401, "unauthorized"))).toBe(false);
    expect(retry(4, new ApiError(401, "unauthorized"))).toBe(false);
  });

  it("refuses to retry a 403 ApiError", () => {
    expect(retry(0, new ApiError(403, "forbidden"))).toBe(false);
  });

  it("retries a generic error below the failure budget", () => {
    expect(retry(0, new Error("network"))).toBe(true);
    expect(retry(1, new Error("network"))).toBe(true);
  });

  it("stops at the third attempt (failureCount 2)", () => {
    expect(retry(2, new Error("network"))).toBe(false);
  });

  it("retries a non-401/403 ApiError (the carve-out is status-scoped)", () => {
    expect(retry(0, new ApiError(500, "server"))).toBe(true);
    expect(retry(0, new ApiError(409, "conflict"))).toBe(true);
  });
});

describe("the queries retryDelay curve", () => {
  const retryDelay = queryClient.getDefaultOptions().queries
    ?.retryDelay as (attemptIndex: number) => number;

  it("doubles with the attempt index", () => {
    expect(retryDelay(0)).toBe(1000);
    expect(retryDelay(1)).toBe(2000);
    expect(retryDelay(2)).toBe(4000);
  });

  it("caps at the 30 s ceiling", () => {
    expect(retryDelay(5)).toBe(30000);
    expect(retryDelay(20)).toBe(30000);
  });
});

describe("the queries cache posture", () => {
  it("keeps the 5-minute staleTime and the 10-minute gcTime", () => {
    const opts = queryClient.getDefaultOptions().queries;
    expect(opts?.staleTime).toBe(5 * 60 * 1000);
    expect(opts?.gcTime).toBe(10 * 60 * 1000);
  });

  it("never refetches on window focus", () => {
    expect(queryClient.getDefaultOptions().queries?.refetchOnWindowFocus).toBe(
      false
    );
  });
});

describe("the mutations onError hook (the global handler)", () => {
  const onError = queryClient.getDefaultOptions().mutations?.onError as
    | ((error: unknown) => void)
    | undefined;

  beforeEach(() => {
    vi.spyOn(console, "error").mockImplementation(() => {});
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("logs the ApiError's message", () => {
    expect(onError).toBeTypeOf("function");
    onError?.(new ApiError(409, "the refusal copy"));
    expect(console.error).toHaveBeenCalledWith(
      "API Error:",
      "the refusal copy"
    );
  });

  it("stays quiet for non-ApiError failures", () => {
    onError?.(new Error("a transport fault"));
    expect(console.error).not.toHaveBeenCalled();
  });
});
