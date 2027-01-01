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

// P341 (the shared-org selection): a long-lived demo stack accumulates
// DEACTIVATED synthetic organisations (the API's DELETE is a soft delete and
// the roster still lists them) — `results[0]` can be one of them, and every
// org-scoped call below it answers 403 organisation_inactive. The session's
// own default (the access token's `default_org_id` claim) wins; then the
// canonical demo organisation; then the first row (the pre-fix behaviour).
export function decodeJwtPayload(accessToken: string): Record<string, unknown> {
  const part = accessToken.split(".")[1] ?? "";
  return JSON.parse(Buffer.from(part, "base64url").toString("utf8")) as Record<string, unknown>;
}

export function pickDemoOrg<T extends { org: { id: string; name?: string } }>(
  orgs: { results?: T[] },
  accessToken?: string,
): string {
  const rows = orgs.results ?? [];
  if (accessToken) {
    const claimed = decodeJwtPayload(accessToken)["default_org_id"];
    if (typeof claimed === "string" && claimed) return claimed;
  }
  const canonical = rows.find((r) => r?.org?.name === "Demo Organisation");
  if (canonical) return canonical.org.id;
  return (rows[0] as T).org.id;
}
