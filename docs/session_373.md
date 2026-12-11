# session_373 — the P181 sprint log (2026-12-11)

The raw record of the P181 cycle: the hooks-tier fragility repair (the
P180 register's own next-dilution head, confirmed by execution at the
pulled HEAD), the six-suite tier-test batch that closed the dilution at
its six sources, the in-step use-accounts trailing-? edge repair the
tier test itself surfaced, the corpus/doc alignment batch, and the
verification matrix.

The workspace refreshed at `d5435e1c` (the owner's session-log update
commit carrying `docs/session_372.md` + `docker/readme_cloudflare_tunnel_config.md` — the raw logs of the owner's OWN external
Cloudflare-Tunnel deployment session over the pushed P180 `bf3c6660`;
that session rebuilt both images at the P179/P180 stack, pinned the web
CSP to `https://ledgersg-api.jesspete.shop`, verified the external
login leg through agent-browser AND playwright-cli, found + documented
the split-host session_hint reload limitation, and merged the P180
manifest counts into `docker/README.md`). The mandated doc reviews:
`docs/session_371.md` (the P180 sprint log),
`docs/REMEDIATION_PLAN_2026-12-11_P180.md` (the P181 plan's model), the
worklog tail, and `docs/session_372.md`. The core docs re-read through
the prior sessions' briefings; the repo's own status surfaces carry the
live numbers.

The environment SURVIVED the session boundary (the third consecutive
survival): the PG 17.12 rootless cluster at 5432 with the dev DB at
v1.2.47, Redis at 6379, the backend at :8000 (healthy, database
connected), the app-role RLS server at :8001, the web dev server at
:3000. No setup leg re-ran; the web dev server was paused for the
coverage runs (the OOM doctrine — 4159 MB total against the Next
server's 513 MB resident) and restored afterwards for the captures,
the mobile-nav verdict and the e2e suite.

**The mandated review batch (all verified by execution or read at the
pulled HEAD):** the two 2026-12-11 audit reports' P179-closed state
re-verified at the five key seams by code read (`auth_service.py:239`
the `webauthn_required` gate; `mfa_service.py:92,101` the
`set_config(..., true)` pair; `return_service.py:70`
`NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}`;
`filing_reminder_service.py:103` the accepted-membership conjunct;
`calculation_service.py:83` the ROUND_HALF_UP) — the register
unchanged; the vitest + playwright configs reviewed (both wired, the
hooks-tier floor the object of THIS cycle's repair-by-tests — the
config changes ZERO threshold values); the owner's `d5435e1c` batch
verified green by execution (the docs-index family census PASSES at
both new docs; the count-parity gate agrees with the manifest at
3063/1189/86); the static gates at base: 25 rows (docs-index +
count-parity + corpus-drift + sandbox-runbook + breach-gauge) + 68 rows
(the Docker backend stack p93–p176 family) all green;
`check_docker_health.py --self-test` PASS; the `.env.example` trio
re-verified by the sweep gate (zero drift, 31 backend + 1 web reads);
the mobile-nav verdict #153 by execution: 17/17 + the translate probe
PASS (7 mid-flight samples) — then re-verified POST-change at the tail.

**THE CYCLE (the P181 plan — `docs/REMEDIATION_PLAN_2026-12-11_P181.md`,
validated against the codebase before execution):**

**The live find (F-3, reproduced by execution at the pulled HEAD):**
the hooks tier passes FRAGILE — measured 59.29/53.05/51.33/59.29
(stmts/branch/funcs/lines) against the floors 58/51/49/57, margins of
1.29/2.05/2.33/2.29 points. The six dilution sources at **0%**:
use-accounts.ts (59 lines), use-audit-log.ts (65), use-fiscal.ts (121),
use-pdpa.ts (257), use-peppol.ts (76), use-sessions.ts (48) — 626
lines of real production surface (the invoice form's posting-account
picker, the governance trail read, the fiscal open/close console, the
PDPA subject-rights surface, the InvoiceNow settings card, the
account-security sessions console).

**The decision (the P180 contract verbatim):** TIER TESTS, the floors
UNCHANGED. The tier's six sources are real production surfaces; the
repair is the tests, the floors stay at 58/51/49/57.

**The legs (TDD — the RED evidence is the measured 0% per-file rows +
the tier's 1–4-point margins; every leg's GREEN is the measured
coverage):**

- **Leg A — the use-accounts.ts suite (7 rows):** the envelope unwrap,
  the multi-param filter querystring in insertion order
  (`account_type=REVENUE&is_active=true`), the undefined-entry drop
  (the is_bank-only variant), the enabled gate, useRevenueAccounts'
  composed filter. **The leg's own RED-first find:** `useAccounts(orgId,
  {})` appended a lone trailing `?` — the pin of the DESIRED bare-URL
  contract failed, the source now yields the BARE list URL when no
  defined entries exist (the queryKey + every defined-filter URL
  byte-identical; no production consumer passes an empty filter — the
  blast radius verified: the bank-account dialog passes defined keys,
  both invoice forms ride useRevenueAccounts).
- **Leg B — the use-audit-log.ts suite (5 rows):** the bare trail URL,
  the full filter set in the params' own insertion order
  (`action=LOGIN&entity_table=coa.account&limit=10&offset=20`), the
  limit-only window, the explicit offset=0 pin, the enabled gate; the
  P24 envelope `{results, count, next, previous,
  field_level_deltas_from}` passes through as the query data.
- **Leg C — the use-fiscal.ts suite (9 rows):** the years/periods reads
  with their envelopes + the enabled gates; the three mutations through
  the shared `useFiscalMutation` seam — every POST URL pinned
  (`.../fiscal-periods/{id}/open/`, `.../close/`,
  `.../fiscal-years/{id}/close/`), each success toast's title pinned,
  BOTH invalidation keys asserted through the invalidateQueries spy
  (`[orgId, "fiscal-periods"]` + `[orgId, "fiscal-years"]`); the onError
  arm (the backend's open-periods message rides the toast) + the
  empty-message `Please try again.` fallback.
- **Leg D — the use-pdpa.ts suite (14 rows):** the marketing-clearance
  probe (the endpoint factory's own `?channel=SMS` suffix) + the
  contactId half of the enabled gate; the DNC evidence write
  (`{source, ticket}`) + the clearance invalidation; the consents read
  + the gate; the MARKETING grant (the `{purpose, channel}` payload);
  the withdrawal (a record never a delete — the reason payload); the
  erasure (the empty-object body + BOTH invalidations); the
  subject-access export (the integrity anchor passes through); the
  breach console trio (the list + the OPEN-record log + the s26B
  assessment PATCH with the `{id, ...payload}` destructure pinned).
- **Leg E — the use-peppol.ts suite (5 rows):** the settings read (the
  PeppolSettings shape) + the enabled gate; the PATCH with the typed
  payload + the success toast + BOTH invalidations (peppol-settings +
  organisation — the org's own enabled/participant_id ride the org
  query) + the onError arms with the message description and the
  empty-message fallback.
- **Leg F — the use-sessions.ts suite (2 rows):** the auth-namespace
  self-scoped read (the is_current marker shape) + the jti-path revoke
  (the `["auth", "sessions"]` invalidation).

**The gate proof (by execution):** `vitest run --coverage` exits 0
with the floors UNCHANGED — the hooks tier 59.29 → **72.64**
statements / 53.05 → **61.21** branches / 51.33 → **70.00** functions
/ 59.29 → 72.34 lines; the six sources at ~100% each (use-audit-log
92.31 branches — two param-set arms left); the tier's margins now
14.64/10.21/21.00/15.34 points; the lib/providers tiers hold their
P180 gains; the whole-suite floor holds; the web file count 144 →
**150** (six new test files; the tests sit under the config's own
`**/__tests__/**` exclusion — the numerators moved, the denominator
did not).

**The corpus batch (the surfaces moved in-step by
`scripts/bump_status_corpus_p181.py`):** the manifest (web_unit 1189 →
**1231**, the badge 4338 → **4380**); the README (the badge + the
intro + the Frontend Unit Tests row prepended with the P181 note);
CLAUDE's Frontend row; PAD's Test Coverage row + the Test-Breakdown
twin; AGENTS's Key-Metrics twin + the Test-Breakdown row; the
z-sandbox runner's expect-lines + the docker README's expected totals;
the poster's badge + stat-note; the sandbox SKILL's §8 vitest line.
The count-parity + corpus-drift gates green post-bump (18 rows).

**The docs batch:** the P181 plan (saved under docs/ with the P178
naming convention); CHANGELOG 3.99.14; DEPLOYMENT §16's P181 row; the
API guide's P181 no-contract-change addendum (the version stays
3.96.0 — zero API surface changes this cycle); the session-373
screenshot set (`docs/screenshots/2044-2052_session373.png`, 9/9
md5-unique, pixel-verified by `scripts/verify-screenshots-p181.py` —
the capture script `scripts/capture-screenshots-session373.js`).

**The verification matrix (the final state):** vitest **1231/1231**
(150 files, the coverage run ×2 both exit 0) · **the coverage gate
GREEN with the floors UNCHANGED** (the F-3 fragile tier repaired) ·
pytest **3063/3063 ×2** consecutive (81.5 s + 83.2 s — the backend
unchanged) · tsc **0** · eslint **0E** (the 3 pre-existing warnings) ·
ruff **×3 gates green** (`make lint` + `make lint-mechanical` +
`make lint-scripts` — the last re-run on the new bump + verify scripts,
green) · mypy ratchet **0/0** · rls_smoke **13/13** as `ledgersg_app`
· mobile-nav **17/17 — verdict #153 POST-change: NO TailwindCSS v4
bug** (re-run on the remediated tree after the use-accounts edge fix
+ the six suites) + the translate probe **PASS** (7 mid-flight
samples interpolating the 300 ms slide, Escape closing) · e2e:full
**86/86** (6.0 m, the live runner with the per-run credentials + the
corpus-equipped restart + the plain-backend teardown) · the corpus/
census/Docker/docs-index/env static gates green (25 + 68 + 18 rows +
the sweep zero-drift + the health self-test PASS) · the screenshots
9/9 verified.

**The honest notes:** (1) the first e2e invocation was the wrong shape
(24 passed — a bare `npx playwright test` without the runner; the
canonical `npm run test:e2e:full` through `scripts/e2e-full-runner.mjs`
is the only honest 86-row invocation, re-run immediately); (2) the
use-accounts trailing-? edge is this cycle's own RED-first find — a
cosmetic-but-real URL-surface inconsistency, fixed at the source with
the blast radius verified (no production consumer passes an empty
filter); (3) the hooks tier's remaining thin siblings (use-reports
51.42%, use-policies 62.96%, use-toast 53.84% — covered but thin) are
REGISTERED in the forward register as the next register head if the
tier dips again.

**The wrap:** the commit + the push through the SSH wrapper (main
only). The forward register: H-02's statutory redesign (the product
ADR), H-03/AUD-06's Box-13 GL sourcing, M-01/M-02+M-03/M-05/M-07/M-08,
AUD-08, AUD-13, the mypy tests remainder, the hooks-tier thin
siblings.
