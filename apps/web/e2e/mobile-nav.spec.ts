import { test, expect } from "@playwright/test";
import { runEmail, runPassword } from "./creds";
import AxeBuilder from "@axe-core/playwright";

/**
 * LEDGERSG MOBILE NAVIGATION TESTS (P12/A-2)
 *
 * The authenticated mobile-nav contract at a 375px viewport: the toggle
 * opens the sidebar overlay, nav links navigate AND auto-close it, Escape
 * closes it (P12/A-1), and the desktop band hides the toggle with the
 * sidebar sticky. Requires E2E_API_URL (npm run test:e2e:full); skips
 * green with a reason otherwise.
 */

const apiUrl = process.env.E2E_API_URL;

test.skip(
  !apiUrl,
  "requires E2E_API_URL (live backend) — run via npm run test:e2e:full"
);

async function loginViaUi(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.locator("input[type='email']").fill(
    runEmail()
  );
  await page.locator("input[type='password']").fill(
    runPassword()
  );
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 20000 });
}

// The HEADER's hamburger toggle (the one with aria-controls). P337: the
// open drawer carries its own "Close navigation" button INSIDE the
// dialog, so a page-wide name query is ambiguous while it is open.
const getToggle = (page: import("@playwright/test").Page) =>
  page
    .locator("header")
    .getByRole("button", { name: /open navigation|close navigation/i });

test.describe("Mobile navigation (P12/A-1 + A-2)", () => {
  test("toggle opens the sidebar overlay and Escape closes it", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaUi(page);

    const toggle = getToggle(page);
    await expect(toggle).toBeVisible();

    // opens
    await toggle.click();
    await expect(toggle).toHaveAttribute("aria-expanded", "true");
    await expect(
      page.getByRole("navigation", { name: /main navigation/i })
    ).toBeVisible();

    // P12/A-1: Escape closes the open overlay
    await page.keyboard.press("Escape");
    await expect(toggle).toHaveAttribute("aria-expanded", "false");
  });

  // -------------------------------------------------------------------------
  // P336/E1: focus moves INTO the drawer on open — in a real browser. The
  // drawer's visibility is discretely transitioned (P13/H-2), so the
  // click-time focus() ran while the computed value was still `hidden`
  // and was a silent no-op: the P12/A-1 contract held only in jsdom (Tab
  // still landed inside and Escape returned focus to the toggle, so
  // nobody was stranded — but the intended move never happened). The
  // shell now re-requests the focus on the following frames; it lands
  // two frames after the click (~35ms, measured in Chromium). The 1s
  // budget covers a slow first paint under dev-mode compilation.
  // -------------------------------------------------------------------------
  test("P336/E1: opening the drawer moves focus onto a link inside it (375x812)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaUi(page);

    await getToggle(page).click();

    await expect
      .poll(
        () =>
          page.evaluate(() => {
            const active = document.activeElement;
            return active instanceof HTMLAnchorElement && !!active.closest("aside");
          }),
        { timeout: 1_000 }
      )
      .toBe(true);
  });

  test("nav link navigates AND auto-closes the sidebar", async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaUi(page);

    const toggle = getToggle(page);
    await toggle.click();
    await expect(toggle).toHaveAttribute("aria-expanded", "true");

    // exact+scoped: the logo link ("L LEDGERSG") substring-matches 'Ledger'
    // otherwise — strict mode resolves to 2 elements.
    await page
      .getByRole("navigation", { name: /main navigation/i })
      .getByRole("link", { name: "Ledger", exact: true })
      .click();
    await expect(page).toHaveURL(/\/ledger\/?$/, { timeout: 20000 });

    // the sidebar closed itself on navigation
    await expect(toggle).toHaveAttribute("aria-expanded", "false");
  });

  test("desktop band: toggle hidden, sidebar sticky", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await loginViaUi(page);

    await expect(getToggle(page)).toBeHidden();

    const sidebar = page.locator("aside");
    await expect(sidebar).toBeVisible();
    await expect(sidebar).toHaveCSS("position", "sticky");
  });

  // -------------------------------------------------------------------------
  // P13 additions: the closed-drawer focusability fix (H-2), the overlay
  // z-index hit-target fix (M-1), and an axe scan of the OPEN overlay —
  // the a11y floor locked in the suite instead of only in the live audits.
  // -------------------------------------------------------------------------

  test("P13/H-2: the closed sidebar is visibility-hidden (not tabbable) at 375", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaUi(page);

    const toggle = getToggle(page);
    await expect(toggle).toHaveAttribute("aria-expanded", "false");

    // The off-canvas drawer must not be focusable: visibility:hidden beats
    // the transform-only off-screen approach (which left ~10 invisible
    // focusables in the tab order before the header).
    const aside = page.locator("aside");
    await expect(aside).toHaveCSS("visibility", "hidden");
    // CSS locator (NOT a role locator): a visibility:hidden element is
    // excluded from the accessibility tree, so getByRole cannot resolve
    // it — which is exactly the behavior this spec pins.
    const firstNavLink = page.locator(
      "aside #main-navigation a[href='/dashboard/']"
    );
    await expect(firstNavLink).toHaveCSS("visibility", "hidden");

    // Opening restores visibility (the animation-friendly flip).
    await toggle.click();
    await expect(aside).toHaveCSS("visibility", "visible");
    await expect(firstNavLink).toHaveCSS("visibility", "visible");
    await page.keyboard.press("Escape");
    await expect(aside).toHaveCSS("visibility", "hidden");
  });

  test("P13/M-1: the X toggle is the real click target while the menu is open", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaUi(page);

    const toggle = getToggle(page);
    await toggle.click();
    await expect(toggle).toHaveAttribute("aria-expanded", "true");

    // The header (z-50) must paint ABOVE the overlay (z-40): the toggle
    // reports its own box (not covered) and clicking it closes the menu.
    const box = await toggle.boundingBox();
    expect(box).not.toBeNull();
    const atCenter = await page.evaluate(
      ([x, y]) => {
        const el = document.elementFromPoint(x, y);
        return el?.closest("button")?.getAttribute("aria-label") ?? null;
      },
      [box!.x + box!.width / 2, box!.y + box!.height / 2]
    );
    expect(atCenter).toMatch(/close navigation/i);

    await toggle.click();
    await expect(toggle).toHaveAttribute("aria-expanded", "false");
  });

  test("P13: the open overlay passes an axe accessibility scan", async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaUi(page);

    const toggle = getToggle(page);
    await toggle.click();
    await expect(toggle).toHaveAttribute("aria-expanded", "true");
    await page.waitForTimeout(400); // let the slide-in finish

    const results = await new AxeBuilder({ page })
      .include("aside")
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
      .analyze();

    const violations = results.violations.filter(
      (v) => v.id !== "color-contrast" // theme-level, tracked separately
    );
    expect(violations, JSON.stringify(violations, null, 2)).toEqual([]);
  });

  // -------------------------------------------------------------------------
  // P23/FE-M1: the drawer-slide transition contract. Tailwind v4 renders
  // translate-x-* through the STANDALONE `translate` CSS property — the
  // aside's transition list must include `translate` or the 300ms slide
  // never interpolates (the drawer snapped pre-P23 while every functional
  // probe stayed green: the state/visibility/focus contracts were correct,
  // the animation was dead config). Asserts the COMPUTED style in a real
  // browser: transitionProperty must contain BOTH `translate` (the v4
  // slide property) AND `visibility` (the P13/H-2 discrete hide), and the
  // duration budget must be live.
  // -------------------------------------------------------------------------

  test("P23/FE-M1: the drawer slide transitions the v4 `translate` property (the compiled contract)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaUi(page);

    const toggle = getToggle(page);
    await expect(toggle).toHaveAttribute("aria-expanded", "false");

    const aside = page.locator("aside");
    const transitionProperty = await aside.evaluate(
      (el) => getComputedStyle(el).transitionProperty
    );
    // v4 compiles -translate-x-full to the standalone `translate`
    // property: without it in the list, the slide snaps.
    expect(transitionProperty).toContain("translate");
    // The P13/H-2 discrete visibility hide stays transitioned.
    expect(transitionProperty).toContain("visibility");

    // The animation budget is live (duration-300): a duration of 0s
    // would mean nothing interpolates even with the right property.
    const transitionDuration = await aside.evaluate(
      (el) => getComputedStyle(el).transitionDuration
    );
    expect(transitionDuration).not.toBe("0s");
  });
});
