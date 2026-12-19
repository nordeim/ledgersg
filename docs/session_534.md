Session 534 — the P264 wave (the PR1 + PR-2/PR3 validated
merge: the production hardening, the declaration semantics, the
reconciliation exactness, the bank import identity, and the
coverage provenance).

The upstream pull (`200d8aca`) was the owner's push of
session_533 (the P263 session's own transcript) + the three
independent PR documents (`docs/independent_PR1_to_merge_after_
careful_validation_against_current_codebase.md`, `docs/PR-2.md`,
`docs/independent_PR3_to_merge_after_careful_validation_against_
current_codebase.md`) + the two archived production-readiness
assessments. Every finding re-validated at source against the
post-P263 tree before admission — the plan's own §0 ledger
(`docs/REMEDIATION_PLAN_2026-12-19_P264.md`): several PR findings
were already fixed by P263 (A01/A05/N-01/N-05 marked so), the PRs'
own patches audited the way they audited each other (PR-1's
rate-inference FIX-4 superseded by the P263 identity dispatch;
PR-2's FIX-8 deadline re-arm superseded by the P263 statutory
pair; PR-2's four corrections of PR-1 adopted; PR-2's proposed
E097/E098 boot-check ids both taken — the check landed as
E101). The dev/demo-posture family stays IGNORED per the
owner's standing instruction.

**Wave A — the production hardening (F-1 + F-2):** the
production profile's renderers are JSON-ONLY (the
copy-on-write `REST_FRAMEWORK` rebind — development keeps the
Browsable API); the DB backend's runtime `CREATE SCHEMA` ×7 +
`GRANT USAGE … TO PUBLIC` fallback is deleted (its premise was
never a real PostgreSQL failure mode — the blanket except
swallowed credential/network failures and retried them with DDL
that widened schema usage to PUBLIC), replaced by the
fail-closed `ledgersg.E101` schema-presence boot check.

**Wave B — the declaration semantics (A03 + A06/N-03 + N-02 +
N-07 + A02):** the duplicate-declaration race answers the SAME
typed `coverage_duplicate_document` the pre-check answers (the
savepoint + the constraint-name dispatch — a genuine two-thread
race test pins it); the bounded fields refuse typed at the
column limits (50/200/20/100); the promised invariants land
(an exclusion requires its reason; only a standard-rated supply
carries GST; net and GST carry the same sign); a naive
`submitted_at` refuses typed; the supply classification reads
the LINE's own rate snapshot over the code's current rate; the
channel identity comes from ANY Peppol attempt (evidence still
DELIVERED-only).

**Wave C — the reconciliation exactness (A08):** `reconcile()`
requires the EXACT amount (the S$1.00 tolerance auto-cleared
unexplained variances with no adjustment journal);
`suggest_matches()` keeps its tolerance; the adjustment-posting
workflow is REGISTERED.

**Waves D + E — the v1.2.88 rung (A09/N-04 + A04/A07/N-10):**
the bank import identity becomes `external_id > reference >
description` (two namespaces, never COALESCE'd) backed by two
partial unique indexes; the IntegrityError branch reports the
race loser in `duplicates[]`; the coverage ledger gains the
EXPLICIT `is_manual` provenance column (declare stamps it; the
build SKIPS manual rows entirely — the pre-P264 shape
overwrote every field but evidence_ref on each F5 recompute);
the `coverage_guard_manual_evidence` trigger makes a manual
row's UPDATE/DELETE refuse at the DB (the
enforce_allocation_append_only idiom). NEW
`scripts/apply_p264_rung.py` ships the held-volume transition
(pre-flights, one-transaction DDL, postcondition probes, the
rung-versioned stamp, idempotent re-run — proven live on both
databases; the four pre-flight queries ran clean).

**Waves F + G — the hygiene + the alignment:** the pytest.ini
dead `filterwarnings` key resolved (`-p no:warnings` dropped,
the Django-6.1 removal signals are ERRORS now — the symbol
verified in the installed Django); the schema's stale P249-era
table comment re-pinned (the census wording + the superseded
deadline rule — a P263 sweep leftover caught by this wave's own
validation); the absolute-security-claims gate lands (the tree
side of PR-2's FIX-14); `eslint-config-next` aligns to the
resolved Next 16.4.6 (the two react-hooks v6
set-state-in-effect findings fixed with the React-documented
render-time adjustment — the P8/S-2 local-edit contract and the
SR mount announcement both preserved, no guardrail weakened).

**The wave's own lesson (earned twice, fixed at source):** the
race test's cleanup TRUNCATE CASCADE from core.organisation
wiped the org-NULL SYSTEM rows (the seeded tax codes + the
chart templates) — the test DB healed by the schema re-apply,
the cleanup re-scoped to the coverage table + the org's own
cascade, and the doctrine pinned in the test's own comment
(never TRUNCATE an org-anchored table CASCADE in a tree whose
system rows live in org-referencing tables). The suite-scope
lesson: the canonical `pytest` (bare) collects BOTH the root
tests/ tree AND the app-level `apps/*/tests/` trees (4573) — a
`pytest tests/` invocation silently drops the 418 app-level
rows (4155); the certification runs the bare form (the
`make test` shape).

**The certification:** backend **4573/4573** (4534 + 39 new
rows, ZERO-SKIP — the rung's 43-strong version-echo pin family
re-pinned in-step) · vitest **1343/1343** (165 files) · e2e
**86/86** · tsc/eslint **0** · the mypy ratchets 0/0 +
3431/3431 · ruff **×3 0** · badge **6002** · schema **v1.2.88**
· census HOLDS **48/157** · the docker health-check self-test
PASS. The corpus re-pin to P264 landed across every surface
(the manifest 4573/6002/3431; CHANGELOG 3.99.97; the version
cells 3.99.97/2.171.0; the README standing gate + badge; the
PAD coverage row; the poster's five labels; the z-sandbox
SKILL's target; the docker runner's expect-lines; the hostinger
skill's p110 arithmetic 4572+1=4573).

**The register after:** REGISTERED — the NEXT z-mirror refresh
(standing; Docker unavailable in the authoring sandbox); the
Django 6.0.11 → 6.1.4 upgrade (its own wave — PR-2/PR-3's
converged recommendation against bundling with accounting
fixes); the reconciliation adjustment-posting workflow (needs
the CA-signed account code); the retention/cascade conflict; N-08
(the tax-point period membership); the GitHub repository
description change (the owner's action — the tree-side gate
shipped); the third-party warnings shrink-only error ratchet.
IGNORED — the dev/demo-posture family (the owner's standing
instruction).
