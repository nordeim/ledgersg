/**
 * P335 / Wave C3 + C8 — the drawer's focus trap, `inert`, and the `dvh`
 * fallback (the fresh-eyes review of the P334 drawer).
 *
 *  (The review also claimed the reverse wrap was a dead key — REFUTED:
 *  the org menu precedes the Log out button in DOM order, so the trap's
 *  `last` is the visible button; measured in Chromium. The e2e geometry
 *  spec pins that wrap.)
 *  - C3b the drawer is `role="dialog" aria-modal="true"` but neither
 *    `<main>` nor the header's actions were `inert` — assistive tech saw
 *    the page behind the modal, and in the 640–767px band "New Invoice"
 *    (visible from sm up, above the overlay) navigated without closing
 *    the drawer.
 *  - C8 engines without `dvh` dropped the drawer's height declaration
 *    (a content-sized fixed box — the pre-P334 unreachability); the
 *    `vh` rule comes first and the `dvh` rule sits behind
 *    `@supports (height: 100dvh)`. (The safe-area inset is REGISTERED:
 *    without `viewport-fit=cover` the inset is always zero — a no-op
 *    class and an iOS-only decision.)
 *
 * jsdom has no layout, so these rows pin the DOM facts (the focus
 * target, the attributes, the class contract); the pixel and hit-test
 * proofs live in e2e/mobile-nav-geometry-p334.spec.ts.
 */

import { describe, it, expect, vi, afterEach } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Shell } from "../shell";

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    user: { full_name: "Demo User", email: "demo@ledgersg.sg" },
    // two organisations: the org menu then carries menuitemradio buttons
    // inside its `hidden` container — the shape that broke the wrap
    organisations: [
      { id: "o1", org: { id: "o1", name: "Org One" } },
      { id: "o2", org: { id: "o2", name: "Org Two" } },
    ],
    currentOrg: { id: "o1", name: "Org One" },
    switchOrg: vi.fn(),
    logout: vi.fn(),
  }),
}));

vi.mock("next/navigation", () => ({
  usePathname: () => "/dashboard",
}));

/**
 * The HEADER's hamburger toggle (it owns aria-controls="main-navigation").
 * P337: the open drawer carries its own "Close navigation" button INSIDE
 * the dialog, so the name is no longer unique while the drawer is open —
 * the toggle is the one in the header.
 */
const getToggle = () => {
  const header = document.querySelector("header");
  if (!header) throw new Error("the shell header must be rendered");
  return within(header).getByRole("button", {
    name: /open navigation|close navigation/i,
  });
};

describe("P335 C3 — the drawer's focus trap and inert backdrop", () => {
  afterEach(() => {
    document.body.style.overflow = "";
  });

  it("C3b: <main> and the header's actions are inert while the drawer is open, restored on close", async () => {
    const user = userEvent.setup();
    const { container } = render(
      <Shell>
        <div>content</div>
      </Shell>
    );
    const main = container.querySelector("main") as HTMLElement;
    const newInvoice = screen.getByRole("link", { name: /new invoice/i });

    expect(main.hasAttribute("inert")).toBe(false);
    expect(newInvoice.closest("[inert]")).toBeNull();

    await user.click(getToggle());
    expect(main.hasAttribute("inert")).toBe(true);
    expect(newInvoice.closest("[inert]")).not.toBeNull();
    // the close toggle itself stays interactive
    expect(getToggle().closest("[inert]")).toBeNull();

    await user.keyboard("{Escape}");
    expect(main.hasAttribute("inert")).toBe(false);
    expect(newInvoice.closest("[inert]")).toBeNull();
  });

  it("C8: the drawer height carries a vh fallback behind a dvh @supports", () => {
    const { container } = render(
      <Shell>
        <div>content</div>
      </Shell>
    );
    const classes = (container.querySelector("aside") as HTMLElement).className.split(/\s+/);
    expect(classes).toContain("h-[calc(100vh-4rem)]");
    expect(classes).toContain("supports-[height:100dvh]:h-[calc(100dvh-4rem)]");
    expect(classes).not.toContain("h-[calc(100dvh-4rem)]");
  });
});
