# Session 260 — P118: the claims-registry drift gate + the CHANGELOG seed

**The task:** the standing template — refresh (pulled `2f950bf9`:
P117 complete + the session-259 log), review the core docs + the
session logs + the P117 plan + the worklog, confirm the stack (the
workspace survived with its processes — the eighth consecutive
session), reproduce the baselines, audit with the repo skills, the
mobile-nav check, validate the audits' open register, create +
validate + execute the remediation plan (TDD), the screenshots, the
docs batch, the worklog, the commit + the push.

**The register (audit 2's M-06, re-validated leg by leg):** the
corpus has grown to ~1.64 MB + 598 docs/ files; the claims tables
carry zero proof links while their proof surfaces exist and are
green; the full archival stays the registered multi-sprint surface —
this sprint executed the two safe legs (the extend-the-gate +
CHANGELOG legs) and landed the precedence note lightweight.

**The sprint (P118, TDD RED-first, 9 pins):**
docs/CLAIMS_REGISTRY.md — the machine-checked claim→proof map (21
claim rows across BOTH README claims tables, every proof path a live
repo file, each row naming its gate) + the authoritative-sources
precedence preamble; CHANGELOG.md seeded P110→P118; the README
claims section links the registry; the 9-pin census gate. **The RED
run caught real drift live**: the second claims table (§IRAS 2026 —
the exact overlapping-tables competition the audit names) + a stale
schema path — both fixed before GREEN.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1961 ×2** (54.11s / 50.51s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** (the §7a lesson applied: the log truncated BEFORE the runs) |
| Mobile-nav probe | **17/17 — the 63rd consecutive verdict: NO TailwindCSS v4 bug** (the 62nd at baseline) |
| rls_smoke (`ledgersg_app`) | 13/13 |
| Corpus gate / Docker static + edited suites | 4/4 · 51/51 |
| DB schema | v1.2.19 unchanged (NO schema change this sprint) |
| tsc / ruff / mypy / env sweep | 0 / 0 (one F401 caught + fixed) / 690≤823 / zero drift |
| Screenshots | **1184-1191 pixel-verified** |

**The docs batch:** the P118 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P118.md`); the manifest + the six
surfaces (1961 / badge 2962); the README/AGENTS/CLAUDE heads + the
README row (v0.8.3) + the claims section's registry block; the
DEPLOYMENT revision preamble; the API guide 3.52.0 (a docs-truth
sprint — zero consumer-visible API change); both posters; the
sandbox skill's §8 numbers; the .env.example P118 re-verification
entry; the worklog entry above.

**The forward register (P119 candidates):** the live Docker
build-and-boot proof (daemon-equipped host) · the PINT-SG official
artefact vendoring + the live AP round-trip (R1-M-06) · **the M-06
corpus archival itself (the 223-report + 259-log restructure — the
landing surfaces now exist: the registry + the CHANGELOG)** · the
MFA/TOTP surface · IRAS API filing integration · F-13.
