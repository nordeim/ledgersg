# REMEDIATION PLAN — P161 (2026-12-13, session 332)
## Audit-2's L-02 (the TOTP 90 s user copy) + L-05 (the seal re-seal debug log) + audit-1's I-02 second half (the docs/ historical sweep + the live-docs index) + the scripts/ lint register (the P61 remainder) + the dead-exports load-flake repair — the small-finishes sprint

| Item | Value |
|---|---|
| Input | The P160 plan's §6 forward register + the session-331 record (the owner's saved log of the completed P160 sprint, pushed and verified at `e8201a4e` + the owner's `431c92e4`) + audit reports 1/2 (2026-12-09) re-read at source on the tree at `431c92e4` + this session's fresh validation: the register sweep found **audit-2's M-04 CLOSED by P153** (`propose_f7_figures` at `return_service.py:1169-1245` + the routed `f7-proposal/` endpoint + the web `F7ProposalDialog` — the refusal-to-invent doctrine UNCHANGED, the proposal is a READ), **audit-2's H-02 medium-term checklist CLOSED by P151** (the transcribe→confirm→receipt dialog at `reports-client.tsx:786-812` + the declaration's SHA-256 receipt), and **audit-2's L-03 CLOSED by P134** (`common/audit_metrics.py` — the three process-local counters `total/failed/failed_critical`, wired at `audit_event_log.emit:125`, surfaced on `/api/v1/health/`'s additive `audit_emit` block; the "metric/alert on all emit failures" rider). The LIVE residuals validated at source this session: **L-02** (the login MFA step at `login/page.tsx:405-436` carries the input + placeholder but NO validity-window copy — the audit's "codes remain valid ~90 s to reduce support load"), **L-05** (`mfa_crypto.seal:72` — `if plaintext.startswith(_ENC_PREFIX): return plaintext` — the idempotent re-seal returns silently; the audit's "consider a debug-level log on re-seal"), **audit-1's I-02 second half** (P159 archived the ~90 ROOT artefacts to `docs/archive/` + the whitelist census gate; the `docs/` tree itself still carries **~229 pre-P100 historical reports** — `Current_Project_Status*.md`, `Comprehensive_Validation_Report*.md`, the 2026-11-24/12-03/12-05/12-06/12-07/12-08 audit pairs — with NO index telling an auditor which doc is CURRENT DOCTRINE; the audit's "docs-index with status (current/superseded) and archiving pre-P100 sprint notes"), and the **scripts/ lint register** (the P160 plan's "P61 register stands" — 61 ruff errors in the repo-root `scripts/` tree, outside the backend gate's `apps/backend` scope: 14×E501 + 11×S603 + 8×S105 + 6×E402 + 4×P102 + 4×I001 + the rest). **This session's own live find**: the vitest `dead-exports` gate (a whole-corpus AST walk, 12.3 s alone) TIMED OUT at the default 10 s under full-suite parallel load — a load-flake, not a code defect; the honest fix is the documented testTimeout allowance (the gate is long-running BY DESIGN) |
| Base | `431c92e4` (the owner's session-331 commit over the pushed-and-verified `e8201a4e`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking/testing/compilation; the refusal-to-invent doctrine; the audit's own fix text is the spec — "The login help text should state that codes remain valid ~90 s to reduce support load" (L-02), "consider a debug-level log on re-seal" (L-05), "Recommend a docs-index with status (current/superseded) and archiving pre-P100 sprint notes" (I-02). The scripts/ register: fix the MECHANICAL classes only (E501 re-wraps, I001 import sorts, P102 f-string prefixes, S603 subprocess-checks, S105/S106 where they are literal-by-design with the registered allowance), never a rewrite. The dead-exports repair: raise the ONE gate's timeout to a number that documents its own design cost (30 s), never restructure the gate |
| Standing gate at base | pytest **2923** (re-run this session, first run clean) · vitest **1072/1072** (re-run this session: the FIRST run flaked the dead-exports gate on the 10 s default — 1 failed | 1071 passed; the clean re-run confirms the corpus; Leg E makes the flake structurally impossible) · tsc 0 · eslint 0 · ruff 0 (the bare backend gate) · mypy ratchet **486 normalized classes** (the §8a-quater basis: `mypy apps --cache-dir=/dev/null --no-incremental | grep ': error:' | sed 's/:[0-9]*:/:/' | sort -u | wc -l` — reproduced EXACTLY this session after two wrong-scope/shape probes; the measure's own trap: the scope is `apps` alone, and the sed must strip `:N:` not `:N:N:`) · mobile-nav **17/17 (verdict #122: NO TailwindCSS v4 bug)** |

---

## 0. The validation ledger (this session's source-verified status — the register re-validated at `431c92e4`)

Every audit item, both reports, swept against the remediation-plan corpus
(this session, grep-verified per row):

- **Audit 1 (2026-12-09):** H-01 (P145) · H-02 (P145, the review-gate
  family) · H-03 (P135 envelope + P145 disclosure + P152 attestation) ·
  H-04 (P143, the counter-0 pre-check) · F-01…F-07 (P144-P148) ·
  M-01…M-12 (P145-P157) · L-01 (P145) · L-02→L-04 (P146-P147) · L-05
  (P160 Leg C) · L-06 (P131, the historical bands) · L-07 (P158) ·
  L-08 (P158) · L-09 (P159) · L-10 (P159) · I-01 (P159) · **I-02 — the
  FIRST half closed by P159 (the root archive + the census gate); the
  SECOND half (the docs/ tree) is THIS sprint's Leg C** · I-03 (P135).
- **Audit 2 (2026-12-09):** H-01 (P150) · H-02 (P145 disclosure + P151
  checklist + the P154 ADR) · H-03 (P152, the DNC attestation) ·
  M-01 (P153, 128-bit codes) · M-02 (P151) · M-03 (P154) ·
  **M-04 (P153 — `propose_f7_figures`, verified this session)** ·
  M-05 (P152) · M-06 (P153, the W097 boot gauge) · M-07 (P155) ·
  L-01 (documented-acceptable, the P100 doctrine) · **L-02 — THIS
  sprint (Leg A)** · **L-03 (P134, the audit_metrics registry — verified
  this session at `common/audit_metrics.py` + `config/urls.py:84`)** ·
  L-04 (P159, the E099 boot gate) · **L-05 — THIS sprint (Leg B)** ·
  I-01 (the corpus gate itself) · I-02 (P159's root half; the docs/
  half rides Leg C) · I-03 (P135) · I-04/I-05 (P160).

**The P160 forward register, re-read:** items 1 (the claim function —
executed IN P160), 3 (the checklist UI — P151), 4 (the F7 assisted
draft — P153) are CLOSED; item 2 (the OVR catalogue row) stays a
REGISTERED product decision (not a bug); item 5 (the scripts/ E501
remainder) is THIS sprint's Leg D.

## 1. Leg A — audit-2's L-02: the TOTP validity-window user copy

**RED** — `apps/web/src/app/(auth)/login/__tests__/totp-validity-copy.p161.test.tsx`:
- the MFA step renders a help line naming the ~90 s window (the
  audit's own text: codes remain valid ~90 s — the ±1-step window
  means each 30 s step's code is accepted through the NEXT step's
  first half; "valid for about 90 seconds after it appears" is the
  user-honest sentence);
- the copy rides the EXISTING step (no new component, no layout
  change — a `<p className="text-xs…">` under the input);
- the recovery-code fallback line mentions the single-use semantics
  (the existing placeholder already says "or a recovery code"; the
  copy adds "each usable once" — the P140 contract's user-side).

**GREEN** — the one `<p>` under the MFA input
(`login/page.tsx:434-436`, after the `</div>` closing the relative
wrapper), the copy pinned by the test. NO backend change (the ±1-step
window itself is the P136-tested domain rule; this leg is user copy).

## 2. Leg B — audit-2's L-05: the seal re-seal debug log

**RED** — `apps/backend/tests/core/test_mfa_crypto_reseal_log_p161.py`:
- `seal()` on an ALREADY-SEALED value (the `enc:` prefix) emits a
  DEBUG-level log record (the logger name `common.mfa_crypto`, the
  message naming the re-seal class) and STILL returns the input
  verbatim (the idempotence contract UNCHANGED — L-05's own "convenient"
  is kept; the log is the observable);
- `seal()` on a PLAINTEXT value emits NO debug record (the log fires
  ONLY on the re-seal class — no log spam on the normal path);
- `unseal()` is untouched (the audit names `seal()` only);
- the `caplog` fixture asserts the record (the pytest idiom).

**GREEN** — `mfa_crypto.py:71-72`: a module logger +
`logger.debug("seal(): re-seal of an already-sealed value (the caller
may be double-saving — the idempotent return is intentional)")` on the
`startswith(_ENC_PREFIX)` branch. Two lines + the logger; the return
is untouched.

## 3. Leg C — audit-1's I-02 second half: the docs/ historical sweep + the live index

The P159 archive closed the ROOT half (the ~90 root artefacts →
`docs/archive/` + the whitelist census gate). The `docs/` tree itself
still buries the live contract: 737 `.md` files of which ~229 are
pre-P100 historical reports (`Current_Project_Status*.md`,
`Comprehensive_Validation_Report*.md`, `*_TEST_REPORT.md`,
`GAP_*_COMPLETE.md`, the superseded 2026-11-24→12-08 audit pairs)
with nothing telling an auditor which doc is CURRENT.

**RED** — `apps/backend/tests/security/test_docs_index_p161.py`:
- `docs/README.md` EXISTS and carries the index table: one row per
  LIVE-CONTRACT doc (the contract set: DEPLOYMENT, the sandbox skill,
  the API guide, the PAD [both copies live at ROOT per the
  two-copies doctrine], CLAIMS_REGISTRY, the Tailwind-V4 report, the
  ADR-P154, the test reports' successors…), each with a one-line
  status (CURRENT);
- the index names `docs/archive/` as the superseded home + links the
  P159 policy README;
- the HISTORICAL class count: after the sweep, `docs/*.md` carries
  ONLY the live contract set + the session/plan/audit records the
  corpus doctrine keeps (the ~30 post-P100 `session_*.md`,
  `REMEDIATION_PLAN_*.md`, the 2026-12-09 audit pair — the LIVE
  register inputs); the pre-P100 historical class
  (`Current_Project_Status*`, `Comprehensive_Validation_Report*`,
  `*_TEST_REPORT`, `GAP_*`, `Code_Review_Audit_2026-11-24*`,
  `AUDIT_REPORT_LEDGERSG_2026-12-03*`,
  `Independent_Code_Review_Audit_Report_2026-12-05..08*`, …) is
  MOVED to `docs/archive/` (the same `git mv` history-preserving
  convention P159 used for the root);
- the census row: a NEW file matching the historical class at
  `docs/*.md` FAILS the gate (the archive-or-justify remedy, the P159
  gate's own shape).

**GREEN** — the `git mv` sweep (one scripted pass, the exact filename
classes listed in the test), then `docs/README.md` (the index table,
hand-written — the one-per-live-doc rows, not a generated dump). The
live session/plan/audit records STAY (the corpus doctrine reads them
as the sprint history; the index's session section names the
convention: `session_<N>.md` and `REMEDIATION_PLAN_<date>_P<N>.md`
are appended per sprint, never indexed one-by-one).

## 4. Leg D — the scripts/ lint register (the P61 remainder)

The repo-root `scripts/` tree sits OUTSIDE the backend gate's scope
(`ruff check .` runs at `apps/backend`; the root tree was never
gated). The 61 errors, by class: 14×E501, 11×S603, 8×S105, 6×E402,
4×P102, 4×I001, 14 others. The honest repair is NOT a rewrite of 40
operational scripts mid-sprint — it is the MECHANICAL classes + the
REGISTERED gate:

**RED** — `apps/backend/tests/security/test_scripts_tree_lint_p161.py`:
- the repo-root scripts/ tree passes `ruff check scripts/` with the
  P161 config: a `pyproject.toml` `[tool.ruff.lint.per-file-ignores]`
  entry (or a root ruff config section) scoping the BY-DESIGN classes
  (S105/S106: the scripts carry literal probe tokens/test paths —
  the P32-M2 test-tree precedent; S603: the scripts RUN git/psql by
  design; E402: the sys.path bootstrap lines) and the E501/I001/P102
  classes FIXED mechanically (re-wraps, import sorts, f-string
  prefixes);
- the gate runs from the REPO ROOT (the tree it measures) with the
  same `--no-header --statistics` shape the honesty gate uses.

**GREEN** — the mechanical fixes (a scripted E501 re-wrap pass with
manual review of each wrap; `ruff --fix` for I001/P102 where safe) +
the scoped per-file-ignores + the standing gate. The `scripts/p160_*`,
`p159_*`, `status_manifest`, `mypy_ratchet`, `env_example_sweep`
operational set is touched ONLY where a wrap/sort is mechanical.

## 5. Leg E — the dead-exports load-flake repair (this session's live find)

**The find:** the vitest `dead-exports` gate (a whole-corpus AST walk
over every `src/` module — 12.3 s standalone) TIMED OUT at vitest's
default 10 s under full-suite parallel load (137 files, 16 workers).
The suite re-ran clean — but a gate that flakes under its own
corpus's load is a gate nobody trusts.

**RED** — the test itself asserts its OWN timeout contract: the
`it(..., 30000)` allowance on the ONE long-running gate (the vitest
`testTimeout` argument), with the comment naming the design cost (the
whole-corpus walk) and the observed load shape (12.3 s standalone;
>10 s under 16-worker contention). The RED is the failure the
baseline already produced: without the allowance, the gate fails
under load — reproducible at a worker count that contends.

**GREEN** — the one-line `it(..., 30000)` + the design-cost comment.
NO restructuring, no worker-count change, no silent skip.

## 6. Forward (registered, not executed)

1. **The OVR scheme catalogue decision** (the P160 register's
   standing row — a product decision, not a bug).
2. **The myTax API ADR's next phase** (the P154 ADR stands; any
   integration sprint is a product call).
3. **The remaining mypy shrink** (486 → lower; the ratchet allows
   shrink-only — a candidate for a dedicated typing sprint).
4. **The vitest worker-count tuning** (if load-flakes recur on OTHER
   gates after Leg E's targeted fix, a global `maxWorkers` or
   `fileParallelism` tune is the next step — never silent).

## 7. The verification matrix (the sprint's standing gate)

pytest **2923 + the new suites** (Leg B's re-seal suite + Leg C's
docs-index gate + Leg D's scripts-lint gate — first full run clean) ·
vitest **1072/1072 + Leg A's copy row + Leg E's timeout assertion**
(1074) · tsc 0 · eslint 0 · **ruff 0 under BOTH invocations** (the
backend bare gate + the NEW scripts-tree gate) · mypy ratchet
**486 normalized classes HELD** (zero new classes; the §8a-quater
measure: `apps`-scope, sed `:N:`-strip, sort -u) · e2e:full **86/86** ·
rls_smoke 13/13 · the corpus gate 8/8 (the manifest + badge bumped
in-step) · mobile-nav 17/17 (verdict #123) · translate PASS · env
sweep zero drift · the Docker batch gates PASS (the sprint touches NO
Docker file) · the fresh-load honest (schema v1.2.44 UNCHANGED — NO
schema rung this sprint; the census stays 39/129/34) · the
dead-exports gate green under BOTH load shapes (standalone + the full
suite).
