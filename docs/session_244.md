# Session 244 — P110: the contained-backend-stack reliability batch

**The task:** the standing template — refresh, review the core docs +
the session logs 241/242/243 + the P109 plan + the worklog, rebuild
the environment, audit with the repo skills, the mobile-nav check,
the full matrix, review the two 2026-12-06 audit reports against the
codebase, create + validate + execute a remediation plan (TDD), the
screenshots, the docs batch (the Docker deployment method the user's
mandate names), the worklog, the commit + the push.

**The finding (the sprint's own, reproduced live):** the schema
file's P107 upgrade block ALTERed `core.pdpa_breach_log` before the
table's CREATE (the P104 end-of-file convention) — a forward
reference. Tolerant loads masked it; the Docker initdb path aborts
(the official postgres entrypoint's `ON_ERROR_STOP` contract,
verified against the upstream source): **exit 3 at line 4516, 30 of
35 objects, the initdb chain dead, the restart loop then skipping
initdb — a silently-broken stack behind a "healthy" pg_isready.** The
static gates never caught it (no daemon in this sandbox class).

**The sprint (P110 — schema v1.2.18, TDD RED-first, 14 backend
tests):** A — the to_regclass guard + the LIVE ON_ERROR_STOP
fresh-boot gate; B — the fail-closed initdb (both databases' 35/117
verified; the completion marker); C — the marker-gated compose db
healthcheck (the temp-server race); D — the health check's env-driven
POSTGRES_TEST_DB pair; E — the orchestrator v2.6.0 (TTY-agnostic
exec, query, update, the extended drift probe, ensure-before-grep);
F — the standing gate + the four in-step pins + the corpus surfaces
(1846 → 1860, badge 2847 → 2861).

**The verification matrix:**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1860 ×2** (43.61s / 43.95s) |
| Web vitest | **920/920** (113 files, zero web changes) |
| e2e:full | **81/81** (4.8m, zero flakes — the fresh web server restart, the OOM doctrine) |
| Mobile-nav probe | **17/17 — the FIFTIETH consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | 13/13 |
| Corpus / Docker static | 4/4 / all green incl. the new p110 gate |
| DB schema | v1.2.18 header; end-state UNCHANGED (35/117) — the live ON_ERROR_STOP gate proves the fresh path |
| tsc / eslint / ruff / mypy / env sweep | 0 / 0 errors (1 pre-existing warning) / 0 / 680/823 / zero drift |

**The docs batch:** the P110 plan; the corpus manifest + the six
surfaces; the README/AGENTS/CLAUDE status heads + the Docker
alternative sections; the DEPLOYMENT revision preamble + the §13
ladder row + the fail-closed first-boot/TTY/query/update teachings;
the API guide 3.44.0 (the P110 addendum — deployment-surface only,
no API change); both posters (ds1: the P110 history line + the 1860
stat; qw4: the 2861/P110 counter + the 110-sprint counter + the
terminal's live count); the sandbox skill's §8 numbers + the two new
§9 rows (the forward-reference class + the TTY class); the root
.env.example's P110 re-verification entry.

**The honest limitation:** no Docker daemon exists in this sandbox —
the container-path claims are verified the strongest way available
here (the live PG-level ON_ERROR_STOP reproduction, the static gate
family, `bash -n` on every edited script); the full `up && seed &&
smoke` on a fresh volume stays registered for a daemon-equipped host.

**The forward register (P111 candidates):** the live Docker
build-and-boot proof on a daemon-equipped host · the PINT-SG official
artefact vendoring + the live AP round-trip · M-08 prescribed periods
/ F7 / F8 / IGDS · the broad-except narrowing batch · L-06 hermetic
posture · the PAD/doc-corpus archival refactor · the repo-wide query
budget · the P109 apportionment residuals · MFA · F-13.
