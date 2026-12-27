/**
 * P319/D (r3's M-03, the UI-flow closure) — the four backend seams that
 * had NO frontend caller, now wired: the F7 request, the auditor-exception
 * deadline extension, the F8 retained-asset schedule (add/delete), and
 * the F8 declare-final declarations. Each hook posts to its own seam with
 * the API's own payload shape and invalidates the gst family on success.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor, act } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import * as apiClient from "@/lib/api-client";
import { toast } from "@/hooks/use-toast";
import {
  useRequestF7,
  useExtendF7Deadline,
  useAddRetainedAsset,
  useDeleteRetainedAsset,
  useDeclareFinal,
} from "../use-reports";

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
        returnRequestF7: (id: string) =>
          `/api/v1/${orgId}/gst/returns/${id}/request-f7/`,
        returnExtendF7Deadline: (id: string) =>
          `/api/v1/${orgId}/gst/returns/${id}/extend-f7-deadline/`,
        returnRetainedAssets: (id: string) =>
          `/api/v1/${orgId}/gst/returns/${id}/retained-assets/`,
        returnRetainedAssetRow: (id: string, assetId: string) =>
          `/api/v1/${orgId}/gst/returns/${id}/retained-assets/${assetId}/`,
        returnDeclareFinal: (id: string) =>
          `/api/v1/${orgId}/gst/returns/${id}/declare-final/`,
      }),
    },
  };
});

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

const ORG = "11111111-1111-1111-1111-111111111111";
const RET = "22222222-2222-2222-2222-222222222222";

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  const Wrapper = ({ children }: { children: ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
  return Wrapper;
}

describe("use-reports P319/D — the four unwired seams' own hooks", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(apiClient.api.post).mockResolvedValue({} as never);
    vi.mocked(apiClient.api.delete).mockResolvedValue({} as never);
  });

  it("useRequestF7 posts the reason to the request-f7 seam", async () => {
    const { result } = renderHook(() => useRequestF7(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate({ returnId: RET, reason: "Box 5 mis-stated the quarter" });
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(apiClient.api.post).toHaveBeenCalledWith(
      `/api/v1/${ORG}/gst/returns/${RET}/request-f7/`,
      { reason: "Box 5 mis-stated the quarter" }
    );
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({ title: "F7 requested" })
    );
  });

  it("useExtendF7Deadline posts the new deadline + the correspondence evidence", async () => {
    const { result } = renderHook(() => useExtendF7Deadline(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate({
        returnId: RET,
        new_deadline: "2026-03-15",
        reason: "ref F7-2026-0417, the officer granted +30 days",
      });
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(apiClient.api.post).toHaveBeenCalledWith(
      `/api/v1/${ORG}/gst/returns/${RET}/extend-f7-deadline/`,
      {
        new_deadline: "2026-03-15",
        reason: "ref F7-2026-0417, the officer granted +30 days",
      }
    );
  });

  it("useAddRetainedAsset posts one schedule row in the API's own shape", async () => {
    const { result } = renderHook(() => useAddRetainedAsset(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate({
        returnId: RET,
        description: "Office equipment retained",
        open_market_value: "10500.00",
        input_tax_claimed: true,
        going_concern_transfer: false,
        acquired_as_going_concern: false,
        source_document_ref: "FA-2026-0031",
      });
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(apiClient.api.post).toHaveBeenCalledWith(
      `/api/v1/${ORG}/gst/returns/${RET}/retained-assets/`,
      {
        description: "Office equipment retained",
        open_market_value: "10500.00",
        input_tax_claimed: true,
        going_concern_transfer: false,
        acquired_as_going_concern: false,
        source_document_ref: "FA-2026-0031",
      }
    );
  });

  it("useDeleteRetainedAsset deletes the row's own endpoint", async () => {
    const { result } = renderHook(() => useDeleteRetainedAsset(ORG), {
      wrapper: createWrapper(),
    });
    const assetId = "33333333-3333-3333-3333-333333333333";
    await act(async () => {
      result.current.mutate({ returnId: RET, assetId });
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(apiClient.api.delete).toHaveBeenCalledWith(
      `/api/v1/${ORG}/gst/returns/${RET}/retained-assets/${assetId}/`
    );
  });

  it("useDeclareFinal posts the three explicit declarations", async () => {
    const { result } = renderHook(() => useDeclareFinal(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate({
        returnId: RET,
        retained_assets_total_omv: "20500.00",
        retained_assets_none: false,
        going_concern_exception: false,
      });
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(apiClient.api.post).toHaveBeenCalledWith(
      `/api/v1/${ORG}/gst/returns/${RET}/declare-final/`,
      {
        retained_assets_total_omv: "20500.00",
        retained_assets_none: false,
        going_concern_exception: false,
      }
    );
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({ title: "Final-return declarations recorded" })
    );
  });

  it("a refused request surfaces the typed error on the toast (never silent)", async () => {
    vi.mocked(apiClient.api.post).mockRejectedValueOnce(
      new Error("Cannot request an F7 for status 'DRAFT'") as never
    );
    const { result } = renderHook(() => useRequestF7(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate({ returnId: RET, reason: "an invalid tender" });
    });
    await waitFor(() => expect(result.current.isError).toBe(true));
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        title: "Requesting the F7 failed",
        variant: "error",
      })
    );
  });

  it("the four remaining hooks' own error branches surface the toast (never silent)", async () => {
    vi.mocked(apiClient.api.post).mockRejectedValue(
      new Error("the typed backend refusal") as never
    );
    vi.mocked(apiClient.api.delete).mockRejectedValue(
      new Error("the typed backend refusal") as never
    );

    const extend = renderHook(() => useExtendF7Deadline(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      extend.result.current.mutate({
        returnId: RET,
        new_deadline: "2026-03-15",
        reason: "ref F7-2026-0417, the officer granted +30 days",
      });
    });
    await waitFor(() => expect(extend.result.current.isError).toBe(true));
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({ title: "Extending the deadline failed" })
    );

    const add = renderHook(() => useAddRetainedAsset(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      add.result.current.mutate({
        returnId: RET,
        description: "Office equipment retained",
        open_market_value: "10500.00",
        input_tax_claimed: true,
      });
    });
    await waitFor(() => expect(add.result.current.isError).toBe(true));
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({ title: "Adding the retained-asset row failed" })
    );

    const remove = renderHook(() => useDeleteRetainedAsset(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      remove.result.current.mutate({ returnId: RET, assetId: "a".repeat(36) });
    });
    await waitFor(() => expect(remove.result.current.isError).toBe(true));
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        title: "Removing the retained-asset row failed",
      })
    );

    const declare = renderHook(() => useDeclareFinal(ORG), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      declare.result.current.mutate({
        returnId: RET,
        retained_assets_total_omv: "20500.00",
        retained_assets_none: false,
        going_concern_exception: false,
      });
    });
    await waitFor(() => expect(declare.result.current.isError).toBe(true));
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        title: "Declaring the final return failed",
      })
    );
  });
});
