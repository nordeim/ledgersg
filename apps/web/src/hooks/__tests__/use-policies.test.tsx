/**
 * P199 (the hooks-tier thin siblings wave) — use-policies: the FIRST
 * web consumer of the core.organisation_setting surface had no test
 * module at all (58.33% statements / 33.33% branches at the wave's
 * measure — the two save mutations and both stored-value readers
 * were the uncovered surface). The house tier-test pattern: the
 * @/lib/api-client boundary mocked, the toast boundary mocked, the
 * QueryClient harness real.
 */

import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor, act } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import * as apiClient from "@/lib/api-client";
import { toast } from "@/hooks/use-toast";
import {
  useOrgPolicies,
  mfaRolesOf,
  classificationOf,
  useSaveMfaPolicy,
  useSaveClassification,
} from "../use-policies";

vi.mock("@/lib/api-client", () => ({
  api: {
    get: vi.fn(),
    put: vi.fn(),
  },
  endpoints: {
    organisations: {
      policies: (id: string) => `/api/v1/${id}/settings/policies/`,
      policy: (id: string, key: string) =>
        `/api/v1/${id}/settings/policies/${key}/`,
    },
  },
}));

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

const MFA_ROW = {
  setting_key: "require_mfa_for_roles",
  setting_value: { roles: ["OWNER", "ADMIN", 42] },
  updated_at: "2026-12-12T00:00:00Z",
};

const CLASSIFICATION_ROW = {
  setting_key: "gst_org_classification",
  setting_value: { classification: "regulation_34_business" },
  updated_at: "2026-12-12T00:00:00Z",
};

describe("use-policies (P199 thin-siblings wave)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("useOrgPolicies lists the member-readable policy rows", async () => {
    vi.mocked(apiClient.api.get).mockResolvedValue({
      results: [MFA_ROW, CLASSIFICATION_ROW],
      count: 2,
    });

    const { result } = renderHook(() => useOrgPolicies("org-1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.data).toBeDefined());
    expect(apiClient.api.get).toHaveBeenCalledWith(
      "/api/v1/org-1/settings/policies/"
    );
    expect(result.current.data?.results).toHaveLength(2);
  });

  it("useOrgPolicies stays disabled without an org", () => {
    const { result } = renderHook(() => useOrgPolicies(null), {
      wrapper: createWrapper(),
    });
    expect(result.current.data).toBeUndefined();
    expect(apiClient.api.get).not.toHaveBeenCalled();
  });

  it("mfaRolesOf reads the stored roles and filters the non-string entries", () => {
    expect(mfaRolesOf([MFA_ROW, CLASSIFICATION_ROW])).toEqual([
      "OWNER",
      "ADMIN",
    ]);
  });

  it("mfaRolesOf answers [] when never saved or malformed", () => {
    expect(mfaRolesOf(undefined)).toEqual([]);
    expect(mfaRolesOf([])).toEqual([]);
    // the roles value not an array — the honest empty answer
    expect(
      mfaRolesOf([
        {
          setting_key: "require_mfa_for_roles",
          setting_value: { roles: "not-an-array" },
          updated_at: "2026-12-12T00:00:00Z",
        },
      ])
    ).toEqual([]);
  });

  it("classificationOf reads the reg-34 row; the default is standard", () => {
    expect(classificationOf([MFA_ROW, CLASSIFICATION_ROW])).toBe(
      "regulation_34_business"
    );
    // never saved / a foreign value — the standard default
    expect(classificationOf([MFA_ROW])).toBe("standard");
    expect(classificationOf(undefined)).toBe("standard");
    expect(
      classificationOf([
        {
          setting_key: "gst_org_classification",
          setting_value: { classification: "something-else" },
          updated_at: "2026-12-12T00:00:00Z",
        },
      ])
    ).toBe("standard");
  });

  it("useSaveMfaPolicy PUTs the roles and toasts the singular stamped window", async () => {
    vi.mocked(apiClient.api.put).mockResolvedValue({
      setting_key: "require_mfa_for_roles",
      setting_value: { roles: ["OWNER"] },
      description: "…",
      updated_at: "2026-12-12T00:00:00Z",
      stamped_enrolment_windows: 1,
    });

    const { result } = renderHook(() => useSaveMfaPolicy("org-1"), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate(["OWNER"]);
    });

    expect(apiClient.api.put).toHaveBeenCalledWith(
      "/api/v1/org-1/settings/policies/require_mfa_for_roles/",
      { roles: ["OWNER"] }
    );
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        title: "MFA policy saved",
        description: expect.stringContaining("a fresh enrolment window"),
        variant: "success",
      })
    );
  });

  it("useSaveMfaPolicy toasts the plural windows and the zero-stamped arm", async () => {
    vi.mocked(apiClient.api.put).mockResolvedValue({
      setting_key: "require_mfa_for_roles",
      setting_value: { roles: ["OWNER", "ADMIN"] },
      description: "…",
      updated_at: "2026-12-12T00:00:00Z",
      stamped_enrolment_windows: 2,
    });

    const { result } = renderHook(() => useSaveMfaPolicy("org-1"), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate(["OWNER", "ADMIN"]);
    });
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        description: expect.stringContaining("2 fresh enrolment windows"),
      })
    );

    // the zero arm — already-enrolled or windowed members
    vi.mocked(apiClient.api.put).mockResolvedValue({
      setting_key: "require_mfa_for_roles",
      setting_value: { roles: [] },
      description: "…",
      updated_at: "2026-12-12T00:00:00Z",
      stamped_enrolment_windows: 0,
    });
    await act(async () => {
      result.current.mutate([]);
    });
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        description: expect.stringContaining(
          "No new enrolment windows were needed"
        ),
      })
    );
  });

  it("useSaveMfaPolicy invalidates the org-policies list", async () => {
    vi.mocked(apiClient.api.put).mockResolvedValue({
      setting_key: "require_mfa_for_roles",
      setting_value: { roles: [] },
      description: "…",
      updated_at: "2026-12-12T00:00:00Z",
      stamped_enrolment_windows: 0,
    });

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });
    const wrapper = ({ children }: { children: ReactNode }) => (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    );
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useSaveMfaPolicy("org-1"), {
      wrapper,
    });
    await act(async () => {
      result.current.mutate(["OWNER"]);
    });

    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["org-1", "org-policies"],
    });
  });

  it("useSaveClassification PUTs the classification and toasts both copy arms", async () => {
    vi.mocked(apiClient.api.put).mockResolvedValue({
      setting_key: "gst_org_classification",
      setting_value: { classification: "regulation_34_business" },
      description: "…",
      updated_at: "2026-12-12T00:00:00Z",
      stamped_enrolment_windows: 0,
    });

    const { result } = renderHook(() => useSaveClassification("org-1"), {
      wrapper: createWrapper(),
    });
    await act(async () => {
      result.current.mutate("regulation_34_business");
    });

    expect(apiClient.api.put).toHaveBeenCalledWith(
      "/api/v1/org-1/settings/policies/gst_org_classification/",
      { classification: "regulation_34_business" }
    );
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        title: "GST classification saved",
        description: expect.stringContaining("regulation 34 notice"),
      })
    );

    // the standard arm
    vi.mocked(apiClient.api.put).mockResolvedValue({
      setting_key: "gst_org_classification",
      setting_value: { classification: "standard" },
      description: "…",
      updated_at: "2026-12-12T00:00:00Z",
      stamped_enrolment_windows: 0,
    });
    await act(async () => {
      result.current.mutate("standard");
    });
    expect(toast).toHaveBeenCalledWith(
      expect.objectContaining({
        description: expect.stringContaining("standard caveat"),
      })
    );
  });
});
