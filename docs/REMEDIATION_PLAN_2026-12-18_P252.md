# REMEDIATION PLAN — 2026-12-18 — P252: the idempotency 409-prose drift closure + the register's documentation-truth tail

**Session 509.** The wave's register rows, validated against the
current tree at `c51b6287` (post-P251, the five 2026-12-18 audit
reports' remediation through P243-P251).

## §0 The standing context

P251 closed the register's last design row (the logout access-token
scoping — schema rung v1.2.86, `core.session_revoke`; the UEN VERIFIED
gate on the Peppol pre-dispatch; the strict calculate serializer;
backend 4388 → 4404; badge 5833). The P251 plan's §2.3 promised the
409-vs-400 doc-side alignment in the same wave; the register tail
recorded it CLOSED, but the prose sites were never edited — this
wave's Module A is that promised closure, now executed honestly.

The dev/demo-posture family (the z_sandbox tunnels
`ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop`, demo
credentials, DEBUG posture) stays **IGNORED** per the owner's
standing instruction — no z_sandbox environment changes.

## §1 Module A — the `idempotency_payload_mismatch` 409-prose drift (the P251 §2.3 row, landed)

**The finding (the P251 plan's own §2.3):** the schema comment, the
column comment, the service docstring/comment, and the test
docstring all say "typed **409**" — but the raise is
`common.exceptions.ValidationError` whose `status_code` is
**HTTP 400** (`common/exceptions.py:98`), and `wrap_response` maps
it to the 400 envelope. The docs' stray "409" is the drift: the
typed-refusal envelope (the code + message) IS the contract; the
status-code prose must name the real 400.

**The deliberate scope limit:** ONLY the
`idempotency_payload_mismatch` family is drifted. The other "typed
409" sites are CORRECT and must not be touched:
- `overlapping_period` / `overlapping_filed_period` /
  `allocation_already_reversed` / the P149 second-payment refusal —
  these raise `DuplicateResource` (`common/exceptions.py:106` =
  literal HTTP 409) — the prose is true.
- The PDPA retention-floor refusal — a literal
  `status.HTTP_409_CONFLICT` Response (`apps/core/views/pdpa.py`) —
  the prose is true.

**The six drift sites (grep-verified):**
1. `apps/backend/database_schema.sql:9802-9803` — the §17b rung
   banner comment ("a changed payload answers the typed 409
   idempotency_payload_mismatch").
2. `apps/backend/database_schema.sql:9834` — the
   `request_hash` column's COMMENT ON COLUMN ("a CHANGED payload
   answers the typed 409 idempotency_payload_mismatch").
3. `apps/backend/apps/gst/services/return_service.py:125` — the
   `_allocation_request_hash` docstring.
4. `apps/backend/apps/gst/services/return_service.py:4295` — the
   replay-check comment above the raise.
5. `apps/backend/apps/core/models/settlement_allocation.py:140` —
   the model field comment.
6. `apps/backend/tests/gst/test_settlement_integrity_p243.py:143` —
   the b2 test docstring.

Plus the two DOC-surface sites (historical plans stay
era-stamped per the P64 mark-never-rewrite doctrine — only the
LIVING surfaces re-pin):
- `API_CLI_Usage_Guide.md` — the P243 addendum's "(1) THE
  SETTLEMENT FINGERPRINT — ... answers the typed 409
  idempotency_payload_mismatch" row: the addendum is a living
  API contract surface; a scoped correction note is appended (the
  historical sentence stays — the P251 addendum above it already
  documents the current state; a new P252 addendum names the 400).
- `docs/REMEDIATION_PLAN_2026-12-18_P243.md` and the P251 plan's
  §2.3 — HISTORICAL, era-stamped: left as-is (the P64 doctrine).

**The tests (TDD):** a doc-truth gate module
`tests/security/test_idempotency_prose_truth_p252.py` asserting:
(a) NO file under `apps/backend/apps`, `apps/backend/tests`, or the
schema file says "409" within a line that also says
`idempotency_payload_mismatch` (the drift class dies structurally);
(b) the REAL status contract — the b2 refusal answers HTTP 400 with
code `idempotency_payload_mismatch` (re-proving the P243 row
end-to-end through the view);
(c) the TRUE-409 family still reads 409 where the code says
`DuplicateResource` (the scope limit is pinned so a future prose
"simplification" cannot over-correct the correct sites).
RED on the unfixed tree (a fails on all six sites), GREEN after the
six edits.

## §2 Module B — the mobile-nav + Tailwind v4 re-proof (the standing row)

The standing ask re-proved on the pulled tree: the e2e 86/86 (the
52nd consecutive mobile-nav proof via `npm run test:e2e:full`), the
agent-browser live check at the 375px viewport (the drawer opens
`expanded=true`, the links visible, the navigation lands —
screenshots 2927-2931), and the source discipline (the
`transition-[transform,translate,visibility]` standalone-translate
shape, `tw-animate-css`, no legacy config). No code change
expected; the row exists to keep the proof consecutive.

## §3 Module C — the corpus re-pin (the standing tail, no counts move)

Backend holds **4404**, web holds **1343**, e2e holds **86**, badge
holds **5833**, schema holds **v1.2.86**, census holds **48/157**.
NO count moves this wave (a docs-only wave): the manifest's wave
label moves P251 → **P252** (session_509), the version cells move
3.99.84 → **3.99.85**, the CHANGELOG gains the 3.99.85 entry, the
API guide gains the P252 addendum, the z-summary + runner
expect-lines hold their counts (the re-pin is the wave label only),
and the screenshots 2927-2931 join the tree.

## §4 The deliverables ring

The screenshots (the session-509 set — 2927-2931), the `.env.example`
zero-drift re-verification, the doc ring (CHANGELOG 3.99.85, the API
guide's P252 addendum, the version cells, the manifest's
wave/session labels), the worklog, the session_511 transcript file,
the P252 completion report, the commit + the SSH push to main.

## The register after this wave

- **CLOSED this wave**: the `idempotency_payload_mismatch`
  409-prose drift (the P251 §2.3 promise, honestly landed).
- **REGISTERED**: the docker/ z-mirror's in-container
  re-verification (needs a Docker host; the configs carry the
  current counts).
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction — no z_sandbox env changes).

## Post-wave audit addendum — the independent re-validation's REGISTERED tail (the P253 candidates)

The session's independent re-validation sweep (the five 2026-12-18
reports re-audited at the P252 tree) confirmed: every Critical/High/
Medium family is FIXED (P243-P251, evidence spot-checked), the
dev/demo-posture family stays IGNORED, and the docker z-mirror
re-verification stays REGISTERED. The sweep surfaced a small
hygiene tail — REGISTERED for the next wave (P253), in descending
worth:

1. **MFA L06 residuals** (report 4, LSG18-L06 — never dispositioned
   by any wave): (a) the TOTP future-window pin — a ±1-step match
   pins `last_used_counter` to the future counter, refusing the
   legitimate current-window code for up to ~30 s (availability-
   only; the remedy: pin to the matched counter only after the
   current-window check); (b) the legacy 10-char recovery codes
   still stored as unsalted SHA-256 (the remedy: force re-mint of
   the legacy shape at next login and/or HMAC-SHA-256 with a server
   pepper).
2. **The f-string sweeper SQL's missing runtime guard** (reports 3
   L02 + 5 LSG18-L02): `filing_break_glass_service.py:103` carries
   the typed-signature fix but not the reports' own named remedy —
   the runtime `assert isinstance(org_id, uuid.UUID)` at the query
   boundary.
3. **Two stale-comment one-liners** (the doc-truth class): the
   lister test's "the newest is v1.2.82" parenthetical
   (`test_lister_default_rung_p177.py:135-137` — the live newest is
   v1.2.86) and the docker SKILL's manual vitest leg
   (`z-sandbox-tests-execution_SKILL.md:211-212` — "160 files /
   1314 tests" vs the live 165/1343).
4. **A verify-then-close row**: report 3 LSG17-L04's act()/
   DialogTitle warnings — the P243-era banking sr-only fix landed;
   one vitest run with stderr inspection confirms zero warnings.

None of these moves the schema; all fit a single lightweight TDD
batch.
