# Session 665 — P330 (2026-12-30)

**The wave**: the five 2026-12-29 independent audit reports' validated
register — every in-scope row re-validated at source, grouped into six
waves, each closed RED-first. The headline is H-02: the below-direct
Box-7 GL divergence two auditors reproduced live against the public
mirror.

## The environment (the recycled shape)

The sandbox was recycled between sessions: the postmaster, Redis and
both dev servers died; the PG data directory, the venv and node_modules
survived. PG restarted on the surviving data (rung v1.2.106), Redis was
rebuilt from source via `docs/setup_leg_redis.sh`, the Playwright
chromium reinstalled. `git pull` brought the owner's four report-only
commits (`aa4da32f`…`38baa1ad` — the five reports + `session_664.md`).

## The register

The FIVE reports read in full; the in-scope rows validated at source
(§0 of `docs/REMEDIATION_PLAN_2026-12-30_P330.md`). The standing rows
unchanged: C-01's dev-mirror half / C-02 / H-01 owner-side (the
intentional dev/demo posture); H-03 proper (the InvoiceNow clock +
cohorts) and H-05 (the F5/F7 form-version model) tax-owner dependent;
H-06's broader GL reconciliation accounting-owner dependent; M-03
branch protection; L-02 Cloudflare beacon; L-03 pillow (13.0.0).
`docs/AUDIT_INDEX.md` re-pinned 87 → 92 reports.

## A — the below-direct Box-7 REDUCTION (HIGH)

`post_apportionment_adjustment` answered the typed `derived_negative`
skip when the filed Box 7 fell below the directly-attributable input
tax; the filing proceeded and GL 1600 kept the FULL direct claim
against a smaller statutory row (the auditors' S$8.00 exhibit: filed
10.00, GL 18.00 — the F7 path additionally reversed the source's
adjustment). The P324 A8 row codified the divergence. Closed: the
negative derivation posts the CONTROLLED REDUCTION — Cr 1600 / Dr the
DIRECT input-tax pool's expense accounts pro-rata (`_direct_pool_composition`
mirrors the compute's own Box-7 population), `direction` + `derived`
on the declaration; the F7 cycle lands coherent (GL 10.00 == the F7's
filed Box 7). RED-first 5 rows + the A8 re-pin; 45/45 across the eight
neighbouring apportionment/GL families.

## B — the InvoiceNow coverage family (HIGH/HIGH/MEDIUM)

B1: a reverse-charge bill read STANDARD_RATED/OVERDUE (false overdue);
IRAS's own InvoiceNow page — "Invoice data for the following
transactions need not be submitted to IRAS: … Reverse charge
transactions" — settles the rule; the RC line contributes no component
family, a pure-RC document reads OUT_OF_SCOPE with the basis, an SR+RC
mix stays MIXED_REVIEW_REQUIRED; `gst_amount` 0 per the ledger's own
CHECK (`ck_coverage_gst_only_standard`). B2: the BCRS deposit inflated
`net_amount` (report 1's "fixed" was classification-only) — the
eligible net is the amount + checksum basis. B3: the default read was
unbounded — a 200-row service window; the page at SQL; the totals over a
lightweight projection; the envelope disclosed when windowed. 10 rows;
293/293 across the peppol family.

## C — the parity drill fails closed (MEDIUM)

`if not applier.is_file(): continue` → `resolve_chain` resolves the
whole chain BEFORE any scratch database (exit 2 names the absent file;
the chain tail must carry the schema header's rung). 3 rows; the live
drill PARITY (exit 0) with the resolver in the path.

## D — the MFA lanes (MEDIUM)

The `gst_amend` step-up (report 4's M-03): the reports page submitted
amendments with no prompt; the hook now skips the two typed codes, the
callsite captures the reason, renders `StepUpPrompt scope="gst_amend"`,
re-fires on verify, handles the enrolment code at the retry (3 web
rows). The passkey probe ladder clears on password change / reset
confirmation / admin unlock (report 4's M-01; 4 rows). E097/E098 refuse
the PUBLISHED development Fernet literals (C-01's production-side
residue; the development profile untouched; 6 rows). Report 4's M-02
(`webauthn_locked` masked) did NOT reproduce — the login page's default
arm already renders the typed notice; kept as a pin with the explicit
branch added.

## E — robustness + parity (LOW)

`expandDecimal` bounds the expansion (`1e-999999999` → null, never
RangeError — three reports executed the module). The three child-ledger
org FKs → PROTECT; the drift gate widened to DDL RESTRICT ∪ NO ACTION ↔
ORM PROTECT over modelled tables (the unmodelled
`invoicing.document_attachment` is out of the ORM's reach). The
P328/P329 manual drives act()-wrapped (report 2's warnings did not
reproduce here).

## F — the recovery artefacts (CRITICAL-class, in-repo)

The runbook replayed the unmodified dump first, double-suffixed
`test_ledgersg_dev` (`…_restore_restore` — reproduced against real GNU
sed), printed the census without asserting it, dropped both live
databases before a rename that could only fail, and claimed
`ON_ERROR_STOP=1` "allows" the role-exists errors (measured live: it
aborts on the first, before any database is created). The recovery
script dropped both live databases BEFORE the replay. Rewritten /
reordered: fresh names first (the word-boundary single substitution),
the replay's error census as the gate, the census asserted on BOTH
restores (the framework-table families excluded — a migrated dev
database read 59 against 48), the cutover only after verification. 7
rows incl. a REAL rootless-PG-17 rehearsal (a `pg_dumpall` replayed
into the `_restore` names, 48/158 asserted, the live pair untouched).

## The incident (honest record)

While debugging the rehearsal, a MANUAL unrewritten-dump replay against
`postgres` followed by a drop of `ledgersg_dev` destroyed the sandbox's
LOCAL dev database (the demo substrate). Rebuilt from the schema file +
the demo bootstrap per the setup skill (rung v1.2.106, census 48/158,
the §15 posture, the framework tables, the demo login 200). The test
database, the repository and the owner's z-sandbox mirror were
untouched. The incident IS the runbook's thesis — and the rehearsal
row itself is rewrite-first and drops only the `_restore` pair.

## The gates

- pytest **5423/0/0** (the attempt-measure honestly recorded: the first
  post-wave full run measured 5414+9 — four corpus pins detecting the
  not-yet-re-aimed surfaces, one in-suite mypy ratchet reading the test
  files mid-annotation, and FOUR genuine catches on this session's own
  changes [an un-named `quantize` rounding, the quantize population
  pin, a hard-coded `127.0.0.1` in the rehearsal test, the audit-index
  rows], each fixed in-step; the definitive re-run green);
- vitest **1474/1474 (181 files)** (+5);
- tsc **0** · eslint **0** · ruff ×3 **0** · the mypy ratchets
  **0/0 + 3428/3428** (the new test files' 16 errors fixed at source —
  never re-pinned upward);
- e2e **86/86** — the 96th consecutive mobile-nav no-Tailwind-v4-bug
  proof riding inside;
- the populated-upgrade drill **PARITY (exit 0)**;
- rls_smoke **17/17** as `ledgersg_app`;
- the `.env.example` sweep **zero drift** (backend 47 ⊆ 48, web 1 ⊆ 2);
- `npm audit` **0**;
- the mobile-nav live probe **17/17** + the compiled v4-safe shape
  DOM-verified at the open state.

## The corpus re-pin

The manifest P330/session_665 — 5423 (MOVES, +37)/1474/86/6983.
CHANGELOG 3.151.0; the version cells 3.151.0 (AGENTS/PAD) +
ledgersg_SKILL 2.104.0 + CLAUDE 2.214.0 + the API guide 3.117.0 (six
API-visible changes; the p207 window holds at 90000 — the P215 note at
87762, the P214 note at 88605) + the poster's P330 family + every count
surface (README, AGENTS, CLAUDE, PAD, DEPLOYMENT, TESTING, the
dev-sandbox skill, the hostinger skill, the docker family) + 4 P330
screenshots PIL-verified, MD5-distinct under `docs/screenshots/`.

## The standing rows (unchanged)

C-01's dev-mirror half / C-02 / H-01 owner-side; H-03 proper + H-05
tax-owner dependent; H-06 accounting-owner dependent; M-03 owner-side;
L-02 Cloudflare beacon; L-03 pillow (13.0.0 stays latest); report 4's
L-02/L-03/L-05/L-06 + S-1…S-5 registered; the full v1.2.89 history
replay registered; the hooks-tier coverage pin never lowered; L-5
rejected.
