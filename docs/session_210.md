# Session 210 — the P95 sprint log

**The brief:** the standing sprint template + the 2026-12-05
independent audit reports (findings A01–A21 + I01–I03 and H-01…H-03 /
M-01…M-08 / L-01…L-05), each finding re-validated against the live tree
before the plan; the Docker least-privilege improvement brief over the
contained backend stack; the mobile-navigation standing check.

**The environment (the FULL-WIPE rebuild):** the sandbox came back
bare — PG 17 re-installed rootless via `docs/setup_pg_z.sh`, Redis
7.2.5 rebuilt from source, the venv + node_modules + chromium-1208
reinstalled, both databases re-created and loaded from
`database_schema.sql` (31 tables / 103 policies), both dev servers up,
the canonical demo substrate bootstrapped. Every P94 baseline number
reproduced BEFORE any change: pytest **1423 ×2** · vitest **845/845
(101 files)** · tsc 0 · eslint 0/0 · ruff 0 · mypy 596/823 · mobile-nav
**17/17** + translate PASS · the env sweep zero drift.

**The audit validation:** A01–A08, A12, A19, L-01/L-02, M-01 CONFIRMED
read in code; H-03's bounds REFUTED (the 5 MB cap + the 10,000-row
ceiling already exist — P16/P19); the NEW finding: the schema's §15c
deliberately omitted the `django_celery_beat` tables while the P94
compose added the beat service with the pinned DatabaseScheduler — the
beat container crash-loops on a fresh volume.

**The plan:** `docs/REMEDIATION_PLAN_2026-12-05_P95.md` — validated
against the tree before execution; TDD RED-first (**43 RED** → GREEN).

**The execution (T1–T9):** schema **v1.2.6** (the beat tables rendered
from the pinned package's own migrations; the three tenant-root
NULL-context SELECT policies replaced with membership/org-context
policies [A04]; the full journal-header immutability + the
reversal-pair transition contract [A08 — the `reversal_of` linkage,
never written before, now is]; `gst_dereg_date` [A12]); the middleware
sets `app.current_user_id` early (before the membership verification,
on every authenticated request); the F5 query aggregates the SGD base
columns with the RC Box-1/Box-6 contract (A01/A02); the PINT-SG
identity (ProfileID + the Singapore tax categories + the fail-closed
unknown-code path + Decimal rates, A03/A19); the superuser boot guard
(`check_runtime_db_role`, A05's code half); the 6-dp `rate()` helper +
the FX PDF presentation (A07/A06); the assert → the typed exception
(A19). The Docker least-privilege stack: the compose serves as
`ledgersg_app`, loopback-only 5432/6379, authenticated Redis,
env-driven DEBUG/SECRET_KEY, digest-pinned images,
`docker-initdb/03-app-role.sh`, the orchestrator v2.2.0 (the
`.docker.env` minter), the P95 gate (6 tests) + the P93/P94 living
contracts moved. The corpus manifest: backend **1423 → 1467**, badge
**2331 → 2375**.

**The gate (POST-change):** pytest **1467P/0F/0S** · vitest 845/845 ·
tsc 0 · eslint 0/0 · ruff 0 · mypy 596/823 · mobile-nav **17/17** +
translate (the THIRTY-SECOND consecutive sprint, no TailwindCSS v4 bug)
· the corpus gate · the P95/P94/P93 stack gates · the schema-doc gate ·
the health check `--self-test` PASS (daemonless exit 2) · 8 screenshots
(784-791) pixel-verified.

**The push:** the full change set committed to `main` and pushed via
the SSH wrapper per the repo's own skill — no new branch.

**The P96 register (handed forward):** the RC GL postings, the
historical `resolve_rate(code, date)` seam (A10/H-01), F5 Boxes
9–12/15/16–21, AP-secret encryption + the SSRF allow-list (A15/H-02),
the audit-trail breadth (A13), account security (A14), the exact
balance + the FX rounding line (A17), number allocation (A18), CSP
enforcement (A20), the CSV-dedupe remainder, M-01…M-08, L-02/L-04/L-05,
the SECURITY DEFINER read functions (the tenth sweep), the F-13 third
rail, and the live Docker build-and-boot proof on a daemon-equipped
host.
