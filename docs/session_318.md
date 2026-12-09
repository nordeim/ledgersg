# Session 318 — P154: The Verification-Gated Claim + the Reviewer≠Filer Segregation Gate

**Date:** 2026-12-09 · **Base:** `124805e5` (the user's session-317 record; P153 landed at `c307919a`)
**Inputs:** the P153 plan's §3 forward register (the auth pair) + audit reports 1/2/3; the user's standing cycle
**Deliverable plan:** `docs/REMEDIATION_PLAN_2026-12-09_P154.md`

## 1. What this session was

The standing cycle: refresh (a FULL-WIPE rebuild — the four setup legs as parallel daemons, both databases + the schema at 39/129, the substrate), baselines exact (pytest 2685, vitest 1039, mobile-nav 17/17 — verdict #113: no TailwindCSS v4 bug, translate PASS), then the two genuinely-open Medium lanes validated at source as **P154** — **M-03** (audit 2: the email-verification claim gate) + **M-07** (audit 1: the reviewer≠filer segregation). NO schema rung: two service gates + two web branches.

**The register's stale entry corrected:** the P152/P153 forward registers carried audit 2's **M-01** (the 128-bit recovery codes) as forward — re-validated at source: `mfa_service.py` mints `token_hex(16)` with the P145 comment (report 3's §2 re-verified the same). The M-01 entry was STALE; this plan's validation ledger retires it with the evidence.

## 2. The two legs (TDD RED-first)

- **Leg A — the email-verification claim gate (M-03):** `email_invitation_service.claim` refuses an unverified claimer with the typed `email_not_verified` (the verify remedy in the message; the P89 token+email dual requirement UNCHANGED; the invitation NOT consumed by the refusal) + the `can_file_gst` role grant in `change_member_role` refuses the unverified member with the same typed code (the audit's "GST-filing role grants" half; non-filing grants untouched — the scope pin). The web: the register page's verify-then-claim panel + the retry affordance (the journey: register → the emailed verify link → accept the still-outstanding invitation). The honest churn re-pinned: the P89 claimer fixtures + the P96 role-hierarchy fixture carry the verified stamp (the P150 conftest precedent).
- **Leg B — the reviewer≠filer segregation gate (M-07):** `file_return` refuses the reviewer filing their own review in a multi-filer org with the typed `reviewer_filer_same` (the `_org_can_file_count` census — the P150 `_holds_privileged_role` query shape, org-scoped); the single-filer org exception is explicit and documented (a one-person org cannot conjure a second filer); the gate fires only on the REVIEWED path (the P108 override gate owns the filer-written-figures class). The web: the filing dialog's typed branch renders the actionable copy and stays open.

**The rider:** `docs/ADR-P154-myTax-submission-integration.md` (audit 2's H-02 medium-term evaluation) — **the IRAS Corppass-gateway submission family verified against the IRAS API Developer Portal** (`POST /submitF5F8ReturnCorpPass` + the F5-offline/F7/transaction-listing endpoints; the GST Submission Plan at 3,500 calls/hour, developer-subscription gated) — the integration **DEFERRED** with four named reopen conditions; the record-then-transcribe posture and its disclosures unchanged while the ADR stands.

**The Docker batch (the user's agent-environment ask):** the orchestrator 2.9.0 → **2.10.0** — the `reset` subcommand (the canonical-book restore: the repo-root `scripts/` mounted read-only at `/repo-scripts` in the compose's api service, the compactor executed INSIDE the container via `docker exec`, then the smoke login) + the p110 gate's version pin moved in-step + the six new agent-reset pins (`test_docker_backend_stack_p154.py`, 71 docker-named gates green).

## 3. The live finds + the notes

- **The compactor's §11e trap:** the p53 probe's MARKER JOURNEYS left standalone journal entries — the compactor's stray-entry delete fired the P119 `trg_journal_entry_no_delete` guard at trigger depth 1 (past sessions' fodder was document-attached and cascaded at depth ≥ 2). The compactor now disables BOTH journal immutability triggers inside its surgical block and re-arms both before commit (verified `tgenabled=O` post-run).
- **The SIGPIPE trap bit again** (§0 convention 5's first live re-offence): the first schema load ran through `psql … | grep … | head` and reported exit 0 (the PIPE's) while the load died mid-file — 0 tables behind a "clean" output. Never pipe a schema load.
- **The `[m` transport-eating display, witnessed:** `matches[matches.length - 1]` DISPLAYS as `matchesatches.length - 1]` (the display layer swallows the CSI-shaped sequence) — od/hexdump proved the files were never corrupted; the P142 byte-pin gate exists for exactly this class (a phantom "corruption" investigated and refuted this session).
- **The react-query stale-cache capture trap:** a capture script whose fixture mints rows through the RAW API must force a fresh reload before locator waits — the page's cached query serves the pre-mint list while the API provably holds the row.
- **The e2e claim journey re-pinned:** the P89 full-claim journey now walks the verification step (the verify token from the backend log — the same channel as the invitation token — then the register page's retry accepts); the members-spec failure was cascade pollution from the journey's refusal (the leftover invitation rows), not a defect of its own.
- **The mypy ratchet:** 702/823 UNCHANGED (the new code is typed cleanly); ruff clean after the timedelta import autofix.

## 4. The verification matrix (all executed)

pytest **2703** (2685 + 8 the claim-gate suite + 4 the segregation suite + 6 the Docker agent-reset gate; ruff 0; mypy ratchet OK — 702/823) · vitest **1047/1047** (1039 + 4 the segregation-refusal dialog suite + 4 the register verify-gate suite) · tsc 0 · eslint 0 · e2e:full **86/86** (first-run clean after the journey re-pin) · rls_smoke **13/13** · the corpus gate 4/4 (the manifest 2703/1047/86, badge **3836** — computed by Python, never hand-typed) · the mobile-nav **17/17** (verdict #113: NO TailwindCSS v4 bug) · translate PASS · env sweep zero drift · the health endpoint's `breach_corpus` block LIVE on the restarted server · the screenshots (session 318: the canonical 8 at **1648-1655** + the sprint's own surface **1656** the segregation refusal dialog — a real API-minted REVIEWED return in a real multi-filer org, refused at the Mark-as-filed click) · the API guide **3.87.0** + the P154 addendum (both new typed refusals + the ADR reference) · both posters · the CHANGELOG 3.87.0 · the Docker cluster's 71 gates · the DEPLOYMENT §16 P154 row · the sandbox skill's §8 counts + the §8a-ter P154 lessons.

## 5. The forward register (P155 candidates)

The P154 plan's §4: **M-09** (audit 1 — the partial-exemption completion: reg-33 numerator / reg-35 / the incidental deduction / the longer-period adjustment) · **M-07** (audit 2 — the GST registration turnover monitor, the `gst.threshold_snapshot` service) · **L-06** (the `DEFAULT_GST_RATE` silent-fallback hard-fail) · **L-07/L-08** (the RC direct-attribution seam; the debit-note sign confirmation) · **M-12's remainder** (the per-org `require_mfa_for_roles` setting) · **L-04** (the quarterly anchor consistency) · **I-02** (the docs index + the pre-P100 archive) · the P87-accept-when-unverified consideration · **L-10/I-01** (the ATOMIC_REQUESTS documentation rule; the metric reconciliation).
