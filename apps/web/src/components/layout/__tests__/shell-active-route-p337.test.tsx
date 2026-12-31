/**
 * P337 (a verified find; WCAG 2.4.8 Location) — the Dashboard nav link is
 * never marked current, and the header's page label falls back to
 * "LedgerSG".
 *
 * next.config.ts sets `trailingSlash: true`, so the address bar — and
 * usePathname() — read "/dashboard/" WITH the slash. isActiveRoute
 * compared that path exactly against "/dashboard": never equal, so the
 * Dashboard link never carried aria-current="page" (the other links were
 * fine through startsWith) and the header label never found its match.
 * The four earlier shell suites mock "/dashboard" without the slash, so
 * none of them could see it; this file mocks the real trailing-slash
 * shapes (measured live at http://localhost:3000/dashboard/: aria-current
 * null, header label "LedgerSG").
 */

import { describe, it, expect, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import { Shell } from "../shell";

// the pathname under test — per-row, so one file covers the real shapes
const { pathnameRef } = vi.hoisted(() => ({
  pathnameRef: { current: "/dashboard/" as string | null },
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    user: { full_name: "Demo User", email: "demo@ledgersg.sg" },
    organisations: [],
    currentOrg: null,
    switchOrg: vi.fn(),
    logout: vi.fn(),
  }),
}));

vi.mock("next/navigation", () => ({
  usePathname: () => pathnameRef.current,
}));

const NAV_LABELS = [
  "Dashboard",
  "Invoices",
  "Quotes",
  "Contacts",
  "Ledger",
  "Banking",
  "Reports",
  "Settings",
] as const;

function renderShell() {
  return render(
    <Shell>
      <div>content</div>
    </Shell>
  );
}

/** the links carrying aria-current="page" — the shell's current-route marks */
function currentNavLinks(container: HTMLElement) {
  const nav = container.querySelector("nav#main-navigation");
  if (!nav) throw new Error("the sidebar navigation must be rendered");
  return Array.from(nav.querySelectorAll('a[aria-current="page"]')).map(
    (a) => a.textContent?.trim()
  );
}

/** the header's visual page label (aria-hidden — a label, not a heading) */
function headerTitle(container: HTMLElement) {
  const header = container.querySelector("header");
  if (!header) throw new Error("the shell header must be rendered");
  return within(header)
    .getByText((_, el) => el?.matches("div[aria-hidden='true']") === true)
    .textContent?.trim();
}

describe("Shell active route — the trailing-slash pathname (P337, WCAG 2.4.8)", () => {
  it('P337: "/dashboard/" (the trailingSlash shape) marks the Dashboard link current and names it in the header', () => {
    pathnameRef.current = "/dashboard/";
    const { container } = renderShell();

    // the ONE current link is Dashboard
    expect(
      screen.getByRole("link", { name: "Dashboard" })
    ).toHaveAttribute("aria-current", "page");
    expect(currentNavLinks(container)).toEqual(["Dashboard"]);
    // every other destination stays unmarked
    for (const label of NAV_LABELS.slice(1)) {
      expect(screen.getByRole("link", { name: label })).not.toHaveAttribute(
        "aria-current"
      );
    }
    // the header's page label resolves to the dashboard (not the "LedgerSG" fallback)
    expect(headerTitle(container)).toBe("Dashboard");
  });

  it("the root path keeps marking Dashboard current (the landing-page alias)", () => {
    pathnameRef.current = "/";
    const { container } = renderShell();

    expect(screen.getByRole("link", { name: "Dashboard" })).toHaveAttribute(
      "aria-current",
      "page"
    );
    expect(currentNavLinks(container)).toEqual(["Dashboard"]);
    expect(headerTitle(container)).toBe("Dashboard");
  });

  it('the slash-less "/dashboard" shape stays current (the four earlier shell suites mock it this way)', () => {
    pathnameRef.current = "/dashboard";
    const { container } = renderShell();

    expect(screen.getByRole("link", { name: "Dashboard" })).toHaveAttribute(
      "aria-current",
      "page"
    );
    expect(headerTitle(container)).toBe("Dashboard");
  });

  // P338 (the web audit's informational, fixed): the prefix match has a
  // SEGMENT boundary — "/invoices-archive" shares the Invoices prefix
  // but is NOT the Invoices route, so NOTHING is marked current.
  it("a prefix-sharing non-route marks nothing current (the segment boundary)", () => {
    pathnameRef.current = "/invoices-archive";
    const { container } = renderShell();

    expect(screen.getByRole("link", { name: "Invoices" })).not.toHaveAttribute(
      "aria-current"
    );
    expect(screen.getByRole("link", { name: "Dashboard" })).not.toHaveAttribute(
      "aria-current"
    );
    expect(currentNavLinks(container)).toEqual([]);
  });

  it("a trailing-slash child route marks only its own section", () => {
    pathnameRef.current = "/invoices/";
    const { container } = renderShell();

    expect(screen.getByRole("link", { name: "Invoices" })).toHaveAttribute(
      "aria-current",
      "page"
    );
    expect(screen.getByRole("link", { name: "Dashboard" })).not.toHaveAttribute(
      "aria-current"
    );
    expect(currentNavLinks(container)).toEqual(["Invoices"]);
    expect(headerTitle(container)).toBe("Invoices");
  });

  it("a repeated trailing slash normalises to the same route", () => {
    pathnameRef.current = "/settings//";
    const { container } = renderShell();

    expect(screen.getByRole("link", { name: "Settings" })).toHaveAttribute(
      "aria-current",
      "page"
    );
    expect(currentNavLinks(container)).toEqual(["Settings"]);
    expect(headerTitle(container)).toBe("Settings");
  });

  it("an unknown pathname marks nothing current and the header keeps its fallback", () => {
    pathnameRef.current = null;
    const { container } = renderShell();

    expect(currentNavLinks(container)).toEqual([]);
    expect(headerTitle(container)).toBe("LedgerSG");
  });
});
