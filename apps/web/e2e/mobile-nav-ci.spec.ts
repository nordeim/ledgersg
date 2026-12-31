import { test, expect } from "@playwright/test";

/**
 * LEDGERSG MOBILE NAVIGATION — THE CI CONTRACT (P59/FE-P59-M1)
 *
 * The no-backend mobile-nav gate: the P12/P13/P23 contract (the drawer
 * toggle, the visibility trap, the overlay, the compiled Tailwind v4
 * `translate` transition, the desktop band) previously ran ONLY against
 * a live dev stack — `mobile-nav.spec.ts` skips without E2E_API_URL, so
 * the CI e2e subset (the always-green 11-file no-backend set) never
 * exercised the nav. A Tailwind v4 upgrade, a globals.css refactor, or
 * an accidental class edit could silently break the drawer in CI (the
 * exact Trap 5(b) regression class in
 * docs/Tailwind-V4-Validation-Report.md: dead animation config that
 * every functional probe misses).
 *
 * This spec runs with NO backend: the three auth calls are intercepted
 * with `page.route()` using the EXACT live response shapes (verified
 * against the real API: {user, tokens{access,refresh,access_expires}} at
 * login; the user object at /auth/me/; {results:[{id, org:{...}}]} at
 * /auth/organisations/). The login flows through the REAL UI (the form,
 * the submit, the redirect) so the auth provider's boot path — the
 * in-memory access token + the session_hint evidence — is exercised
 * faithfully; the dashboard's data calls return empty-list envelopes
 * (the truthful-empty render path).
 */

import { loginViaMockedUi } from "./mobile-nav-mocks";

test.describe("Mobile navigation — the CI contract (P59/FE-P59-M1, no backend)", () => {
  test("the drawer toggle opens/closes and the closed aside is visibility-hidden at 375", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaMockedUi(page);

    // the toggle is visible below md (the mobile affordance)
    const toggle = page.getByRole("button", { name: /open navigation/i });
    await expect(toggle).toBeVisible();

    // P13/H-2: the CLOSED drawer is visibility:hidden below md — the
    // off-screen focusables must leave the tab order (WCAG 2.4.3/2.4.7).
    const aside = page.locator("aside").first();
    expect(await aside.evaluate((el) => getComputedStyle(el).visibility)).toBe(
      "hidden"
    );

    // open: visibility flips visible immediately (discretely-animatable)
    await toggle.click();
    await expect
      .poll(() =>
        aside.evaluate((el) => getComputedStyle(el).visibility)
      )
      .toBe("visible");

    // the modal overlay is present (P12: z-40 under the z-50 header)
    const overlay = page.locator("div.fixed.inset-0.z-40").first();
    await expect(overlay).toHaveCount(1);

    // the X (close) toggle is the real hit target (P13/M-1) — the HEADER's
    // toggle: the open dialog also carries its own close button (P337)
    const closeBtn = page
      .locator("header")
      .getByRole("button", { name: /close navigation/i });
    const hit = await closeBtn.evaluate((el) => {
      const r = el.getBoundingClientRect();
      const topEl = document.elementFromPoint(
        r.x + r.width / 2,
        r.y + r.height / 2
      );
      return topEl === el || el.contains(topEl);
    });
    expect(hit).toBe(true);

    // close via the X: visibility stays visible THROUGH the slide-out
    // (the discrete flip lands at the END) then flips to hidden.
    await closeBtn.click();
    await expect
      .poll(
        () => aside.evaluate((el) => getComputedStyle(el).visibility),
        { timeout: 5000 }
      )
      .toBe("hidden");
  });

  test("P23/FE-M1: the drawer slide transitions the standalone `translate` property (the compiled v4 contract)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaMockedUi(page);

    const aside = page.locator("aside").first();
    // THE compiled truth (Trap 5(b)): Tailwind v4 renders translate-x-*
    // through the STANDALONE `translate` property, so the transition
    // list MUST compile to transition-property: transform,translate,
    // visibility — a transform-only list leaves the 300ms slide dead.
    const transitionProperty = await aside.evaluate(
      (el) => getComputedStyle(el).transitionProperty
    );
    const props = transitionProperty.split(",").map((s) => s.trim());
    expect(props).toContain("translate");
    expect(props).toContain("visibility");
    expect(props).toContain("transform");

    // and the engine actually animates: a non-zero duration paired with
    // the property list above (a duration of 0s means nothing to
    // interpolate — the dead-config shape the P23 fix closed).
    const duration = await aside.evaluate(
      (el) => getComputedStyle(el).transitionDuration
    );
    expect(duration).not.toBe("0s");

    // open and mid-flight assert the translate property IS what changes:
    // the closed drawer sits at -100% x; the open drawer at 0.
    await page.getByRole("button", { name: /open navigation/i }).click();
    await expect
      .poll(() =>
        aside.evaluate((el) => getComputedStyle(el).visibility)
      )
      .toBe("visible");
    await expect
      .poll(() => aside.evaluate((el) => getComputedStyle(el).translate))
      .toBe("0px"); // translate-x-0 — the standalone property, not transform
  });

  test("Escape closes the open drawer (P12/A-1)", async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaMockedUi(page);

    await page.getByRole("button", { name: /open navigation/i }).click();
    const aside = page.locator("aside").first();
    await expect
      .poll(() =>
        aside.evaluate((el) => getComputedStyle(el).visibility)
      )
      .toBe("visible");

    await page.keyboard.press("Escape");
    await expect
      .poll(() =>
        aside.evaluate((el) => getComputedStyle(el).visibility)
      )
      .toBe("hidden");
  });

  // -------------------------------------------------------------------------
  // P336/E1: the open drawer takes focus — pinned in the no-backend lane
  // too, because the live spec (mobile-nav.spec.ts) skips without
  // E2E_API_URL and this contract is exactly the kind a Tailwind or
  // globals.css refactor breaks silently (a discretely-transitioned
  // visibility makes a click-time focus() a no-op while every other
  // probe stays green). Same assertion as the live row, same 1s budget.
  // -------------------------------------------------------------------------
  test("P336/E1: opening the drawer moves focus onto a link inside it (375x812)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await loginViaMockedUi(page);

    await page.getByRole("button", { name: /open navigation/i }).click();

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

  test("the desktop band: toggle hidden, aside sticky and visible at 1280 (P13)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await loginViaMockedUi(page);

    const toggle = page.getByRole("button", { name: /open navigation/i });
    await expect(toggle).toBeHidden();

    const aside = page.locator("aside").first();
    expect(await aside.evaluate((el) => getComputedStyle(el).visibility)).toBe(
      "visible"
    );
    expect(await aside.evaluate((el) => getComputedStyle(el).position)).toBe(
      "sticky"
    );
  });
});
