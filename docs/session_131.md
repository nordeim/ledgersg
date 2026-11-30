I'll start by setting up a task list for this comprehensive assignment, then work through it systematically.
Environment fully recovered again. Refreshing the repo:
`session_127` is the user's capture of my P55 delivery — nothing new to act on. This cycle is **P56 (session 128)** on a recovered host. The register's most executable standing item is **INFO-45-1 (the cold-reload 401 console-noise class — observed in every e2e run for ~10 sprints)** — a real frontend defect, and the first `src/` change in many sprints. Let me update the plan and start the baselines:
The api-client has the 401-refresh logic with `hasSessionEvidence()`. Let me find the original registration and measure the noise concretely:
The original registration: **"the cold-reload `/auth/me/` 401→refresh→retry console noise — the documented P4/E-1 design"**. The reactive 401-refresh is by design; the fixable part is that a *known-stale* token still gets fired first. Let me read the api-client fully:
The access token is in-memory only; the cold-reload path fires the first call anonymous → 401 → refresh-retry. Let me read the auth provider's boot sequence — that's where the noise originates:
The boot sequence is clear: `checkSession` fires `/auth/me/` with **no token in memory** (the token is never persisted) → 401 → refresh-retry. That's the noise. Let me check how the e2e authenticates (the fix must not break its boot path):
Backend baseline 0. Let me find the e2e structure:
`session.spec.ts` is exactly the cold-reload contract (outcome-asserted, so the fix keeps it green). Now the existing unit spec idiom:
The mocking idiom is clear, and I can see the existing spec pins the noisy 3-call mechanism — it will be updated to the new 2-call contract as part of the behavior change. Let me check the vitest baseline and then run the e2e baseline:
Vitest 779/779 ✓. Now the e2e:full baseline alone:
e2e 48/48 ✓. Now the measurement+RED artifact — let me mirror the mobile-nav audit's browser idiom:
**RED EXECUTED — the measured noise is even worse than registered: TWO noisy 401s on `/auth/me/` per cold reload** (the StrictMode double-mount fires the boot effect twice; both fire anonymous, then the single-flight refresh + retry). Let me check the existing specs that pin the old mechanism:
Three specs pin the old mechanism (the middle one needs the update; the dead-session one survives with the same outcomes). Let me check the P17 redirect spec:
The P17 scenarios are order-agnostic (both 401s) — they survive the fix unchanged. Only the two "3-call" specs pin the old mechanism. Writing the P56 plan:
Now the unit RED spec (written before the fix):
**Unit RED confirmed** — 3 failed, 1 passed (the anonymous guard, by design). Now the GREEN — the fix:
**Unit GREEN — 4/4.** Now re-pinning the two mechanism-pinned specs to the new contract:
One failure — let me see the detail:
The pre-refresh was skipped — the `sessionKnownDead` flag leaked from a prior spec. Let me see which one:
The module-level flag leaks across specs — and semantically, `clearAuth()` (the reset-all-auth-state call) should reset it too. Fixing:
**Vitest 783/783 (93 files).** Now the new e2e test (session.spec.ts's natural continuation):
Updating the file's header comment (it documents the old mechanism):
**PROBE PASS — 2/2 GREEN**: 0 noisy 401s (was 2), and 35 requests (was 38 — the saved round trips visible). Now the canonical substrate + the full e2e alone:
**e2e 49/49 — the silent-reload test green.** Now the full matrix:
tsc caught a real type error in my spec (the `$?` after a pipe read `head`'s status). Fixing the cast:
Now the browser gates alone, then the probes:
All probes re-PASS. Now the coverage ratchet (re-running the full suite), build, and CSP:
**Full matrix complete.** Now the `.env.example` note + the captures (400-407):
All pixel-verified. Now the docs truth pass — the line-based patcher:
One ci.yml miss — let me find its actual count strings:
A stale count found in ci.yml (line 242: "40 specs"). Let me see and fix it:
Now DEPLOYMENT.md and the API guide:
Now the worklog, the session_128 log, and the P56 report:
Pre-commit verification — the intended file set:
Exact intended set (28 files; the production diff is exactly one source file). The three commits:
Three commits, tree clean. The push via the SSH wrapper:
**Push verified** — remote @ `1bfc53c6`. Shredding the key and writing the post-push raw logs:
**P56 sprint (session 128) delivered and pushed to `main`** — remote verified at `0482f8de` == local HEAD, tree clean, all keys shredded.

## What was done this cycle

**Workspace & environment** — the **recovered-host path** again: the PG data directory *and its processes*, Redis, the venv, node_modules all survived; the full stack answered health checks before any rebuild. `git pull` brought in your `session_127` log. **Every baseline gate reproduced exactly** (1199P/5S · 779/779 · 48/48 e2e ALONE · 17/17 mobile-nav · 13/13 RLS · ruff 148/73 · all probes PASS).

**The audit found one defect, closed by TDD RED→GREEN — the register's oldest standing frontend line:**
- **M1 (INFO-45-1, closed eleven sprints after its P45 registration) — the cold-reload 401 console-noise class**: the access token is in-memory ONLY (the zero-JWT-exposure mandate), so every full page reload boots with no token; the boot's first call (`GET /auth/me/`) fired **anonymous**, ate a 401, refreshed through the cookie, and retried. **Measured by the probe's RED run: 2 noisy 401s per React StrictMode double-mounted boot** (38 requests). Fixed in exactly **ONE production file** (the first `src/` change since P44), `src/lib/api-client.ts`: when the `session_hint` evidence exists but the token does not, **pre-refresh first** — the request then carries a fresh token: **0 noisy 401s, 35 requests where 38, one round trip saved per 401**. A `sessionKnownDead` flag (reset by `setAccessToken` AND `clearAuth` — the suite caught the first version's cross-test leak) keeps the dead-session path at exactly one refresh POST; the request still fires after a failed pre-refresh so login/register never bounce a re-login; the anonymous visitor is untouched (the P4/E-1 guard, pinned by the probe's S2).

**The tests moved with the contract** (the first count change since P49): the new unit spec (4 scenarios) + the two mechanism-pinned specs re-pinned (3 calls → 2) + the new e2e test "the cold reload is silent" in `session.spec.ts` — **vitest 779 → 783 (92 → 93 files), e2e 48 → 49**.

**The verdicts you asked for:**
- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — 17/17 (the 80th/81st settlements) + the `translate` probe PASS.
- **Vitest + Playwright: in place, current — and ADDED to this sprint** (a new spec file + a new e2e test ride the existing configs; no config changes needed): 783 specs + 49 e2e, all green, the coverage ratchet green.
- **`.env.example`: zero drift** — the P56 surface reads no configuration at all; the re-verification note included in the commit.

**Full matrix on the remediated tree**: 1199P (unchanged — zero backend files) · 783/783 · **49/49 e2e run ALONE** on the reset substrate · 17/17 · 13/13 · 5/5 · ruff 148/73 · audit 0 · the P46–P56 probes all PASS. tsc even caught a type slip in my own spec before it shipped.

## Key deliverables (all pushed)

- [REMEDIATION_PLAN_2026-11-30_P56.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-30_P56.md) + [REPORT](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-30_P56_REPORT.md) · [session_128 log](/home/z/my-project/ledgersg/docs/session_128.md) (+ raw logs 129/130) · [worklog.md](/home/z/my-project/ledgersg/worklog.md)
- [the fix](/home/z/my-project/ledgersg/apps/web/src/lib/api-client.ts) + [the new spec](/home/z/my-project/ledgersg/apps/web/src/lib/__tests__/api-client-cold-reload-prerefresh.test.ts) + [the p56 probe](/home/z/my-project/ledgersg/scripts/p56-probe-cold-reload-silence.js)
- Screenshots 400–407 in `docs/screenshots/` — pixel-verified on the reset canonical state
- [DEPLOYMENT.md](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) updated; [API_CLI_Usage_Guide.md](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) validated live with the P56 Addendum (no contract change — the wire sequence becomes refresh-first, same endpoints, no version bump); README/CLAUDE 2.57.0/AGENTS/SKILL 2.43.0/PAD 3.46.0/ci.yml rolled forward (the truth pass also caught a stale "40 specs" reference in ci.yml → 49).

4 commits on `main` (code → screenshots → docs → session logs), pushed via the SSH wrapper with the `--remote` override; the wrapper verified the remote ref each time, and the operator key was shredded (3-pass overwrite) after each use.
