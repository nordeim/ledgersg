# Session 270 — P128: the HALF_UP line-rounding alignment (audit 1's F-02/F-07)

**The task:** the standing template — re-clone (the workspace was
FULL-WIPE — the seventeenth session), review the core docs + the
session logs + the P127 plan + the worklog, re-validate the two NEW
independent audits (`Independent_Code_Review_Audit_Report_2026-12-08_1.md`
+ `_2.md`, committed `b8e097fc`, auditing HEAD `314620ed` = the P127
tree) against the codebase, write + execute the P128 plan (TDD
RED-first), the screenshots, the docs batch, the commit + the push.

**The baselines (reproduced on the fresh-wipe rebuild before any
change):** backend **2092** (run 1, 58.81s) · vitest **924/924** ·
tsc 0 · eslint **0 errors / 1 warning** (the F-11 warning, exactly as
audit 1 measured it) · mobile-nav **17/17 — the EIGHTY-SECOND
consecutive verdict: NO TailwindCSS v4 bug** · mypy 684≤823 · env
sweep zero drift. The full-wipe rebuild walked the sandbox skill
end-to-end (rootless PostgreSQL 17 via setup_pg_z.sh, both databases +
the 35/117 schema pair, Redis 7.2.5 from source, the venv, npm + the
chromium re-download — the cached build was one version stale, the
§0 convention #8 trap avoided), both dev servers via daemonize.py,
the canonical substrate + the compactor.

**The sprint (TDD RED-first, +7 backend tests → 2099; +6 web tests →
930; NO schema change — v1.2.26 holds):** audit 1's F-02 — "Server
line rounding is banker's rounding (HALF_EVEN), the client and GST
engine use HALF_UP … A 1-cent difference between the preview the user
approves and the persisted tax invoice, plus a statutory base
(`line_amount`, hence GST and F5 Box 1/6) that depends on a rounding
mode the rest of the system doesn't use." The remedy:

- **The backend leg** — `DocumentService.add_line`'s three bare
  `.quantize()` sites (the 4dp discount, the 2dp line amount, the 2dp
  total) are explicitly `ROUND_HALF_UP`: the ambient context's default
  was HALF_EVEN, so an exact-half amount with an even kept digit (the
  audit's own probe: 3 × 33.335 = 100.005) persisted `line_amount`
  **100.00** while `money()`, `calculate_line_gst` and the client
  preview all said **100.01**.
- **The client leg** — the web `gst-engine.ts` mirrors the server's
  exact arithmetic (discount 4dp HALF_UP → line 2dp HALF_UP → GST 2dp
  on that base): the preview the user approves IS the persisted tax
  invoice, to the cent, at every boundary.
- **The shared boundary table** — ONE table executed by BOTH suites
  (`tests/invariants/test_half_up_line_rounding_p128.py` + the
  engine's vitest block, row-for-row): the audit's discriminating rows
  and the both-modes pins — the table-driven evidence the audit itself
  prescribed.
- **RED → GREEN:** backend RED 4 failed (the audit's exact evidence
  reproduced live) → GREEN 7/7; web RED 7 failed → GREEN 63/63; full
  suites after: pytest **2099** ×2 · vitest **930/930**.
- **The trivial lows riding the sprint** — F-10 (`money()`/
  `display_money()` drop the `float` their bodies reject — the mypy
  ratchet re-measured, 684 unchanged) · F-11 (the tree's single
  eslint warning, the unused `expect` in `e2e/pdpa.spec.ts`, removed —
  the PAD's "ESLint 0 errors / 0 warnings" register row is true
  again).

**The Docker-stack repair:** the static review of the four
deployment files (docker-compose.yml · docker-initdb/02-test-db.sh ·
backend_api_service_docker.sh · tests/check_docker_health.py) found
the P93-P122 posture intact and ONE real defect: all six orchestrator
colour constants carried ONLY the ESC escape text with no styling
sequence (RED='\\033' instead of RED='\\033[0;31m') — every log line
rendered escape junk on a daemon host. Restored verbatim
(byte-verified via od), the orchestrator bumped 2.7.0 → 2.8.0 with
the in-step p110 gate pin update. The live lesson: the six colour
bytes were applied through a file-based patch script after the shell
transport mangled two earlier inline attempts — the `[m`-class
truncation, the sandbox skill's own §9 documented trap, re-confirmed
live this session.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **2099 ×2** (53.44s + 54.94s; 2092 + 7 new) |
| Web vitest / tsc / eslint | **930/930** (+6) / 0 / **0 errors, 0 warnings** (the F-11 closure) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** |
| Mobile-nav probe | **17/17 — the 83rd consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus gate / Docker static gates / doc-truth gates | green (badge **3110**) / green (p110's 14/14 with the 2.8.0 pin) / green |
| ruff / mypy | **0 tree-wide** / 684≤823 (unchanged, post-F-10) |
| DB schema | **v1.2.26 (unchanged — the app-level fix)** |
| Env sweep | zero drift (no new variables) |
| Screenshots | **1264-1271 — all pixel-verified** (the remediated backend restarted first) |

**The docs batch:** the P128 plan
(`docs/REMEDIATION_PLAN_2026-12-08_P128.md` — its §0 validation
ledger re-validates BOTH audits finding-by-finding at the P127 tree,
its §4 register carries the prioritized forward queue); CHANGELOG.md;
the manifest + the corpus surfaces (the README badge/suites/Backend
Suite row; audit 1's I-01 — the Component-status Backend row's stale
**2069** cell the corpus gate does NOT pin — re-bumped to 2099; the
CLAUDE Frontend row; the PAD Test Coverage row; DEPLOYMENT's
expected-count; the sandbox skill's §8 numbers); the AGENTS/CLAUDE
heads (CLAUDE 2.125.0); DEPLOYMENT (the P128 revision preamble; the
from-clone step-by-step guide re-verified against this session's own
fresh-host walk); the API guide 3.62.0 (the line-calc HALF_UP
semantics — no envelope change; the boundary-class value delta
documented); both posters (2099/930/3110); the Docker orchestrator
2.8.0 note in README/AGENTS/CLAUDE; the worklog entry + this log.

**The forward register (P129 candidates):** audit 2's H-01 code half
(the Peppol ProfileID reconcile — the live sandbox `DELIVERED` receipt
needs a daemon/network-equipped host) + audit 1's F-03 (the
tax-invoice completeness gate > S$1,000) · F-04 (the PDPA hard-erase
payments pre-check + typed 409) · F-01 (the tax-point filed-period
typed warning) · F-06 (the historical rate bands — schema v1.2.27
rung) · audit-2 M-04 (the proxy fail-closed boot check) · M-03 (the
override alert seam) · M-01's ladder · F-05 (the request-transaction
I/O deferral) · F-08 (CI permissions + SHA pins) · I-01's remainder ·
the dev host-split cookie alignment · H-02 MFA/TOTP (the long-term
register) · the live Docker build proof · the live InvoiceNow AP
round-trip · IRAS API filing.
