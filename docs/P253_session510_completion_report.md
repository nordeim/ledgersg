# LedgerSG P253 — Session 510 Completion Report (2026-12-18)

**Status: COMPLETE — the full certification green.** backend pytest **4421/4421 (exit 0, zero skips)** · vitest **1343/1343 (165 files)** · e2e **86/86 (the 53rd consecutive mobile-nav proof)** · tsc/eslint clean · mypy ratchet **held at 3432** · badge **5850** · schema **v1.2.86 → v1.2.87** (ADD COLUMN ONLY) · census **holds 48/157**. Committed & pushed to `main`.

## The wave (the session-509 independent sweep's REGISTERED hygiene tail, per [docs/REMEDIATION_PLAN_2026-12-18_P253.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P253.md))

### (a) The TOTP future-window availability fix — LSG18-L06a (report 4)

**The finding:** `_matched_counter` accepts the ±1 skew window; a code accepted from the +1 (future) step pinned `last_used_counter` above the current window, so the legitimate holder's CURRENT code was refused with the typed `invalid_totp` for up to ~30 s (availability-only).

**The design (pressure-tested live):** the naive "+1 pins the current counter" would let the same future code verify twice at its natural window (a single-use regression). The honest design is a **one-shot state** the device row could not encode — schema rung **v1.2.87** (ADD COLUMN ONLY): `core.totp_device.skipped_window_start`. The future-jump acceptance stamps the skipped window's start; the skipped window's own code verifies **exactly once** (the `_replay_refused` exception clears the stamp at its acceptance — the same window's code cannot verify twice); the stamp self-expires across the window roll; the +1 code's own replay still meets the pin equality and refuses. The three verify arms (login / step-up / deactivate) rewired to the helper; the monotonic pin and the anti-replay doctrine byte-unchanged.

### (b) The legacy recovery-code force-re-mint — LSG18-L06b (report 4)

The pre-P145 10-char rows are brute-forceable at rest and cannot be re-hashed in place. The audit's own named remedy landed: a consumed legacy row (mint-time probe — minted before the 2026-12-09 P145 cutover) **revokes its outstanding legacy siblings in the same consume path**. The holder is never bricked mid-login (the legacy row still consumes); the 128-bit shape keeps the standing batch semantics. The HMAC-SHA-256 + pepper re-key stays **REGISTERED** (the dual-read migration story for existing digests).

### (c) The sweeper's runtime UUID guard — reports 3 L02 + 5 LSG18-L02's named remedy

`_expire_stale` gains the runtime `assert isinstance(org_id, uuid.UUID)` at the f-string SQL's interpolation point — defense-in-depth beside the P240 typed signature (the `uuid` import promoted from TYPE_CHECKING to a real import).

### (d) The doc-truth one-liners + the verify row

The p177 parenthetical reads v1.2.87; the docker SKILL's manual vitest leg reads 165/1343; the act()/DialogTitle warnings row closed by inspection — **zero `act(...)` warnings across the vitest suite** (the P243-era banking fix holds).

## The TDD gate (`tests/security/test_mfa_future_window_p253.py`, 10 rows RED-first all green)

- **a-family** — a1: the +1 acceptance keeps the current window valid; a2: the replayed +1 code still refused; a3: the monotonic pin contract holds; a4: the unified typed refusal word.
- **b-family** — b1: the legacy row still consumes; b2: the sibling revocation; b3: the new-shape control (siblings stay live); b4: the atomicity (consumed + revoked together).
- **c-family** — c1: the non-UUID shape refuses at the guard; c2: the live UUID still sweeps.

## The incidents found live (both the documented classes)

1. **The data-pollution incident** (the P251 wave's own class): two debug users' device rows committed to the shared test DB broke the p185 reseal walk (2 unsealable rows) and the p136 audit-trail counts. Remedy: the debug rows deleted, the test DB reloaded clean at v1.2.87 (the P249 convention), the p136 header pin re-pinned in-step, the full MFA family re-certified **137/137**.
2. **The stale-connection incident**: the backend server started before the DB reload held dead connections — the register call silently committed nothing. Remedy: the backend restarted before re-seeding (the demo substrate re-seeded through the real flows).

## The corpus re-pin (the P253 label; backend +10)

The manifest P253/session_510 (4421/1343/86, badge 5850); the CHANGELOG 3.99.86; the version cells 3.99.86; the README badge + rows + the Database row v1.2.87; the AGENTS/PAD header matrices + Key Metrics + Test Breakdown; the CLAUDE backend cell; the TESTING guide tail; the Hostinger skill's figure rows; the sandbox setup skill header; the DEPLOYMENT §7 comment; the poster's full family (badge tiles, schema tile, stat-note, foot-prov, sprint tile, both plan links); the docker runner's expect-lines; the docker README's totals row; the z-summary (live counts + session pointer + the P253 wave entry); the z-sandbox SKILL (wave label + target sentence + vitest leg); the backend README's schema row; the API guide's P253 addendum + stamp; the p136/p177/p216 in-step pins.

## The mobile-nav standing row (the 53rd proof)

The agent-browser live check at the 375px viewport — the drawer opens `expanded=true`, the links visible, the Reports navigation lands (the Tailwind v4 standalone-`translate` discipline at `shell.tsx:290` holding); the screenshots **2932-2937** under `docs/screenshots/`; the e2e 86/86 via `npm run test:e2e:full`.

## The register after the wave

- **CLOSED**: the TOTP future-window availability nit (L06a); the legacy recovery-code force-re-mint (L06b's revocation half); the sweeper's runtime UUID guard; the two stale-comment one-liners; the act()-warnings verify row.
- **REGISTERED**: the recovery-code **pepper re-key** (the HMAC-SHA-256 + server-pepper hardening — needs the dual-read migration story for existing digest rows); the docker/ z-mirror's in-container re-verification (needs a Docker host).
- **IGNORED**: the dev/demo-posture family (the owner's standing instruction — no z_sandbox env changes).
