# REMEDIATION PLAN — 2026-12-18 — P254: the recovery-code pepper re-key (the REGISTERED hardening half of L06b — HMAC-SHA-256 + the server pepper, the dual-read migration story)

**Session 511.** The wave's register rows, validated against the
current tree at `cff58f38` (post-P253; the session-510 wave landed the
L06b force-re-mint half — the legacy revocation — and REGISTERED the
pepper re-key as the deferred hardening: "the HMAC-SHA-256 + pepper
re-key needs a migration story for existing digest rows (they cannot
be re-hashed in place) — a pepper knob + a dual-read window at a
future wave. Registered in §5." This is that wave).

## §0 The standing context

P253 closed the independent re-validation's REGISTERED hygiene tail:
the TOTP future-window availability fix (schema rung v1.2.87, the
one-shot `skipped_window_start`), the legacy recovery-code
force-re-mint (the revocation half of L06b), the sweeper's runtime
UUID guard, the doc-truth one-liners, and the act()-warnings verify
row. The full certification: backend 4421/4421, vitest 1343/1343, e2e
86/86 (the 53rd mobile-nav proof), mypy ratchet 3432, the census HOLDS
48/157 at v1.2.87. This session re-validated all of it standing
(17/17 on the spot modules, the schema at v1.2.87, the census's 26
core tables).

**The row this wave lands** — report 4's LSG18-L06b hardening half
(the audit's exact words: "Recovery hashes are unsalted SHA-256,
which is fine for 128-bit codes but weak for legacy 10-char codes
that are still honoured" — with the remedy "use HMAC-SHA-256 with a
server pepper"). The P253 wave closed the WEAK half by revoking the
legacy rows at the consume seam; this wave closes the STORAGE half:
every digest the mint writes is an HMAC-SHA-256 under a server-side
pepper, so a leaked `code_hash` column alone cannot be brute-forced
offline against any low-entropy shape (the pepper is not in the
database).

**Grounded sites** (both re-verified at the current tree this
session):
- the mint: `confirm_enrollment`'s bulk_create
  (`apps/core/services/mfa_service.py:728`) — the single write path
  for recovery digests;
- the consume: `_consume_recovery_code`'s normalised candidates
  (`:495`) — the single read path;
- no other digest site exists (the webauthn service references the
  consume only as a comment precedent; the views never touch
  `code_hash`).

**Why this needs a rung story at all** (the REGISTERED half): the
existing rows are plain sha256 — they cannot be re-hashed in place
(a hash of a hash changes the digest contract; the raw codes are gone
— shown once). The migration story is the **dual-read window**, the
E097/E098 rotation precedent the codebase already carries: while
`MFA_RECOVERY_PEPPER` is set, the mint writes peppered digests and
the consume probes BOTH forms (the peppered HMAC first, then the
plain sha256 as the legacy read); the plain-read window exists so a
deployment holding pre-pepper rows keeps consuming them (never
bricks the holder mid-login — the P253 availability doctrine); when
the last plain row is consumed/revoked, the operator retires the
window (the settings-only change; the runbook documents it).

## §1 Module A — the peppered digest seam

**The design:** a `MFA_RECOVERY_PEPPER` settings knob
(`config("MFA_RECOVERY_PEPPER", default="")` — the base.py block
beside MFA_ENCRYPTION_KEY, the house pattern) + a
`_peppered_digest(raw)` helper in mfa_service
(`hmac.new(pepper.encode(), raw.encode("ascii"),
hashlib.sha256).hexdigest()` — the HMAC-SHA-256 the audit names).
The mint writes the peppered digest **when the pepper is set**;
with no pepper the mint keeps the plain sha256 (the dev/testing
postures and every pre-existing test row stay byte-identical — the
back-compat contract; the production gate below forces the pepper
in production).

**The consume's dual-read:** the candidates set grows from
`{raw, upper, lower}` × plain-sha256 to the same three variants ×
{peppered-HMAC, plain-sha256} (the peppered first — the new-shape
fast path; the plain read keeps the pre-pepper rows consuming).
The `_P145_CUTOVER` legacy probe (the P253 force-re-mint) rides the
MINT TIME, unchanged — the pepper changes the digest BYTES, not the
legacy revocation semantics.

**The interplay rows (the P253 contract must hold):**
- the P253 legacy revocation fires on a LEGACY consume regardless of
  the pepper (the mint-time probe is digest-form-agnostic);
- a peppered mint + a peppered consume round-trips (the holder's
  codes work);
- the pre-pepper rows (plain digests) still consume under the
  dual-read (the migration window);
- the deviation notice (the F-09 "N codes left" count) is
  form-agnostic (already keyed on `used_at/revoked_at`, untouched).

**The tests (TDD, `tests/security/test_recovery_pepper_p254.py`):**
- a1: with the pepper set, the mint's stored digest IS the
  peppered HMAC (not the plain sha256) — RED on the unfixed tree.
- a2: the peppered row consumes through the real login verify seam
  (the round-trip row).
- a3: a PRE-PEPPER row (plain sha256) still consumes while the
  pepper is set (the dual-read migration window row).
- a4: with NO pepper, the mint keeps the plain sha256 (the
  back-compat row — GREEN-by-design control).
- a5: the P253 force-re-mint still fires on a legacy consume with
  the pepper set (the interplay row).

## §2 Module B — the production boot gate (the E098 mirror)

**The design:** the seventh production check, `ledgersg.E100`
(the next free id after E099 — the E097/E098/E099 register's own
numbering): **a deployment holding recovery-code rows with no
pepper fails the production boot** (the posture the audit demands —
the unsalted-at-rest shape is exactly what the report flags; the
gate forces the operator to set the pepper before production runs).
The three refusal shapes mirror E098's:
1. a pepper TOO WEAK when set (shorter than 32 chars — the
   gate's own entropy floor);
2. recovery rows with no pepper (the posture refusal);
3. no rows + no pepper is CLEAN (MFA unused — the platform runs).
The dev/testing profiles keep the documented throwaway defaults
(the z_sandbox family stays IGNORED — no dev env changes); the
injection seam (`_pepper=`, `_rows=` kwargs) mirrors the E098
`_key`/`_previous` contract.

**The tests (in the same module):**
- b1: the check exists and is registered (`ledgersg.E100` in the
  checks registry).
- b2: a weak pepper fails the boot (the entropy floor).
- b3: rows with no pepper fails the boot (the posture refusal).
- b4: no rows + no pepper is clean (the MFA-unused posture).
- b5: a strong pepper + rows is clean (the production posture).

## §3 Module C — the corpus rows (the env contract)

- the `.env.example` gains the `MFA_RECOVERY_PEPPER` block (the
  annotated one-liner, the MFA_ENCRYPTION_KEY block's own shape);
- the `docs/DEPLOYMENT.md` §12 gains the pepper row (the E100
  gate's runbook line, the §12.9 E098 precedent);
- the `docker/env_settings_explained.md` gains the knob row (the
  z-mirror's env contract);
- the API guide's P254 addendum names the posture change (the
  recovery digests are HMAC-SHA-256 under a server pepper in
  production; the dual-read window for pre-pepper rows) — no
  endpoint shape moved.

## §4 Module D — the standing rows (re-proof, no code expected)

- **The mobile-nav row (the 54th proof):** the agent-browser live
  check at 375px + the e2e:full 86/86 + the source discipline
  (the `transition-[transform,translate,visibility]` shape, the
  `tw-animate-css` declared, no legacy config).
- **The vitest/playwright configs:** both in place; no change
  expected.
- **The z-mirror row:** Docker is NOT available in this sandbox
  this session — the row stays REGISTERED (the standing register).

## §5 The register after this wave

- **CLOSED this wave**: the recovery-code pepper re-key (L06b's
  storage half — the HMAC-SHA-256 + server pepper, the dual-read
  migration window, the E100 production gate); the env-contract
  rows (.env.example, DEPLOYMENT §12, the docker env doc, the API
  guide addendum).
- **REGISTERED**: the docker/ z-mirror's in-container
  re-verification (Docker unavailable in this sandbox); the
  plain-read window's retirement is an OPERATOR runbook step
  (documented, not code).
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction — no z_sandbox env changes; the dev/testing profiles
  keep the documented throwaway defaults).
