# LedgerSG P258 — Session 522 Completion Report (2026-12-19)

**Status: COMPLETE — the full certification green.** backend pytest **4477/4477** · vitest **1343/1343 (165 files)** · e2e **86/86** · tsc/eslint **0** · the tests mypy ratchet **3432** · the product ratchet **0/0** · ruff clean (the bare gate) · badge **5906** · schema HOLDS v1.2.87 · census HOLDS 48/157. Committed & pushed to `main`.

## The wave (the P257 plan's REGISTERED families, per [docs/REMEDIATION_PLAN_2026-12-19_P258.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P258.md))

The upstream pull brought the owner's session-521 log + the VPS runbook family from a separate exploration — no new audits; the wave is the previous plan's REGISTERED follow-ons plus the runbook's own §11 doc-defect register (all 8 rows live-verified this session):

1. **The migration-runner assurance family (report 7's C1/H1)** — the P249 rung now applies the `audit.append_event` replacement (an upgraded DB's function gains the coverage whitelist member the audit's controlled experiment found missing); the rung-stamp ledger gains the **ordered-history gate** (an earlier-version stamp REFUSES — live-proven: 1.2.86 refused / 1.2.87 the documented idempotent re-stamp / 1.2.88 allowed; the numeric tuple comparison, never the lexical max); the rung's postcondition compares the routine's normalized definition BEFORE the stamp. 3 test rows.
2. **The DB-level settlement backstops (report 5's LSG21-H04 / report 2's composite-key ask)** — the three evidence columns become **org-scoped composite FKs** (`FOREIGN KEY (org_id, linked_*) REFERENCES parent(org_id, id)`; the parents carry `UNIQUE (org_id, id)`): an org-A payment can no longer back org-B's allocation at the direct-SQL boundary — the cross-tenant row refuses on the composite FK's own constraint name (live-proven), the same-org row lands. The census HOLDS 48/157; the rung ledger re-stamped `p258_composite_fk_backstop`. 3 test rows.
3. **The VPS doc-truth wave (the runbook §11's five stale rows)** — the canonical SKILL's end-state census corrected to 48/157 (the four P207-era sites era-marked, the history stays honest); the vitest file count 161 → 165; the framework-migrate wording clarified; the status header's P205-era commit line marked historical; the **A.15 wipe-and-redeploy appendix** landed (the recurring wipe is the canonical refresh path since P235 — A.13's in-place ladder is the superseded shape).

**The discipline highlights:** the `ADD CONSTRAINT IF NOT EXISTS` PostgreSQL-invalid shape was caught by the live psql run before the fresh-load gate (the DO-block idempotent pattern is the house form — recorded as a P258 rebuild-lesson); the schema-edit → re-stamp discipline (the p244 a3 ledger-hash test) held; the stamp gate's three arms were live-proven directly; the mobile-nav Tailwind v4 discipline live-verified at 375px again (`translate-x-0`, computed `translate: 0px`); 5 screenshots PIL-verified; the .env.example sweep zero-drift.

## The standing register after

- **REGISTERED**: the apply-family scripts' individual marker hardening (the p243 P244/P245-insertion fix — report 7's C1 deeper ask); the NEXT z-mirror refresh (standing — Docker unavailable in the authoring sandbox; the mirror must apply the composite-FK rung before the re-stamp).
- **IGNORED**: the dev/demo-posture family per the owner's standing instruction (the z_sandbox dev environment unchanged).
