/**
 * P99/L-04 — the per-run E2E credentials seam.
 *
 * The pre-P99 e2e specs carried the hardcoded fallback
 * `process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg"` (and the demo
 * password) in fourteen spec files — a static, committed credential pair
 * the 2026-12-05 audit's L-04 flagged: "per-run generated credentials
 * with teardown expiry".
 *
 * The contract now: the runner (`scripts/e2e-full-runner.mjs`, wired to
 * `npm run test:e2e:full`) generates a fresh pair per run, bootstraps
 * the demo substrate under it, exports it to the specs through the
 * environment, and blacklists the session's refresh token at teardown.
 * The specs read the pair HERE — never a silent demo fallback: a missing
 * pair is a visible error (the run was launched outside the runner),
 * not an unauthenticated-looking login against the long-lived demo
 * account.
 *
 * The module lives in e2e/ (e2e infrastructure — the src/ orphan-graph
 * gate correctly rejects a src file no Next.js entry imports) and stays
 * bare-named so Playwright's default testMatch never collects it; the
 * vitest pin imports it from src/lib/__tests__ across the boundary.
 */

export function runEmail(env: NodeJS.ProcessEnv = process.env): string {
  const email = env.E2E_DEMO_EMAIL;
  if (!email) {
    throw new Error(
      "E2E_DEMO_EMAIL is not set — the e2e suite requires the per-run " +
        "generated credentials the runner mints (npm run test:e2e:full). " +
        "The hardcoded demo fallback was retired in P99/L-04."
    );
  }
  return email;
}

export function runPassword(env: NodeJS.ProcessEnv = process.env): string {
  const password = env.E2E_DEMO_PASSWORD;
  if (!password) {
    throw new Error(
      "E2E_DEMO_PASSWORD is not set — the e2e suite requires the per-run " +
        "generated credentials the runner mints (npm run test:e2e:full). " +
        "The hardcoded demo fallback was retired in P99/L-04."
    );
  }
  return password;
}

/**
 * P143 — the forced-reset dedicated pair's seam (the runner's corpus
 * legs mint it; the same contract as the run pair above: a missing pair
 * is a VISIBLE error, never a silent undefined — the spec's skip is
 * driven by the same env presence, this seam narrows the type for the
 * journey body).
 */
export function forcedResetEmail(env: NodeJS.ProcessEnv = process.env): string {
  const email = env.E2E_FORCED_RESET_EMAIL;
  if (!email) {
    throw new Error(
      "E2E_FORCED_RESET_EMAIL is not set — the forced-reset journey " +
        "requires the runner's dedicated corpus pair (the runner arms " +
        "the corpus-equipped backend before the suite; run via npm run " +
        "test:e2e:full)."
    );
  }
  return email;
}

export function forcedResetPassword(env: NodeJS.ProcessEnv = process.env): string {
  const password = env.E2E_FORCED_RESET_PASSWORD;
  if (!password) {
    throw new Error(
      "E2E_FORCED_RESET_PASSWORD is not set — the forced-reset journey " +
        "requires the runner's dedicated corpus pair (the runner arms " +
        "the corpus-equipped backend before the suite; run via npm run " +
        "test:e2e:full)."
    );
  }
  return password;
}
