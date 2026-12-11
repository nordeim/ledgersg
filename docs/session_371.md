# session_371 — the P180 sprint log (2026-12-11)

The raw record of the P180 cycle: the frontend coverage-ratchet
standing-red repair (the F-2 register head, confirmed by execution at
the pulled HEAD), the five-suite tier-test batch that closed the
dilution at its four sources, the corpus/doc alignment batch, and
the verification matrix.

The workspace refreshed at `52024757` (the owner's
`docs/session_370.md` raw-log commit — the session-369
delivered-state re-validation record — over the pushed `e1081e87`).
The mandated doc reviews: `docs/session_369.md` (the prior session's
own log), `docs/REMEDIATION_PLAN_2026-12-11_P179.md` (the P179
cycle's plan — the P180 plan's model), the worklog tail, and
`docs/session_370.md`. The core docs re-read through the prior
sessions' briefings; the repo's own status surfaces carry the live
numbers.

The environment SURVIVED the session boundary (the second consecutive
survival): the PG 17.12 rootless cluster at 5432 with the dev DB at
v1.2.47 (the census re-verified at 129 policies / 34 RLS tables
through the rootless `psql`), Redis at 6379, the backend at :8000 and
the app-role RLS server at :8001 (both healthy), the web dev server
at :3000. No setup leg re-ran; the web dev server was paused for the
coverage runs (the OOM doctrine — 4159 MB total against the Next
server's 640 MB resident) and restored afterwards for the mobile-nav
verdict and the e2e suite.

**The mandated review batch (all verified at the pulled HEAD):** the
two 2026-12-11 audit reports' P179-closed state re-verified at the
five key seams by code read (`auth_service.py:239` the
`webauthn_required` passkey gate; `mfa_service.py:92,101` the
`set_config(..., true)` pair; `return_service.py:70`
`NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}`;
`filing_reminder_service.py:103` the accepted-membership conjunct;
`calculation_service.py:83` the ROUND_HALF_UP) — the register
unchanged; the vitest + playwright configs reviewed (both suites
wired, the coverage ratchet the object of this cycle's repair); the
Docker/z-sandbox/docs-index static gates re-run green by execution
(36 rows); `check_docker_health.py --self-test` PASS; the `.env.example`
trio re-verified by the sweep gate (88 rows, zero drift).

**THE CYCLE (the P180 plan — `docs/REMEDIATION_PLAN_2026-12-11_P180.md`,
validated against the codebase before execution):**

**The live find (F-2, reproduced by execution at the pulled HEAD):**
`vitest run --coverage` was STANDING-RED — the src/lib per-glob floor
(statements 68.04 < 75, branches 73.86 < 80, functions 50.42 < 57,
lines 68.92 < 77) and all four src/providers floors (60/51.92/56/59.4
vs 63/58/63/62). The thresholds were last re-measured at the P65-era
94-file surface while the suite grew to 138 files. The per-file
dilution map (from `coverage-final.json`): webauthn.ts 3.3% (the
passkey ceremony seam — a HIGH-severity auth surface with zero
tests), utils.ts 7.1%, providers/index.tsx 0%, api-client.ts 68.7%
(the endpoints factories + the queryClient callbacks uncovered),
auth-provider.tsx 60.6%. The hooks tier passes but barely (margins of
1–4 points — REGISTERED as fragile, not repaired this cycle).

**The decision (the plan's own contract):** TIER TESTS, the floors
UNCHANGED. The P65 floor(measured) convention exists for an honest
re-measurement of a CHANGED surface; applying it here would LOWER
eight floors against a LIVE surface — exactly the "silent lowering"
the F-2 record forbids. The P68 downward precedent is file-DELETION
only, never dilution. The four dilution sources are real production
surfaces; the repair is the tests.

**The legs (TDD — the RED evidence is the standing coverage gate
itself; every leg's GREEN is the measured per-file coverage):**

- **Leg A — the webauthn.ts suite (18 rows):** the base64url codec
  round-trip (the URL-safe alphabet, the pad-normalization branches,
  the length-0/3 shapes, the ArrayBuffer form), both parse directions
  (the challenge/user.id buffers, the displayName `?? name` fallback,
  the empty exclude/allow defaults, the transports passthrough), the
  `webAuthnAvailable` probe's three arms (no `window.PublicKeyCredential`;
  no `navigator.credentials`; the complete mock), both serialized
  ceremonies (the attestation answer with `getTransports` and its
  `?? []` fallback; the assertion answer with the userHandle
  present/null branch; both null-credential typed throws).
- **Leg B — the utils.ts suite (17 rows):** `cn` (the tailwind-merge
  conflict resolution, the falsy filtering, the conditional
  composition), `formatCurrency` (the number/string/NaN/decimals/
  negative arms — the currency symbol's placement is the ICU's own
  choice, the rows pin the invariants), `formatDate` (string/Date/
  invalid/custom-options), `generateId`, `debounce` (the trailing-only
  call with the last args; the rapid-call reset).
- **Leg C(a) — the api-client endpoints completion (11 rows):** the
  six never-called factory families (gst with the full F5 lifecycle +
  the turnover monitor + the pay rung, accounts, reports, quotes,
  fiscal with the open/close twin, peppol) + the banking transaction
  tail — every URL string pinned against the backend's URL table.
- **Leg C(b) — the queryClient callbacks suite (11 rows):** the
  queries retry predicate (the 401/403 carve-out, the generic budget
  at 0/1/2, the non-401/403 ApiError retry), the retryDelay curve
  with the 30 s cap, the cache posture (staleTime/gcTime/
  refetchOnWindowFocus), the mutations' retry-0 pin and the onError
  split (an ApiError logs its message; a generic error stays quiet).
- **Leg D — the providers-index suite (3 rows):** the composition
  root renders children with the auth context DEFINED inside, the
  Toaster's viewport rides the tree, the `useAuth` re-export identity.
  (The App Router's `useRouter` needs the stable-reference stub — the
  session family's own convention.)
- **Leg E — the auth-provider completion (10 rows):** login's
  `totp_code` branching + the session setup; logout's teardown both
  ways (the POST + the failed-POST local teardown); hasPermission's
  three rows (no role, the true flag, the false flag); the `useAuth`
  outside-provider typed throw; switchOrg's unknown-id no-op;
  refreshOrganisations' org-less recovery path; register's org-less
  honest state.

**The gate proof (by execution):** `vitest run --coverage` exits 0
with the floors UNCHANGED — src/lib 68.04 → **90.37** statements /
73.86 → **93.96** branches / 50.42 → **80.67** functions / 68.92 →
**90.35** lines; src/providers 60 → **95.45** / 51.92 → **75** /
56 → **96** / 59.4 → **96.03**; the whole-suite floor holds; the web
file count 138 → **144** (six new test files; the tests sit under the
config's own `**/__tests__/**` exclusion — the numerators moved, the
denominator did not).

**The corpus batch (the surfaces moved in-step):** the manifest
(web_unit 1119 → **1189**, the badge 4268 → **4338**); the README
(the badge URL + the intro split + **the Frontend Unit Tests row
repaired from the stale P140-era 1000/122-file counts** — the
AUD-12 doc-drift class, the row the corpus gates never pinned + the
coverage-gate row ⚠️ → ✅ with the P180 note); CLAUDE's Frontend row;
PAD's Test Coverage row + the Test-Breakdown twin; AGENTS's
Key-Metrics twin + the Test-Breakdown row; the z-sandbox runner's
expect-lines + the docker README's expected totals; the poster's
badge + stat-note; the sandbox SKILL's §8 vitest line (1189 / 144
files + the P180 note). The count-parity gate green post-bump (163
corpus/parity rows).

**The docs batch:** the P180 plan (saved under docs/ with the P178
naming convention); CHANGELOG 3.99.13; DEPLOYMENT §16's P180 row; the
API guide's P180 no-contract-change addendum (the version stays
3.96.0 — zero API surface changes this cycle); the session-371
screenshot set (`docs/screenshots/2035-2043_session371.png`, 9/9
md5-unique, pixel-verified by `scripts/verify-screenshots-p180.py` —
the capture script
(`scripts/capture-screenshots-session371.js`).

**The honest notes (including this session's own display-artifact near-miss): the tool-output layer eats the `[m` byte pair from displayed content — the screenshot verifiers' duplicate-branch code READ as a mangled `seend5]` token through grep and repr displays while the bytes on disk were always the CORRECT `seen[md5]` (byte-verified: 73 65 65 6e 5b 6d 64 35); the near-miss "repair" rewrote identical bytes (the git diff proved the no-op) and a false intermediate claim of a NameError fix was retracted in-step — the runbook's own display-artifact doctrine ("verify the bytes on disk before concluding anything — never 'repair' the constant based on a redacted display") proven on a second surface, recorded as this session's lesson:**

1. the first Leg B rows pinned the currency
symbol's placement before discovering the jsdom ICU places "$" where
the browser places "S$" — the rows now pin the environment-agnostic
invariants (the parsing, the grouping, the decimals, the sign, the
NaN fallback), with the ICU choice documented in the suite's own
comment; (2) the lint-scripts gate caught the bump script's F541
(no-placeholder f-string) LIVE — fixed in-commit, the P177 lesson
holding; (3) the hooks tier passes at 1–4-point margins and is
REGISTERED as fragile (six 0%-covered hooks — use-accounts,
use-audit-log, use-fiscal, use-pdpa, use-peppol, use-sessions — the
next dilution trips it; the repair is this cycle's own shape).

**The verification matrix (the final state):** vitest **1189/1189**
(144 files, 210 s, the plain run) · **the coverage gate exit 0** (the
same suite under `--coverage` — the F-2 gate green) · pytest
**3063/3063 ×2** consecutive (79 s each — the backend unchanged,
both runs on the final tree) · tsc **0** · eslint **0E** (the 3
pre-existing warnings) · ruff **×3 gates green** (`make lint` +
`make lint-mechanical` + `make lint-scripts`) · mypy ratchet **0/0** ·
rls_smoke **13/13** as `ledgersg_app` · mobile-nav **17/17 — verdict
#152: NO TailwindCSS v4 bug** (the POST-change run on the remediated
tree) + the translate probe **PASS** (7 mid-flight samples
interpolating the 300 ms slide, Escape closing) · e2e:full **86/86**
(5.9 m, the live runner with the per-run credentials + the
corpus-equipped restart + the plain-backend teardown) · the corpus/
census/Docker/docs-index/env static gates green (163 + 36 + 88 rows)
· the screenshots 9/9 verified.

**The wrap:** the commit + the push through the SSH wrapper (main
only). The forward register: the hooks-tier fragility (this cycle's
own registered note — the next dilution repair is the same shape),
H-02's statutory redesign (the product ADR), H-03/AUD-06's Box-13 GL
sourcing, the M-family register, the mypy tests remainder.
