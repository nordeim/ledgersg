import { test, expect, type Page } from "@playwright/test";

import { loginViaMockedUi } from "./mobile-nav-mocks";

/**
 * LEDGERSG MOBILE NAVIGATION — THE GEOMETRY CONTRACT (P334/E1, no backend)
 *
 * The P59 contract pins the drawer's BEHAVIOUR (toggle, visibility,
 * overlay, transition). This spec pins its GEOMETRY — the two defects
 * the P334 in-browser probe measured on the P333 tree:
 *
 *  1. PHONE LANDSCAPE (667×375, 740×360): the drawer was a fixed
 *     `h-screen` box with `overflow-y: visible` and an `absolute
 *     bottom-0` footer — its 481px of content could not scroll, so
 *     Banking / Reports / Settings rendered BELOW the box and could not
 *     be reached, and the footer covered a nav link.
 *  2. PORTRAIT (Pixel 5): the sticky header (z-50, later in DOM order)
 *     painted over the drawer's top 64px — the logo link, the first
 *     focusable in the trap, was entirely hidden behind it (WCAG 2.2
 *     SC 2.4.11 Focus Not Obscured).
 *
 * Neither is a Tailwind v4 defect (the trap sweep is the P59 spec's);
 * both are layout facts only a real browser can measure, so this spec
 * runs in the default `mobile-nav` project at a real phone viewport.
 */

async function openDrawer(page: Page): Promise<void> {
  await page.getByRole("button", { name: /open navigation/i }).click();
  await expect(page.locator("aside").first()).toBeVisible();
  // let the 300ms slide settle before measuring boxes
  await page.waitForTimeout(400);
}

async function drawerGeometry(page: Page) {
  return page.evaluate(() => {
    const aside = document.querySelector("aside");
    if (!aside) throw new Error("no aside");
    const a = aside.getBoundingClientRect();
    const cs = getComputedStyle(aside);
    const links = Array.from(
      aside.querySelectorAll<HTMLElement>("#main-navigation a"),
    );
    const logout = aside.querySelector<HTMLElement>(
      'button[aria-label="Log out"]',
    );
    const header = document.querySelector("header");
    const h = header ? header.getBoundingClientRect() : null;
    const logo = aside.querySelector<HTMLElement>('a[href^="/dashboard"]');
    const lr = logo ? logo.getBoundingClientRect() : null;
    const logoTop = lr && logo
      ? document.elementFromPoint(lr.x + lr.width / 2, lr.y + lr.height / 2)
      : null;
    return {
      aside: { top: a.top, bottom: a.bottom, height: a.height },
      scrollable:
        aside.scrollHeight > aside.clientHeight &&
        (cs.overflowY === "auto" || cs.overflowY === "scroll"),
      overflowY: cs.overflowY,
      headerBottom: h ? h.bottom : null,
      links: links.map((l) => ({
        text: (l.textContent ?? "").trim(),
        top: l.getBoundingClientRect().top,
        bottom: l.getBoundingClientRect().bottom,
      })),
      logout: logout ? logout.getBoundingClientRect().top : null,
      logoObscured: !!(lr && logo && logoTop && !logo.contains(logoTop)),
      viewportHeight: window.innerHeight,
    };
  });
}

for (const vp of [
  { width: 667, height: 375, label: "667×375" },
  { width: 740, height: 360, label: "740×360" },
  // P335/C9: the iPhone-SE landscape — the shortest real phone height
  // (320px): the drawer leaves 256px and every destination must still
  // be reachable (measured by the P335 13-viewport probe; pinned here)
  { width: 568, height: 320, label: "568×320" },
]) {
  test(`phone landscape ${vp.label}: every navigation destination is reachable (P334/E1)`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: vp.width, height: vp.height });
    await loginViaMockedUi(page);
    await openDrawer(page);

    const g = await drawerGeometry(page);
    // The drawer is a scroll container sized to the viewport BELOW the
    // header — never a fixed 100vh box whose tail is unreachable.
    expect(g.aside.top, "the drawer starts below the header").toBeGreaterThanOrEqual(
      (g.headerBottom ?? 0) - 1,
    );
    expect(g.aside.bottom, "the drawer ends at the viewport").toBeLessThanOrEqual(
      g.viewportHeight + 1,
    );
    expect(g.scrollable, "the drawer scrolls when its content overflows").toBe(true);

    // The statutory destinations: each can be scrolled into the visible
    // box and hit-tested to ITSELF (not the footer, not the header).
    for (const name of ["Banking", "Reports", "Settings"]) {
      const link = page.getByRole("dialog", { name: "Navigation" }).getByRole("link", {
        name,
        exact: true,
      });
      await link.scrollIntoViewIfNeeded();
      await page.waitForTimeout(100);
      const hit = await link.evaluate((el) => {
        const b = el.getBoundingClientRect();
        const top = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
        return !!top && (el === top || el.contains(top));
      });
      expect(hit, `"${name}" must be hit-testable inside the drawer`).toBe(true);
    }

    // The session kill switch stays reachable too.
    const logout = page.getByRole("dialog", { name: "Navigation" }).getByRole("button", {
      name: "Log out",
    });
    await logout.scrollIntoViewIfNeeded();
    const logoutHit = await logout.evaluate((el) => {
      const b = el.getBoundingClientRect();
      const top = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
      return !!top && (el === top || el.contains(top));
    });
    expect(logoutHit, "Log out must be hit-testable inside the drawer").toBe(true);
  });
}

test("phone portrait: the header never obscures the drawer's first focusable (P334/E1, WCAG 2.4.11)", async ({
  page,
}) => {
  // the project device is Pixel 5; the specs set their own viewport for
  // the sweep — pin the portrait phone shape explicitly
  await page.setViewportSize({ width: 393, height: 851 });
  await loginViaMockedUi(page);
  await openDrawer(page);

  const g = await drawerGeometry(page);
  expect(g.logoObscured, "the logo link's centre must hit-test to the logo").toBe(false);
  expect(g.aside.top).toBeGreaterThanOrEqual((g.headerBottom ?? 0) - 1);

  // and the close affordance (the header's X — the open dialog carries its
  // own close button too, P337) stays clickable above it
  await expect(
    page.locator("header").getByRole("button", { name: /close navigation/i }),
  ).toBeVisible();
});

test("the focus trap's reverse wrap reaches the visible Log out control (P335)", async ({
  page,
}) => {
  // A fresh-eyes review claimed this wrap was a dead key whenever the org
  // menu was closed. REFUTED: the org menu precedes the Log out button in
  // DOM order, so the trap's `last` is the visible button — pinned so
  // the order (or the trap) cannot regress silently.
  await page.setViewportSize({ width: 393, height: 851 });
  await loginViaMockedUi(page);
  await openDrawer(page);

  const dialog = page.getByRole("dialog", { name: "Navigation" });
  const logo = dialog.locator('a[href^="/dashboard"]').first();
  await logo.focus();
  await page.keyboard.press("Shift+Tab");
  await expect(dialog.getByRole("button", { name: "Log out" })).toBeFocused();

  // …and the forward wrap from the last control returns to the logo
  await page.keyboard.press("Tab");
  await expect(logo).toBeFocused();
});

test("the page behind the open drawer is inert; the close toggle stays live (P335/C3b)", async ({
  page,
}) => {
  // 700px wide: the drawer is modal (below md) while the header's
  // "New Invoice" link is visible (sm up) and painted ABOVE the overlay —
  // it used to navigate without closing the drawer.
  await page.setViewportSize({ width: 700, height: 400 });
  await loginViaMockedUi(page);
  const main = page.locator("main");
  const newInvoice = page.locator('header a[href^="/invoices/new"]');
  await expect(main).not.toHaveAttribute("inert", "");
  await expect(newInvoice).toBeVisible();

  await openDrawer(page);
  await expect(main).toHaveAttribute("inert", "");
  await expect(newInvoice).toBeAttached(); // still rendered — just inert
  const covered = await newInvoice.evaluate((el) => {
    const b = el.getBoundingClientRect();
    const top = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
    return !!top && !(el === top || el.contains(top));
  });
  expect(covered, "an inert link is not the hit target").toBe(true);
  // the HEADER toggle (the open dialog carries its own close button too — P337)
  const closeToggle = page
    .locator("header")
    .getByRole("button", { name: /close navigation/i });
  await expect(closeToggle).not.toHaveAttribute("inert", "");

  await page.keyboard.press("Escape");
  await page.waitForTimeout(400);
  await expect(main).not.toHaveAttribute("inert", "");
  await expect(page.getByRole("button", { name: /open navigation/i })).toBeVisible();
});
