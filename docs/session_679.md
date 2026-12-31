# Session 679 — P337: the baseline-truth wave (2026-12-31)

**Plan:** `docs/REMEDIATION_PLAN_2026-12-31_P337.md`. **Baseline:** `main` @ `22c62fd7`.

## What was done (test-first; each fix mutation-checked)
- **The P336 residue.** The seven (in fact nine) documentation count pins are green with no test loosened. The complete backend suite ran to the end for the first time since P336: 5960 passed, 2 failed (9:58); both were fixed and re-verified individually.
- **Mobile navigation (the owner's concern).** It works and there is no Tailwind CSS v4 bug: Playwright mobile-nav 19/19, and a live probe at 320/375/390/412/767/768/1280/1440 passes visibility, clipping, backdrop, focus-in, link tap targets, scrolling, Escape, and horizontal overflow. Eight screenshots: `docs/screenshots/p337_*`. The "17/17 standalone audit script" older docs cite never existed as a script; it was the Playwright project.
- **A fresh audit of the P336 code.** Backend: no Critical/High, 7 Low, 6 Informational. Web/Docker: 2 Medium, 3 Low, 3 Informational.
- **Fixed (backend):** a logout sent with another lineage's refresh token now also fences the caller's own access-token lineage; a re-registered passkey no longer inherits the old lock ladder; the pay seam swallows only the duplicate-key violation; the v1.2.109 applier no longer relabels 1.2.90/1.2.91 provenance on held volumes (the relabel moved below the fresh-boot seed); the vacuous passkey-attestation row, the untested FILED→AMENDED containment arm and the untested regenerate rate limit now have tests; the passkey-added and MFA-enabled emails, the F7 request message and the banking CSV error now tell the truth / use the typed envelope.
- **Fixed (web):** the Dashboard nav link is marked as the current page (trailing-slash comparison); dashboard alert cards stack correctly at phone and tablet widths (measured live); the mobile drawer has its own close control inside the dialog; `Regenerate recovery codes` on the MFA settings card (codes shown once, copy/download, the `recovery_codes` step-up lane).
- **Fixed (Docker):** `backend_api_service_docker.sh` refuses to boot the contained stack when the API is published on a non-loopback bind while the loopback WebAuthn posture flag is on.
- **Config:** `apps/backend/.env.example` documents `WEBAUTHN_CONTAINED_LOOPBACK` (the one drift found).

## Gates
Backend: ruff clean; tests ratchet 3428/3428; product ratchet 0/0; the complete run above. Web: vitest 1553 / 195 files; tsc exit 0; eslint clean; Playwright 94 (22 always + 72 gated). One P336/E1 drawer-focus vitest row is load-sensitive (fails under CPU contention, passes alone) — left as is.

## Not done (budget)
- The manifest and every count surface still carry the P336 figures (5943 / 1518 / 94); they agree with each other, so the corpus pins are green, but they are stale against this tree (5962 backend after the two fixes; 1553 web).
- The version cells (AGENTS/PAD 3.158.0), the API-guide version entry, the CHANGELOG's L2 wording correction (the snapshot trigger guards snapshot-only writes; a statement that also re-stamps `computed_at` passes).
- Registered: a `rediss://` compactor URL; the `compute_f5_return` SQL twin; a regeneration audit word + outbox notice (next rung); the restore script's re-run after an abort; the atomic lint's `return create(...)` blindness; the outbox CHECK's `NOT VALID` shape; two more plain-string error bodies (`banking/views.py` 276, `journal/views.py` 372); a live Docker boot (no daemon here).
