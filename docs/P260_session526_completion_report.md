# LedgerSG P260 — Session 526 Completion Report (2026-12-19)

**Status: COMPLETE — the full certification green.** backend pytest **4484/4484** (the first run's 2 failures — the E501 + the mypy +4, both my edit fallout — fixed; the second run's single TC003 in the new module fixed; the third run green) · vitest **1343/1343 (165 files)** · e2e **86/86** (the full retry; the first run's single bcrs fill-timeout did not reproduce — the sibling tests with the identical fill sequence passed in the same run) · tsc/eslint **0** · the tests mypy ratchet **3432** · the product ratchet **0/0** · ruff clean (the bare + lint-scripts gates) · badge **5913** · schema HOLDS v1.2.87 (a block relocation only) · census HOLDS 48/157. Committed & pushed to `main`.

## The wave (the P259 plan's REGISTERED follow-on, per [docs/REMEDIATION_PLAN_2026-12-19_P260.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P260.md))

The upstream pull was the owner's push of the session-524 log (docs-only). The wave: the apply-family scripts' adoption of `_extraction_guard`, executed family-wide.

**The survey (18 scripts classified):** the 8 marker-pair extractors are the insertion-class surface (p240, p241, p242, p243, p244, p245, p249, p251); the signature-slice family (p227 `_bodies`, p228) and the inline-SQL family (p229-p239, p253) are immune by construction. All eight marker-pair scripts now consult `guard_foreign_rungs` at their psql boundaries **before any database is touched** (p249 guards both its blocks).

**The adoption's RED row found THREE real insertion-class contaminations** (the P259 survey's short-lookahead classifier had mis-called them prose):
1. **p242's whole block** rode inside p241's span — re-fenced to the block's own trailing separator; p241's era-pinned 45/150 census re-aimed to the live 48/157 pair.
2. **The §P258 composite-FK block** (my own P258 wave's mid-block placement) rode inside p245's span — relocated to a standalone position after p245's closing notice+END; the at-most-one CHECK (P245's own register) returned to p245's span before its seed.
3. **p249's append_event companion carried 16,172 chars of foreign DDL** (the §20 breach-log/organisation riders — 29 statements) — its fence was "the next top-level CREATE", now the function's own closing `$$;`.

**The guard refinement:** the header regex is now LINE-ANCHORED — a real rung block opens at column 0; prose mentions of other rungs ride on INDENTED continuation lines (the P221/P223 whitelisting prose inside function bodies) and are legal schema-comment style. The un-anchored P259 shape false-refused every span whose bodies carry such mentions.

**The live proofs:** the re-fenced p241, the relocated p245, and the re-fenced p249 all re-apply green on both databases; the p243 regression holds; the rung ledger re-stamped `p260_insertion_class`. 3 test rows (`tests/security/test_extraction_guard_family_p260.py`).

## The standing register after

- **REGISTERED**: the NEXT z-mirror refresh (standing — Docker unavailable in the authoring sandbox).
- **IGNORED**: the dev/demo-posture family per the owner's standing instruction (the z_sandbox dev environment unchanged).
