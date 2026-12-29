# Session 659 — P327 (2026-12-29)

**The wave**: the audit-index discoverability closure (the register's own
21-report drift — the P286/G3 re-run contract executed after five landed
report batches) + the file-hook's duplicate-feedback residual (the two
in-dialog refusal codes that still toasted).

## The environment (the full-wipe rebuild)

The sandbox arrived fully wiped (no PG, no Redis, no venv, no
node_modules — only an older chromium-1200 cache). The rebuild walked the
dev-sandbox skill's own legs:

- PG 17 rootless via `docs/setup_pg_z.sh` (census verified 48/158 on
  both databases; the §3 grants + the full §15 re-POSTURE; the
  `ledgersg_app` password set BEFORE the first pytest run);
- Redis 7.2.5 from source (`docs/setup_leg_redis.sh`, PONG verified);
- the backend venv + the web node_modules + chromium-1208 (the legs ran
  as background tasks — the tool's own background mode, NOT bare
  nohup: the reaper kills the whole process group instantly on this
  sandbox class — the lesson recorded in the skill's §0);
- the `.env` files verbatim from `.env.example` (only `DB_HOST`
  127.0.0.1);
- the framework migrate + the daemonized backend + the substrate
  bootstrap + the daemonized web (login 200, web 307).

The two repo paths (`~/projects/draft-…/ledgersg` and
`/home/z/my-project/ledgersg`) materialized as ONE bind-mounted
directory — every canonical script worked with its documented
`/home/z/my-project` paths unchanged.

## The register (the eight requested audit reports)

All eight reports (`2026-12-28_{1..5}` + `2026-12-27_{1,2,4}`) re-read
in full; every category-(d) finding verified CLOSED at source:

- the five 2026-12-28 reports' rows — N-1 (the apportionment GL
  posting derived from the FILED Box 7), N-2 (the persisted compute-time
  snapshot + the re-sourced computed label), M-1 (the F7 supersession
  persistence), M-2 (the typed reversal result), M-3 (the org PATCH
  unknown-field 400), M-4 (the monthrange fixtures), M-5 (the Payment
  ORM PROTECT mirror), M-7 (the populated-upgrade chain), L-01 (the
  decimal-gate exponent branch), L-1 (the divergence remedy copy), L-2
  (the venv-portable ruff paths), L-3 (the residual acknowledgment),
  L-4 (the five-FK RESTRICT rung v1.2.106) — all closed at P324/P325;
  the P326 wave closed their container/web halves;
- the three 2026-12-27 reports' rows — the ORM PROTECT mirrors, the
  checkSession race, the portability trio, the parity drill battery —
  all closed by P318–P321;
- the standing rows unchanged: C-01/C-02/C-03/H-01 owner-side (the
  intentional dev/demo mirror posture — ignored BY DESIGN per the
  owner's instruction); H-02/H-03 registered for their own waves
  (tax-advice dependent); M-4/M-6 owner-side (GitHub settings); L-06
  the pillow watch (PyPI latest stays 13.0.0 — the fix STILL not
  shipped, re-verified live this session).

The baseline matrix measured GREEN on the untouched tree BEFORE any
wave edit: pytest **5383/0/0** · vitest **1459/1459 (178 files)** · tsc
0 · eslint 0 — the P326 manifest counts reproduced exactly (the
cleanest possible baseline evidence).

## A — the audit-index discoverability closure (MEDIUM)

`docs/AUDIT_INDEX.md` carried **66 reports · last re-pinned 2026-12-22
(P286)** while the docs/ tree holds **87** report files. Five batches
landed since the last re-pin (12-23 ×7 → P294–P297; 12-26 ×5 →
P306–P310; 12-27 ×4 → P311–P318; 12-28 ×5 → P319–P326) — **21
reports** the register silently missed, including the five 2026-12-28
reports that drove the P324/P325 remediations themselves.

Closed RED-first: the truth family `test_audit_index_truth_p327.py`
measured 3/3 RED on the stale index; the builder's PLAN_MAP gained the
four date families (each naming the consuming plan family per the
worklog's own records); the index regenerated 66 → 87; the family went
GREEN. A future batch landing without the re-run now fails the suite —
the register's own drift class is structurally impossible.

## B — the file-hook's duplicate-feedback residual (MEDIUM)

`useFileGSTReturn`'s `onError` skipped the two MFA codes (the
P175/P177 rows) but not the filing dialog's OWN typed refusal codes —
`residual_input_tax_unacknowledged` and `reviewer_filer_same`. On the
real round trip both TanStack callbacks fired: the generic "Filing
failed" toast ALONGSIDE the in-dialog alert. The dialog-level tests
mock the hook entirely (the mock's `mutate` captures the callsite
handler), so the duplicate was invisible to the family — the hook-level
rows were the missing pin.

Closed RED-first: the two vitest rows measured RED (the toast fired);
the two codes joined the skip list (the in-dialog surfaces ARE the
feedback); GREEN.

## The gates

- pytest **5386/0/0** (the first post-change run measured 5383+3 — the
  corpus-pin machinery detecting the manifest's P327 cells mid-edit:
  the p214 tail count, the p233 README exec block, the p207 sweep note;
  each fixed in-step; the definitive re-run green);
- vitest **1461/1461 (178 files)**;
- tsc **0** · eslint **0** · ruff ×3 **0** (one E501 my own PLAN_MAP
  edit introduced — fixed in-step);
- the mypy ratchets **0/0 + 3428/3428**;
- e2e **86/86** (5.8m — the **93rd consecutive mobile-nav
  no-Tailwind-v4-bug proof** riding inside; live-verified at both states
  this session through agent-browser: the open posture
  `transitionProperty: "transform, translate, visibility"` + identity
  + visible; the closed posture `translate: -100%` + `visibility:
  hidden`);
- the populated-upgrade drill **PARITY (exit 0)** live;
- the `.env.example` sweep **zero drift** (backend 47 ⊆ 48, web 1 ⊆ 2);
- `npm audit` **0**; `pip-audit` clean.

## The corpus re-pin

The manifest P327/session_659 — 5386/1461/86/6933. CHANGELOG 3.148.0;
the version cells 3.148.0 (AGENTS/PAD) + ledgersg_SKILL 2.101.0 +
CLAUDE 2.211.0 + the API guide 3.114.0's P327 addendum (no API-visible
change; the p207 window widened 84000 → 87000 — the P215 note at 84100,
the P214 note at 84943) + the poster's P327 family + every count
surface (README, AGENTS, CLAUDE, PAD, DEPLOYMENT, TESTING, the
dev-sandbox skill, the hostinger skill, the docker family) + the
AUDIT_INDEX itself (87 rows) + 4 P327 screenshots PIL-verified under
`docs/screenshots/`.

## The standing rows (unchanged)

z-mirror 镜像重建 owner-side; Django 6.1 the standing skip; C-01…
H-01 owner-side; H-02/H-03 registered for their own waves; M-6
owner-side; L-06 pillow (13.0.0 stays latest); the hooks-tier coverage
pin never lowered; L-5 rejected.
