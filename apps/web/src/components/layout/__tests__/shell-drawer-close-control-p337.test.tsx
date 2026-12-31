/**
 * P337 (verified in the DOM; a11y) — the drawer's close button sat
 * OUTSIDE the dialog.
 *
 * The open mobile drawer is `<aside role="dialog" aria-modal="true">`.
 * The only control that closed it (the header's hamburger/X toggle)
 * lives in the `<header>`, AFTER the aside in DOM order — outside the
 * dialog element. A modal dialog is expected to contain its own close
 * control: in a modal-mode screen reader the virtual cursor is confined
 * to the dialog, so the toggle (and the page around it) may not be
 * exposed at all, leaving no in-dialog way to dismiss.
 *
 * The fix: while the drawer is open the aside renders its own
 * "Close navigation" button (the same handler as the toggle), placed
 * after the logo link so the logo stays the trap's FIRST focusable (the
 * P335 reverse-wrap contract) and inside the trap's focusable set. It is
 * not rendered while the drawer is closed. The existing focus
 * management is untouched and re-pinned here: focus moves in on open,
 * and a close returns focus to the hamburger.
 */

import { describe, it, expect, vi, afterEach } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Shell } from "../shell";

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
  usePathname: () => "/dashboard",
}));

/**
 * The HEADER's hamburger toggle. P337: the open drawer now carries a
 * second "Close navigation" button INSIDE the dialog, so a page-wide
 * name query is ambiguous while the drawer is open — the toggle is the
 * one in the header (it owns aria-controls="main-navigation").
 */
const getToggle = () => {
  const header = document.querySelector("header");
  if (!header) throw new Error("the shell header must be rendered");
  return within(header).getByRole("button", {
    name: /open navigation|close navigation/i,
  });
};

const INSIDE_CLOSE = 'aside button[aria-label="Close navigation"]';

describe("Shell drawer — a close control inside the dialog (P337)", () => {
  afterEach(() => {
    document.body.style.overflow = "";
  });

  it("P337: the open dialog contains a close control named \"Close navigation\"", async () => {
    const user = userEvent.setup();
    render(
      <Shell>
        <div>content</div>
      </Shell>
    );

    await user.click(getToggle());
    const dialog = screen.getByRole("dialog", { name: "Navigation" });
    expect(dialog).toHaveAttribute("aria-modal", "true");

    // the control is INSIDE the dialog element, not only in the header
    const insideClose = within(dialog).getByRole("button", {
      name: "Close navigation",
    });
    expect(insideClose).toBeInTheDocument();
    expect(dialog.contains(insideClose)).toBe(true);
    // the header toggle still exists beside it (the P13/M-1 hit target)
    expect(getToggle()).toHaveAccessibleName("Close navigation");
  });

  it("P337: activating the inside close control closes the drawer and returns focus to the hamburger", async () => {
    const user = userEvent.setup();
    const { container } = render(
      <Shell>
        <div>content</div>
      </Shell>
    );

    await user.click(getToggle());
    expect(document.body.style.overflow).toBe("hidden");
    const main = container.querySelector("main") as HTMLElement;
    expect(main.hasAttribute("inert")).toBe(true);

    const insideClose = screen
      .getByRole("dialog", { name: "Navigation" })
      .querySelector<HTMLButtonElement>(INSIDE_CLOSE);
    expect(insideClose).not.toBeNull();
    await user.click(insideClose as HTMLButtonElement);

    // closed: the dialog semantics, the scroll lock and the inert page all go
    expect(screen.queryByRole("dialog", { name: "Navigation" })).toBeNull();
    expect(getToggle()).toHaveAttribute("aria-expanded", "false");
    expect(getToggle()).toHaveAccessibleName("Open navigation");
    expect(document.body.style.overflow).toBe("");
    expect(main.hasAttribute("inert")).toBe(false);
    // the existing focus-return contract: focus lands back on the toggle
    expect(getToggle()).toHaveFocus();
  });

  it("P337: the inside close control is not rendered while the drawer is closed (before open and after close)", async () => {
    const user = userEvent.setup();
    const { container } = render(
      <Shell>
        <div>content</div>
      </Shell>
    );

    expect(container.querySelector(INSIDE_CLOSE)).toBeNull();

    await user.click(getToggle());
    expect(container.querySelector(INSIDE_CLOSE)).not.toBeNull();

    await user.keyboard("{Escape}");
    expect(container.querySelector(INSIDE_CLOSE)).toBeNull();
    expect(screen.queryByRole("dialog", { name: "Navigation" })).toBeNull();
  });

  it("P337: the logo link stays the trap's first focusable; the close control joins the trapped set after it", async () => {
    const user = userEvent.setup();
    const { container } = render(
      <Shell>
        <div>content</div>
      </Shell>
    );

    await user.click(getToggle());
    const aside = container.querySelector("aside") as HTMLElement;
    const focusables = Array.from(
      aside.querySelectorAll<HTMLElement>(
        "a[href], button:not([disabled]), input:not([disabled]), " +
          "select:not([disabled]), textarea:not([disabled]), " +
          '[tabindex]:not([tabindex="-1"]):not([disabled])'
      )
    );
    // the P335 reverse-wrap contract: Shift+Tab from the logo wraps to Log out
    expect(focusables[0].getAttribute("href")).toBe("/dashboard");
    const closeIndex = focusables.findIndex(
      (el) => el.getAttribute("aria-label") === "Close navigation"
    );
    // P338 (the web audit's Low): the P335 contract is "after the logo"
    // — the exact DOM index is not the contract (a future focusable
    // between logo and close would break the row without breaking it)
    expect(closeIndex, "the close control is inside the trap").toBeGreaterThan(0);

    // focus moves in on open — the first navigation link (unchanged)
    expect(document.activeElement).toBe(
      screen.getByRole("link", { name: "Dashboard" })
    );
  });
});
