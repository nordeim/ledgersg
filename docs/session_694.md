Starting the P344 wave: refreshing the workspace and centering on `session_691.md`/`session_692.md`.
`session_692.md` is the owner's log of the P343 session — no new reports (the register holds at 99), no new action items. P344 proceeds on the standing template, with the fresh audit focused on the P343 changes themselves. Checking the environment first.
The stack is fully up. The P344 audit's first target: any caller of the three membership seams beyond views and tests (a management command or service that P343's hardening would now break).
Only the members view calls the seams — the P343 hardening is complete. Second audit target: the compactor's phase-4 block relies on `connection` being imported by the journal phase earlier in the same function — a fragile cross-phase coupling.
`session_692.md` read — no action items. The stack is up, and the seam audit confirms only the view calls the membership services. Now the phase-4 coupling: `connection` is imported once inside the journal phase (line 413) and used by phase 4 (line 487+) — a latent cross-phase coupling. Hardening it defensively, then running the third harness (`audit-browser-probe.mjs` — never yet executed) against the local stack.
Now the third harness — `audit-browser-probe.mjs`, retained and target-configurable since P341 but never executed. Reviewing its checks and running it against the local stack.
The probe runs 8/8 PASS with zero page errors — but the API-response capture was empty. Checking what host the web app actually calls so the probe's capture window is honest.
The web app calls `localhost:8000`, not `127.0.0.1:8000` — I passed the wrong knob value. Adding the loopback-equivalence (both names are the same stack) and re-running.
The capture works, but with loopback equivalence it now also sweeps the web app's own static assets. Tightening the filter to API paths only.
The probe is now fully validated: 8/8 PASS, 36 clean API captures (the four `auth/me/` 401s are the expected pre-login/post-logout session probes). The harness trio is complete for the first time. Launching the standing validation loop: the full e2e run and the full backend suite in parallel.
While both run: the static gates and quick checks on the settled tree.
All static gates green. Drafting the P344 plan while the two suites run.
e2e: 90 passed / 4 skipped / 0 failed (exit 0). Now the reset loop while the backend suite finishes.
RESET OK — the loop closes again. Now both Python harnesses.
Harnesses match the registered baseline (zero-filing 20/20; live-API 42/44). Screenshots next.
Screenshots and mobile-nav evidence captured. Waiting for the backend suite.
Three failures are the expected poster pins. The fourth is the scripts-tree lint — my phase-4 edit likely tripped it. Checking.
My import landed mid-comment-block. Moving it after the complete comment.
All 40 green — the standing lint gate caught my own mid-wave edit, exactly as designed. Now the corpus re-pin (counts hold this wave; the wave labels move).
Corpus family green (246). Filling the plan figures, then the session log, worklog and docker notes.
The tree is exactly the intended set. Staging, secret-scanning, committing and pushing.
# P344 is committed and pushed — `2fc8f6b1` on `main` (remote verified)

**Verified** (observed on this stack, this session)

- **The harness trio is complete.** `audit-browser-probe.mjs` — the third of your three test scripts, retained and target-configurable since P341 but never before executed — ran against the local stack: **8/8 checks PASS, zero page errors**. The run exposed its own gap: the API-response capture window matched nothing on a loopback target (the web app calls `localhost:8000` while the knob was passed `127.0.0.1`). Fixed — loopback names are now treated as the same stack and the capture filters to `/api/` paths — giving 36 clean API captures; the four `GET /api/v1/auth/me/` 401s are the app's expected pre-login/post-logout session probes, now documented as the probe's baseline.
- **The fresh audit of the P343 changes:**
  - The membership seams' blast radius is view-only — a repo-wide sweep finds no other production caller, so the keyword-only `actor` hardening broke nothing.
  - The compactor's phase-4 trigger-disable block now owns its `connection` import (it had ridden the journal phase's local — an invisible cross-phase coupling). Behavior-neutral.
- **The standing loop:** e2e on the canonical book **90 passed / 4 skipped / 0 failed** (exit 0); the reset closed the loop — `RESET OK` back to canonical. Zero-filing 20/20; live-API 42/44 (the two InvoiceNow coverage rows, still your registered cohort ruling).
- **Backend suite:** 6073 collected, 6069 passed at run time. The 4 reds: three were the expected poster corpus pins (this commit's re-pin turns them green — the family re-ran 246 green), and the fourth was the scripts-lint gate catching **my own mid-wave import placement** — fixed in-commit, the gate family re-ran 40 green. The standing gate doing exactly its job.
- **Mobile navigation: works, no Tailwind CSS v4 bug** — `translate: 0px; visibility: visible`, scroll lock, Escape closes; 11 screenshots under `docs/screenshots/p344_*`.
- Gates: ruff ×2, mypy 0/0 and 3425/3425, atomic lint, env sweep, tsc, Docker statics + health-checker self-test — all green.

**Unchanged / registered**

- No new independent audit report landed (the register holds at 99; `session_692.md` was your log of the P343 session — read, no action items).
- Still open: the InvoiceNow cohort evaluator, the v1.2.110 rung family and the owner rulings, the z-mirror demo-account lock (no new feedback), a live Docker boot (no daemon here), and — by instruction — the z-mirror rebuild and Django 6.1.
- Corpus counts **hold** this wave (6073 / 1554 / 94 / badge 7721) — no new test rows: the probe is a harness and the import hardening is behavior-neutral.

The commit carries the plan, `docs/session_693.md`, the changelog (3.165.0), the version cells (AGENTS/PAD 3.165.0, ledgersg_SKILL 2.115.0, CLAUDE 2.226.0, API guide 3.130.0), the poster's wave labels, AUDIT_INDEX re-pinned to P344, and the doc updates (DEPLOYMENT, dev-sandbox skill, docker family, worklog).

Files:
- [REMEDIATION_PLAN_2027-01-01_P344.md](/home/z/projects/draft-26633945-91e2-44bd-b293-f151419d6d0e/download/REMEDIATION_PLAN_2027-01-01_P344.md)
- [p344_dashboard_mobile_390x844_nav_open.png](/home/z/projects/draft-26633945-91e2-44bd-b293-f151419d6d0e/download/p344_dashboard_mobile_390x844_nav_open.png)
