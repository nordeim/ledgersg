/**
 * Peppol Hooks Tests (P181 / session 373 — Leg E)
 *
 * The InvoiceNow settings surface (P10/M-10) — the "Send via InvoiceNow"
 * 400's own remedy card. Pins:
 * - the GET read (the PeppolSettings shape, the enabled gate)
 * - the PATCH write: the typed payload, the success toast, and BOTH
 *   invalidations (peppol-settings + organisation — the org's own
 *   enabled/participant_id fields ride the org query)
 * - the onError toast with the message description + the empty-message
 *   fallback
 */
import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor, act } from "@/__tests__/utils";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import React from "react";
import { usePeppolSettings, useUpdatePeppolSettings, PeppolSettings } from "../use-peppol";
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
      peppol: (orgId: string) => ({
        settings: `/api/v1/${orgId}/peppol/settings/`,
      }),
    },
  };
});

vi.mock("@/hooks/use-toast", () => ({
  toast: vi.fn(),
}));

const mockedGet = vi.mocked(apiClient.api.get);
const mockedPatch = vi.mocked(apiClient.api.patch);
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

const configured: PeppolSettings = {
  enabled: true,
  participant_id: "0123456789001",
  is_configured: true,
  access_point_provider: "AP-Provider-A",
  auto_transmit: true,
  retry_attempts: 3,
  status: "configured",
};

describe("usePeppolSettings", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("reads the org's InvoiceNow settings", async () => {
    mockedGet.mockResolvedValueOnce(configured);

    const { result } = renderHook(() => usePeppolSettings("org-1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/peppol/settings/");
    expect(result.current.data).toMatchObject({
      is_configured: true,
      status: "configured",
      participant_id: "0123456789001",
    });
  });

  it("stays idle without an org (the enabled gate)", () => {
    const { result } = renderHook(() => usePeppolSettings(null), {
      wrapper: createWrapper(),
    });

    expect(result.current.fetchStatus).toBe("idle");
    expect(mockedGet).not.toHaveBeenCalled();
  });
});

describe("useUpdatePeppolSettings", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("PATCHes the typed payload, toasts, and invalidates BOTH keys", async () => {
    mockedPatch.mockResolvedValueOnce({ ...configured, auto_transmit: false });

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useUpdatePeppolSettings("org-1"), {
      wrapper: createWrapper(queryClient),
    });

    const payload = {
      enabled: true,
      participant_id: "0123456789001",
      auto_transmit: false,
      access_point_provider: "AP-Provider-A",
      retry_attempts: 3,
    };
    await act(async () => {
      result.current.mutate(payload);
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPatch).toHaveBeenCalledWith(
      "/api/v1/org-1/peppol/settings/",
      payload
    );
    expect(mockedToast).toHaveBeenCalledWith({
      title: "InvoiceNow settings saved",
      variant: "success",
    });
    // the org's own enabled/participant_id live on the organisation — the
    // org query must go stale too (the hook's own honesty comment).
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["org-1", "peppol-settings"],
    });
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["org-1", "organisation"],
    });
  });

  it("the error arm surfaces the backend's message in the toast", async () => {
    mockedPatch.mockRejectedValueOnce(
      new Error("Participant ID format invalid for the SG network")
    );

    const { result } = renderHook(() => useUpdatePeppolSettings("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({ participant_id: "not-a-uen" });
    });
    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(mockedToast).toHaveBeenCalledWith({
      title: "Failed to save InvoiceNow settings",
      description: "Participant ID format invalid for the SG network",
      variant: "error",
    });
  });

  it("an empty error message falls back to the saving-copy description", async () => {
    mockedPatch.mockRejectedValueOnce(new Error(""));

    const { result } = renderHook(() => useUpdatePeppolSettings("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({ enabled: false });
    });
    await waitFor(() => expect(result.current.isError).toBe(true));

    expect(mockedToast).toHaveBeenCalledWith({
      title: "Failed to save InvoiceNow settings",
      description: "An error occurred while saving.",
      variant: "error",
    });
  });
});
