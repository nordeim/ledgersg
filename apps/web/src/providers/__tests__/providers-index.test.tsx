/**
 * P180 / Leg D — the Providers composition root's first test (the F-2
 * dilution map: providers/index.tsx at 0% — the QueryClientProvider +
 * AuthProvider + Toaster wiring that EVERY page mounts through, never
 * so much as rendered by a test). The rows prove the composition
 * provides what it wires: a child sees the auth context, and the toast
 * surface rides the tree.
 */

import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

// the AuthProvider's useRouter needs the App Router context — the
// P19/FE-L7 stable-reference stub convention the session family uses
const routerStub = { push: vi.fn(), replace: vi.fn(), back: vi.fn(), prefetch: vi.fn() };
vi.mock("next/navigation", () => ({
  useRouter: () => routerStub,
}));
// P318/E (the 2026-12-27 audit reports 1/4's M-02): the deterministic
// transport the sibling session/completion families carry — the
// unmocked api left checkSession's mount effect racing the teardown
// (unhandled window rejections on hosts where it settles late)
vi.mock("@/lib/api-client", async () => {
  const actual = await vi.importActual<typeof import("@/lib/api-client")>(
    "@/lib/api-client"
  );
  return {
    ...actual,
    api: { get: vi.fn(), post: vi.fn() },
  };
});
import * as apiClient from "@/lib/api-client";

import { Providers, useAuth } from "../index";

const Probe = () => {
  // inside the composition the context is DEFINED (the wiring's whole
  // point): isLoading true at first render, user null, not yet authed
  const auth = useAuth();
  return (
    <div data-testid="probe">
      {auth.isLoading === true ? "loading" : "settled"}|{auth.user === null ? "anon" : "user"}
    </div>
  );
};

const ToastProbe = () => {
  // the Toaster mount (its own toast-provider context) must be part of
  // the same tree — the composition renders children AND the toast
  // surface together
  return null;
};

describe("Providers (the composition root)", () => {
  it("renders children with the auth context defined (not the throw)", async () => {
    vi.mocked(apiClient.api.get).mockRejectedValue(new Error("offline"));
    render(
      <Providers>
        <Probe />
        <ToastProbe />
      </Providers>
    );
    // P318/E: await the mount-time checkSession's settled state — the
    // effect never races the teardown (the unhandled-rejection class)
    await waitFor(() => expect(apiClient.api.get).toHaveBeenCalled());
    // P318/E: the settled composition answers the DEFINED context —
    // isLoading false, user null (the effect resolved cleanly; the
    // probe never observes a torn-down provider)
    expect(screen.getByTestId("probe")).toHaveTextContent("settled|anon");
  });

  it("renders the toast surface inside the same composition", async () => {
    vi.mocked(apiClient.api.get).mockRejectedValue(new Error("offline"));
    const { container } = render(
      <Providers>
        <Probe />
        <ToastProbe />
      </Providers>
    );
    await waitFor(() => expect(apiClient.api.get).toHaveBeenCalled());
    // the Toaster's viewport is in the tree (the toast-provider's own
    // ol[tabindex] region); the composition mounted it, not the page
    expect(container.querySelector("ol")).not.toBeNull();
  });

  it("exports the same useAuth hook the provider module defines", async () => {
    const providerModule = await import("../auth-provider");
    expect(useAuth).toBe(providerModule.useAuth);
  });
});
