# Session 602 — P298: the audit corpus's own convergence — the seven reports' validated actionable set + the owner-mandated deliverable wave

**2026-12-25 · commit range `c45a818d` → this wave's commit · the plan: `docs/REMEDIATION_PLAN_2026-12-25_P298.md`**

## The recovery point

The sandbox was fully recycled (the third consecutive full-rebuild
class): the repo re-cloned at HEAD `c45a818d` (the seven new
independent audit reports + the owner's z_sandbox cycle commits on
top of P297's `89281be6`), the rootless PG 17 re-provisioned via
`docs/setup_pg_z.sh` (the full initdb path), both databases re-loaded
(census **48/158 both, v1.2.101 fresh-boot**; the §15 posture riders
applied belt-and-braces), Redis 7.2.5 rebuilt from source, the venv +
node_modules + the matching chromium-1208 reinstalled, both dev
servers up, the demo substrate bootstrapped + compacted (the demo
login answered **200** on the first probe).

## The inputs (all seven reports re-validated at HEAD before planning)

The seven NEW independent audit reports
(`docs/Independent_Code_Review_Audit_Report_2026-12-23_{1..7}.md`)
— deduplicated into ONE registry, every row validated against the
codebase this session:

- **The actionable set executed**: H6 (the npm-audit pair — reproduced
  live, 2 high, exactly the two advisories), M-02 (the rung tooling —
  the stale census allow-list, the 11 hardcoded psql paths, the
  p288/p294 shared-module gap), R3-M01 (the quarterly
  missing-periods bug — confirmed at source + the audits' own
  standalone reproduction; no quarterly test existed), L-02 (the
  vitest warnings — reproduced live: 5 Radix warnings over the 20
  banking files + the React unique-key warning in dashboard-truth),
  H5/M-05 (the `pg_dumpall` restore runbook — report _4 EXECUTED the
  mixed-state oracle: 0 DROP statements, post-snapshot rows survive),
  M9 (the WebAuthn pair missing from the external recipe), R3-L02
  (the credential doc drift), R3-C01 (the Docker PAT + the committed
  refresh JWT — present at HEAD, redacted this wave).
- **The statutory/owner rows HELD** (never blind-fixed — the P285
  window-rejection precedent): the tax-owner ruling family (H3/H4),
  FIN-01 netting, OPS-01 pagination, the bounded-batch row, BCRS
  disclosure, SB-I invariants, S-L2, the sid alignment (confirmed
  benign-by-construction), the org-FK family, branch protection, the
  dev-mirror posture family (ignored per the owner's standing
  instruction), z-mirror (the owner's, independent), Django 6.1
  (skipped per instruction).
- **The audits' own corpus-edit finding (H-04) REGISTERED** (the
  Critical rows deleted from reports _1/_5 without remediation — the
  owner's records preserved verbatim; the redaction wave touches only
  the OPERATIONAL docs).

## The waves (every code change RED-first)

- **Wave A — the dependency-security triage**: `npm audit fix` —
  es-toolkit 1.44.0 → 1.54.0 (prod chain via recharts;
  GHSA-mc5p-3gj7-h877) + parse5 8.0.0 → 8.1.1 (dev chain via jsdom;
  GHSA-wp8c-jm64-5g84) — both transitive, in-range, lockfile only.
  Closure: npm audit 0 high, tsc 0, eslint 0, the full vitest green.
- **Wave B — the quarterly missing-periods fix** (the batch's ONE
  product-code bug): `get_missing_filing_periods` — periods span
  `step` months (never the cursor's own month), the cycle anchors on
  the registration month (a 2026-02-01 registrant's first period is
  Feb→Apr — the pre-fix 1/4/7/10 anchor silently DROPPED February and
  March), only periods with `period_end < today` disclose (honestly
  applied to BOTH frequencies — the standing MONTHLY pins stay
  green), the existing rows fetch in ONE bulk query. +5 tests
  (tests/gst/test_missing_periods_quarterly_p298.py).
- **Wave C — the rung-tooling era honesty**: apply_p243's census
  allow-list admits `{"45/150", "48/157", "48/158"}` (the current-era
  pair; a v1.2.101-tree re-run is the idempotent no-op); the 11
  pre-P244 scripts (p228..p242) resolve psql through the
  PG_BIN → sandbox-if-exists → `shutil.which` chain (the hard
  author-sandbox absolutes retire); p288/p294's inline gates BECAME
  delegations to the shared `_rung_pre_flight` module (215 lines of
  duplication retired; the behavioral pins re-aimed at the shared
  module's monkeypatch target; the stamper tests keep their own).
  +6 pins (tests/security/test_rung_tooling_era_p298.py).
- **Wave D — the vitest warning class**: the four banking
  DialogContents gain `aria-describedby={undefined}` (the Radix
  contract for description-less dialogs); the dashboard-truth
  fixture's compliance_alerts entry gains its `id`. +1 source-level
  guard pin. The full vitest run now emits ZERO warnings.
- **Wave E — the secret hygiene**: the Docker Hub PAT
  (procedure.md :711/:713) + the committed refresh JWT
  (auto-logout_fix.md :38) REDACTED (the shapes preserved; the values
  never reproduced in any project doc). REGISTERED: the revocation is
  the owner's immediate action (redaction at HEAD does not scrub
  git history).
- **Wave F — the docs family**: the fail-closed restore runbook
  (DROP/CREATE + ON_ERROR_STOP=1 + the census verification — report
  _4's executed oracle folded in; the off-host backup posture); the
  WebAuthn pair joins the external recipe's five-knob list + the
  auto-logout doc's duplicated-fragment artifact repaired; the
  credential provenance (both demo-credential truths named with their
  volume-provenance); the Category-I reconciliation (the a475d0c4
  grant was REVERTED at 4862665f — the verification table's row is
  the HEAD truth).
- **Wave H — `make schema-parity`** (scripts/schema_parity_check.py):
  a scratch DB loaded fresh from the schema file diffed against the
  live test DB across 11 normalized catalog dimensions — exit 1 on
  drift (the inline-vs-standalone rung-duplication class). Green at
  HEAD. The full v1.2.89→ladder harness stays REGISTERED as the
  CI-lane follow-up.
- **Wave G — the owner-mandated deliverables**: the mobile-nav
  11-point probe (**11/11 — the 65th consecutive no-Tailwind-v4-bug
  proof**, live through agent-browser at 375×812: the drawer contract
  in the DOM, rect.x 0/-256, the computed transition-property, 9
  anchors, body locked, Escape/backdrop/X/link-auto-close); the
  five-shot screenshot set (PIL-verified 5/5 under
  docs/screenshots/); the vitest + playwright configs VERIFIED
  established and green (the "add" mandate satisfied by the verified
  lanes — no config churn warranted); the .env.example sweep zero
  drift (the corpus gates green); DEPLOYMENT's fresh-host quick path
  re-validated end-to-end on this fully-recycled sandbox + the
  `make schema-parity` step; the API guide's P298 Addendum (the
  quarterly disclosure's corrected shape); the poster's surfaces
  re-pinned; the dev-sandbox skill's P298 rebuild notes; the backend
  Docker quartet (the orchestration script 2.38.0 — the
  compose/02-test-db/health-check contract unchanged, the no-rung
  wave); the docker/ family re-pinned (the runner's expect-lines,
  the README totals, the z-sandbox skill's briefs, the refresh
  summary's P298 row + the P297 duplication repaired, the
  env-settings/tunnel-readme credential provenance).

## The definitive gates (all observed first-hand)

pytest **5124/5124** (the final definitive run clean — 5113 + 11 new
rows; the poster/corpus re-pin surfaces re-aimed in-step) · vitest
**1393/1393** (169 files, ZERO warnings) · e2e **86/86** (the full
minted lane) · tsc 0 · eslint 0 · **npm audit 0 high** (the Wave-A
closure) · `make lint` ×3 0 · mypy 0/0 + 3428/3428 (tests) · census
**48/158** both DBs at **v1.2.101** (NO rung) · `make schema-parity`
**PARITY across all 11 dimensions** · screenshots PIL-verified 5/5
(the **65th** consecutive mobile-nav no-Tailwind-v4-bug proof) ·
badge **6603** (5113→5124 + 1392→1393 + 86 holds).

## The register after this wave

REGISTERED: the owner's immediate actions (the Docker PAT revocation
+ the session-lineage revocation + the git-history scrub decision +
branch protection — all owner-side); the audits' corpus-edit finding
(H-04); the full v1.2.89→ladder parity harness (the CI-lane
follow-up); the mirror web container's settings-page/mfa-card setup
failures (cause unknown — never blind-fixed); the standing owner rows
unchanged (the tax-owner ruling family, FIN-01 netting, OPS-01
pagination + the bounded-batch row, BCRS disclosure, SB-I invariants,
S-L2 advisory-lock, the step-up sid alignment, the org-FK family
beyond banking.payment, the dev-mirror posture family [ignored by
design], Django 6.1 [skipped], z-mirror [the owner's, independent]) +
the prior registered info rows.

**The suggested next step**: the owner's next z-mirror re-run at this
tree (the code-level changes — the quarterly fix, the dependency
tria, the warning fixes — re-validate at the mirror; NO rung to
apply); the next authoring wave's first input is the P298 changeset
self-audit over the same three channels.
