# Remediation Plan — P112: the typed-handler narrowing batch

> **Date:** 2026-12-07 · **Sprint:** P112 · **Session:** 248
> **Source register:** the two independent audits
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md` (R1) and
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md` (R2) —
> re-validated finding-by-finding against the **P111-remediated**
> codebase BEFORE this plan was written (HEAD `983b323e`).
>
> **Baseline reproduced before any change:** backend **1895 passed ×2**
> (100.90s / 87.90s) · vitest **920/920 (113 files)** · tsc 0 · eslint
> 0 errors (1 pre-existing warning) · **e2e:full 81/81** (5.4m) ·
> mobile-nav **17/17 — the 52nd consecutive verdict: NO TailwindCSS v4
> bug** · rls_smoke **13/13** as `ledgersg_app` · the corpus gate 4/4 ·
> the Docker static gates 57/57 · ruff 0 tree-wide · the mypy ratchet
> 682/823 · the env sweep zero drift · the stack live (PG 17 :5432,
> Redis :6379 PONG, backend :8000 login 200, web :3000 307).

## 0. The validation ledger (every finding re-checked against the P111 code)

### The audits' register, re-validated this session

| Code | Claim | Verdict (against the P111 code) |
|---|---|---|
| **R2 M-01** | "39 broad excepts · 1 prod assert · 1 print() · scoped csrf_exempt" — the remedy: "Typed handlers + structured logs on payment/transmission/auth" | **CONFIRMED OPEN — THIS SPRINT.** The prod `assert` (payment_service:1212) was fixed by P95's typed guard (verified in code); `print()` was cut by P107 (zero prod prints — verified live); the csrf scope is the documented CSP-report seam. The LIVE residue: **44 unannotated `except Exception` sites** across `apps/` + `common/` + `config/` (the audit counted 53 tree-wide; 9 carry the P107 `noqa` annotations). Top files: `auth_service.py` 8 · `xml_validation_service.py` 6 · `membership_cache.py` 5 · `tenant_context.py` 4 · `peppol/tasks.py` 3 · `transmission_service.py` 3 · `reconciliation_service.py` 3 · `dashboard_service.py` 3 + 13 singles |
| R2 M-01 (the auth seam) | — | **A REAL DEFECT VALIDATED THIS SESSION:** `auth_service.refresh_token` (4 sites) catches bare `Exception` and re-raises `ValidationError(f"Invalid refresh token: {str(e)}")` — the raw SimpleJWT `TokenError` internals (algorithm details, token structure hints) leak into the API response body. The audit's "masked root causes" is here a *root-cause leak* |
| R1 M-06 | PINT-SG "validation" is a 13-assertion locally-authored subset, not the official rule set | OPEN — re-verified: the vendored `PINT-UBL-validation.sch` carries 20 rules, title "LedgerSG business-rule layer (P35)", the header itself registers what is "deliberately OUT … (registered, not faked)". Stays forward (the official artefact vendoring + the live AP round-trip) |
| R2 M-03 | access token in JS memory; MFA absent | OPEN — re-verified: no TOTP/OTP surface in auth_service/auth views. Stays forward |
| R2 L-02 | repo-wide query budget | OPEN — re-verified: zero `assertNumQueries` tests tree-wide. Stays forward |
| R1 M-08 | prescribed periods / F7 / F8 / IGDS | **FIXED (P111)** — the v1.2.19 columns, the offset arithmetic, the F7/F8 paths, the IGDS gate all verified this session |
| R2 M-02 | parallel-approval proof | **FIXED (P111)** — `test_parallel_approval_p111.py` standing |
| R1 H-01..M-07 + R2 H-01..H-06, M-04..M-07 | the P93–P111 batches | **FIXED** — re-verified through the green baseline matrix |

### The doctrine this sprint follows (the audit's own remedy, plus the repo's)

The audit's recommendation is *narrowing*, not elimination: a broad
except is legitimate ONLY where the failure is genuinely
"anything may break and the caller must not see it" (the cache
invalidation / audit-emission / email-delivery seams — the
already-annotated `noqa: BLE001` pattern with a WHY comment and a
`logger.warning`). Where the failure domain is KNOWN (SimpleJWT token
errors, lxml XML errors, redis cache errors, celery task errors), the
handler must be TYPED — the audit's "typed handlers" — and the
re-raise must never forward raw library text to the client.

## 1. The work items (TDD, RED-first)

### P112-A — the auth error-text leak fix (the real defect)

- **A1 —** `refresh_token`'s four `except Exception as e: raise
  ValidationError(f"Invalid refresh token: {str(e)}")` sites narrow to
  `except TokenError` (SimpleJWT's own base for malformed/expired/
  blacklisted-structurally tokens) — and the ValidationError carries a
  FIXED message ("Invalid or expired refresh token."), never `{str(e)}`.
  The `from e` chain keeps the root cause in the server log for
  forensics; the client sees only the fixed text (the repo's own
  register-response doctrine: "byte-identical whether … or not").
- **A2 —** the remaining auth_service sites (logout blacklist
  idempotency, audit emission, verification email — the
  already-documented "must never fail the caller" seams) gain the
  `# noqa: BLE001` annotation + the typed-first shape where the
  domain is knowable (e.g. `redis.RedisError` for the cache seams).

### P112-B — the typed-handler sweep (the 44 sites, file by file)

- **B1 —** every site gets ONE of exactly three treatments, decided
  per-site by the failure domain (the audit's own triage):
  1. **TYPED** — the except clause names the real exception(s)
     (lxml's `etree.XMLSyntaxError` / Schematron errors; redis's
     `RedisError`; celery's `OperationalError`; Django's
     `IntegrityError`/`DatabaseError`; requests/httpx transport
     errors); unknown escapes chain to the 500 path (fail-closed, not
     silently swallowed);
  2. **ANNOTATED BROAD** — `except Exception:  # noqa: BLE001 — <the
     why>` where the seam is genuinely "never fail the caller" (the
     cache/audit/email seams — the existing P107 pattern);
  3. **REMOVED** — the try/except wraps code that cannot raise the
     feared failure (dead defensiveness; the narrowest treatment).
- **B2 —** every surviving site logs STRUCTURED (the audit's
  "structured logs"): `logger.warning("...: %s", e)` with the
  module-qualified logger, `exc_info=True` where the stack matters —
  never `print`, never f-string interpolation into the log call.
- **B3 —** the peppol transmission/acknowledgement seams keep their
  FAILED/RETRY state machine untouched — only the handler TYPE and
  the log shape change (no behavioural drift; the P97 egress-contract
  tests are the pin).

### P112-C — the standing gate + the in-step pins

- **C1 —** `tests/invariants/test_typed_handlers_p112.py` (~20 tests,
  RED-first): the auth leak fix (a malformed refresh token returns the
  FIXED message — `assert "algorithm" not in body` / the exact
  message; an expired token likewise; a blacklisted token likewise),
  the typed-handler contract for the known domains (the xml validation
  service raises typed errors on malformed XML; the membership cache
  seam swallows a redis failure and serves; the peppol transmission
  FAILURE path is unchanged), the TREE-WIDE gate: **zero unannotated
  `except Exception`** in `apps/` + `common/` + `config/` (the
  regex-count gate — the count may only go DOWN from 44 to 0
  unannotated; the annotated set is allowed but frozen by the same
  gate at its post-P112 count).
- **C2 —** the corpus manifest + the six status surfaces
  (1895 → 1895+N).

## 2. The verification gate (POST-change, the full table)

pytest full ×2 (1895+N) · vitest 920 (no web-code change expected —
re-run to prove) · tsc 0 · eslint 0/0 · ruff 0 (the BLE001
annotations must satisfy the existing ruff config) · mypy ratchet
≤682/823 · **e2e:full 81/81** (the auth-path specs are the pin: the
login/refresh/logout journeys must pass byte-identical — the leak fix
changes only malformed-token error text, which the e2e suite does not
assert verbatim) · the mobile-nav probe (the 53rd verdict) ·
rls_smoke 13/13 · the corpus gate 4/4 (the manifest bumped FIRST) ·
the Docker static gates 57/57 · the env sweep zero drift · the
screenshots (the canonical session-248 set) pixel-verified.

## 3. Registered forward (deliberately not executed)

The live Docker build-and-boot proof (daemon-equipped host) · the
PINT-SG official artefact vendoring + the live AP round-trip
(R1-M-06) · MFA (R2-M-03) · the repo-wide query budget (R2-L-02) ·
L-06 hermetic posture · the PAD/doc-corpus archival refactor · the
directly-exempt attribution leg + the annual true-up + the reg-33
numerator rules (the P109 residuals) · the F7 annual-consolidation
mode · the F8 straddling-supplies computation · IRAS API filing
integration · F-13.
