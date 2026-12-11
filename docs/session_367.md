# session_367 — the P179 sprint log (2026-12-11)

The raw record of the P179 remediation cycle: the two 2026-12-11
independent audit reports (`Independent_Code_Review_Audit_Report_2026-12-11_1.md`
and `_2.md`) validated finding-by-finding against the live tree, the
four Highs closed at source, the live find, the 14-leg TDD execution,
and the deliverables batch (screenshots, `.env.example` verification,
the backend Docker PG 17 alignment, the docs batch, worklog, the push).

The workspace refreshed at `3eb9f614` (the owner's session-log update
commit carrying the new audit pair). The core docs (AGENTS, CLAUDE,
README, the architecture document, the skill) re-read through
parallel briefings; `docs/session_365.md`, `docs/session_366.md`,
`docs/REMEDIATION_PLAN_2026-12-11_P178.md` and the worklog tail set
the P178-landed state (3022/1119/86, schema v1.2.47, the Box-13 CHECK
rung + the F-7 sid gate + the lint-scripts honesty repair).

The sandbox had been recycled: the PG cluster survived at v1.2.47
(39/129 live), Redis/venv/node_modules rebuilt through the repo's own
setup legs, the app-role server joined :8001, and both dev servers came
up on the demo substrate. The z-sandbox mirror's expected totals were
re-pinned by P178's own gate — no drift this cycle.

**The audit validation.** Both reports walked finding-by-finding
against the code. Report 1: AUD-01 (HIGH — the passkey login bypass:
`if not totp_code and has_live_credential(...)` lets a passkey-only
account + password + any junk `totp_code` reach `generate_tokens()`)
confirmed at the login seam; AUD-02 (the `set_config(..., FALSE)` on
BOTH branches of `set_login_user_context` — the pooled connection
keeps the previous request's user id past the transaction) confirmed;
AUD-05 (the staleness gate reads `issue_date` while the computation
uses `COALESCE(tax_point_date, document_date)`) confirmed at the gate;
AUD-07 (non-ASCII `totp_code` compares as bytes) confirmed; AUD-03's
reachable half (the NEW-shape 128-bit recovery codes pass a locked
device) confirmed in `verify_login_code`; AUD-04 (the enrolment
remedy URL points at the 404 `/mfa/enroll/`) confirmed against the
three pins; AUD-10 (the blank `filing_reference` `or ""` hole)
confirmed at the service boundary; M-04/L-01/M-06 each confirmed.
Report 2: H-01 (the negative-box over-refusal) — its statutory
premise checked against the IRAS primary source ("negative amounts
are not allowed in Box 13" only — the minus sign is legal on every
other box), contradicting the repo's own P146 premise; H-05 (the
breach stamp-after-notifications ordering — an SMTP outage leaves the
forced-reset failed open) confirmed in `_alert_user`; H-02 (the
turnover monitor) sized for the forward register (a product ADR
first); AUD-09 (the amend seam's missing step-up) confirmed against
the P137 seam census.

**The baseline matrix.** pytest **3022 ×2** consecutive · vitest
1119/1119 · tsc 0 · eslint 0E · e2e:full 86/86 · mobile-nav 17/17 +
the translate probe — **verdict #149: NO TailwindCSS v4 bug** (the
mandated check, pre-change). One gate was standing-RED at base: the
P161 docs-index gate — the owner's new 2026-12-11 audit pair tripped
the historical-class census because `FAMILY_PATTERNS` hardcoded the
2026-12-09 date. **The cycle's live find** (the seventh consecutive
audit-revalidation find): the gate contradicted its own docstring
("the families are appended per sprint").

**The plan.** `docs/REMEDIATION_PLAN_2026-12-11_P179.md` — the P178
naming convention, 14 legs A–N, each TDD red-first, the statutory
premises re-verified against the IRAS primary sources, the forward
register for the findings deliberately deferred (H-02's ADR, the
Box-13 GL sourcing, the rotation runbook family). Validated against
the codebase before execution (the helper inventory, the URL routes,
the P146 premise rows, the OVERRIDABLE set).

**The execution (red → green, every leg).** Leg A: the docs-index
family generalises (the dated audit pattern; the contradictory
historical pattern removed; `docs/README.md` names the convention).
Leg B: AUD-01's conjunct is gone — the passkey-only refusal fires
whatever the payload carried. Leg C: both `set_config` branches move
to `TRUE` (the house pattern; the P160 RLS suite re-verified). Leg D:
the non-ASCII totp counter compares as BYTES (the typed
`invalid_totp`). Leg E: the staleness gate reads the computation's
own basis — the payment-allocation tax-point move into the period
now refuses the filing (the transactional fixture taught the
Postgres `NOW()` transaction-start lesson, the P147 teardown
doctrine for unmanaged tables). Leg F: the hard negative-box refusal
narrows to `NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}` — the
v1.2.47 `chk_box13_nonnegative` boundary; the P146 module re-pinned
in-step. Leg G: the breach stamps land FIRST (the
state-before-notifications rule; the freeze moved 50 → 52 in-step).
Leg H: the recovery-code escape hatch under the device lock. Leg I:
the enrolment URL repairs to the live route (three pins re-pinned).
Leg J: the amend seam is the fifth step-up seam (the sid threaded from
the view). Leg K: the blank `filing_reference` refuses typed. Leg L:
the reminder recipients carry the accepted-membership conjunct. Leg
M: the summary quantizes name their ROUND_HALF_UP. Leg N: the p176
fixtures derive from the service clock (the L-01 flake root-caused to
TIME_ZONE=Asia/Singapore vs the UTC host). AUD-11's window semantics
documented.

**The verification.** pytest **3063/3063 ×2** (77.5 s each, +41
rows) · vitest 1119/1119 · tsc 0 · eslint 0E · ruff ×3 gates · mypy
ratchet 0/0 · rls_smoke 13/13 · e2e:full 86/86 · the corpus gates
green (badge 4227 → 4268, manifest 3022 → 3063) · the Docker stack
gates green · **verdict #150: NO TailwindCSS v4 bug, re-verified
POST-change** (mobile-nav 17/17 + the translate probe on the
remediated tree). The schema rung v1.2.47 HOLDS — no schema change
this cycle.

**The deliverables.** The corpus bump (`scripts/bump_status_corpus_p179.py`
— manifest, README badge, the z-sandbox README/runner counts); the
docs batch — DEPLOYMENT.md (§4 the ON_ERROR_STOP note, §12.9/§12.10's
seam list with the amend seam, §16 the P179 row), the API guide
3.95.0 → 3.96.0 (the P179 addendum — four REAL behavior changes:
the passkey login refusal contract, the amend step-up 403, the
Box-13-only negative rule, the recovery-under-lock escape hatch),
the AUD-12 doc drift (the F7/F8 note, the box model table), the
poster counts, the sandbox SKILL's §8 numbers, the CHANGELOG
3.99.12, the PAD row, the docs README index. The `.env.example`
trio re-verified against the settings' own reads (zero missing
variables — the P179 legs added no env surface).

**The dev-DB substrate reset + the session's own screenshots.** The
post-cleanup dev database re-loaded from `database_schema.sql`
(v1.2.47, the 39/129 census re-verified) and the demo substrate
re-bootstrapped through the API (the session40 script: user, org,
contact, bank account, invoice, credit note, 36 ledger lines, 11
approved invoices, the F5 return). The canonical 9-page capture set
landed as `docs/screenshots/2026-2034_session367.png` (login,
dashboard, reports, invoices, banking, ledger, settings, the mobile
viewport nav closed + open — the Tailwind verdict's own surface).

**The backend Docker batch.** The contained stack's db image moved
`postgres:16-alpine` → `postgres:17-trixie` (the z-sandbox mirror's
own live-verified manifest digest — the PG 17 family across the dev
sandbox, the contained stack and the mirror; the musl alpine base
retired for the glibc trixie one so the collation behaviour matches).
The db healthcheck's first-boot start_period moved to the mirror's
proven 180s. The orchestrator moved v2.10.0 → v2.11.0 (the `update`
entry warns the PG-major note: a pre-P179 16 volume must `reinit` or
dump/restore — the 17 binaries refuse the 16 data directory). The
p110/p154 gates' version pins moved in-step (the standing
convention); the Docker stack gates: **77 passed**;
`check_docker_health.py --self-test` PASS. The 02-test-db.sh census
pair verified unchanged at 39/129 against the fresh live load.
README/AGENTS/CLAUDE's alternative-deployment sections updated
in-step (the v2.11.0 + PG 17 family note).

**The continuation's own find (F-2, the coverage ratchet).** The final
verification matrix ran `vitest run --coverage`: the tests are green
(1119/1119) but the coverage RATCHET is standing-RED — the src/lib
per-glob floor fails (statements 68.04 < 75, branches 73.86 < 80) and
all four src/providers floors fail (60/56/51.92/59.4 vs 63/63/58/62).
The thresholds were last re-measured at the P65-era 94-file surface;
the suite has since grown to 138 files and the newer lib/providers
files joined without tests, diluting the tiers. The recent
verification matrices had stopped claiming the gate without recording
the standing red. The README's coverage row now carries the honest
standing-red status and the repair (tier tests, or the
floor(measured) re-pin under the P65 convention — a decision, never a
silent lowering) is REGISTERED at the forward register's head.

**The push.** The worklog entry (below), the session_367 log (this
file), the local commit on main, and the push through
`docs/ssh_git_wrapper_v3.py` per
`docs/how-to-git-push-using-ssh-wrapper_SKILL.md` — the SSH key from
the task message, no new branches.

**The forward register (P180 candidates):** H-02's statutory
redesign (the calendar-year retrospective basis + the strict `>`
threshold + the capital-asset exclusion + evidenced forecasts; the
product ADR first), H-03/AUD-06's Box-13 GL sourcing (the
revenue-account flag; the OVR/myTax family), M-01 (the audit-emit
criticality decision), M-02+M-03 (the rotation/reseal runbook + the
ceremony serialization), M-05 (the reminder outbox), M-07 (the
bounded corpus reader), M-08 (the F8 retained-asset schedule), AUD-08
(the deactivate factor requirement), AUD-13 (the compliance-wording
product copy), the typing remainder (mypy tests — unchanged).
