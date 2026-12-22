# P293 Completion Report — session 592: the seam's own completeness (the argv's dangling flag + the fence's own evidence)

> **Status: DELIVERED.** Commit: this wave's commit on `main`.
> Plan: `docs/REMEDIATION_PLAN_2026-12-22_P293.md`. Inputs: the
> standing self-audit mandate re-run over the P292 changeset
> (commit `84fdac8a`), audited twice (a fresh-eyes subagent pass
> over each family + a personal source verification of every
> Medium/Low before planning — the headline finds empirically
> reproduced: the dangling-argv IndexError twice, the non-canonical
> version shapes through the real guard, the twin-sibling debris
> split against the real walk, the falsy-user_id/long-sid crash
> shapes against the real sweep). Every row re-validated at HEAD
> `991f27b8` before planning. All gates green and measured.

## What was delivered

### Wave A — the argv seam's own completeness (M-A the Medium + L-A)

| The pre-P293 failure | The P293 answer |
| --- | --- |
| the dangling `--rung-version` (and the `--applied-by` twin) answered a RAW IndexError traceback on a statutory record — the exact untyped-traceback class the P292/C comment ("the argv/header read needs no guard of its own") claimed closed (true for malformed VALUES, false for a truncated command line); and the guard's "expected the N.N.N triplet" message was never enforced — `1.2.99.1` compared GREATER than the current rung and was stampable, with the 2-part, negative, whitespace-split, PEP-515 underscore, plus-sign, unicode-digit and leading-zero shapes all passing | the `_argv_value` helper answers the typed refusal naming the flag at the seam (never the IndexError); the `_is_canonical_triplet` enforcement (three plain ASCII integer parts, no leading zeros unless the part is exactly "0") makes the message TRUE — the refusal names the value and the canonical shape; the apply family's 18 literals and the regex-validated header read pass untouched; the a-series drives the argv seam END-TO-END through real subprocess (the typed exit, the message on stderr, no traceback) |

### Wave B — the fence family's own evidence + hardening (M-B + M-C + L-E + L-F)

- **M-B**: the sweep's fence-write test asserted only the blacklist
  count — the fence ROW itself (user, sid "0", reason REPLAY) is
  now asserted; a get_or_create regression can no longer pass.
- **M-C**: the successor-propagation seam is pinned with the chain:
  a sid=0 token rotates → the successor's refresh carries `sid: 0`
  → the fence row lands → the successor's OWN rotation refuses
  `refresh_revoked` (the lineage the propagation carried is the
  lineage the fence kills).
- **L-E (the lawful-claim hardening)**: `_canonical_uuid` (the
  round-trip check — `str(UUID(key)) == key` kills `""`/`0`/short/
  padded shapes while passing every real PK string) +
  `_fence_sid_is_rowable` (a scalar sid whose `str()` fits
  VARCHAR(64); NEVER truncated — a lineage key is never mangled)
  gate both writers: an unusable user_id answers the sweep's
  honest `return 0` (the replay is still refused by the CALLER at
  both call sites — the sweep is defense-in-depth, never the
  refusal itself); an over-long sid skips the fence ROW while the
  outstanding sweep still blacklists the lineage's tokens (more
  revocation, never less); the logout's blacklist — its own
  guarantee — is untouched, and a DB failure on a LAWFUL row still
  fails the logout honestly (the P251 doctrine draws the line at
  claim lawfulness, never at write convenience).
- **L-F (the declaration)**: the int-sid successor's resource-layer
  fate is DECLARED and pinned — the access layer's `isinstance(str)`
  fail-closed refusal regardless of any fence row IS the doctrine
  (the platform mints str sids only; a raw int sid is a foreign
  mint; normalizing at the successor would silently legitimize
  foreign mints).

### Wave C — the survivor's own name (L-C + L-D + L-I)

- Every `survivors` entry carries the FULL PATH — the scope the
  mismatched/missing/errors arms print; the P292 a-series
  assertions re-aimed to the strictly-stronger full-path
  membership.
- The debris walk's `_evidence_twin_of` check: an AGED leftover
  that shares a named survivor's final-name prefix AND re-derives
  to the SAME digest rides the survivor verdict (spoken for +
  named) — never a "reclaim by hand" invitation in the same report
  that names its sibling a survivor. A different-digest leftover
  KEEPS its debris verdict (the never-chase doctrine stands).
- The two unpinned survivor sites (the compensating emit-outage,
  the broad-except reached_link), the cross-row DEDUPE, and the
  command's SURVIVOR line + summary count gain their pins (the
  print pin driven end-to-end through `call_command`).
- The SURVIVOR copy acknowledges the anchor-less shape (re-running
  alone never clears it — the manifest row needs its own
  hand-link); the summary line reads `report["survivors"]`
  directly (the same indexing shape as every sibling arm).

### Wave D — the probe's own honesty (L-G + L-H)

- The failure branch splits on `code != 0` FIRST: a FAILED probe
  (a psql/connection failure inside the container) answers its own
  copy ("the probe itself FAILED — the volume was never
  classified; fix the probe's connection, not the volume") — the
  P291 G-2 doctrine ("a failed probe is never permission to
  classify") extended to the health probe family. The
  healthy-banner count-mismatch keeps the stale-volume copy; the
  unparseable-banner diagnosis stands.
- `sql is P263_APPLY_PATH_STAMP_SQL` becomes `==` (identical
  today, refactor-proof — identity degraded silently under any
  refactor that routed the SQL through a string operation).

### Wave E — the copy's own pin (L-B)

- The apply gate's "the DDL apply is refused" copy (P292/E1) is
  pinned BEHAVIORALLY (the P291 d1 connection-refused fixture
  shape) — the plan's promised e1 test, delivered; the stamper's
  own twin keeps "the stamp".

### NO schema rung

v1.2.99 HOLDS — every fix is service/command/script level (the
P287/P290/P291/P292 precedent: a rung with no DDL is noise). The
census HOLDS 48/158 on both DBs.

## The measured gates (all green)

| Gate | Result |
| --- | --- |
| backend pytest | **5019/5019** (4996 + 23: the argv seam's completeness 5 [the dangling --rung-version + the dangling --applied-by, both end-to-end through the real argv; the non-canonical matrix — the 2-part, the stampable 4-part, the negative, the whitespace-split, the PEP-515 underscore, the plus-sign, the unicode digits, the leading zero — all refused typed; the canonical-earlier control; the current re-stamp control], the fence's own evidence + hardening 7 [the sweep's fence ROW asserted, the successor-propagation chain, the int-sid access declaration, the unlawful-user_id skip, the over-long-sid sweep (fence skipped, lineage still swept), the logout's unlawful-sid skip, the lawful zero-sid control], the survivor's own name 8 [the full-path survivor, the twin rides the survivor verdict, the different-digest control, the compensating emit-outage survivor, the post-link commit-failure survivor, the cross-row dedupe, the SURVIVOR print line + summary count, the unattributed control], the probe's own honesty 2 [the failed probe names its own failure + the healthy-banner control], the apply-gate copy pin 1; ZERO-SKIP, the canonical bare-`pytest` scope) |
| web vitest | **1389/1389** (169 files — no web surface change; the standing proof) |
| e2e | **86/86** (the canonical full runner `npm run test:e2e:full`, POST-CHANGE against the restarted P293 backend; the **58th consecutive** mobile-nav no-Tailwind-v4-bug proof — 17/17 + the live drawer contract measuring the aside's own computed `transition-property: transform, translate, visibility`, 9 links at 375×812, executed pre-wave at the localhost origin) |
| tsc / eslint / ruff ×3 | **0 / 0 / 0** (the SIM102 compound-condition fold + the import-order fix triaged in-step) |
| mypy | **0/0 product + 3428/3428 tests** (both ratchets hold; the product ratchet caught the FK-lookup type — the helper returns the UUID OBJECT, never the string) |
| schema | **v1.2.99 HOLDS** (no rung) |
| census | **48/158 HOLDS** (both DBs, the canonical framework-excluding probe) |
| badge | **6494** |
| corpus gates | **56/56** (the p213/p228/p233/p159/p216/p214 families — after the full corpus re-pin; the poster's stat-note backend figure re-aimed in-step) |
| screenshots | **5/5 PIL-verified** (all five hashes unique, non-blank, the drawer contract probe inside the capture) |

## The register after P293

| Item | Disposition |
| --- | --- |
| The S-L2 residue (the advisory-lock provable closure) | REGISTERED (a design wave the owner can call; the fence + the TTL remain the guarantees) |
| The apply-rung family's pre-flight gate (p245–p287 siblings) | REGISTERED (P293's Wave A lands the argv/triplet seam the whole family shares at the stamper; the family note now carries the rc==3 fatal trio p244/p249/p251 — fail-closed, benign) |
| The recovery-row unique-completes constraint | REGISTERED (needs a rung; the duplicate is benign) |
| The step-up family's sid alignment (mfa_service.py:1027 + webauthn_service.py:858 — truthiness gates, fail-closed, outside the fence family) | REGISTERED (NEW — an owner-callable doctrinal wave) |
| The cross-user logout RLS shape (the fence write's user_id vs the RLS GUC's caller under production RLS) | REGISTERED (NEW — pre-existing since P291, fail-loud) |
| The populated-volume rehearsal | The owner's z-mirror (NO rung to apply — the volumes stay at v1.2.99) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure | REGISTERED (unchanged) |
| The SB-I info family | REGISTERED (invariants; no action) |
| z-mirror rebuild; Django 6.1; branch protection | The owner's / skipped per instruction |
| The dev-mirror posture family | Ignored by design |
