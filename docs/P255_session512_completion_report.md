# LedgerSG P255 — Session 512 Completion Report (2026-12-19)

**Status: COMPLETE — the full certification green.** backend pytest **4434/4434** · vitest **1343/1343 (165 files)** · e2e **86/86 (the 55th consecutive mobile-nav proof)** · tsc/eslint clean · bare ruff + the scripts-tree gates clean · the tests mypy ratchet **3432** · the product mypy ratchet **0/0** · badge **5863** · NO schema rung (the census HOLDS 48/157, the schema HOLDS v1.2.87). Committed & pushed to `main`.

## The wave (the owner's z-sandbox changes validated + the tails closed, per [docs/REMEDIATION_PLAN_2026-12-19_P255.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P255.md))

### The owner's `7a1223e2` (the P254 mirror refresh) — VALIDATED

The owner executed the REGISTERED z-mirror refresh on the real Docker host: volumes wiped, fresh initdb at v1.2.87, census 45/150 → 48/157, the FULL canonical run **4431/1343/86 ALL GREEN** after their in-step fixes. This wave reviewed and confirmed every change, examined at the tree and executed:

1. **The coverage_service `is_configured` @property fix (the genuine runtime bug)** — validated LIVE: the property shape confirmed; the pre-fix parens call raises exactly `TypeError: 'bool' object is not callable`. **This was MY P249's own defect** (shipped in `fcc551e7`) — the warm authoring test path never drove a configured org through the coverage read; the mirror's fresh environment did, first try.
2. **The auth_service `cast("Token", …)` pair**, the **mfa_service `exclude_pk: uuid.UUID` annotation**, the **production E100 `_rows` narrowing** — all verified (the affected families 84/84, the pepper module 10/10, mypy 0 on all four files).
3. **The runner + docker docs** — the census gate 48/157, the P244 psql shim, the ledger-stamp arming (version+hash derived from the mounted schema file), the expect-lines: examined, consistent with the tree.

### The P249 typing tail — CLOSED

The mirror's cold-cache product ratchet exposed **+3 over the pinned 0** — all in `apps/peppol/views.py`, all P249's own additions (verified via `git show fcc551e7`): the untyped `get_permissions` that REPLACED the typed `:136` override, `_get_org`, `_get_return`. Restored in the file's own house shapes (`Sequence[_SupportsHasPermission]`, `Organisation`, `GSTReturn`); the product ratchet **0/0** again, zero behavior change (the peppol family 91/91). **The lesson executed at home: run BOTH ratchets cold after any rebuild.**

### The TDD gate (`tests/peppol/test_coverage_property_regression_p255.py`, 3 rows)

- **a1**: the CONFIGURED org through the REAL `coverage_position` — `ap_configured=True`, no TypeError (the row that was RED at `fcc551e7`; **the RED claim proven live** by scratch-reverting the owner's one-line fix).
- **a2** (control): the no-settings org reads `ap_configured=False` (the P249 r6 posture pinned beside it).
- **a3** (source discipline): no `.is_configured()` paren call anywhere in apps/ — **the bug class can't return silently**.

### The sandbox rebuild (the wave's own prerequisite)

The authoring sandbox was recycled between sessions. Rebuilt via the repo's own scripts; the PG **data directory survived** (both DBs held at v1.2.87 with the full schema — only the empty runtime subdirs recreated + the stale pid cleared, NO re-initdb); the venv/node_modules rebuilt; the `.env` restored from `.env.example`. The lessons recorded in the sandbox skill's new P255 section.

## The corpus re-pin (the P255 label; backend +3)

The manifest P255/session_512 (4434/1343/86, badge **5863** — the p84 self-consistency gate caught my first 5865 pin; the badge is the SUM); CHANGELOG 3.99.88; the version cells; the README badge + rows; the AGENTS/PAD matrices; the CLAUDE cell; the TESTING tail; the Hostinger skill; the sandbox skill (+ the rebuild-lessons section); the DEPLOYMENT §7 comment; the poster's full family; the docker runner expect-lines; the docker README totals; the z-summary (counts + the P255 VALIDATION entry + the session pointer); the z-sandbox SKILL; the API guide's P255 addendum + stamp (no endpoint shape moved).

## The mobile-nav standing row (the 55th proof)

The agent-browser live check at 375px (the drawer opens `expanded=true`, the links visible, the navigation lands — the Tailwind v4 standalone-`translate` discipline holding) + the e2e 86/86 via `npm run test:e2e:full`; the screenshots under `docs/screenshots/`.

## The register after the wave

- **CLOSED**: the P254 z-mirror refresh **VALIDATED** (the cycle's row); the P249 typing tail (the product ratchet 0/0); the coverage property-call regression gap (the P255 module).
- **REGISTERED**: the NEXT mirror refresh (the P255+ tree) — standing posture; the coverage ledger's WEB surface (the member panel, P249's standing row); the plain-read window retirement (an operator step, documented at DEPLOYMENT §12.9c).
- **IGNORED**: the dev/demo-posture family (the owner's standing instruction — no z_sandbox env changes).
