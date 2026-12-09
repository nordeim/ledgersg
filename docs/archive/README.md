# docs/archive/ — the root-artefact archive (P159, audit 1's I-02)

**ARCHIVED SNAPSHOT — not live doctrine.** This directory holds the
~90 session reports, remediation plans, prior audit reports, historical
PAD/README drafts, and one-off analysis artefacts (`.md`, `.docx`, `.pdf`,
`.json`) that accumulated at the repo root across the project's first
~100 sprints. The 2026-12-09 independent code review (audit 1, finding
I-02) verified the class: "~100 session artefacts sit at the repo root …
Valuable history, but it buries the live contract."

**The policy (P159, 2026-12-11):**

- The **live contract** stays at the repo root: `README.md`, `AGENTS.md`
  (= the PAD), `Project_Architecture_Document.md` (the second PAD copy),
  `CLAUDE.md`, `CHANGELOG.md`, `API_CLI_Usage_Guide.md`,
  `AGENT_BRIEF.md`, `ACCOMPLISHMENTS.md`, `AGENT_BRIEF_UPDATE_PLAN.md`,
  `PDPA_RETENTION_MATRIX.md`, `TOKEN_THEFT_RUNBOOK.md`, `TESTING.md`,
  `HF_docker_config.md`, `worklog.md` (the live session log),
  `ledgersg_SKILL.md` (the loadable skill), plus the root's config files
  (`Makefile`, `requirements.txt`, `.env.example`, `.gitignore`, `LICENSE`,
  …) and the code directories (`apps/`, `docs/`, `scripts/`, `skills/`,
  `docker/`).
- Everything else a sprint produces — per-session reports, plans,
  validation summaries, superseded drafts — goes here (or, better, under
  `docs/` if still current), never to the root.
- The root census is **gated**:
  `tests/security/test_root_artefact_census_p159.py` fails the suite if
  a tracked non-contract file appears at the root. To add a new live root
  file, extend the gate's whitelist WITH a justification comment — the
  gate is the audit's own "repository hygiene" fix made structural.
- The archived files were moved with `git mv` — file history is
  preserved; links and blame follow the files here.

**Do not treat anything in this directory as current.** For the current
architecture read the PAD (`AGENTS.md` / `Project_Architecture_Document.md`);
for current status read `README.md` §Current Status + the corpus manifest
(`scripts/status_manifest.json`); for the deployment path read
`docs/DEPLOYMENT.md`.
