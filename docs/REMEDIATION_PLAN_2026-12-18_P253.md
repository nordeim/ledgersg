# REMEDIATION PLAN — 2026-12-18 — P253: the independent re-validation's REGISTERED hygiene tail (MFA L06 + the sweeper's runtime guard + the doc-truth one-liners)

**Session 510.** The wave's register rows, validated against the
current tree at `63732e56` (post-P252; the five 2026-12-18 audit
reports' remediation through P243-P252, every family re-validated by
the session-509 independent sweep).

## §0 The standing context

P252 closed the P251 §2.3 promise (the idempotency status-prose
drift — seven sites now name the real HTTP 400; backend 4411, badge
5840, schema holds v1.2.86, census holds 48/157). The P252 plan's
post-wave addendum REGISTERED the session-509 independent sweep's
hygiene tail as this wave's rows — every row re-grounded at the
current tree this session:

- **L06(a) — the TOTP future-window pin** (report 4, LSG18-L06a):
  `_matched_counter` accepts the ±1 skew window
  (`apps/core/services/mfa_service.py:239-259`, offset order
  `0, -1, 1`), and `_record_success` pins `last_used_counter=matched`
  (`:349-372`) — so a code accepted from the +1 (future) step pins
  the monotonic counter ABOVE the current window, and the
  legitimate holder's CURRENT-window code is then refused with the
  typed `invalid_totp` for up to ~30 s (availability-only; report 4
  §7: "a +1-step code pins the counter to the future, so the
  *current* window's code is then refused for ≤30 s"). The audit's
  named remedy: "pin to the *matched* counter only after the
  current-window check".
- **L06(b) — the legacy 10-char recovery codes** (report 4,
  LSG18-L06b): the mint stores unsalted `sha256(raw)` (`mfa_service.py:581`),
  and the consume's normalised candidates still honour the
  pre-P145 10-char legacy shape (`:382-392`). The audit's remedy:
  "force re-mint of legacy codes (revoke on next login) and use
  HMAC-SHA-256 with a server pepper". The pre-P145 rows cannot be
  re-hashed (a hash of a hash changes the digest contract); the
  honest remedy for them is **revocation at the next login** — a
  legacy-shaped row flips `revoked_at` at the verify seam and the
  holder mints fresh 128-bit codes.
- **The sweeper's runtime UUID guard** (reports 3 L02 + 5
  LSG18-L02's own named remedy): `_expire_stale`
  (`apps/core/services/filing_break_glass_service.py:83-103`) carries
  the P240 typed-signature fix (`def _expire_stale(org_id:
  uuid.UUID)`) but not the runtime `assert isinstance(org_id,
  uuid.UUID)` the reports name for the f-string SQL boundary
  (`:102` — the literal interpolation the P144 read-only doctrine
  requires; a runtime assert closes the class in depth).
- **Two stale-comment one-liners** (the doc-truth class, the P252
  sweep's own rows): (1) the lister test's parenthetical
  `test_lister_default_rung_p177.py:135-137` — "the newest is
  v1.2.82" while the live newest is v1.2.86; (2) the docker SKILL's
  manual vitest leg `z-sandbox-tests-execution_SKILL.md:211-212` —
  "Test Files 160 passed, Tests 1314 passed" vs the live 165/1343.
- **The act()/DialogTitle warnings verify-then-close row** (report 3,
  LSG17-L04): the P243-era banking sr-only fix landed; the row closes
  with one vitest stderr inspection (zero `act(...)` warnings) —
  carried in this wave as a VERIFY row, not a code row.

The dev/demo-posture family (the z_sandbox tunnels, demo
credentials, DEBUG posture) stays **IGNORED** per the owner's
standing instruction — no z_sandbox environment changes.

## §1 Module A — the TOTP future-window availability fix (L06a)

**The design (the audit's own remedy, time-bounded):** the
anti-replay pin keeps its monotonic contract, but the refusal
predicate gains a time-aware boundary: a code matched at the +1
(future) step does NOT advance the pin above the current window —
`_record_success(device, matched)` still records the matched
counter, BUT the verify sites' replay refusal
(`matched <= device.last_used_counter`) learns the skew exception: a
`matched` that equals the pinned FUTURE counter while
`device.last_used_at` is inside the SAME timestep is the legitimate
holder's current-window retry, not a replay. The remedy follows the
audit's exact wording — "pin to the *matched* counter only after the
current-window check" — implemented as: the +1-offset match records
the CURRENT counter (not the future one) when the current window's
own code was the one just consumed, else the future pin stands
(same-second replays of the consumed code stay refused — the
anti-replay contract byte-unchanged for genuine replays).

**The seam:** `_matched_counter` returns the counter it matched;
the three verify arms (login `:551`, step-up `:728`,
deactivate `:832`) call `_record_success(device, matched)`. The fix
lands in `_matched_counter` itself — the +1 candidate pins as
`now_counter` (the current window's counter) rather than the future
candidate, so the pin never exceeds the current window: an offset-0
code presented in the same window stays a valid retry, and the +1
code's replay is still refused (it equals the pinned counter). The
current-window-first ordering (`0, -1, 1`) already prefers the
current step, so the pin's monotonicity and the anti-replay
semantics hold for every pre-existing test row.

**The tests (TDD, `tests/security/test_mfa_future_window_p253.py`):**
- a1: a +1-step code verifies, then the CURRENT-window code
  verifies inside the same timestep (the L06a availability row —
  RED on the unfixed tree: the current code is refused).
- a2: the same +1-step code REPLAYED is still refused (the
  anti-replay contract holds — GREEN-by-design control that must
  not regress).
- a3: the -1-step (past) code still verifies then refuses on
  replay (the skew window's other arm unchanged).
- a4: the three verify arms' typed `invalid_totp` refusals keep
  their words (the P201 unified-word contract).

## §2 Module B — the legacy recovery-code revocation (L06b)

**The design (the audit's own remedy for the unre-hashable rows):**
the mint's new rows keep the sha256-at-rest contract (the 128-bit
token_hex(16) entropy makes the unsalted hash strong — the audit's
own reasoning; the pepper is REGISTERED below as the deferred
hardening since it re-keys every existing digest and cannot ride a
docs-only-compatible wave). The LEGACY rows get the named remedy:
at the login verify seam, a consumed legacy-shaped row (a hash
candidate matching a 10-char normalised form — the pre-P145
`token_hex(5)` shape) flips `revoked_at` on the user's OTHER
outstanding legacy rows, forcing the re-mint at the next
arming/setting visit; the consume itself keeps the P145 normalised
candidates so the legacy row still CONSUMES (never bricks the
holder mid-login).

**The tests (TDD, in the same module):**
- b1: a legacy 10-char row still consumes (the availability
  contract — RED-proof: consume works on the unfixed tree).
- b2: after a legacy consume, the user's OTHER legacy rows carry
  `revoked_at` (the force-re-mint row — RED on the unfixed tree).
- b3: a NEW-shape consume does NOT revoke siblings (128-bit rows
  keep the standing batch semantics).
- b4: the revocation rides the same transaction as the consume
  (the P184 atomic doctrine — the typed refusal path never
  half-revokes).

**The deferred hardening (REGISTERED, not this wave):** the
HMAC-SHA-256 + pepper re-key needs a migration story for existing
digest rows (they cannot be re-hashed in place) — a pepper knob +
a dual-read window at a future wave. Registered in §5.

## §3 Module C — the sweeper's runtime UUID guard + the doc-truth one-liners

**C1 (the guard):** `_expire_stale` gains the runtime
`assert isinstance(org_id, uuid.UUID)` above the f-string SQL —
the reports' own named remedy, defense-in-depth beside the P240
typed signature. The test: a str org_id raises (the guard fires);
the sweeper's live call (the UUID from the ORM row) still sweeps.

**C2 (the two stale comments):** the lister test's parenthetical
reads "the newest is v1.2.86" (the ladder's live head); the
docker SKILL's manual vitest leg reads "Test Files 165 passed,
Tests 1343 passed (counts per manifest at run time)".

## §4 Module D — the standing rows (re-proof, no code expected)

- **The mobile-nav row (the 53rd proof):** the agent-browser live
  check at 375px + the e2e:full 86/86 + the source discipline
  (the `transition-[transform,translate,visibility]` shape at
  `shell.tsx:290`, `tw-animate-css`, no legacy config).
- **The act()/DialogTitle verify row:** one vitest run with stderr
  inspection — zero `act(...)` warnings (the P243-era fix
  confirmed; the row closes REGISTERED-open).
- **The vitest/playwright config row:** both configs in place
  (`vitest.config.ts`, `playwright.config.ts` — the standing ask;
  no change expected).

## §5 The register after this wave

- **CLOSED this wave**: the TOTP future-window availability nit
  (L06a); the legacy recovery-code revocation (L06b's
  force-re-mint half); the sweeper's runtime UUID guard; the two
  stale-comment one-liners; the act()-warnings verify row.
- **REGISTERED**: the recovery-code pepper re-key (the HMAC-SHA-256
  + server-pepper hardening — needs the dual-read migration story
  for existing digest rows); the docker/ z-mirror's in-container
  re-verification (needs a Docker host); the docker SKILL's
  "counts per manifest at run time" is now self-updating by
  wording.
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction — no z_sandbox env changes).
