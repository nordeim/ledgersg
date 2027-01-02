import { defineConfig, devices } from "@playwright/test";

/**
 * LEDGERSG PLAYWRIGHT CONFIGURATION
 *
 * Purpose: E2E testing for critical user flows
 * Coverage: Auth, Invoice creation, Dashboard navigation
 *
 * Projects:
 * - Default: chromium only (works on any machine with `npx playwright install chromium`)
 * - Full matrix (firefox, webkit, Mobile Chrome, Mobile Safari): opt in with
 *   PLAYWRIGHT_PROJECTS=all — requires `npx playwright install` for those browsers.
 *   Rationale (B-1): declaring browsers that are not installed makes
 *   `npm run test:e2e` fail wholesale; green-by-default beats red-by-default.
 *   Mobile viewport coverage is always exercised by the responsive tests in
 *   e2e/navigation.spec.ts via setViewportSize, so the default set loses nothing.
 * - mobile-nav (P333): the mobile-navigation contract — Chromium at a Pixel 5
 *   viewport. It owns e2e/mobile-nav*.spec.ts and is the ONLY project that
 *   runs them (the `chromium` project testIgnores them); see MOBILE_NAV_SPECS.
 *
 * Selecting a set (P336/E3 — the two suites the owner asked to keep distinct):
 * - No-backend set (the CI fast lane): `npx playwright test` — every project,
 *   and the backend-gated specs skip with a documented reason. One project by
 *   name: `npx playwright test --project=mobile-nav` (19 tests; without
 *   E2E_API_URL 11 run and the 8 backend-gated rows of e2e/mobile-nav.spec.ts
 *   skip — with E2E_API_URL set the project is 19/19) or `--project=chromium`.
 * - Backend-gated set: `npm run test:e2e:full` (mints the per-run credential
 *   pair, seeds the substrate, sets E2E_API_URL) — or directly
 *   `E2E_API_URL=http://127.0.0.1:8000 E2E_DEMO_EMAIL=… E2E_DEMO_PASSWORD=… \
 *   npx playwright test`. Narrow either with `--project=<name>` / `--grep=<text>`;
 *   with E2E_API_URL set the run is serial by contract (see liveBackend below).
 *
 * Backend-dependent specs (auth error surfacing, the authenticated invoice
 * form, the session-persistence/reload specs) read E2E_API_URL and skip when
 * it is unset — same green-by-default philosophy. `npm run test:e2e:full`
 * sets E2E_API_URL=http://127.0.0.1:8000 and requires the Django backend +
 * Redis to be running.
 *
 * P347: e2e/tax-code-flags.spec.ts joins the backend-gated set (2 rows —
 * the reverse-charge hint on the invoice form's line, P346's API flags
 * consumed). It follows the invoices.spec.ts journey idiom (UI login →
 * client-side navigation; no submission — no financial rows are written).
 *
 * See https://playwright.dev/docs/test-configuration
 */

const fullMatrix = process.env.PLAYWRIGHT_PROJECTS === "all";

// P16/FE-M4: the LIVE suite (E2E_API_URL set) mutates shared backend
// state — the p11 ensureDemoActivity helpers are check-then-create and
// the banking/invoices specs assume file ordering. That contract used
// to live only in the npm script's --workers=1; anyone running
// `E2E_API_URL=... npx playwright test` re-enabled the race. Encode it
// here: the default (no-backend) suite stays parallel; the live suite
// runs serially in the config itself.
const liveBackend = Boolean(process.env.E2E_API_URL);

// P333/P334: the mobile-navigation contract's spec set (the dedicated
// Pixel 5 project owns it; every other project ignores it)
const MOBILE_NAV_SPECS = /mobile-nav.*\.spec\.ts/;

export default defineConfig({
  testDir: "./e2e",

  /* Run tests in files in parallel — except the live suite (see above) */
  fullyParallel: !liveBackend,

  /* Fail the build on CI if you accidentally left test.only in the source code */
  forbidOnly: !!process.env.CI,

  /* Retry on CI only */
  retries: process.env.CI ? 2 : 0,

  /* Opt out of parallel tests on CI for stability; the live suite is
     serial by its own contract (P16/FE-M4). */
  workers: process.env.CI ? 1 : liveBackend ? 1 : undefined,

  /* Terminal summary always; HTML report written without opening a
   * browser; JUnit XML joins the backend/vitest evidence contract
   * (P116) — the e2e lane's machine-readable results land beside
   * vitest-report.xml as playwright-report.xml (P294/Wave B5). */
  reporter: [
    ["list"],
    ["html", { open: "never" }],
    ["junit", { outputFile: "playwright-report.xml" }],
  ],

  /* Artifacts from failed runs */
  outputDir: "./test-results",

  /* Shared settings for all the projects below */
  use: {
    /* Base URL to use in actions like `await page.goto('/')` */
    baseURL: process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000",

    /* Collect trace when retrying the failed test — and retain it on
       failure. P20/FE-M6: local runs have retries: 0, so
       on-first-retry produced NO trace for local failures (only the
       screenshot); retain-on-failure is Playwright's recommended policy
       for exactly this setup. */
    trace: "retain-on-failure",

    /* Screenshot on failure */
    screenshot: "only-on-failure",

    /* Video recording */
    // P21/FE-L5: retain-on-failure, matching the trace policy — local runs
    // have retries: 0, so on-first-retry recorded no video for local
    // failures (the exact flaw the P20 trace fix documented).
    video: "retain-on-failure",

    /* Viewport */
    viewport: { width: 1280, height: 720 },

    /* P20/FE-M6: pin the locale + timezone — the app renders dates via
       toLocaleDateString("en-SG") and date-only strings parse as UTC
       midnight; an unpinned runner timezone makes date assertions
       runner-dependent (and masked the off-by-one the P20/FE-M7 fix
       closed). Asia/Singapore is the user base. */
    locale: "en-SG",
    timezoneId: "Asia/Singapore",

    /* Action timeout */
    actionTimeout: 15000,

    /* Navigation timeout */
    navigationTimeout: 15000,
  },

  /* P13: expect-level timeout for web-first assertions (the default 5s
     is tight for dev-mode on-demand route compilation). */
  expect: { timeout: 10_000 },

  /* Configure projects — chromium by default, full matrix via PLAYWRIGHT_PROJECTS=all.
   * P333: the mobile-navigation contract runs in its own default project at a
   * real phone viewport (Pixel 5). The specs set their own viewports for the
   * 375/800/1280 sweep, so the desktop project no longer duplicates them — the
   * default run keeps the same test count while the drawer is exercised from
   * a mobile device context on every run (the Tailwind v4 trap sweep). */
  projects: [
    {
      name: "chromium",
      testIgnore: MOBILE_NAV_SPECS,
      use: { ...devices["Desktop Chrome"] },
    },
    {
      name: "mobile-nav",
      testMatch: MOBILE_NAV_SPECS,
      use: { ...devices["Pixel 5"] },
    },

    // P334/E4: the mobile-nav specs belong to the `mobile-nav` project
    // (Chromium at Pixel 5) — the full matrix's "Mobile Chrome" is the
    // SAME engine at the SAME device, a true duplicate, and ignores them.
    // P335/C5: the P334 ignore covered EVERY matrix project, silently
    // dropping WebKit / Firefox drawer coverage — and the drawer leans
    // on engine-sensitive behaviour (`translate` transitions, `dvh`,
    // discrete `visibility`). The specs are backend-free (always-green)
    // and stay in the other three projects.
    ...(fullMatrix
      ? [
          { name: "firefox", use: { ...devices["Desktop Firefox"] } },
          { name: "webkit", use: { ...devices["Desktop Safari"] } },
          { name: "Mobile Chrome", use: { ...devices["Pixel 5"] } },
          { name: "Mobile Safari", use: { ...devices["iPhone 12"] } },
        ].map((project) =>
          project.name === "Mobile Chrome"
            ? { ...project, testIgnore: MOBILE_NAV_SPECS }
            : project,
        )
      : []),
  ],

  /* Run local dev server before starting the tests */
  webServer: {
    command: "npm run dev",
    /* P20/FE-M6 note: Playwright has no strictPort knob and rejects
       port+url together — the url stays the readiness probe. Residual
       caveat (documented, not fixable at this level): under
       reuseExistingServer a pre-existing server on :3000 is still reused
       by design (CI does not reuse). */
    /* P215/CR-4: the readiness probe honours PLAYWRIGHT_BASE_URL —
       the same seam + fallback the baseURL line above reads. On a
       host where the dev server is reachable at the env URL but not
       at loopback (the CageFS class the Hostinger VPS documents), a
       hardcoded loopback probe never reuses the running server and
       launches a doomed second one (the duplicate-dev-server .next
       corruption class, SKILL §14). Env unset: byte-identical. */
    url: process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000",
    reuseExistingServer: !process.env.CI,
    timeout: 120 * 1000,
  },
});
