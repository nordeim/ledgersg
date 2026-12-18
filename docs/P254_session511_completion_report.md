# LedgerSG P254 — Session 511 Completion Report (2026-12-18)

**Status: COMPLETE — the full certification green.** backend pytest **4431/4431** · vitest **1343/1343 (165 files)** · e2e **86/86 (the 54th consecutive mobile-nav proof)** · tsc/eslint clean · bare ruff + the scripts-tree gates clean · **mypy ratchet held at 3432** · badge **5860** · NO schema rung (the pepper is service/settings-level) · schema **holds v1.2.87** · census **holds 48/157**. Committed & pushed to `main`.

## The wave (the P253 plan's REGISTERED hardening half, per [docs/REMEDIATION_PLAN_2026-12-18_P254.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P254.md))

### The recovery-code pepper re-key — report 4's LSG18-L06b storage half

**The finding (the audit's exact words):** "Recovery hashes are unsalted SHA-256, which is fine for 128-bit codes but weak for legacy 10-char codes" — remedy: "use HMAC-SHA-256 with a server pepper". The P253 wave closed the WEAK half (the legacy force-re-mint revocation); this wave closes the STORAGE half: a leaked `code_hash` column alone can no longer be brute-forced offline.

**The design:**
- **The knob** — `MFA_RECOVERY_PEPPER` (base.py, the MFA_ENCRYPTION_KEY house block).
- **The peppered mint** — with the pepper set, the mint writes `HMAC-SHA-256(pepper, code)` (the `_recovery_digest` helper); with no pepper it keeps the plain sha256 (the dev/testing postures and every pre-existing test row byte-identical — the back-compat contract).
- **The dual-read migration window** (the E097/E098 rotation precedent) — the consume probes BOTH forms, so rows minted before the pepper keep consuming (never bricks a holder mid-login — the P253 availability doctrine). The P253 force-re-mint is mint-time-keyed, digest-form-agnostic (the interplay row pinned).
- **The E100 production gate** (the seventh registered check, the E098 mirror) — recovery rows with no pepper refuse the production boot; a <32-char pepper (the entropy floor) refuses it too; no rows + no pepper is clean (MFA unused); the dev/testing profiles keep the empty default (the z_sandbox family stays IGNORED).

### The TDD gate (`tests/security/test_recovery_pepper_p254.py`, 10 rows RED-first all green)

- **a-family** — a1: the mint writes the peppered HMAC; a2: the peppered row round-trips at login; a3: a pre-pepper row keeps consuming (the dual-read window); a4: no pepper keeps the plain sha256 (the control); a5: the P253 force-re-mint still fires under the pepper (the interplay).
- **b-family** — b1: the E100 check exists and is registered; b2: a weak pepper fails the boot; b3: rows with no pepper fail the boot; b4: no rows + no pepper is clean; b5: a strong pepper + rows is clean.

### The env contract

Both `.env.example` templates carry the annotated block (the root index map + the backend executable row); the sweep re-run live: **SWEEP OK — zero drift**. The runbook: DEPLOYMENT **§12.9c** (the pepper posture, the E100 gate, the window-retirement note). The docker env doc carries the P254 knob note (the mirror's EMPTY dev default; the mirror refresh itself stays REGISTERED — Docker unavailable in the authoring sandbox this session).

## The lessons found live

1. **The heredoc-abort lesson**: an asserted-failed `python - <<EOF` writes NOTHING — the settings import "landed" only in memory. Every edit re-verified against the file after the run.
2. **The subsection-numbering lesson**: my first runbook ref said §12.10 — but §12.10 is the breach-corpus runbook (taken); the new subsection is **§12.9c**, and all three code/env cross-refs were fixed to match.
3. **The mypy-honesty lesson**: the `object`-return + `ModuleType.__class__ and _mod` hack failed strict mode (truthy-function, attr-defined); the honest `ModuleType` return closed all 11 errors to zero.
4. **The RED-phase test-shape flaws**: the bulk_create row order is not the codes order (the set-comparison fix); a3's blanket `.update()` collided the `code_hash` unique constraint (the single-row re-mint fix).

## The corpus re-pin (the P254 label; backend +10)

The manifest P254/session_511 (4431/1343/86, badge 5860); CHANGELOG 3.99.87; the version cells 3.99.87; the README badge + rows; the AGENTS/PAD header matrices + Key Metrics + Test Breakdown; the CLAUDE backend cell; the TESTING guide tail; the Hostinger skill's figure rows; the sandbox setup skill header; the DEPLOYMENT §7 comment; the poster's full family (badge tiles, stat-note, foot-prov, sprint tile, both plan links); the docker runner's expect-lines; the docker README's totals row; the z-summary (live counts + session pointer + the P254 wave entry); the z-sandbox SKILL (wave label + target sentence); the API guide's P254 addendum + stamp.

## The mobile-nav standing row (the 54th proof)

The agent-browser live check at the 375px viewport — the drawer opens `expanded=true`, the links visible, the navigation lands (the Tailwind v4 standalone-`translate` discipline at `shell.tsx:290` holding); the screenshots **2938-2943** under `docs/screenshots/`; the e2e 86/86 via `npm run test:e2e:full`.

## The register after the wave

- **CLOSED**: the recovery-code pepper re-key (L06b's storage half — the HMAC-SHA-256 + server pepper, the dual-read migration window, the E100 production gate); the env-contract rows (both .env.example templates, DEPLOYMENT §12.9c, the docker env doc note, the API guide addendum).
- **REGISTERED**: the docker/ z-mirror's in-container re-verification (Docker unavailable in the authoring sandbox this session — the next refresh applies the knob documentation only).
- **IGNORED**: the dev/demo-posture family (the owner's standing instruction — no z_sandbox env changes; the dev/testing profiles keep the empty pepper default).
