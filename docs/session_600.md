# Session 600 — P297: the mirror's own truth — the PR pair's verified verdicts + the fresh load's own posture

**2026-12-23 · commit range `a475d0c4` → this wave's commit · the plan: `docs/REMEDIATION_PLAN_2026-12-23_P297.md`**

## The recovery point

The sandbox recycle took the workspace but kept the PG data directory:
the repo re-cloned at `a475d0c4` (the owner's z-mirror cycle commit —
the deployment/test procedure doc, both PR docs, the sanity-check
script, and the app_user grant labeled P298), the rootless PG
restarted (the recycle had dropped `pg_notify`/`pg_tblspc` and seven
other runtime directories — recreated, the cluster recovered clean),
both databases at **v1.2.101** (158 policies, the canonical substrate
intact — the demo login answered 200 on the first boot), Redis
rebuilt from source, the venv + node_modules + the Playwright
chromium reinstalled. The wave centered on `docs/session_598.md` (the
P296 log) + `docs/session_599.md` (the owner's P296 narrative
transcript).

## The inputs (all three channels re-validated at HEAD before planning)

1. **The owner's z-mirror PR pair** — the rebuild at `0086835c`
   answered backend 5018/91/3 + web 1360/4/10; the PR docs classify
   the failures A–I and propose two code fixes. **Every claim was
   tested empirically, not just read:**
   - **PR-2's mechanism DISPROVEN.** The claim (app_user "never
     received SELECT" because it predates the ALTER DEFAULT
     PRIVILEGES block) is true of that statement but irrelevant — the
     blanket `GRANT … ON ALL TABLES IN SCHEMA core,…` at ~5203
     (present since the repo's origin) covers every table existing at
     load time. The **fresh-load probe**: a scratch DB loaded exactly
     as `02-test-db.sh` loads the schema measures ledgersg_app
     holding SELECT+INSERT+UPDATE on app_user and **zero tables
     missing SELECT**. The observed mirror gap was its own volume's
     Category-G "restore §15 posture" repair over-revoking. The
     owner's grant kept (belt-and-braces); the ~20-tables follow-up
     DROPPED.
   - **PR-1's Category B root-caused to the invocation.** The compose
     `x-dev-env` anchor sets `DB_USER: ledgersg_app` for the api
     service — the mirror's bare `docker exec` pytest inherited the
     serving role. The empirical proof: the same test file ERRORS
     with the mirror's exact RLS violation as ledgersg_app and passes
     **7/7** as the canonical superuser. The tenant_context fixture
     NOT adopted; the canonical invocation already documented.
   - **Category C not reproducible** at the pinned ruff 0.15.2
     (10/10). **Category H** — the one code-level row (Wave C).
2. **The P296 changeset self-audit** (the standing mandate, performed
   personally): **0 Critical, 0 High, 1 Medium, 2 Low** — the
   Wave-B discriminator + both narrowed arms + the Wave-C resolution
   chain verified clean at source; the sanity script clean for its
   dev purpose. The admissible rows: M-1 the PAD badge cell (the
   P296 re-pin's half-updated status line), L-1 the Key Metrics
   header's stale era label, L-2 the Category-H closure.
3. **The register** — all standing rows HELD; the six 2026-12-21
   reports' 4 STILL_OPEN partials re-verified CLOSED at HEAD; the
   mobile-nav probe **11/11 — the 63rd consecutive** proof (the
   drawer contract live at 375×812: `transition-[transform,translate,
   visibility]` in the DOM, rect.x=0, the v4 transition-property, 9
   anchors, body locked, Escape, backdrop, X, link navigation with
   auto-close).

## The waves (every code change RED-first)

- **Wave A — the doc-truth tail**: the PAD badge cell 6565 → 6588
  (the g7 pin RED-first — the manifest-riding structural pin on BOTH
  PAD copies' status-header badge); the Key Metrics header
  neutralized in both copies.
- **Wave B — the mirror's own truth**: the validation verdicts
  appended to both PR docs (the owner's records preserved verbatim);
  the procedure doc's §13 pitfall rows B/C/G/I re-classified with the
  verified root causes + the B/C/I subsection addenda + §16's
  green-matrix note (the code-fixable set is EMPTY; the FULL §8
  command is the path — 5113/1392/86 expected).
- **Wave C — the compile engine's honest skip**: the guarded dynamic
  import in both engine-dependent files (the static import's
  file-level error class killed; a NAMED skip where the engine cannot
  load; unchanged assertions everywhere it loads). The vitest-4 API
  probes that shaped it (both live-probed): `it.each` passes NO
  TestContext to its rows; `it.skipIf(fn)` treats a function as
  truthy-always — the each-rows became a per-it registration loop.
  The guard-shape source pins (+2, no new file) + the rename drill
  (12 skipped + 5 passed + the resolver test's honest
  missing-package failure).

## The in-flight finds (folded into the plan's §4)

- **PAD's own frontend expected-output block** had sat at the
  P48-era figures (92 files / 779 tests) for 100+ waves — unpinned by
  every gate in the family. Fixed in-step + the g2 extension pins
  PAD's block to the manifest.
- **The e2e first attempt's 84-not-run** — the sandbox recycle wipes
  `~/.cache/ms-playwright`; `npx playwright install chromium`
  restored the lane (chromium-1208, matching 1.58.2).
- **The rootless-PG recovery** — the recycle dropped nine runtime
  directories (`pg_notify`, `pg_tblspc`, …); recreated with the
  correct permissions, the cluster recovered with both DBs intact.

## The definitive gates (all observed first-hand)

pytest **5113/5113** (run 1: 5110 + 3 — exactly the poster
re-pin-owed class; the final run clean) · vitest **1392/1392** (169
files) · e2e **86/86** (the full minted lane) · tsc 0 · eslint 0 ·
ruff ×3 0 · mypy 0/0 + **3428/3428** (tests) · warnings-ratchet
**0/0** · census **48/158** both DBs at **v1.2.101** (NO rung) · the
corpus re-pin re-observed (all **51** corpus/doc-truth gates green
after the re-pin at the final tree) · the `.env.example` sweep zero
drift (47 backend reads) · screenshots PIL-verified 5/5 (the **64th**
consecutive mobile-nav no-Tailwind-v4-bug proof: 11/11 live + the
compiled contract inside the capture) · badge **6591**.

## The register after this wave

Registered: the mirror web container's settings-page/mfa-card setup
failures (cause unknown — no mirror vitest log; never blind-fixed);
the owner's a475d0c4 "P298" schema comment (kept verbatim — the
owner's own label; this wave is P297, the next sequential authored
wave); the standing owner rows unchanged (S-L2 advisory-lock, the
step-up sid alignment, the org-FK family beyond banking.payment, the
tax-owner ruling family, FIN-01 netting, OPS-01 pagination + the
bounded-batch row, BCRS disclosure, SB-I invariants, the GitHub
branch-protection rows, Django 6.1, the dev-mirror posture family) +
the P296 registered info rows (p243's raw env-honour, the ratchet
errors-arm copy, the DO-block race, d2c's PATH-sanitize, f1b/f1c's
live-DB coupling, the codemod indentation, the index text-typed
`->>`).

**The suggested next step**: the owner's next z-mirror re-run at this
tree with the FULL §8 command (the code-fixable set is empty — the
invocation is the whole contract); the next authoring wave's first
input is the P297 changeset self-audit over the same three channels.
