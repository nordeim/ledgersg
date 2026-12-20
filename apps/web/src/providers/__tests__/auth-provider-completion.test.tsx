/**
 * P180 / Leg E — the auth-provider completion (the F-2 dilution map:
 * auth-provider.tsx at 60.6% — the login/register/logout flows, the
 * hasPermission rows, the refreshOrganisations recovery path, the
 * switchOrg no-op branch and the useAuth guard had never executed).
 * The session family covers checkSession/switchOrg/selectOrgById;
 * these rows close the rest of the provider's own surface.
 */

import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { act, render, screen, waitFor } from "@testing-library/react";
import * as apiClient from "@/lib/api-client";

const push = vi.fn();
// P19/FE-L7: the stable-reference router stub (the session family's
// own convention — a fresh object per render re-triggers the effect).
const routerStub = { push, replace: vi.fn(), back: vi.fn(), prefetch: vi.fn() };
vi.mock("next/navigation", () => ({
  useRouter: () => routerStub,
}));

vi.mock("@/lib/api-client", async () => {
  const actual = await vi.importActual<typeof import("@/lib/api-client")>(
    "@/lib/api-client"
  );
  return {
    ...actual,
    api: { get: vi.fn(), post: vi.fn() },
  };
});

import { AuthProvider, useAuth } from "../auth-provider";

const ORG_A = "11111111-1111-4111-8111-111111111111";
const ORG_B = "22222222-2222-4222-8222-222222222222";

const role = (flags: Partial<Record<string, boolean>> = {}) => ({
  id: "r1",
  name: "ADMIN",
  can_manage_org: false,
  can_manage_users: false,
  can_manage_coa: false,
  can_create_invoices: false,
  can_approve_invoices: false,
  can_void_invoices: false,
  can_create_journals: false,
  can_manage_banking: false,
  can_file_gst: false,
  can_view_reports: false,
  can_export_data: false,
  ...flags,
});

const orgsPayload = (flags: Record<string, boolean> = {}) => ({
  results: [
    {
      org: { id: ORG_A, name: "Org A" },
      role: role(flags),
      is_default: true,
    },
    {
      org: { id: ORG_B, name: "Org B" },
      role: role(flags),
      is_default: false,
    },
  ],
  count: 2,
});

const userPayload = { id: "u1", email: "ops@ledgersg.sg", full_name: "Ops" };
const tokens = { access: "a", refresh: "r", access_expires: "2030-01-01" };

// A holder object captured via useEffect — the react-hooks/immutability
// rule forbids mutating outer-scope values in a render body (the
// session family's own P17/FE-M2 convention).
function makeHolder() {
  const holder: Record<string, unknown> = {};
  function HolderProbe() {
    const auth = useAuth();
    React.useEffect(() => {
      Object.assign(holder, {
        login: auth.login,
        logout: auth.logout,
        register: auth.register,
        switchOrg: auth.switchOrg,
        hasPermission: auth.hasPermission,
        refreshOrganisations: auth.refreshOrganisations,
        isAuthenticated: auth.isAuthenticated,
        currentOrg: auth.currentOrg,
      });
    });
    return (
      <div data-testid="probe">
        {auth.isAuthenticated ? "authed" : "anon"}|{auth.currentOrg?.name ?? "none"}
      </div>
    );
  }
  return { holder, HolderProbe };
}

beforeEach(() => {
  vi.clearAllMocks();
  push.mockReset();
  // the mount-time session check: an authed user with the two-org list
  vi.mocked(apiClient.api.get).mockImplementation(async (url: string) => {
    if (url.includes("/organisations/")) return orgsPayload({ can_file_gst: true });
    return userPayload;
  });
});

describe("useAuth outside the provider (the guard)", () => {
  it("throws the typed error", () => {
    function Bare() {
      useAuth();
      return null;
    }
    // React surfaces the hook's own throw as a render error — silence
    // the expected console noise and assert the message
    const spy = vi.spyOn(console, "error").mockImplementation(() => {});
    expect(() => render(<Bare />)).toThrow(
      "useAuth must be used within an AuthProvider"
    );
    spy.mockRestore();
  });
});

describe("login (the totp_code branching + the session setup)", () => {
  it("posts the plain pair without a totp_code and sets up the session", async () => {
    vi.mocked(apiClient.api.post).mockResolvedValue({ user: userPayload, tokens });
    const { holder, HolderProbe } = makeHolder();
    render(
      <AuthProvider>
        <HolderProbe />
      </AuthProvider>
    );
    await waitFor(() => expect(screen.getByTestId("probe")).toBeTruthy());
    await act(async () => {
      await (holder.login as (e: string, p: string) => Promise<void>)(
        "ops@ledgersg.sg",
        "pw"
      );
    });
    expect(apiClient.api.post).toHaveBeenCalledWith(
      "/api/v1/auth/login/",
      { email: "ops@ledgersg.sg", password: "pw" }
    );
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("authed")
    );
  });

  it("carries the totp_code when the second factor is supplied", async () => {
    vi.mocked(apiClient.api.post).mockResolvedValue({ user: userPayload, tokens });
    const { holder, HolderProbe } = makeHolder();
    render(
      <AuthProvider>
        <HolderProbe />
      </AuthProvider>
    );
    await act(async () => {
      await (holder.login as (
        e: string,
        p: string,
        t: string
      ) => Promise<void>)("ops@ledgersg.sg", "pw", "123456");
    });
    expect(apiClient.api.post).toHaveBeenCalledWith("/api/v1/auth/login/", {
      email: "ops@ledgersg.sg",
      password: "pw",
      totp_code: "123456",
    });
  });
});

describe("logout (the teardown)", () => {
  it("posts the endpoint, clears the session and routes to login", async () => {
    vi.mocked(apiClient.api.post).mockResolvedValue({});
    const { holder, HolderProbe } = makeHolder();
    render(
      <AuthProvider>
        <HolderProbe />
      </AuthProvider>
    );
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("authed")
    );
    await act(async () => {
      await (holder.logout as () => Promise<void>)();
    });
    expect(apiClient.api.post).toHaveBeenCalledWith("/api/v1/auth/logout/");
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("anon")
    );
    expect(push).toHaveBeenCalledWith("/login");
  });

  it("still tears down locally when the logout POST fails", async () => {
    vi.mocked(apiClient.api.post).mockRejectedValue(new Error("offline"));
    const { holder, HolderProbe } = makeHolder();
    render(
      <AuthProvider>
        <HolderProbe />
      </AuthProvider>
    );
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("authed")
    );
    await act(async () => {
      await (holder.logout as () => Promise<void>)();
    });
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("anon")
    );
  });
});

describe("hasPermission (the role gate)", () => {
  it("answers false with no current role (the no-org state)", async () => {
    vi.mocked(apiClient.api.get).mockImplementation(async (url: string) => {
      if (url.includes("/organisations/")) return { results: [], count: 0 };
      return userPayload;
    });
    const { holder, HolderProbe } = makeHolder();
    render(
      <AuthProvider>
        <HolderProbe />
      </AuthProvider>
    );
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("anon")
    );
    expect((holder.hasPermission as (p: string) => boolean)("can_file_gst")).toBe(
      false
    );
  });

  it("reads the current role's flags", async () => {
    const { holder, HolderProbe } = makeHolder();
    render(
      <AuthProvider>
        <HolderProbe />
      </AuthProvider>
    );
    // P273 mirror refresh: wait for the org-bearing state — "authed"
    // renders as soon as /auth/me/ lands, before the organisations read
    // populates currentRole (the role flags read below).
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("authed|Org A")
    );
    expect((holder.hasPermission as (p: string) => boolean)("can_file_gst")).toBe(
      true
    );
    expect(
      (holder.hasPermission as (p: string) => boolean)("can_manage_users")
    ).toBe(false);
  });
});

describe("switchOrg's unknown-id branch (the no-op guard)", () => {
  it("does nothing for an id not in the list", async () => {
    const postMock = vi.mocked(apiClient.api.post).mockResolvedValue({});
    const { holder, HolderProbe } = makeHolder();
    render(
      <AuthProvider>
        <HolderProbe />
      </AuthProvider>
    );
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("Org A")
    );
    await act(async () => {
      (holder.switchOrg as (id: string) => void)("not-a-known-org");
      await new Promise((r) => setTimeout(r, 50));
    });
    // the default org is still the current org; no persist POST fired
    expect(screen.getByTestId("probe")).toHaveTextContent("Org A");
    expect(postMock).not.toHaveBeenCalledWith(
      expect.stringContaining("set-default-org"),
      expect.objectContaining({ org_id: "not-a-known-org" })
    );
  });
});

describe("refreshOrganisations (the recovery path)", () => {
  it("refetches the list and lands an org for an org-less user", async () => {
    // first mount: authed but org-less (the fresh-acceptance shape)
    vi.mocked(apiClient.api.get).mockImplementation(async (url: string) => {
      if (url.includes("/organisations/")) return { results: [], count: 0 };
      return userPayload;
    });
    const { holder, HolderProbe } = makeHolder();
    render(
      <AuthProvider>
        <HolderProbe />
      </AuthProvider>
    );
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("none")
    );
    // then the org arrives (the accept-invitation journey's next read)
    vi.mocked(apiClient.api.get).mockImplementation(async (url: string) => {
      if (url.includes("/organisations/")) return orgsPayload();
      return userPayload;
    });
    await act(async () => {
      await (holder.refreshOrganisations as () => Promise<void>)();
    });
    await waitFor(() =>
      expect(screen.getByTestId("probe")).toHaveTextContent("Org A")
    );
  });
});

describe("register (the self-serve loop's first half)", () => {
  it("posts the register ONCE and mints no session (P197: the verified gate retired the register→auto-login chain)", async () => {
    // P196 (audit 1's L-1): the register answers the calm 201 message
    // body. P197 (the verified-email gates): the login ceremony is
    // gated on the verified email — the register→auto-login chain is
    // RETIRED (auto-signing-in would always 401 for a fresh account;
    // the state-blind gate answers the same 401 a wrong password
    // answers, closing the chain oracle P196 documented residual).
    vi.mocked(apiClient.api.post).mockImplementation(async () => ({
      message: "Registration received. If this address is new…",
    }));
    const { holder, HolderProbe } = makeHolder();
    render(
      <AuthProvider>
        <HolderProbe />
      </AuthProvider>
    );
    await act(async () => {
      await (holder.register as (
        e: string,
        p: string,
        n: string
      ) => Promise<void>)("new@ledgersg.sg", "pw", "New User");
    });
    expect(apiClient.api.post).toHaveBeenCalledWith("/api/v1/auth/register/", {
      email: "new@ledgersg.sg",
      password: "pw",
      full_name: "New User",
    });
    // P197: NO login leg — the register is the ONLY call; the session
    // establishes through the login page AFTER the emailed verify link.
    expect(apiClient.api.post).toHaveBeenCalledTimes(1);
  });
});
