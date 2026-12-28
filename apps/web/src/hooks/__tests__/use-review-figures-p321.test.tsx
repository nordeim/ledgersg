/**
 * P321/Wave A — the review hook's two lanes (the P319 review-figures
 * capability's UI closure): the PLAIN string lane (the P10 one-click
 * review — byte-identical, posts the empty body) and the PAYLOAD lane
 * (the reviewer's certified figures — {boxes, override_reason}, the
 * changed-boxes-only delta payload the dialog supplies).
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor, act } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import * as apiClient from "@/lib/api-client";
import { useReviewGSTReturn } from "../use-reports";

vi.mock("@/lib/api-client", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api-client")>();
  return {
    ...actual,
    api: {
      get: vi.fn(),
      post: vi.fn(),
      delete: vi.fn(),
    },
    endpoints: {
      ...actual.endpoints,
      gst: (orgId: string) => ({
        ...actual.endpoints.gst(orgId),
        returnReview: (id: string) => `/api/v1/${orgId}/gst/returns/${id}/review/`,
      }),
    },
  };
});

const ORG = "11111111-1111-1111-1111-111111111111";
const RET = "22222222-2222-2222-2222-222222222222";
const REVIEW_URL = `/api/v1/${ORG}/gst/returns/${RET}/review/`;

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  const Wrapper = ({ children }: { children: ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
  return Wrapper;
}

describe("useReviewGSTReturn P321 — the two lanes", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(apiClient.api.post).mockResolvedValue({} as never);
  });

  it("the plain string lane posts the empty body (the P10 one-click review unchanged)", async () => {
    const { result } = renderHook(() => useReviewGSTReturn(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate(RET);
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(apiClient.api.post).toHaveBeenCalledWith(REVIEW_URL, {});
    expect(apiClient.api.post).toHaveBeenCalledTimes(1);
  });

  it("the payload lane posts the reviewer's certified figures + the reason", async () => {
    const { result } = renderHook(() => useReviewGSTReturn(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate({
        returnId: RET,
        boxes: {
          box6_output_tax: "880.00",
          box10_tourist_refund: "55.00",
        },
        override_reason: "the corrected figures the reviewer certifies",
      });
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(apiClient.api.post).toHaveBeenCalledTimes(1);
    expect(apiClient.api.post).toHaveBeenCalledWith(REVIEW_URL, {
      boxes: {
        box6_output_tax: "880.00",
        box10_tourist_refund: "55.00",
      },
      override_reason: "the corrected figures the reviewer certifies",
    });
  });
});
