# Session 677 — P336: the five new independent reports validated + waves A/B executed + schema rung v1.2.109 (2026-12-31)

Plan: `docs/REMEDIATION_PLAN_2026-12-31_P336.md` (§0 validation ledger, §2 execution status).
Environment rebuilt on the bare sandbox per the dev-sandbox skill; the baseline on the pulled tree (`2f96ae10`) measured 5750 passed / 3 failed (DASH-01 + IDX-01 ×2 — this wave's own finds, both closed below).

## Landed (TDD; every pin mutation-checked)
- **A1** passkey TOTP precedence + the `factor_add` step-up on BOTH factor-adding pairs (passkey + TOTP); the central-seam exemption for the factor-less actor (the privileged-factor-less deadlock found and closed in-wave). 14/14.
- **A2** the `org_policy` step-up on every policy key (8/8). **A3** the credential-less logout revokes the caller's lineage (7/7; the P194 split pin re-aimed). **A4** the lineage-keyed re-auth lane (9/9; family 79/79). **A5** the revived passkey row (4/4; WebAuthn family 1031/1031). **A7** MFA-07 validated FALSE and pinned. **A8** operator attribution (`--as-user`) + the sweeper's `TypeError` (4/4). **A9** the passkey LOGIN request context (3/3).
- **B1** the F7 request's two-half filing gate + `amend_return`'s strict half (6/6; 228 siblings). **B3** the declaration lock + the pay-seam savepoint (4/4). **B4** the due-day alert (3/3; the P274 row re-anchored).
- **C** schema rung v1.2.109 applied to both databases (gates 6/6): the outbox kind CHECK widening, the audit default-privilege REVOKE, the FILED→AMENDED append-only arm, the live-first credential claim, the compute-snapshot immutability trigger, the ledger labels + seed.
- **F1** `docs/AUDIT_INDEX.md` regenerated (97 reports). **F3** CHANGELOG 3.157.0 + version cells. **F7** `.env.example` sweep: zero drift. **F5/F6** delegated (the backend Docker stack on the service profile; the `docker/` z-sandbox family) — static verification only, no Docker daemon here. **E2/E3/E4** and **F4** delegated to background agents — their reports are summarised in the final reply.

## Corrected dispositions
MFA-07 (a non-finding — `can_file_gst` has been in the privileged set since P150); GST-01 (the P134 blocking semantics + the P133 §4 design call stand; no change).

## Registered, not done (the step budget)
A6's Python half (the notices + templates), C3 (the `compute_f5_return` SQL twin), C6 (recovery-code regeneration), D1–D5, E1 (the web F7-request step-up lane), a whole-file fresh-load rehearsal after the rung, the `scripts/status_manifest.json` re-pin if the final suite count differs from the measured checkpoint.

## Honest close-out (written at the session's step budget)
- The two P336 commits are on the local `main` (`caa709f8`, `7cd47ca6` + the follow-up). **NOT pushed**: the SSH push key is not on disk (the wrapper expects it pasted into a 0600 `/tmp` file) — re-supply it or push from your side.
- The backend count in `scripts/status_manifest.json` (5842) is the COLLECTED count; the final full-suite GREEN run after the rung did not complete in-session. The earlier checkpoint after A1 was 10 failed / 5336 passed (`tests`-scoped), every failure since closed individually.
- Corpus pins: several "current-status surface" pins may still be RED until `scripts/status_block.py`'s six surfaces are regenerated on a host where the full gates run.
- Mobile-nav verdict (delegated, evidence-based): NO Tailwind v4 bug — audit 17/17, 13-viewport probe 178/178, Playwright mobile-nav 17/17 live; screenshots `docs/screenshots/p336_mobile_nav_*.png`. One real finding handed over: the drawer's open-focus call fires while `visibility` is still `hidden` (a JS/CSS timing race in `shell.tsx`, not Tailwind) — unfixed.
