# REMEDIATION_PLAN_2026-12-30 P332 — the schema file's populated-database guard (r4's S-4) + the v1.2.108 posture rung (r4's S-1 + S-5) + the P331 review follow-through

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no mirror
feedback landed; act only on outcome/results feedback); Django 6.1 the
standing skip; z_sandbox dev/demo warnings ignored BY DESIGN (do not
change the z_sandbox dev env settings); `skills/` excluded from code
checking, testing, compilation.

**Register sources, all re-validated at source this session (2026-12-30)
against the P331 tree (`c065c89d` + the owner's `f888534a`, which carries
only `docs/session_668.md` — the owner's verbatim record of the P331
completion; NO new independent audit reports landed):**
- the five `2026-12-29` reports re-validated — every row P330/P331 closed
  reads CLOSED at source; the registered rows re-validated one by one;
- the P331 diff under fresh eyes — two own checks (the login serializer
  already allows a 64-char `totp_code`, so the grouped recovery code is
  deliverable end-to-end; the reseal command's failures still reach the
  console through the root handler) + an INDEPENDENT review of the code
  diff (no critical/high/medium finding; one LOW note — taken as Wave C);
- the environment: the full-survival shape (PG at rung 1.2.107, Redis,
  both dev servers, the ssh shim, chromium) — the readiness probes
  sufficed.

## §0 Validation ledger

| Row | Claim | Validated at source | Disposition |
|---|---|---|---|
| r4 S-4 | the schema file opens with `DROP SCHEMA … CASCADE` ×7 — a bare reload over a populated database destroys it | lines 92–98; every documented load path starts from a FRESH database (the setup script, the docker initdb, the drill's scratch names, the p227 scratch check); the §16/§17/§15c section re-grants are sed-extracted and never execute the head; psql `\if` already in use (owner_password/app_password) | **Wave A** |
| r4 S-1 | `core.organisation.chk_igds_evidence` is NOT VALID | `convalidated = f` on both live databases; ZERO violating rows (7 / 204 organisations) | **Wave B** |
| r4 S-5 | `ledgersg_app` retains a dead table-level INSERT grant on `audit.event_log` | live ACL `INSERT, SELECT`; both writers (`audit.append_event`, the `audit.log_change` trigger) are SECURITY DEFINER; a direct insert is RLS-refused | **Wave B** |
| r4 S-2 / S-3 | the rung-ledger checksum is not a state fingerprint; two fresh-boot rows read `STANDALONE-UPGRADE` | unchanged | REGISTERED (design / cosmetic) |
| P331 review note | the P331 postcondition `prosrc LIKE '%RECOVERY_CODE_USED%'` also matches the explanatory comment inside the function body | the P331 comment names the word; a removed whitelist entry would still pass the probe | **Wave C** |
| P331 follow-through | the grouped recovery code is deliverable end-to-end | `LoginSerializer.totp_code` carries `max_length=64`; the service normalises spaces/dashes | CLOSED at source — pin |
| P331 follow-through | the reseal command still reports useful detail | the root logger's console handler carries the `logger.error` detail; the command prints the failed device ids | CLOSED at source |
| r4 I-01 (alert role) | the step-up error lacks `role="alert"` | the shared `Alert` carries it (P331) | NOT REPRODUCING — pin |

## §1 the validated register

### A (LOW, data-loss class — the populated-database guard, r4's S-4)

`database_schema.sql` destroys a populated database when loaded over
it. **Fix:** before the DROP block the load probes `pg_tables` and
REFUSES a populated database (`ON_ERROR_STOP` aborts; nothing is
touched) unless the operator passes `-v ledgersg_force_reload=1`. RED: a
real-PG rehearsal on a scratch database — a bare second load returned 0
after wiping a planted sentinel → GREEN: the load aborts before the DROP
block, the sentinel and the schemas survive, the flagged load reloads
deliberately. Docs: DEPLOYMENT's NEVER warning gains its mechanical
backstop; the dev-sandbox skill's test-DB reload procedure carries the
flag.

### B (LOW/INFO — the v1.2.108 posture rung, r4's S-1 + S-5)

`chk_igds_evidence` VALIDATED (a violating row refuses the rung loudly);
the dead INSERT grant REVOKED (the append-only guarantee no longer leans
on RLS policy state). Function- and ACL-level moves are census-blind —
the census HOLDS 48/158. `scripts/apply_p332_rung.py` (the p325 twin-
source doctrine, anchored on the block's own notice line because the
P325 guard reads "the first DO after its banner"); THE_CHAIN extended;
the ~49 header/changelog/ledger pins re-aimed to v1.2.108; the §15 GRANT
line loses INSERT; `test_app_role_lane_p276` c6 re-pinned (and gains the
direct-INSERT refusal probe); the container-lane mirror (two steady-state
probes + `verify_p332_rung_or_die` + the orchestrator's 2.51.0 entry).
Applied + stamped on both live databases. The P64/P65 rows that prove a
direct insert into the audit log is refused were re-aimed in-step: the
refusal now comes from the missing table privilege ("permission
denied") BEFORE the RLS policy — the stronger, earlier mechanism; the
rows accept either refusal.

### C (LOW — the P331 review follow-through)

The P331 postconditions (the applier's `_VERIFY_WORD`, the initdb mirror,
the health probe, the docker text pin) match the WHITELIST MEMBER
(`'RECOVERY_CODE_USED')`) — never the bare word the function body's own
comment also names.

## §2 Execution order

A → B → C, then the gates (pytest, vitest, tsc, eslint, ruff ×3, the
mypy ratchets, e2e, the drill, rls_smoke, the env sweep, npm audit, the
mobile-nav live audit), the screenshots, the corpus re-pin (manifest
P332/session_669, CHANGELOG 3.153.0, the version cells, every count
surface, the docker family), the worklog, the session_669 log, the
commit, the SSH-wrapper push.

## §3 Standing rows (unchanged unless re-classified above)

- C-01 (the dev-mirror signing root + the runner fallback) / C-02 /
  H-01 — owner-side / the intentional dev-demo posture.
- H-03 proper (the InvoiceNow transaction-date clock + cohorts) and
  report 5's H-05 (the effective-dated F5/F7 form-version model) —
  tax-owner ruling; H-06's broader GL reconciliation — accounting-owner
  design.
- r4's L-02 (re-auth failures count toward the account lock), L-03 (the
  SameSite-only refresh/login CSRF posture), L-04 (the `service`
  profile's MFA boot gates), L-05 (the per-user step-up window across
  organisations), and L-06's enrolment-expiry / recovery-regeneration
  members — design rows for their own waves.
- r4's S-2 (the rung-ledger checksum semantics) and S-3 (the two
  `STANDALONE-UPGRADE` provenance labels) — registered.
- M-03 branch protection; L-02 Cloudflare beacon; L-03 pillow (13.0.0
  stays latest); the full v1.2.89 history replay (registered CI
  follow-up); the hooks-tier coverage pin never lowered; L-5 rejected.
