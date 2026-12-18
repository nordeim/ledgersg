Session 508 — the P251 wave. Resuming after the step-limit stop:

The environment persisted (the tree intact, PG + Redis up, both DBs at v1.2.86
with the 48/157 census). Module A stood at 4/9 — the fix map from the last
session's diagnostic subagent.

Finishing Module A GREEN (the five diagnosed fixes):

The `verify=False` pre-decode in `logout_user` (the sid row lands even for an
already-blacklisted predecessor — SimpleJWT's constructor fires the blacklist
refusal, so the payload must be read independently); the missing
`SessionRevoke` import in `list_sessions` (the 500); the rotation fence moved
BEFORE the blacklist lookup (the typed `refresh_revoked` surfaces for the
successor case — the cross-artifact fence); the sessions-console honesty test
re-aimed at the retained SUCCESSOR (the logout blacklists its own presented
token, so that row correctly disappears — the honest row is the outstanding
successor of the dead lineage); the a3 row re-aimed at the shared refusal
contract (the presented token is both blacklisted and lineage-revoked — the
stock envelope answers; the TYPED code fires for the not-blacklisted
successor). Module A: 9/9 + the touched auth families 47 green.

Module B — the UEN VERIFIED gate on the Peppol pre-dispatch (the P243 ADR-4
transmission half; the audits' M06/M07 family): RED first (b1/b5 fail for the
right reason — the gate does not exist), then the gate in `transmit_invoice`
AFTER the `is_configured` check, BEFORE the transmission-log row: knob ON +
PENDING/EXPIRED claim → the typed `uen_claim_unverified` (the file gate's own
code + remedy copy); VERIFIED/LEGACY proceed; knob OFF keeps the demo posture.
5/5 + the whole peppol family 88 green.

Module C — the strict calculate serializer (the LSG18-L02 remainder): RED
first (the `is_inclusive` probe silently computed 200), then the unknown-key
refusal in `GSTCalculationRequestSerializer.validate` — the typed 400 naming
the offending key and the accepted set. 2/2 + the whole gst family green.

The P113 ratchet's honest note: the resource-layer sid check adds ONE indexed
EXISTS SELECT per authenticated request — `invoicing/documents/` moves
5 → 6 with the remediation-plan note (never a silent bump).

The census re-pin sweep (the subagent's map + my corrections): 35+ test
modules re-pinned to 48/157 + v1.2.86; the docker health contract's
fakes/pins (46→48, 151→157); the mypy ratchet held at 3432 (my three new
modules annotated to zero findings — the `headers=` idiom, the
`type: ignore[arg-type]` on the simplejwt annotation gap, the
self-contained typed peppol helpers); the manifest P251/session_508
(4404/1343/86, badge 5833); the runner expect-lines; the z-summary's live
counts + the P250/P251 wave entries (the subagent's P242 historical-badge
over-edit reverted); the README badge + database cell; the AGENTS/PAD header
matrices + Key Metrics + Test Breakdown + version cells 3.99.84; the CHANGELOG
3.99.84 entry; the API guide's P251 addendum (the route fix: the real
Peppol dispatch surface is `documents/{id}/send-invoicenow/`, not an invented
`/peppol/invoices/{id}/transmit/` — the routes gate caught my own drift); the
TOKEN_THEFT_RUNBOOK §3.3 update (the ≤15-minute window is CLOSED for the
logged-out lineage); the poster's figures.

The full certification: backend pytest 4404/4404 · vitest 1343/1343 (165
files) · e2e 86/86 (the 51st consecutive mobile-nav proof) · tsc/eslint clean
· the corpus-gate family green — the counts match the manifest exactly.

The live proofs: the demo substrate re-seeded through the real flows
(register → outbox token → verify-email/confirm → login → create the org —
the strict-serializer refusals observed LIVE on my own first two attempts:
`currency_code` and `industry` answered the typed unknown-field 400, exactly
the Module C contract); the screenshots 2919-2926 (dashboard, reports,
invoices, ledger, banking, settings, the mobile nav OPEN + navigated — the
Tailwind v4 standalone-`translate` discipline holding at the 375px viewport).

The register after the wave: the dev/demo-posture family stays IGNORED per
the owner's standing instruction; the logout-scoping row is CLOSED (the
register's last design row landed).
