/**
 * PDPA Hooks Tests (P181 / session 373 — Leg D)
 *
 * The subject-rights surface (P102/M-03 + P105-A + P152/H-03): the consent
 * lifecycle, the DNC marketing-clearance probe, the retention-floor erasure,
 * the subject-access export, and the s26 breach console. Pins:
 * - every org-scoped URL against the backend's URL table (the marketing-
 *   clearance factory's own ?channel= suffix included)
 * - the enabled gates (orgId AND contactId for the contact sub-resources)
 * - the mutation payloads (the MARKETING purpose, the withdraw reason,
 *   the erase empty body, the subject-access email) and the
 *   invalidateQueries keys the surfaces' caches ride
 * - the {id, ...payload} destructure on the breach assessment PATCH
 */
import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, waitFor, act } from "@/__tests__/utils";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import React from "react";
import {
  useMarketingClearance,
  useRecordDncCheck,
  useConsents,
  useGrantConsent,
  useWithdrawConsent,
  useEraseContact,
  useSubjectAccess,
  useBreachLog,
  useLogBreach,
  useAssessBreach,
  ConsentRecordRow,
} from "../use-pdpa";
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
      contacts: (orgId: string) => ({
        consents: (id: string) =>
          `/api/v1/${orgId}/invoicing/contacts/${id}/consents/`,
        consentWithdraw: (id: string, consentId: string) =>
          `/api/v1/${orgId}/invoicing/contacts/${id}/consents/${consentId}/withdraw/`,
        marketingClearance: (id: string, channel: string) =>
          `/api/v1/${orgId}/invoicing/contacts/${id}/marketing-clearance/?channel=${channel}`,
        erase: (id: string) => `/api/v1/${orgId}/invoicing/contacts/${id}/erase/`,
        dncCheck: (id: string) => `/api/v1/${orgId}/invoicing/contacts/${id}/dnc-check/`,
      }),
      pdpa: (orgId: string) => ({
        subjectAccess: `/api/v1/${orgId}/pdpa/subject-access/`,
        breachLog: `/api/v1/${orgId}/pdpa/breach-log/`,
        breachLogDetail: (id: string) => `/api/v1/${orgId}/pdpa/breach-log/${id}/`,
      }),
    },
  };
});

const mockedGet = vi.mocked(apiClient.api.get);
const mockedPost = vi.mocked(apiClient.api.post);
const mockedPatch = vi.mocked(apiClient.api.patch);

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

const liveConsent: ConsentRecordRow = {
  id: "consent-1",
  purpose: "MARKETING",
  channel: "EMAIL",
  granted_at: "2026-12-01T00:00:00Z",
  source: "web-form",
  withdrawn_at: null,
  withdrawn_reason: "",
  superseded_at: null,
  is_live: true,
};

describe("useMarketingClearance", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("probes the registry channel's clearance (the factory's own ?channel= suffix)", async () => {
    mockedGet.mockResolvedValueOnce({
      contact_id: "c1",
      channel: "SMS",
      cleared: false,
      reasons: ["no consent on record"],
      consent_granted: false,
      do_not_contact: false,
      attestation_required: true,
      dnc_attestation: null,
    });

    const { result } = renderHook(
      () => useMarketingClearance("org-1", "c1", "SMS"),
      { wrapper: createWrapper() }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith(
      "/api/v1/org-1/invoicing/contacts/c1/marketing-clearance/?channel=SMS"
    );
    expect(result.current.data?.attestation_required).toBe(true);
  });

  it("stays idle without a contact (the AND-gate's contactId half)", () => {
    const { result } = renderHook(
      () => useMarketingClearance("org-1", "", "SMS"),
      { wrapper: createWrapper() }
    );

    expect(result.current.fetchStatus).toBe("idle");
    expect(mockedGet).not.toHaveBeenCalled();
  });
});

describe("useRecordDncCheck", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("POSTs the evidence (source + ticket) and invalidates the clearance probe", async () => {
    mockedPost.mockResolvedValueOnce({ recorded: "ok" });

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useRecordDncCheck("org-1", "c1"), {
      wrapper: createWrapper(queryClient),
    });

    await act(async () => {
      result.current.mutate({ source: "PDPC DNC Registry", ticket: "DNC-2026-123" });
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/v1/org-1/invoicing/contacts/c1/dnc-check/",
      { source: "PDPC DNC Registry", ticket: "DNC-2026-123" }
    );
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["pdpa", "clearance", "org-1", "c1"],
    });
  });
});

describe("useConsents", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("reads the contact's consent history (live first)", async () => {
    mockedGet.mockResolvedValueOnce({ results: [liveConsent], count: 1 });

    const { result } = renderHook(() => useConsents("org-1", "c1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith(
      "/api/v1/org-1/invoicing/contacts/c1/consents/"
    );
    expect(result.current.data?.results[0]).toMatchObject({
      channel: "EMAIL",
      is_live: true,
    });
  });

  it("stays idle without a contact", () => {
    const { result } = renderHook(() => useConsents("org-1", ""), {
      wrapper: createWrapper(),
    });

    expect(result.current.fetchStatus).toBe("idle");
    expect(mockedGet).not.toHaveBeenCalled();
  });
});

describe("useGrantConsent", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("POSTs the MARKETING grant for the channel and invalidates the history", async () => {
    mockedPost.mockResolvedValueOnce(liveConsent);

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useGrantConsent("org-1", "c1"), {
      wrapper: createWrapper(queryClient),
    });

    await act(async () => {
      result.current.mutate("SMS");
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/v1/org-1/invoicing/contacts/c1/consents/",
      { purpose: "MARKETING", channel: "SMS" }
    );
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["pdpa", "consents", "org-1", "c1"],
    });
  });
});

describe("useWithdrawConsent", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("POSTs the withdrawal (a record, never a delete) with its reason", async () => {
    mockedPost.mockResolvedValueOnce({ ...liveConsent, is_live: false, withdrawn_at: "2026-12-11T00:00:00Z" });

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useWithdrawConsent("org-1", "c1"), {
      wrapper: createWrapper(queryClient),
    });

    await act(async () => {
      result.current.mutate("consent-1");
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/v1/org-1/invoicing/contacts/c1/consents/consent-1/withdraw/",
      { reason: "withdrawn from the contacts page" }
    );
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["pdpa", "consents", "org-1", "c1"],
    });
  });
});

describe("useEraseContact", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("POSTs the retention-floor erasure and invalidates contacts + consents", async () => {
    mockedPost.mockResolvedValueOnce({
      message: "erasure applied within the retention floor",
      contact: { id: "c1", name: "Jane Tan", is_active: false },
    });

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useEraseContact("org-1", "c1"), {
      wrapper: createWrapper(queryClient),
    });

    await act(async () => {
      result.current.mutate();
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/v1/org-1/invoicing/contacts/c1/erase/",
      {}
    );
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["contacts", "org-1"],
    });
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["pdpa", "consents", "org-1", "c1"],
    });
  });
});

describe("useSubjectAccess", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("POSTs the export by email (the integrity anchor passes through)", async () => {
    mockedPost.mockResolvedValueOnce({
      email: "jane@example.com",
      generated_at: "2026-12-11T00:00:00Z",
      count: 1,
      subjects: [],
      integrity: {
        algorithm: "sha256",
        digest: "abc123",
        payload: "subjects",
      },
    });

    const { result } = renderHook(() => useSubjectAccess("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate("jane@example.com");
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/v1/org-1/pdpa/subject-access/",
      { email: "jane@example.com" }
    );
    expect(result.current.data?.integrity).toMatchObject({
      algorithm: "sha256",
      payload: "subjects",
    });
  });
});

describe("useBreachLog", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("reads the org's breach records (the DPO console's list)", async () => {
    mockedGet.mockResolvedValueOnce({
      results: [
        {
          id: "br-1",
          reported_by_email: "dpo@ledgersg.sg",
          discovered_at: "2026-12-10T00:00:00Z",
          breach_class: "LOSS",
          affected_count: 3,
          is_significant_scale: false,
          description: "misplaced paper file",
          containment_action: "recovered",
          assessment_outcome: null,
          pdpc_notified_at: null,
          individuals_notified_at: null,
          assessed_notifiable_at: null,
          pdpc_due_at: null,
          clock_status: "OPEN",
          status: "OPEN",
          created_at: "2026-12-10T00:00:00Z",
          updated_at: "2026-12-10T00:00:00Z",
        },
      ],
      count: 1,
    });

    const { result } = renderHook(() => useBreachLog("org-1"), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedGet).toHaveBeenCalledWith("/api/v1/org-1/pdpa/breach-log/");
    expect(result.current.data?.results[0]).toMatchObject({
      status: "OPEN",
      clock_status: "OPEN",
    });
  });

  it("stays idle without an org (the enabled gate)", () => {
    const { result } = renderHook(() => useBreachLog(""), {
      wrapper: createWrapper(),
    });

    expect(result.current.fetchStatus).toBe("idle");
    expect(mockedGet).not.toHaveBeenCalled();
  });
});

describe("useLogBreach", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("POSTs the OPEN record and invalidates the breach log", async () => {
    mockedPost.mockResolvedValueOnce({});

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useLogBreach("org-1"), {
      wrapper: createWrapper(queryClient),
    });

    const payload = {
      discovered_at: "2026-12-10T09:00:00Z",
      breach_class: "LOSS" as const,
      affected_count: 3,
      description: "misplaced paper file",
      containment_action: "recovered",
    };
    await act(async () => {
      result.current.mutate(payload);
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/v1/org-1/pdpa/breach-log/",
      payload
    );
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["pdpa", "breach-log", "org-1"],
    });
  });
});

describe("useAssessBreach", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("PATCHes the assessment (the id strips from the payload)", async () => {
    mockedPatch.mockResolvedValueOnce({});

    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
    });
    const invalidateSpy = vi.spyOn(queryClient, "invalidateQueries");

    const { result } = renderHook(() => useAssessBreach("org-1"), {
      wrapper: createWrapper(queryClient),
    });

    await act(async () => {
      result.current.mutate({
        id: "br-1",
        assessment_outcome: "NOT_NOTIFIABLE",
      });
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPatch).toHaveBeenCalledWith(
      "/api/v1/org-1/pdpa/breach-log/br-1/",
      { assessment_outcome: "NOT_NOTIFIABLE" }
    );
    expect(invalidateSpy).toHaveBeenCalledWith({
      queryKey: ["pdpa", "breach-log", "org-1"],
    });
  });

  it("the CHANGED outcome carries the notification stamps (the payload destructure)", async () => {
    mockedPatch.mockResolvedValueOnce({});

    const { result } = renderHook(() => useAssessBreach("org-1"), {
      wrapper: createWrapper(),
    });

    await act(async () => {
      result.current.mutate({
        id: "br-1",
        assessment_outcome: "NOTIFIABLE_PDPC",
        pdpc_notified_at: "2026-12-11T02:00:00Z",
        individuals_notified_at: null,
      });
    });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(mockedPatch).toHaveBeenCalledWith(
      "/api/v1/org-1/pdpa/breach-log/br-1/",
      {
        assessment_outcome: "NOTIFIABLE_PDPC",
        pdpc_notified_at: "2026-12-11T02:00:00Z",
        individuals_notified_at: null,
      }
    );
  });
});
