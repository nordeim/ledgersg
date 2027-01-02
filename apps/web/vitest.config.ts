import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import path from "path";

/**
 * LEDGERSG VITEST CONFIGURATION
 *
 * Purpose: Unit and integration testing for components and utilities
 * Coverage Targets:
 * - lib/gst-engine.ts: 100% (critical for IRAS compliance)
 * - Components: 90% (aspirational — the enforced floor is the
 *   whole-suite ratchet below)
 * - Hooks: 85% (aspirational — the ENFORCED hooks-tier floor sits at
 *   the measured value; raise it as coverage improves)
 */

export default defineConfig({
  plugins: [react()],
  test: {
    name: "ledgersg-web",
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/__tests__/setup.ts"],
    include: ["src/**/*.{test,spec}.{ts,tsx}"],
    exclude: ["node_modules", "dist", ".next"],
    coverage: {
      provider: "v8",
      reporter: ["text", "html", "json"],
      reportsDirectory: "./coverage",
      // P10/M-13: the coverage ratchet. The previous thresholds (85/85/80)
      // had NEVER passed — a fictional gate that never ran in CI or
      // pre-push. The ratchet sits at the measured floor (post-P10,
      // with Tasks 9-13's new surfaces included): statements 62.88%,
      // branches 52.33%, functions 51.97%, lines 63.19%. A REAL gate
      // that fails on regression. The debt to the 85% bar is registered
      // in the P10 plan; the ratchet is the mechanism that raises the
      // floor over time — bump these numbers as coverage improves,
      // never lower them.
      //
      // P13/M-4: per-glob thresholds (Vitest 4) lock the src/lib floor —
      // the header's "lib/gst-engine.ts: 100% (critical for IRAS
      // compliance)" claim is now an enforced surface instead of a
      // comment. gst-engine itself sits at 100/96.77/100/100; the glob
      // ratchet is set at the directory's measured floor so the whole
      // lib tier cannot regress below today's level.
      //
      // P20/FE-M5: the measured surface now INCLUDES src/app/** and
      // src/providers/** (the blind spots the P20 audit flagged — the
      // route clients carry most of the money-flow UI and sat outside
      // the ratchet). Measured with the app+providers tiers included:
      // statements 71.92 / functions 61.39 / branches 68.96 / lines
      // 72.5 — including them RAISES the whole-suite floor, so the
      // ratchet rises with the surface. Per-glob floors for the app,
      // components, and providers tiers sit at their measured values.
      // src/stores/** stays excluded (documented): the single zustand
      // store is exercised through the guard/form suites but is not a
      // meaningful standalone coverage unit — registering it needs its
      // own suite.
      thresholds: {
        // whole-suite floor (P20/FE-M5: raised 62/51/52/63 → 71/60/68/71
        // with the app+providers tiers now measured; P28/CFG-M2: raised
        // again 71/60/68/71 → 73/62/70/73 at the P27-measured floor
        // 73.39/62.38/70.72/73.95 — the ratchet the P21–P27 reports
        // recorded but never wrote into the config; a ratchet nobody
        // bumps is a rubber stamp; P64/CFG-M1: raised again at the
        // session-148-measured floor 74.22/63.57/71.99/74.87 — the
        // same convention, floor(measured), never lowered)
        // P347/CFG: raised at the wave-measured floor (the P347 run:
        // 84.31 lines / 75.94 functions / 76.8 branches / 83.33
        // statements — the tax-code flag rows + the contact-mutation
        // coverage rows lifted the suite; floor(measured), never lowered)
        lines: 84,
        functions: 75,
        branches: 76,
        statements: 83,
        // the lib tier floor (P13/M-4 measured 71.23/74.8/52.32/73.2;
        // P29/CFG-M2 raised at the measured floor 73.80/54.65/78.29/75.80
        // statements/functions/branches/lines — the P28 follow-up: the
        // per-glob tiers had sat at their P20 values since they were set)
        "src/lib/**": {
          // P65/CFG-M1: raised at the engine-measured floor (the probe-run
          // actuals: lines 77.35 / functions 57.14 / branches 80.11 /
          // statements 75.6 — the json-based aggregation follow-up the
          // P64 register carried; floor(measured), never lowered)
          // P347/CFG: raised at the wave-measured floor (89.05 / 77.54 /
          // 94.27 / 88.89)
          lines: 89,
          functions: 77,
          branches: 94,
          statements: 88,
        },
        // P18/CFG-L2: the hooks tier floor (P18-measured 52.81/47.34/
        // 36.15; P29/CFG-M2 raised at the measured floor 55.89/47.34/
        // 51.16/55.63 — the branches tier sat 15 points below the truth,
        // the widest rubber stamp in the config)
        "src/hooks/**": {
          // P65/CFG-M1: raised at the engine-measured floor (57.83/49.76/
          // 51.14/58.04 — the probe-run actuals); P199/CFG-M1: raised
          // again at the wave's measured floor (79.52/79.33/66.99/79.25 —
          // the thin-siblings wave: use-policies + use-toast gained
          // their first modules (both at 100/100 statements/branches —
          // toast at 90 branches), the use-reports additions lifted it
          // to 78.94; floor(measured), never lowered)
          // P347/CFG: raised at the wave-measured floor (81.49 / 80.64 /
          // 68.84 / 80.98 — the contact-mutation coverage rows; the tier
          // had ALSO slipped below the 79 floor at HEAD unseen, a latent
          // red ratchet this wave's run caught: the P347 rows lift it
          // honestly, the floor never lowered)
          lines: 81,
          functions: 80,
          branches: 68,
          statements: 80,
        },
        // P20/FE-M5: the app tier floor (P20-measured 74/65/72/74;
        // P29/CFG-M2 raised at the measured floor 75.51/65.67/73.21/76.30)
        "src/app/**": {
          // P347/CFG: raised at the wave-measured floor (82.76 / 71.34 /
          // 76.83 / 81.62)
          // P65/CFG-M1: raised at the engine-measured floor (77.1/66.66/
          // 74.7/76.14 — the probe-run actuals)
          // P68/CFG-M1: re-measured at the SHRUNKEN surface — the dead
          // match-suggestions.tsx deletion removed its (test-exercised,
          // never-rendered) lines from this tier's denominator: lines
          // 76.85 / statements 75.86 measured post-deletion; the floor
          // tracks floor(measured) DOWNWARD for the smaller file set
          // (the same engine-measured-floor convention — the tier's
          // files went from N to N−1, this is not a weakening against a
          // live surface); branches/functions unchanged (passing).
          lines: 82,
          functions: 71,
          branches: 76,
          statements: 81,
        },
        // P20/FE-M5: the components tier floor (P20-measured 83/75/69/84;
        // P29/CFG-M2 raised at the measured floor 83.28/76.24/69.27/84.34)
        "src/components/**": {
          // P347/CFG: raised at the wave-measured floor (89.27 / 80.54 /
          // 72.57 / 87.64 — the statutory-hint rows)
          lines: 89,
          functions: 80,
          branches: 72,
          statements: 87,
        },
        // P20/FE-M5: the providers tier floor (P20-measured 62/62/59/61;
        // P29/CFG-M2 raised at the measured floor 63.11/63.64/58.54/62.11)
        "src/providers/**": {
          // P347/CFG: raised at the wave-measured floor (96.81 / 100 /
          // 75 / 96.12)
          lines: 96,
          functions: 100,
          branches: 75,
          statements: 96,
        },
        // P29/CFG-M2: the shared tier — NEW. The P20 tier set covered
        // lib/hooks/app/components/providers and missed src/shared (the
        // same blind-spot class the P20 audit closed for app+providers):
        // the shared money-formatting/date primitives sat gated only by
        // the whole-suite floor. Measured 73.39/62.50/76.47/73.00.
        "src/shared/**": {
          // P347/CFG: raised at the wave-measured floor (90.36 / 95.24 /
          // 82.98 / 89.13)
          lines: 90,
          functions: 95,
          branches: 82,
          statements: 89,
        },
      },
      include: ["src/**/*.{ts,tsx}"],
      exclude: [
        "node_modules/",
        "**/*.d.ts",
        "**/*.config.*",
        "**/_*.{ts,tsx}",
        "**/types/**",
        // P20/FE-M5: the test helper (src/__tests__/utils.tsx) is test
        // infrastructure, not production surface — it was silently
        // counted in the whole-suite numbers.
        "**/__tests__/**",
        // documented exclusion (see the thresholds comment): the single
        // zustand store has no standalone coverage unit.
        "src/stores/**",
      ],
    },
    // Test timeout
    testTimeout: 10000,
    // Retry failed tests in CI
    retry: process.env.CI ? 2 : 0,
  },
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
});
