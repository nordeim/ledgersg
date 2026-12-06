# Session 233 — the P106 sprint (the GL-truth + Peppol-identity + audit-diff + cloud-completion batch)

The re-entry: the workspace had been RESET (a full wipe — the clone,
PG, Redis, the venv and node_modules were all taken). The clone
rebuilt from the remote at `26d90123` — the P105 docs batch plus the
TWO new independent audit reports (`docs/
Independent_Code_Review_Audit_Report_2026-12-06_1.md` and `_2.md`,
committed after the P105 push). The environment rebuilt through the
sandbox skill's own documented path (PG 17 via `docs/setup_pg_z.sh`,
Redis 7.2.5 from source, the venv, node_modules + chromium-1208, both
dev servers daemonised, the substrate bootstrapped). The baselines
reproduced BEFORE any change: pytest **1703 + 1 failed ×2** — the
single failure traced to the session's own find **F-0**: `.env.example`
documents `RATELIMIT_IP_META_KEY` as "UNSET (the default — blank)" and
ships the blank line, but python-decouple resolves the blank to `""` —
so a fresh `.env` built through the skill's own sed path trips the
P101 default-keying gate. The fix at the source (`config(...) or
None`) rides this sprint; the existing failing test WAS the RED pin.
vitest **905/905**.

The register validated finding-by-finding BEFORE the plan (the audits'
claims re-checked against the code, with the refutations):
- R1-H-01/H-02 (the GL↔F5 posting divergence — RC purchases credit AP
  with the self-assessed GST and post nothing to GST Output; blocked
  input GST capitalises into the 1600 asset): CONFIRMED by code read
  (the audit Verified them by execution).
- R1-M-01 (Box 13 includes RC purchases): CONFIRMED.
- R1-M-05 (the Peppol identity pair — the precedence discard + the
  unprefixed 0195 form): CONFIRMED both; the `0195:SGUEN<UEN>` format
  independently re-verified against Peppol Directory/SAP guides.
- R2-H-05 (the audit changed_fields NULL class): CONFIRMED, with the
  ROOT CAUSE traced this session — the SQL trigger always computed the
  diff; the NULL rows come from `audit.append_event` itself (the
  INSERT omits the column; the column has no default).
- R2-H-03 (no production superuser guard): REFUTED — the P95/A05 boot
  guard `ledgersg.E095` exists at production.py:189-229.
- R2-M-04 (the PDPA erase-block): REFUTED — the P102 test
  `test_erase_redacts_pii_and_keeps_the_floor` pins the floor; the
  anonymise-in-place design IS the audit's own recommended alternative.
- R2-L-01 (the thin .env.example): REFUTED — the sweep proves the
  backend template covers every config() read.
- R1-M-02/M-03/M-04/M-07/M-08, L-05/L-06: confirmed-open, REGISTERED
  FORWARD (the plan's §3), with the README known-limitations section
  carrying the honest disclosure.

The plan: `docs/REMEDIATION_PLAN_2026-12-06_P106.md` (the standing
naming convention; validated against the codebase before execution).

The RED batch: six new test files, **27 RED captured** (the GL↔F5
invariants 10 RED + 4 pre-green boundary pins; the Peppol identity 3;
the audit diff 4; the hardening set 4; the rotation soak 1; the Docker
cloud gates 5) + the two updated Docker gates (p93's bind-form, p98's
env-driven seed span) RED against the current code.

The GREEN sequence: the journal posting split (A — RC both-sides +
AP-net + the claimability split, through select_related); the Box 13
fix (A2 — the P95 test's pin corrected in-step, the old pin encoded
the defect); the Peppol derivation + the generator ProfileID pin (B);
the schema v1.2.14 batch (C — append_event computes the diff, the
P106c idempotent block sets DEFAULT '{}' NOT NULL, the §13 ladder +
changelog + version-pin test + both live DBs re-applied — the
whole-file reload IS a full wipe, the substrate re-bootstrapped); the
hardening set (D — CSP caps, the bodyless 204, the PDF heading map,
the exact-balance serializer, the rotation soak, the F-0 `or None`);
the Docker cloud pair (E — the bind knob, the LEDGERSG_API_URL seam,
the in-container least-privilege probe, the 117-policy pin, the
initdb echo, the orchestrator v2.5.0).

The sprint's own honest findings, fixed in-sprint: F-0 (the blank-key
env coupling — the baseline failure, root-caused to the decouple/blank
contract and fixed at the source); the full-suite logger-orphaning
class hit the CSP log-capture test (the P103 precedent applied — the
fresh-logger capture through the module attribute); the P95 F5 test's
Box 13 pin carried the defect (corrected with the M-01 fix); the
P102-P105 screenshot scripts carried a pre-existing E501/I001 residue
at HEAD behind the Makefile's PATH-dependent invocation (closed in
passing — lint-scripts now 0).

The closing gate: backend **1748 ×2** (45s + 46s) · vitest **905/905**
· tsc 0 · eslint 0/0 · ruff 0 tree-wide · lint-mechanical 0 ·
lint-scripts 0 · format-check 0 · mypy ratchet **673/823** (the ratchet
SHRANK) · pip-audit 0 + npm audit 0 · **e2e:full 74/74** · mobile-nav
+ translate + the agent-browser live walk — the FORTY-FOURTH
consecutive TailwindCSS-v4 verdict (the standalone `translate`
property + `transition-property: transform, translate, visibility`
probed live on the open AND closed drawer at 375px; the nav link
click auto-closes) · rls_smoke 13/13 as ledgersg_app · the corpus gate
4/4 (**1748 · 905 · 74 · badge 2727**) · the env sweep zero drift ·
the Docker gates 35/35 (static — no daemon in this sandbox; the live
build proof re-registered) · the schema gates (v1.2.14 — 35/117
UNCHANGED) · the screenshots 898+ pixel-verified (the money shots: the
trial-balance/GST-F5 reconciliation surfaces + the standing
dashboard/banking/mobile-nav set).

The docs batch: the plan + this log; the README P106 milestone + the
Current-Status rows (Backend 1748, Database v1.2.14) + the
security-table stale rows corrected (the CSP report-only and Argon2
rows contradicted production.py since P97/P72) + the NEW
"Known limitations (GST scenarios not yet modelled)" compliance
subsection (the audits' honest-disclosure ask) + the InvoiceNow row
re-scoped to "XML generation + subset validation" (M-06/R2-H-02); the
AGENTS/CLAUDE heads (CLAUDE 2.103.0); the corpus manifest + the six
status surfaces; the DEPLOYMENT revision preamble (the P106 fresh-host
re-verification story) + the §4 counts + the §7 expected output + the
§13 ladder row + the Docker cloud path; the API guide 3.40.0 + the
P106 addendum (the posting contract with the worked Dr/Cr examples,
the SGUEN identity, the audit-diff contract, the bodyless 204, the
cloud pair); both posters (ds1: the P106 history line + the 1748
stat; qw4: the 2727/P106 counter + the 106-sprint counter + the
terminal's live count); the sandbox skill's §8 readiness numbers
post-P106 + the F-0 troubleshooting row; the root `.env.example` P106
re-verification + the two Docker knobs documented in the index.

The register forward: M-02 apportionment (R1), M-03 TX-E semantics
(R1), M-04 time-of-supply + the manual-box cross-validation
(R1+R2-H-01), M-07 the breach notification clock (R1 — its own schema
+ beat + surface batch), M-8 F7/F8/IGDS (R1), the official PINT-SG
artefact vendoring + the live AP sandbox round-trip (R1-M-06/R2-H-02),
the posted-header freeze (R2-H-04 part 2), the number-allocation
unique backstop (R2-M-02), the broad-except/print hygiene batch
(R2-M-01), the date-line sweep (R2-M-05), L-06 the hermetic-suite
posture (R1), the doc-corpus archival refactor (R1-L-05/R2-M-06), the
repo-wide query budget (R2-L-02), MFA (long-term), the live Docker
build proof (no daemon in this sandbox — re-registered), F-13, the
audit-log export/digest surface, the breach-log e2e spec.
