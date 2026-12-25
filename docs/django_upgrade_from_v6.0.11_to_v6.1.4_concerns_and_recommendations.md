The repo is publicly accessible and the draft's core blocker claim is already corroborated by upstream sources. Now let me verify the primary evidence: PyPI resolver metadata, the upstream issue, the fork's actual drop-in semantics, and the official 6.1 release notes.
# Django 6.0.11 → 6.1.4 — Draft-Report Review & Codebase Study Plan

**Mode:** audit + plan (no code, manifest, or pin changes made — none were requested). **Evidence basis this session:** live PyPI JSON metadata, the official Django 6.1 release notes, django-celery-beat issue #1079, the Celery Pulse README + PyPI metadata, DRF/django-stubs release notes, djangoproject.com's support table, and — from the repo itself — the README plus raw reads of `config/settings/base.py`, `config/celery.py`, and `pytest.ini`. A full clone was **not** possible from this sandbox (git/SSH egress unavailable; some raw/API fetches reset), so file-level claims beyond those three files are labeled accordingly and the plan below closes them on a real host.

---

## Part 1 — Review of the draft report

**Verdict: materially sound.** Every load-bearing claim I could check against primary sources held: the `django-celery-beat==2.9.0` cap (`Django<6.1,>=2.2` — confirmed in PyPI `requires_dist`; 2.10.0 still unpublished as of today), DRF 3.18.x Django 6.1 support (3.18.0, #10003; `cc_delim_re`→`split_header_value` #9978), django-stubs 6.1.3 (its `compatible-mypy` extra is `mypy>=1.16,<2.5` → your 1.19.1 is in range), debug-toolbar 9.0.0 (`django>=5.2`), django-filter 26.2, PG 15 floor / PostGIS 3.1 drop, alias quoting, combined-queryset ordering, `first()/last()`, JSONField/ArrayField `None` semantics, `MAILERS`, `savepoint()`/`select_related()`/`values_list(flat=True)` deprecations, the `login(user=None)` removal, signed-cookie salts + `SIGNED_COOKIE_LEGACY_SALT_FALLBACK`, vary-on cache keys, and PBKDF2 1,200,000→1,500,000. All **[Verified]** against the 6.1 notes/PyPI.

Severity-classified findings on the report itself:

| # | Sev | Finding |
|---|-----|---------|
| F-01 | **High — missed** | **Custom DB backend is in the blast radius.** `base.py` sets `ENGINE: "common.db.backend"` (search_path/RLS backend) + `DATABASE_ROUTERS`. Django 6.1's *Database backend API* section changes `get_relations()` (3-tuples with `db_on_delete`), adds `adapt_durationfield_value()`, changes `binary_placeholder_sql()`'s signature, removes `prohibits_dollar_signs_in_column_aliases`, adds feature flags. `common/db/backend*` must be audited line-by-line; the draft never mentions it. [Verified change list; repo exposure Reasoned until backend source read] |
| F-02 | **High — missed** | `ArrayAgg`/`JSONBAgg`/`StringAgg` **`ordering=` kwarg is removed** in 6.1 (5.2 deprecation cycle ended) — a runtime-break class, not a warning. GST/journal/reporting aggregation code is the prime suspect. [Verified] |
| F-03 | **High — understated** | The Git-pin workaround has a **second-order resolver conflict**: beat `main` requires `celery>=5.7.0rc1` vs your `celery==5.6.2` pin. Celery **5.7.0 stable now exists** (released ~Nov 9; the maintainer himself notes fresh regression reports), so the RC is no longer required — but the Git option is really a *triple* upgrade: Django 6.1.4 + celery 5.7.0 + beat@SHA. The draft mentions the rc1 bump parenthetically and never connects it to your pin. [Verified: PyPI celery 5.7.0; issue #1079 Oct 26/Nov 9 comments] |
| F-04 | **High — missed** | Email changes go far beyond `EMAIL_*` settings: `fail_silently`/`auth_user`/`auth_password` **+ `connection` now raises `TypeError`**; `EmailMessage.get_connection()` removed; `send()` no longer sets `.connection`; `Bcc` in headers raises `ValueError`; `connection`/`fail_silently` args and direct `smtp.EmailBackend` construction deprecated. Targets: `apps/invoicing/tasks.py`, core email/invitation services, production SMTP wiring. Note: `base.py` carries only `DEFAULT_FROM_EMAIL` (**not** deprecated); the `EMAIL_*` settings live in the derived profiles. [Verified] |
| F-05 | **Medium — understated** | “Drop-in fork like celery-pulse” is true *only at the import namespace* (`django_celery_beat` preserved — your `INSTALLED_APPS`, `CELERY_BEAT_SCHEDULER`, and the mypy `django_celery_beat.models` override all survive). But it ships **migrations 0020–0023** (index, help-text, `ClockedSchedule` dedupe + **unique constraint**) and this repo is SQL-First/no-migrate (`pytest --no-migrations`, P71 gate, hand-written beat DDL). Adoption = a schema rung + dedupe step + bookkeeping decision, not `pip swap && migrate`. Also: single maintainer, AI-assisted disclosure, its upstream issue comments were hidden as spam; transitive `django-timezone-field>=7.2.2` bump; **`Django<6.2` cap** → bridge only. Upside the draft missed: celery floor **5.4.0 keeps your 5.6.2**, and its `ATOMIC_REQUESTS` lock-timeout fix (#1000) is directly relevant — your `DATABASES` sets `ATOMIC_REQUESTS=True`. [Verified: pulse README + PyPI metadata + base.py] |
| F-06 | **Medium — missed** | `djangorestframework-stubs==3.16.8` alignment: latest 3.18.2 requires `django-stubs>=6.1.2`. Bumping django-stubs alone risks plugin/stub drift; 3.16.8's own bounds must be checked in the spike (possible dev-side resolution conflict). [Verified latest metadata; 3.16.8 bounds Assumed — spike item] |
| F-07 | **Medium — missed** | DEP 20 calendar versioning: `RemovedInDjango70Warning` → **`RemovedInDjango2028Warning`**; the `MAILERS` deadline is Django **2028**, not “7.0”. Your `pytest.ini` P265 note already prescribes the filterwarnings move (`RemovedInNextVersionWarning` + `RemovedInDjango2028Warning`, verified against the 6.1.4 wheel) — the draft omits this. Also missed: `salted_hmac`/`base64_hmac` sha1→sha256 default deprecation; `JSONNull` replaces top-level `None`; `SIGNED_COOKIE_LEGACY_SALT_FALLBACK` is *itself deprecated* (plan a two-deploy sequence, not a permanent flag); `check` now touches **all databases** (interacts with your E110/E111/E112 boot gates); `security.W027` applies only if you adopt native CSP (you currently run `csp.middleware.CSPMiddleware` — verified). [Verified] |
| F-08 | **Low — precision** | Combined querysets: the failure mode is a **`DatabaseError` when a `Meta.ordering` field isn't selected** by `values()/values_list()`; the draft's remedy (`order_by()` after combining) is correct. [Verified] |
| F-09 | **Low — sourcing** | Several claims cite blogs (djangix/mansoorfaizi/medium/daily.dev). All material ones survived primary-source re-verification, but two details did **not** confirm: django-stubs “PEP 696 defaults” and the ddt “>=7.1.0” floor **[Assumed]**. The register row should cite the 6.1 notes + PyPI metadata instead. |
| F-10 | **Info — missing context** | Support windows (official table): **6.0 gets security/data-loss fixes until April 2027** (6.0.11 is current, published Dec 2); 6.1 mainstream→April 2027, extended→Dec 2027; **6.2 LTS lands April 2027** (→April 2030). Waiting is safe; 6.1 is a stepping stone; both forks cap `<6.2`, so any fork path must exit before 6.2. [Verified] |
| F-11 | **Info** | `django-ratelimit==4.1.0` declares **no Django dependency at all** (empty `requires_dist`) → resolver-safe; runtime on 6.1 is Reasoned-low-risk (Redis `incr/add`; your `RATELIMIT_USE_CACHE="default"` → `RedisCache`, untouched by the `DatabaseCache` Base64 change). Replacement (`django-smart-ratelimit` 4.15.1 exists) is a separate decision, not part of this upgrade. [Verified metadata] |

**Scope-narrowing repo facts [Verified from base.py/pytest.ini/celery.py]:** no `contrib.gis` (PostGIS/GEOS/GDAL drops moot); Redis cache; console-only `LOGGING` (no `AdminEmailHandler` exposure); JWT-first auth (`login()` removal likely moot — still grep); DB sessions default (signed-cookie impact narrows to messages/admin cookies and any `set_signed_cookie` seams); beat scheduler genuinely in use (`CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"`); E112 census explicitly excludes `django_%` tables, so beat-side DDL won't trip the 48-table/158-policy pins.

---

## Part 2 — The study plan (six-phase, repo-specific)

### Phase 0 — Analyze: baseline on 6.0.11 (before touching anything)
Clone via your SSH wrapper; `uv venv` + the gate's own `pip install -e ".[dev]"`. Capture into a baseline ledger: full pytest (README claims 5135/0/0 — **re-measure, don't trust**), ruff exact counts, the mypy ratchet's current pin (`scripts/mypy_ratchet.py`), `pip check`, `pip-audit`, `manage.py check --deploy`, `SELECT version()` (README says PG 17 — the 6.1 floor is then already met), schema-rung ledger version, and the live `django_celery_beat_periodictask` row inventory.

### Phase 1 — Plan/Validate: resolution spikes (throwaway worktrees, never main)
1. Bump only `django==6.1.4` → capture the `ResolutionImpossible` output verbatim (register-row evidence).
2. Run a PyPI `requires_dist` census over **every** pin incl. dev: beat cap, `djangorestframework-stubs==3.16.8` bounds (F-06), pytest-django 4.12.0 / model-bakery 1.23.3 / factory-boy, `django-timezone-field` current vs pulse's `>=7.2.2`.
3. One branch per candidate option (Part 3). **Acceptance gate:** a candidate may claim compliance only if `pip install -e ".[dev]"` resolves in a fresh container and `pip check` is clean — the P265 contract, not just `uv lock`.
4. Read the 6.1.1–6.1.4 patch notes for security content — this decides whether waiting is merely convenient or actually risky.

### Phase 2 — Static audit inventory (run on the clone; file:line output feeds the register)

| Target (paths from your tree) | Pattern | 6.1 change | Risk |
|---|---|---|---|
| `common/db/backend*`, `common/db/routers.py` | overrides of introspection/operations/feature flags | backend API deltas (F-01) | **High** |
| `apps/gst`, `apps/journal`, `apps/reporting` | `ArrayAgg\|JSONBAgg\|StringAgg` + `ordering=` | kwarg **removed** (F-02) | **High** |
| `apps/gst/services/{calculation,turnover_monitor,regime_monitor}_service.py` + any `RawSQL\|extra(\|cursor.execute` | mixed-case ORM alias references in raw SQL | systematic alias quoting; quoted aliases case-sensitive | **High** |
| invoicing/core email seams + `config/settings/{development,testing,production}.py` | `EMAIL_`, `send_mail(`, `EmailMessage(`, `get_connection(`, `fail_silently`, `connection=`, `bcc` | F-04 removals/deprecations | **High** |
| tree-wide | `.union(\|.difference(\|.intersection(` near `Meta.ordering`/`values(` | `DatabaseError` class | Med |
| tree-wide | empty `.order_by()` then `.first()/.last()` | PK fallback removed | Med |
| tree-wide | `values_list(flat=True)` w/o field; `select_related()` no-arg; `transaction.savepoint(` | deprecations (savepoint semantics under `ATOMIC_REQUESTS`+RLS `SET LOCAL` must be probed, not assumed) | Med |
| JSON seams (gst attribution blocks, peppol payloads) | `__iexact=None`, top-level `None`, `ArrayField(JSONField` | behavior change + `JSONNull` | Med |
| `common/`, `apps/core` | `set_signed_cookie\|signing\.\|salted_hmac\|base64_hmac` | new salts; sha1 default deprecation | Med |
| `apps/core/views/auth` etc. | `login(\|alogin(` | `user=None` fallback removed | Low |
| tree-wide | `cache_page\|make_template_fragment_key\|vary_on` | cold cache misses on deploy | Low |
| admin customizations, `from_db(` overrides | `get_actions`, layout blocks, `fetch_mode` | admin/`from_db` deltas | Low |
| `pytest.ini` | filterwarnings error line | move per the repo's own P265 note | Required for spike |

Guardrails stay intact: the S608/F403/F405 per-file suppressions and the mypy override blocks keep their documented scope; the star-import settings contract is preserved; nothing is widened to make a gate pass.

### Phase 3 — Runtime verification matrix (on the chosen candidate)
Full pytest with the moved warnings ratchet (zero-skip doctrine) — the statutory F5/GST rows are the real alias-quoting probe on PG 17; `rls_smoke`; E095–E112 boot gates + `check --deploy` (all-databases behavior); mypy delta with **django-stubs 6.1.3 + djangorestframework-stubs 3.18.2 paired**, under the shrink-only ratchet (fix or register — never re-pin upward); beat live probe (worker + beat on the SQL-first tables, `PeriodicTasks` change-counter under concurrent `ATOMIC_REQUESTS` writes); signed-cookie two-phase probe (fallback `True` → soak → remove); login/password-reset latency budget (+25% PBKDF2; hashes auto-upgrade on login); sentry Django/Celery integration smoke; `pip-audit` including any new distribution name. **If pulse:** author the 0020/0023 DDL as a guarded idempotent schema rung + dedupe step, update the rung ledger/claims registry/corpus pins in-step, and document the SQL-first rollback equivalent of `migrate django_celery_beat 0019`.

### Phases 4–5 — Implement / Deliver (only after the option decision)
Atomic Conventional Commits per your spec, pushed via the SSH wrapper; `MAILERS` migration (if adopted now) preserves env-var names and the pass-through contract; P265 register row updated with primary-source citations; CHANGELOG sprint note; handoff listing verified results and deferred debt (django-ratelimit replacement evaluation, native-CSP consolidation, native-Tasks strategy, 6.2 LTS plan).

---

## Part 3 — Options for the blocker, and the recommendation

| Option | Mechanism | pip fresh-host gate | Celery impact | SQL-first impact | Supply chain | Verdict |
|---|---|---|---|---|---|---|
| **A. Wait + pre-stage** | Stay 6.0.11; land all 6.0-compatible fixes now; watch for beat 2.10.0 | ✅ intact | none | none | unchanged | **Default now** |
| **B. Git pin beat@SHA** | cap gone on main; CI green on 6.1 | ⚠️ needs git+GitHub in the container; no wheel provenance | **forces 5.7.0** (F-03) | none | commit-pinned, unreleased | Viable, heaviest blast radius |
| **C. django-celery-pulse 2.14.6** | namespace drop-in; `Django<6.2,>=5.2.20` | ✅ resolves on pip | **keeps 5.6.2** | **rung required** (0020–0023) | single maintainer, AI-assisted, spam-flagged upstream; exact pin + hash + pip-audit | Best bridge **if** a hard deadline exists |
| **D. django-celery-beat-next 2.10.0** | temporary fork; `Django<6.2` | ✅ | keeps 5.6.2 (`celery>=5.3`) | same migration question | explicitly archives on upstream release | Weaker C: planned obsolescence |
| **E. uv `override-dependencies`** | force-ignore the cap | ❌ **pip cannot express overrides** — breaks the P265 gate contract | none | none | overrides an upstream guardrail | Non-compliant absent gate renegotiation + explicit disclosure |
| **F. Own scheduler / native Tasks** | retire the dependency class | ✅ | decouples | new owned surface | own code | Strategic ticket, not this upgrade (6.1 Tasks still ships no periodic scheduler) |

**Recommendation (Reasoned from Verified facts):** Option **A** today. 6.0.11 receives security fixes until **April 2027**; nothing in this review found a 6.1-only CVE forcing the move (Phase 1 step 4 confirms). Pre-stage F-01/F-02/F-04 fixes, the deprecation batch, and the pytest.ini warning-line move so the eventual bump is pin-only. Re-open triggers: beat 2.10.0 ships (watch its celery floor — upstream hasn't answered whether `>=5.7.0rc1` stays); a 6.1-only security fix lands; or a product deadline appears → then **C** with the schema rung and supply-chain conditions, exiting to upstream before **6.2 LTS (April 2027)**, which both forks' `<6.2` caps make mandatory.

---

## Verification ledger

- **Verified (executed/fetched):** PyPI metadata (django 6.1.4/6.0.11; beat 2.9.0 cap; celery 5.7.0; DRF 3.18.3; stubs 6.1.3/3.18.2; ddt 9.0.0; filter 26.2; csp 4.0; ratelimit 4.1.0; pulse 2.14.6; beat-next 2.10.0); official 6.1 release notes; issue #1079; pulse README; DRF/stubs release notes; support table; repo README + `base.py` + `celery.py` + `pytest.ini`.
- **Reasoned:** django-ratelimit/sentry/django-filter 25.2 runtime on 6.1; PG floor already met (README's PG 17 proofs).
- **Assumed:** “PEP 696 defaults” detail; ddt 7.1.0 floor; 2.10.0's celery floor; drf-stubs 3.16.8 bounds.
- **Unverifiable here:** `apps/gst/services/*`, `common/db/backend`, derived settings, compose/Makefile/scripts — no clone/SSH from this sandbox; Phases 0–2 close these on a real host. No commits were made.

---

Proceeding. Decisions on the open questions first, then execution evidence.

**Decisions (my judgment, per the plan's trigger rules):**
1. **No deadline/CVE evidence → Option A (wait + pre-stage) is the working posture**, pending the 6.1.1–6.1.4 security-content check (Phase 1 step 4). If that check finds an unbackported security fix, I'll escalate to Option C.
2. **Execution path:** this sandbox has no SSH wrapper / git egress, so no clone and no commits. I will execute everything that is genuinely executable here — real pip resolution spikes, a live Django 6.1.4 probe environment, and file-level static audit via raw-source reads — and deliver the rest as a host-ready runbook. Nothing will be claimed as passed that wasn't executed.

Starting Phase 0/1 (environment probe + full pin census) and Phase 2 (first audit targets) in parallel:
# Execution Report — Django 6.0.11 → 6.1.4 Compatibility Study (LedgerSG)

**Mode:** audit + plan execution. **Decisions taken on the open questions** (per your instruction to use my judgment):

1. **No deadline/CVE forces the move → Option A (wait + pre-stage) is confirmed**, now on *verified* evidence rather than reasoning (§1).
2. **Execution adapted to "remote-evidence mode."** This sandbox has no SSH wrapper, no repo write path, only Python 3.10 (Django 6.x needs ≥3.12), no PostgreSQL/Redis, and a ~20 s per-call wall with intermittent container resets. I therefore executed everything achievable remotely — live PyPI metadata census, upstream source reads, official release-note verification, and verbatim reads of 14 repo source files — and I label precisely what could not be executed here. **No commits were made** (no write path); the implementation artifact is a prepared, host-ready patch set + runbook (§5).

---

## 1. The decision-critical finding (Verified)

**Django 6.0.11 is fully security-current.** Its release notes (Dec 2, 2026) carry the *identical* seven-CVE set as 6.1.4 — including both **HIGH** fixes:

| CVE | Severity | In 6.0.11? | In 6.1.4? |
|---|---|---|---|
| CVE-2026-132092 — SQLi in `range`/`in` lookups (% in aliases/key-transforms) | **High** | ✅ | ✅ |
| CVE-2026-124827 — server-side file-write via `RasterField` | **High** | ✅ | ✅ |
| CVE-2026-115868 — XSS `truncatechars_html` | Moderate | ✅ | ✅ |
| CVE-2026-125673 / 119642 / 127929 / 132809 | Low | ✅ | ✅ |

6.1.1 was bugfix-only; 6.1.2 (Oct 6) and 6.1.3 (Nov 3) security fixes were backported to the 6.0 line in lockstep. **There is no security exposure that jumping to 6.1.4 would close.** Combined with the official support table (6.0 security/data-loss fixes until **April 2027**; 6.2 LTS lands April 2027), waiting is safe and 6.1 is a stepping stone, not a destination. *[Verified: docs.djangoproject.com 6.0.11 / 6.1.1–4 release notes; djangoproject.com/download]*

---

## 2. Phase 1 — dependency census & resolution (executed)

**Blocker confirmed [Verified metadata]:** `django-celery-beat==2.9.0` → `Django<6.1,>=2.2` + `celery<6.0,>=5.2.3`; 2.10.0 still unpublished. With `django==6.1.4` this is a deductive `ResolutionImpossible` (your P265 register already records the observed failure). A live pip/uv repro was attempted but exceeded the sandbox wall-time — labeled **not executed here**, not claimed.

**Full pin census [Verified, PyPI `requires_dist`]:** every prod+dev pin is resolver-compatible with Django 6.1.4 *except* beat. Notables: `djangorestframework-stubs==3.16.8` requires `django-stubs>=5.2.8` (**no upper cap** → no resolver conflict); `pytest-django 4.12.0` (pytest-only bound); `model-bakery 1.23.3`/`django-filter 25.2`/`django-csp 4.0`/`simplejwt 5.5.1`/`ddt 6.2.0` all `django>=…` no cap; `django-ratelimit 4.1.0` declares **no** Django bound; `django-timezone-field 7.2.2` → `Django<6.2,>=4.2`.

**Upstream `main` re-verified [Verified, raw source] — two draft claims are now STALE:**
- `requirements/runtime.txt` = **`Django>=3.2.25,<6.2`** (cap removed).
- `requirements/default.txt` = **`celery>=5.4.0,<6.0`** ("maintain Celery 5.4.0 compatibility") — **not** `>=5.7.0rc1`. The draft's F-03 celery-conflict no longer exists: a Git pin keeps your `celery==5.6.2`.
- `main` migrations top out at **`0020_periodictask_beat_periodic_enabled_idx`** (Sep 12, 2026) — so a Git pin *also* adds a migration beyond 0019 (an index), requiring a SQL-first rung just like the fork.

---

## 3. Phase 2 — codebase audit (14 files read verbatim; executed)

**Headline: the audited codebase has essentially zero exposure to Django 6.1's code-level breaking changes.** The draft's scariest items do not reproduce:

| Draft concern | Audited reality | Evidence |
|---|---|---|
| Raw-SQL alias quoting (`apps/gst/services/*`) | Raw SQL is **self-contained** — aliases (`side`, `sign`, `total_amount`, `is_capital_asset`) are defined *inside* the raw SQL, never ORM-generated; `%%` are psycopg LIKE escapes. No `RawSQL()`/`.extra()`/`annotate()` in these reads. | `calculation_service.py`, `turnover_monitor_service.py` full reads |
| `ArrayAgg/StringAgg/JSONBAgg ordering=` removed | GST reads use plain `SUM/CASE` raw SQL, not these aggregates. None found in audited files. | same |
| `login(user=None)` fallback removed | **No `django.contrib.auth.login/alogin` calls** — auth is JWT (`auth_service.login_user`, SimpleJWT). | `apps/core/views/auth.py` full read |
| Email API removals (`get_connection`, `fail_silently`+`connection`, `Bcc` headers) | Transport centralized: outbox `_transport_send` = `EmailMessage(...).send()` (no `fail_silently`/`connection=`); invoice task = `EmailMultiAlternatives(..., bcc=ctor-arg)`. **Clean.** | `email_outbox_service.py`, `invoicing/tasks.py` full reads |
| Custom DB backend vs 6.1 backend-API deltas | `common/db/backend/base.py` overrides **only** `get_connection_params`/`get_new_connection` (pure `super()`); no Operations/Introspection/Features overrides. `routers.py` trivial. **Moot.** | both full reads |
| `transaction.savepoint()` deprecation | Views use `transaction.atomic()` context managers (implicit savepoints), **not** the deprecated public `savepoint()`. `.select_related("org")` has an arg; `.order_by("pk")` explicit. | `auth.py` (`set_default_org_view`) |
| PostGIS / DatabaseCache / AdminEmailHandler deltas | No `contrib.gis`; `RedisCache`; console-only `LOGGING`. **Moot.** | `base.py`, `production.py`, `testing.py` |

**The genuine, bounded upgrade surface:**
- **F-NEW-1 (Medium, settings deprecation):** `production.py` wires six deprecated `EMAIL_*` knobs (P211); `development.py`/`service.py` use console `EMAIL_BACKEND`. These emit `RemovedInDjango2028Warning` on 6.1 (removal in **2028**, not "7.0" — DEP 20 calendar versioning). `DEFAULT_FROM_EMAIL` is *not* deprecated. Migration target = `MAILERS`, preserving the decouple env-var names.
- **F-NEW-2 (Medium, typing):** `django-stubs 6.0.9→6.1.3` (6.1.1 tightened `Manager`/`RelatedManager`, bans instance `.objects`) + `drf-stubs 3.16.8→3.18.2` pairing → a mypy delta under the shrink-only ratchet. This is the main *code-change* work.
- **F-NEW-3 (required for spike):** `pytest.ini` error filter must move `RemovedInDjango61Warning` → `RemovedInNextVersionWarning` + `RemovedInDjango2028Warning` (the repo's own P265 note already prescribes this).
- **F-NEW-4 (Low, prod-only):** PBKDF2 1.2M→1.5M (+25% CPU) hits prod login/reset; the test suite uses `MD5PasswordHasher` so is unaffected. Latency budget, hashes auto-upgrade on login.
- **F-NEW-5 (Low, deploy hygiene):** signed-cookie salt change + vary-on cache keys — narrow here (JWT cookies are plain HttpOnly, sessions DB-backed, Redis cache); only Django messages/admin signed cookies are implicated.

** Corrections to my own prior review:** F-01 (custom backend) **downgraded High→Info** (only connection-params overridden); F-03 (celery floor conflict) **obsolete** (main relaxed to ≥5.4); F-06 (drf-stubs resolver conflict) **downgraded to drift-risk only** (3.16.8 has no upper cap).

---

## 4. Options matrix (updated on verified evidence)

| Option | Django bound | celery | SQL-first cost | Provenance | Verdict |
|---|---|---|---|---|---|
| **A. Wait + pre-stage** | 6.0.11 (security-current → Apr 2027) | 5.6.2 | none | unchanged | **DEFAULT** |
| **B. Git pin beat@main SHA** | `<6.2` | **keeps 5.6.2** (≥5.4) | rung for `0020` index | upstream celery org, *unreleased* commit; git in fresh-host container | Viable bridge |
| **C. django-celery-pulse 2.14.6** | `<6.2,≥5.2.20` | **keeps 5.6.2** (≥5.4) | rung for `0020–0023` (index + help-text + ClockedSchedule dedupe/unique) | PyPI release; single maintainer, AI-assisted, upstream comments spam-hidden; `ATOMIC_REQUESTS` lock fix relevant (you run `ATOMIC_REQUESTS=True`) | Best bridge if deadline |
| D. beat-next 2.10.0 | `<6.2` | keeps 5.6.2 | same | archives on upstream release | Weaker C |
| E. uv `override-dependencies` | forced | — | — | **pip fresh-host gate cannot express overrides** | Non-compliant |
| F. Own scheduler / native Tasks | — | decouples | new owned surface | 6.1 Tasks ships **no** periodic scheduler | Strategic ticket |

**Both B and C cap `<6.2`** (as does `timezone-field 7.2.2`) → any fork/commit bridge **must exit to upstream before 6.2 LTS (April 2027)**. B and C are now near-equivalent on blast radius (both keep celery 5.6.2, both need a rung); B trades fork-trust for unreleased-commit provenance, C trades upstream-official for a versioned release + extra scheduler fixes.

**Recommendation: A.** Re-open triggers: beat 2.10.0 ships to PyPI; a 6.1-only CVE *not* backported (none today); a hard product deadline; or approaching the April 2027 6.0 EOL → then **C** (or B) with the schema rung, exiting to upstream for 6.2.

---

## 5. Implementation artifact — prepared, host-ready (not applied; no write path here)

**Pre-stage on 6.0.11 today:** the audit shows the code is already 6.1-clean, so there are **no mandatory 6.0-compatible code fixes** — the deprecations either don't occur or their replacements (`MAILERS`, `savepoint_create`) are 6.1-only. The pre-stage value is this evidence base + the register row + the runbook below, so the eventual bump is mechanical.

**Bump-day commit sequence** (atomic Conventional Commits, full gate matrix re-run on a real host, push via your SSH wrapper):
1. `build(deps): django 6.0.11→6.1.4` + beat→{2.10.0 | pulse 2.14.6 | git@SHA}; `django-stubs→6.1.3` (+`django-stubs-ext`), `drf-stubs→3.18.2`, `ddt→9.0.0`, `django-filter→26.2` (optional); celery stays 5.6.2. **Gate:** fresh-container `pip install -e ".[dev]"` resolves + `pip check` clean.
2. `feat(schema): beat rung` *(only if pulse/git)* — guarded idempotent DDL replicating `0020` [git] / `0020–0023` [pulse] + rung-ledger stamp + claims/corpus pins. E112 census excludes `django_%` tables, so the 48/158 census holds.
3. `refactor(settings): EMAIL_*→MAILERS` — production six knobs + dev/service console, env names preserved (or defer; warnings-only until 2028).
4. `test(pytest): move deprecation error filter` to `RemovedInNextVersionWarning` + `RemovedInDjango2028Warning`.
5. `fix(types): stubs-6.1.3 mypy delta` — narrow reverse-relation annotations to `RelatedManager`/`ManyRelatedManager` (or drop per plugin inference); **shrink-only ratchet, no upward re-pin, no widened suppressions**.
6. `docs(deploy): signed-cookie transitional + PBKDF2 budget` — `SIGNED_COOKIE_LEGACY_SALT_FALLBACK=True` soak→remove; cache cold-miss note.

**Paste-ready P265 register-row update:**
> *6.1.4 upgrade re-verified 2026-12-25. Blocker persists (beat 2.9.0 `Django<6.1`). Upstream main now `Django>=3.2.25,<6.2` + `celery>=5.4.0,<6.0` (the earlier `>=5.7.0rc1` floor was relaxed) + migration 0020. 6.0.11 carries the full 6.1.4 CVE set (incl. CVE-2026-132092/124827 HIGH) → no security urgency; 6.0 supported to Apr 2027. Codebase audit (14 files): zero exposure to 6.1 code-level breaking changes; real surface = EMAIL_*→MAILERS deprecation, stubs-6.1.3 mypy delta, pytest filter move, PBKDF2 prod latency. Decision: HOLD on 6.0.11; bridge = pulse 2.14.6 or beat@main (both keep celery 5.6.2, both need a SQL-first rung, both cap <6.2 → exit to upstream before 6.2 LTS).*

---

## 6. Verification ledger

- **Verified (executed/fetched):** PyPI metadata for ~20 pins; beat main `runtime.txt`/`default.txt`/`setup.py`/migrations; Django 6.0.11 + 6.1.1–4 + 6.1 release notes; verbatim reads of `base.py`, `celery.py`, `pytest.ini`, `calculation_service.py`, `turnover_monitor_service.py`, `invoicing/tasks.py`, `email_outbox_service.py`, `common/db/backend/base.py`, `common/db/routers.py`, `production.py`, `development.py`, `testing.py`, `apps/core/views/auth.py`, `apps/core/tasks.py`; README + settings dir (P295, Dec 22: 5089 tests, schema v1.2.97).
- **Reasoned:** blocker `ResolutionImpossible` (metadata-deductive); Option C full-set resolvability (metadata-complete); near-zero 6.1 code exposure (audited surfaces); ratelimit/sentry/filter runtime low-risk; PG17 floor met (README).
- **Assumed:** django-stubs "PEP 696 defaults" detail; ddt 7.1.0 first-support floor; 2.10.0 retaining the ≥5.4 celery floor; `mfa_service` recovery digest using stdlib `hmac` (not read).
- **Unverifiable here (host-phase):** full pytest/mypy/ruff/pip-audit/`check --deploy`; Django 6.1.4 runtime micro-probes (no Python 3.12); **tree-wide grep** (blobless clone succeeded but checkout never completed in-sandbox); live resolution spikes; `docker-compose.yml`/`ci.yml` exact lines.

**Host-phase commands to close the gaps** (run on a real host via your SSH wrapper):
```bash
uv venv --python 3.12 && uv pip install -e ".[dev]"          # baseline on 6.0.11
pytest -q && make lint-mypy && ruff check . && pip-audit     # re-measure, don't trust README counts
rg -n "ArrayAgg|StringAgg|JSONBAgg|\.union\(|select_related\(\)|transaction\.savepoint\(|values_list\([^)]*flat=True|salted_hmac|set_signed_cookie" apps/backend
# spike branch: bump django==6.1.4 (+pulse 2.14.6) → uv pip compile + fresh-container pip install -e ".[dev]"
```

**Deferred debt:** django-ratelimit replacement evaluation (unmaintained; separate decision); native-CSP consolidation; native-Tasks scheduler strategy; 6.2 LTS plan (both bridges cap `<6.2`).

**Bottom line:** the upgrade is *blocked only at the beat pin*, the code itself is 6.1-ready, and 6.0.11 is security-current — so the correct, evidence-backed action is to **hold on 6.0.11**, land the register row + runbook, and execute the mechanical bump when beat 2.10.0 ships or a deadline/EOL trigger fires. No guardrails were weakened, no suppressions widened, and nothing is claimed to pass that wasn't executed.

---

# Critical Review — Alternative Upgrade Proposal vs. My Plan

**Verdict in one line:** the alternative is a competent *execution* checklist for the day a bump is forced, but it contains **one verified factual error, one repo-contract-violating instruction, one guardrail-weakening suggestion, and no urgency analysis** — and on the evidence gathered this session, its core recommendation (swap to a fork *now*) is the wrong decision for LedgerSG today.

---

## 1. What the proposal gets right (credit where due)

- Blocker identification (`beat 2.9.0` `Django<6.1`), the `pip install -e ".[dev]"` solvability contract, and the SQL-First + `managed=False` framing — all match verified reality.
- Pulse preserves the `django_celery_beat` import namespace; **never install both distributions simultaneously** — verified against the pulse README.
- Exit-to-upstream once 2.10.0 ships; `MAILERS` migration as a *separate* commit; staging beat-scheduler observation; awareness of the `make migrate` exit-code guard (though mishandled — see H-2).
- The `union()/Meta.ordering`, `savepoint()`, `.order_by().first()`, and PBKDF2-latency audit points are all real 6.1 changes.

---

## 2. Severity-classified findings

### High

| # | Finding | Evidence |
|---|---|---|
| **H-1** | **Factual error — signed-cookie fallback.** The proposal claims "6.1 默认保留对旧 Cookie 的回退" and advises "不要关闭回退". The 6.1 release notes state the opposite: *"The default value of the transitional setting `SIGNED_COOKIE_LEGACY_SALT_FALLBACK` is now **False**"*, and the transitional setting is **itself deprecated**. Acting on the proposal's assumption silently rejects legacy signed cookies at deploy. Correct plan: explicitly set `True` for one soak window, then remove (two-deploy sequence). | **Verified** (6.1 notes) |
| **H-2** | **Repo-contract violation — "执行 `python manage.py migrate`".** LedgerSG's beat tables are *hand-written SQL-first DDL, never ORM-migrated* (your own pyproject comment); `pytest.ini` runs `--no-migrations`; the P71 gate forbids local migrations; schema moves through the **rung ladder** with the E111 ledger gate and E112 census. A blanket `migrate` (a) bypasses the rung ladder, (b) has unknown `django_migrations` bookkeeping state (**Unverifiable here** — must be inspected first), and (c) if `--fake`d, **leaves pulse's `ClockedSchedule` UNIQUE constraint absent — the very DDL its concurrency fix depends on**, silently degrading the fix. Correct path: a guarded idempotent schema rung replicating pulse `0020–0023` DDL (index + help-text + dedupe + unique), rung-ledger stamp, explicit bookkeeping decision. The proposal relegates this to a Phase-4 afterthought ("可能需要 `--fake`"). | **Verified** (pytest.ini, pyproject, pulse README); **Reasoned** (E111 mechanism from `base.py`) |
| **H-3** | **No urgency analysis → wrong default action.** The proposal recommends the fork swap *now* without checking whether anything forces the move. Verified this session: **6.0.11 (Dec 2, 2026) carries the identical seven-CVE set as 6.1.4, including both HIGH fixes (CVE-2026-132092 SQLi, CVE-2026-124827)**; 6.0 is security-supported to **April 2027**. Fork-now buys **zero security benefit**, adds single-maintainer supply-chain risk, and — since **both pulse and beat-next cap `Django<6.2`** — forces a *second* beat-dependency migration + *second* rung before 6.2 LTS (April 2027). Wait = one migration, one rung, upstream provenance. | **Verified** (release notes, support table, fork metadata) |
| **H-4** | **Guardrail weakening — mypy "known noise" overrides.** Phase 3 suggests adding `disable_error_code` for "django-stubs 6.1 已知噪声". That is precisely the "weaken guardrails to pass gates" class your spec forbids and the repo's own doctrine rejects: the ratchet is **shrink-only, fix-or-register**, and every existing suppression is a *verified contract-shaped false positive with a single documented home* (P30/P32/P170). Stub-tightening errors are real type work (narrow reverse-relation annotations to `RelatedManager`/`ManyRelatedManager`, or drop them per plugin inference) — not noise to blanket-disable. Also, "mypy 错误数应该接近 0" is true only of the **product** ratchet (P170 zero); the **tests-tree** ratchet sits at ~3428 (P285) with a registered +123 latent tail (P234). The baseline must record **both**. | **Verified** (commit-message record, ratchet structure) |
| **H-5** | **Missed runtime-break classes.** The proposal covers `EMAIL_*` *settings* deprecation but not the 6.1 **email API removals** (`fail_silently`/`auth_user`/`auth_password` + `connection` → `TypeError`; `EmailMessage.get_connection()` removed; `Bcc` in headers → `ValueError`), and omits entirely the **`ArrayAgg`/`JSONBAgg`/`StringAgg` `ordering=` kwarg removal** (a hard `TypeError` class, not a warning). My verbatim reads show the audited email transport and GST services are clean — but the tree-wide grep for these is mandatory, and the proposal never schedules it. | **Verified** (6.1 notes; audited files) |

### Medium

| # | Finding | Evidence |
|---|---|---|
| **M-1** | **Pulse and beat-next treated as interchangeable.** Their migration deltas differ materially: pulse adds `0020–0023` (index + help-text + **irreversible** `ClockedSchedule` dedupe + UNIQUE); upstream `main`/beat-next adds only `0020_periodictask_beat_periodic_enabled_idx`. Different rung, different exit. beat-next is also explicitly **archived once the official release ships** (azataiot, issue #1079) — a forced exit, not a standing alternative. | **Verified** (pulse README, main migrations tree, issue #1079) |
| **M-2** | **Under-specified exit strategy.** Pulse's README documents the switch-back: **unapply to `0019` first** (`migrate django_celery_beat 0019`), then swap; merged duplicates stay merged. Upstream `main` has its **own `0020`** — a numbering collision with pulse's `0020` — so "核对迁移状态" is not enough; the documented unapply-first sequence is required, adapted to SQL-first terms. | **Verified** (pulse README); **Reasoned** (collision: exact pulse filenames pending wheel inspection) |
| **M-3** | **Floating `>=` pins violate repo discipline.** `>=2.14.0`, `>=6.1.0`, `>=7.1.0`, `>=26.1` re-introduce the drift class P201 explicitly registered ("pinned == — the range floated across the mirror's baked set") and undermine fresh-host reproducibility. Use exact pins: `pulse==2.14.6`, `django-stubs==6.1.3`, `drf-stubs==3.18.2`, `ddt==9.0.0`, `filter==26.2`. | **Verified** (pyproject P201 comment, census) |
| **M-4** | **Stale/wrong versions.** django-stubs latest is **6.1.3** (Dec 5, 2026), not 6.1.2; "等到 7.0 移除" is stale — DEP 20 renamed 7.0 → **Django 2028** (`RemovedInDjango2028Warning`); the ddt "7.1.0 first-support" floor and filter "26.1 tested/DRF-3.18-required" claims are unverified (9.0.0 and 26.2 are the verified latest). | **Verified** (PyPI, releases); **Assumed** (the two unverified floors) |
| **M-5** | **Missing dev-deps.** No `djangorestframework-stubs` pairing (3.18.2 requires `django-stubs>=6.1.2`; your 3.16.8 has no upper cap, so it resolves but drifts); no `django-timezone-field` transitive **5.x → 7.2.x** bump (pulse requires `>=7.2.2`, beat-next `>=7.2.1`) affecting `CrontabSchedule.timezone`. | **Verified** (metadata) |
| **M-6** | **Warning-filter prescription conflicts with repo doctrine.** `pytest.ini` already carries `default` + `error::RemovedInDjango61Warning`, and the P265 note prescribes the exact move to `RemovedInNextVersionWarning` + `RemovedInDjango2028Warning`. The proposal's blanket `-W error::DeprecationWarning` would fail the zero-skip suite on **third-party** deprecations that P264 deliberately keeps at `default` (separate shrink-only ratchet lane). | **Verified** (pytest.ini read) |
| **M-7** | **No fork supply-chain due diligence.** Pulse: single maintainer, AI-assisted disclosure, its upstream issue comments hidden as spam; `pip-audit` (the CI gating auditor) must track the new distribution name; exact pin + hash. The proposal names none of this. | **Verified** (forum/issue) |

### Low / Info

- **L-1:** Raw-SQL risk **over-calibrated** for `apps/gst/services/*`: verbatim reads prove the SQL is self-contained (aliases defined in the raw SQL, no `RawSQL`/`.extra()`/ORM-alias references) — the proposal's "高风险/可能性很高" framing inherits the draft's false alarm. `peppol/journal/reporting` remain unaudited; the grep should run **before** the bump, not after (audit-on-a-moving-target).
- **L-2:** Misses the `login()/alogin()` `user=None` removal grep (verified no exposure — JWT auth), `security.W027` (only if native CSP adopted; you run django-csp), and the 6.1 `check`-touches-all-databases interaction with the E095–E112 boot gates.
- **L-3:** PBKDF2: `testing.py` uses `MD5PasswordHasher` → the suite is unaffected; the budget is **prod-only**. Pinning lower iterations via `PASSWORD_HASHERS` is a security downgrade requiring explicit tradeoff disclosure — prefer capacity over weakening.
- **L-4:** Phase 0 baseline misses `pip check`, `pip-audit`, `check --deploy`, PG server version, rung-ledger version, beat-row inventory; the CI gate is `make lint-mypy` (ratchet), not bare `make typecheck`. PG floor: README shows **PG 17 verified live** (P119/P58), proposal says 16+ — floor met either way; verify compose/CI/prod actuals.

---

## 3. Head-to-head comparison

| Dimension | Alternative proposal | My plan | Assessment |
|---|---|---|---|
| **Decision basis** | Upgrade now; no CVE/support-window analysis | Hold: 6.0.11 security-current (all 7 CVEs) to Apr 2027; triggers defined | **Mine** — verified evidence vs. unstated urgency |
| **Blocker paths** | pulse / beat-next / wait; Git-pin dropped | A/B/C/D/E/F matrix; Git-pin re-evaluated (main's celery floor relaxed to ≥5.4 → keeps 5.6.2) | Mine broader; both correctly keep celery 5.6.2 |
| **Schema handling** | "run `migrate`", `--fake` maybe | Guarded idempotent rung + ledger stamp + bookkeeping; E112 census holds (`django_%` excluded) | **Mine** — the proposal's instruction violates the SQL-first contract |
| **Pin discipline** | floating `>=` | exact `==` per P201 | **Mine** |
| **Dev-deps coverage** | stubs/ddt/filter; misses drf-stubs, timezone-field | full census incl. drf-stubs 3.18.2 pairing, ext/timezone-field transitives | **Mine** |
| **Warnings** | blanket `error::DeprecationWarning` | repo's own P265 filter move; third-party stays `default` | **Mine** — proposal breaks the zero-skip suite |
| **mypy** | "noise" `disable_error_code` overrides | fix-or-register, shrink-only, both ratchets baselined | **Mine** — proposal weakens a guardrail |
| **Audit sequencing** | bump first, audit after | audit on 6.0.11 first; bump is mechanical | Mine lower-risk; proposal workable but riskier |
| **Risk calibration** | raw SQL "high risk" (disproven for gst) | audited surfaces ≈ zero exposure; real surface = settings/stubs/warnings/PBKDF2 | **Mine** — evidence-calibrated |
| **Supply chain / exit** | thin; exit "核对" | fork conditions + documented unapply-first exit + `<6.2` cap horizon | **Mine** |
| **Evidence discipline** | no labels, several stale facts | Verified/Reasoned/Assumed/Unverifiable ledger | **Mine** (per your spec) |
| **Where the proposal is genuinely additive** | explicit staging beat observation step; `make migrate` guard awareness; separate MAILERS commit | same intent, less operational detail on staging | Credit — fold its staging checklist into the runbook |

---

## 4. Recommendation

**Keep Option A (hold on 6.0.11) as the decision layer.** The alternative proposal does not establish any forcing function, and the verified security parity removes the only legitimate urgency argument. Its execution mechanics are ~70% aligned with mine, but **H-1 through H-4 must be corrected before it is safe to run in this repo** — as written, it would (a) reject legacy cookies on a false assumption, (b) bypass the rung ladder and potentially fake away a load-bearing UNIQUE constraint, (c) erode the mypy ratchet, and (d) commit to a fork it must exit again within ~4 months.

**If a hard deadline emerges**, run the corrected hybrid: exact pins (`pulse==2.14.6` *or* `beat@main` SHA with supply-chain conditions) → schema **rung** (never blanket `migrate`; inspect `django_migrations` state first; replicate the real DDL) → audit-before-bump greps (incl. `ArrayAgg ordering=`, email-API removals) → repo-doctrine warning filters → fix-or-register mypy under both ratchets → staging beat + PBKDF2 budget → documented unapply-first exit to upstream before 6.2 LTS.

**Ledger note:** all severity findings above rest on evidence already executed this session (release notes, PyPI metadata, upstream source, 14 verbatim repo file reads). Still pending host-phase: tree-wide greps, `django_migrations` bookkeeping inspection, pulse wheel migration filenames, and the full gate matrix — none of which the alternative proposal schedules either.

---

# Critical Review — Alternative Upgrade Proposal vs. Mine

**Verdict.** The alternative plan is a competent *generic* Django 6.0→6.1 playbook and correctly identifies the beat blocker, the fork options, and most audit targets. But it is built on **structure-level inspection, not file-level evidence**, and it contains **two high-severity defects** (a backwards signed-cookie claim and a `migrate` instruction that collides with this repo's SQL-First doctrine), **one strategic misjudgment** (it never establishes *why upgrade now*), and several omissions that my evidence-backed plan catches. Where the two disagree, mine is better supported; where they agree, the agreement is genuine.

---

## A. Findings on the alternative plan (severity-classified)

| # | Sev | Type | Claim in alt plan | Assessment & correction |
|---|---|---|---|---|
| A1 | **High** | Factual error | “6.1 默认保留对旧 Cookie 的回退…不要关闭回退” | **Backwards.** The 6.1 release notes state `SIGNED_COOKIE_LEGACY_SALT_FALLBACK` **defaults to `False`** — legacy cookies are *rejected* by default; you must explicitly set `True` to keep them, and the setting is itself deprecated (transitional). The instruction "don't turn off the fallback" invert the actual default. *[Verified: 6.1 notes]* Repo impact is Low (JWT plain HttpOnly cookies, DB sessions; only messages/admin signed cookies implicated), but the claim as written is wrong. |
| A2 | **High** | Operational risk | “只需替换依赖名并执行 `migrate`” / “升级完成后需要跑一次 `python manage.py migrate`” | **Collides with the repo's SQL-First contract.** `pytest.ini` runs `--no-migrations --reuse-db`; the P71 gate forbids local `migrations/`; beat tables are hand-written DDL in `database_schema.sql`, never ORM-migrated. Running `migrate` trips the documented guard and creates `django_migrations` rows inconsistent with the rung ledger. The alt plan *recognizes* this in §4 but never resolves it — and `--fake` alone records the migrations **without creating pulse's index/unique constraint**, silently degrading pulse's `ClockedSchedule` concurrency fix. **Correct path (mine):** replicate `0020–0023` DDL as a guarded idempotent schema rung + dedupe + ledger stamp; never run `migrate`. *[Verified: pytest.ini, pyproject beat comment; Reasoned: guard behavior]* |
| A3 | **High** | Strategic | Whole plan is “先解阻塞” — upgrade now via fork | **No need established.** It never checks security urgency or the support window. Verified: **6.0.11 carries the identical 7-CVE set as 6.1.4 (incl. both HIGH)** and is security-supported to **April 2027**; **6.2 LTS lands April 2027**. There is no CVE or deadline forcing a fork swap today. My plan's Option A (hold + pre-stage) is the evidence-backed default; the alt plan unconditionally commits to a single-maintainer fork without justification. *[Verified: 6.0.11/6.1.4 notes; support table]* |
| A4 | **Medium** | Misallocated effort | Raw-SQL alias quoting = “高风险…唯一可能造成运行时查询失败的类别” | **Not borne out by the code.** Verbatim reads of `calculation_service.py` and `turnover_monitor_service.py` show the raw SQL is **self-contained** — aliases (`side`, `sign`, `total_amount`) are defined *inside* the raw SQL, lowercase, with **no `RawSQL()`/`.extra()`/ORM-alias references**. The 6.1 quoting change is moot here. The alt plan flags "可能性很高" (high possibility) without reading the files; effort should go to the stubs mypy delta, not this. *[Verified: full file reads]* |
| A5 | **Medium** | Omission | pytest advice: “加入 `-W error::DeprecationWarning`” | Misses that `pytest.ini` **already** has `error::django.utils.deprecation.RemovedInDjango61Warning`, and that class **does not exist in 6.1** — left in place it breaks pytest at startup (unknown warning category). The repo's own P265 note prescribes moving it to `RemovedInNextVersionWarning` + `RemovedInDjango2028Warning`. The alt plan adds a filter but never removes/moves the breaking one. *[Verified: pytest.ini + repo note]* |
| A6 | **Medium** | Omission | Dev-dep table lists django-stubs, ddt, filter, ratelimit, csp | **Omits `djangorestframework-stubs`** (3.16.8 → 3.18.2; 3.18.2 requires `django-stubs>=6.1.2`) and the transitive `django-stubs-ext` bump. Bumping django-stubs alone leaves DRF stub/plugin drift. *[Verified: PyPI metadata]* |
| A7 | **Medium** | Guardrail risk | mypy: “如果某类错误是 django-stubs 6.1 的已知噪声，在 overrides 中…添加 `disable_error_code`” | Invites **suppression-first**, which conflicts with your no-weakening doctrine and the shrink-only ratchet. The honest path is fix-or-register with a verified rationale per finding; new blanket `disable_error_code` entries to make the gate pass are exactly the drift class the repo's discipline exists to prevent. My plan: fix types, never re-pin upward, keep suppressions scoped. *[Reasoned from your spec]* |
| A8 | **Medium** | Convention violation | Uses `>=` ranges throughout (`pulse>=2.14.0`, `stubs>=6.1.0`, `ddt>=7.1.0`, `filter>=26.1`) | The repo pins **`==`** everywhere (P201/N-4: "the range floated across the mirror's baked set"). Floating ranges break the mirror-validated pin discipline and the fresh-host reproducibility contract. My plan keeps `==`. *[Verified: pyproject]* |
| A9 | **Low** | Stale facts | django-stubs “最新 6.1.2”; django-filter “>=26.1”; README “PostgreSQL 16+” | Latest django-stubs is **6.1.3**; django-filter latest **26.2**; repo evidence points to **PG 17** verified live (P119/P58), not a "16+" requirement. None change the conclusion (PG floor met), but the specifics are stale/imprecise. *[Verified: PyPI; README sprint notes]* |
| A10 | **Low** | Overstatement | beat-next “直接跟随上游 main” | beat-next 2.10.0 is a **one-off snapshot** fork explicitly archived once upstream releases — not a continuous mirror of `main`. *[Verified: issue #1079 / PyPI]* |
| A11 | **Low** | Omission | Exit strategy: “官方 2.10.0 是否包含这些迁移需要…核对” | Underweights a concrete hazard: upstream `main` **already has its own `0020_periodictask_beat_periodic_enabled_idx`**, *different* from pulse's `0020–0023`. If you applied pulse via `migrate` (alt's path), the `django_migrations` states diverge on switch-back. My SQL-first-rung path never populates `django_migrations`, so the exit is a clean pin swap + DDL reconciliation. *[Verified: upstream migrations tree]* |
| A12 | **Low** | Omission | No supply-chain discussion of pulse | Omits the trust signals: single maintainer, AI-assisted disclosure, upstream comments hidden as spam, and `pip-audit` coverage of the new distribution name. Also omits that **both forks and `timezone-field 7.2.2` cap `<6.2`** → any bridge must exit before 6.2 LTS. *[Verified: forum/PyPI]* |
| A13 | **Low** | Nuance | PBKDF2: “通过 PASSWORD_HASHERS 显式固定迭代次数…临时缓解”; baseline “mypy 错误数应该接近 0” | Pinning iterations down is a security downgrade (disclosed, but unnecessary for +25% CPU); the alt plan also misses that `testing.py` uses **MD5** so the suite is unaffected — only prod latency matters. And the repo has **two** ratchets (product 0, tests-tree ~3.4k); "接近 0" is true only for product scope. *[Verified: testing.py; settings-listing sprint notes]* |

---

## B. Where the alternative plan is correct (genuine agreements)

- Beat `2.9.0` `Django<6.1` is the hard blocker; `pip install -e ".[dev]"` must stay solvable. ✔
- pulse keeps the `django_celery_beat` import namespace → `INSTALLED_APPS`/scheduler unchanged; **never co-install both distributions**. ✔
- Three unblock paths (pulse / beat-next / wait-for-2.10.0) are the right option set. ✔
- `MAILERS` migration in a **separate commit**, not the upgrade PR; let deprecation warnings surface first. ✔ (matches my staged runbook)
- Audit targets `union()/order_by()`, `.order_by().first()`, `savepoint()`, PG floor, ratelimit keep-and-flag, csp keep-and-test are all legitimate generic checks. ✔
- PG server version is not a blocker. ✔

---

## C. Head-to-head comparison

| Dimension | Alternative plan | My plan | Edge |
|---|---|---|---|
| **Why upgrade now** | Assumes yes; unblock first | Verified no urgency (6.0.11 CVE-parity, supported → Apr 2027, 6.2 LTS horizon) → hold + pre-stage | **Mine** |
| **Method** | Structure inspection; hypothetical audit ("可能性很高") | 14 files read verbatim; exposure measured ≈ zero | **Mine** |
| **SQL-First integration** | "run migrate" (then unsure in §4); `--fake` fallback | Guarded schema rung replicating `0020–0023` DDL; never migrate; census holds | **Mine** |
| **Signed cookies** | Default-keeps-fallback (wrong) | Default `False`; explicit transitional `True`→soak→remove | **Mine** |
| **pytest filter** | Add `-W error` | Move the existing breaking `RemovedInDjango61Warning` line per repo P265 note | **Mine** |
| **Dev deps** | stubs/ddt/filter; `>=` ranges | + drf-stubs/ext pairing; `==` pins; ddt 9.0.0 | **Mine** |
| **mypy discipline** | Add `disable_error_code` for "noise" | Fix-or-register, shrink-only, scoped suppressions | **Mine** |
| **Supply chain / exit** | Not addressed; migration-state "核对" | Trust signals + `<6.2` cap horizon + clean rung-based exit | **Mine** |
| **Option set & blocker ID** | Correct | Correct | Tie |
| **Staged MAILERS / audit targets** | Correct | Correct | Tie |

---

## D. The two decisive differences

1. **Strategy.** The alt plan's entire structure presumes the upgrade should happen immediately and spends its effort unblocking. It never produces the one piece of evidence that decides the question: **6.0.11 is security-current and supported for ~4 more months, and 6.1 is a stepping stone to the 6.2 LTS that both forks cap below.** Committing a production accounting system to a single-maintainer fork without a forcing CVE or deadline is an unjustified supply-chain and maintenance cost. My Option A avoids it entirely while still doing all the de-risking work.

2. **SQL-First reality.** The alt plan's headline `migrate` instruction is the single most dangerous line in it for *this* repo. It half-retracts it in §4 but never lands on the correct resolution, and its `--fake` fallback would silently skip the very DDL (index + unique constraint) that makes pulse's fixes real. My rung-based approach is the only one consistent with the repo's permanently-disabled-migrations doctrine, and it also makes the eventual switch-back to upstream trivial.

---

## E. Net recommendation

Keep **Option A (hold on 6.0.11 + pre-stage)** as the decision; the alt plan does not overturn it and supplies no counter-evidence. **If a deadline or a future unbackported CVE forces the move**, execute my bump-day runbook — fork swap with `==` pins, the **schema rung (not `migrate`)**, the pytest-filter move, the drf-stubs pairing, and fix-first mypy — rather than the alt plan's `migrate`/`>=`/suppression-first instructions. The alt plan is a useful checklist of *generic* 6.1 concerns, but its two high-severity defects and its "upgrade now" premise make it unsafe to adopt as written for LedgerSG.

*Ledger: Verified — 6.0.11/6.1.x release notes, support table, PyPI metadata (stubs 6.1.3, drf-stubs bounds, pulse/beat-next/timezone-field caps), upstream beat main requirements + migrations tree, and verbatim reads of pytest.ini, the GST services, email outbox/invoice tasks, auth views, DB backend/router, and settings profiles. Reasoned — migrate-guard behavior and suppression-discipline judgments. Assumed — ddt 7.1.0 first-support floor (recommend 9.0.0). Unverifiable here — the repo's exact `make migrate` guard and full-tree grep (host-phase).*

---

两份反馈的执行力很强，但它们的性质不同：一份是**针对原方案的批判性评审**，另一份是**对同一方案的第二轮独立批判**。两者在核心判断上高度一致——**原方案“立即用 fork 解阻塞、升级到 6.1”的默认动作缺乏紧迫性依据，且 `migrate` 指令与 LedgerSG 的 SQL-First 契约冲突**——但在若干事实细节和 severity 定级上存在分歧。以下逐项核实，区分“应接受的修正”与“需要打折扣的批评”。

---

## 一、反馈中经核实成立、应直接接受的修正

### H-1：签名 Cookie 回退方向写反了 — 完全成立

Django 6.1 官方文档明确：`SIGNED_COOKIE_LEGACY_SALT_FALLBACK` 的默认值在 6.1 中变为 **`False`**，旧版默认是 `True`；该过渡设置在 **Django 2028 中将被移除**，届时旧签名 Cookie 不再被接受。原方案“6.1 默认保留对旧 Cookie 的回退……不要关闭回退”的表述与事实相反。正确操作是显式设为 `True` 跑一个浸泡窗口，然后移除，不能依赖默认值。

不过反馈对 LedgerSG 的影响定级（“Low”）需要补充：项目使用 JWT + DB session，签名 Cookie 的暴露面主要在 admin/messages 场景，实际用户会话不受影响。**修正指令是必须的，但不需要因此触发额外部署窗口**——在升级 PR 中加一行 `SIGNED_COOKIE_LEGACY_SALT_FALLBACK = True` 并注释“6.1 过渡设置，计划在 6.2 升级前移除”即可。

### H-3：没有紧迫性分析，这是反馈最有分量的批评 — 成立

6.0.11 的安全支持截止日期是 **2027 年 4 月 30 日**，与 6.2 LTS 的发布窗口重合。6.0.11 和 6.1.4 是**同一次安全发布**的产物，修复的是同一组 7 个 CVE，包括两个 HIGH 级别的问题。在 6.0.11 已经包含全部修复的前提下，**fork-now 在安全收益上为零**，却引入单维护者 fork 的供应链风险，并且由于 pulse 和 beat-next 的上限都是 `Django<6.2`，在 6.2 LTS 到来时必须**第二次**做 beat 依赖迁移。反馈“wait = 一次迁移、一次 rung、上游 provenance”的判断成立。

这一点直接推翻了原方案“阶段 1 立即解阻塞”的前提。**修正后的默认动作应改为：保持 6.0.11，把原方案的审计和预置工作提前完成，但不动依赖。**

### M-1 / M-2：pulse 与 beat-next 不可互换，退出策略需要“先 unapply” — 成立

pulse 在 2.9.0 的 `0019` 之上追加了 **`0020`–`0023`**，其中 `0023` 是 `ClockedSchedule` 的 UNIQUE 约束，并且包含**不可逆的 dedupe 操作**。上游 `main`/beat-next 的迁移增量不同（仅 `0020_periodictask_beat_periodic_enabled_idx`），而且**编号 `0020` 与 pulse 的 `0020` 碰撞**。反馈 M-2 指出“切回上游前必须先 `migrate django_celery_beat 0019` unapply”，这个序列是 pulse 文档明确要求的，不是可选项。原方案中“核对迁移状态”的表述确实过于笼统，应替换为文档化的 unapply-first 退出序列。

### M-3 / M-4：浮动 `>=` pin 违反 P201 纪律；版本数字有陈旧 — 成立

`pyproject.toml` 的 P201 注释明确写着“pinned == — the range floated across the mirror's baked set”。原方案使用 `>=2.14.0`、`>=6.1.0`、`>=7.1.0`、`>=26.1` 确实重新引入了已登记的漂移类。核实后的最新版本：`django-stubs==6.1.3`（2026-12-05），`django-filter==26.2`（26.1 是首个测试 6.1 的版本，26.2 是当前最新）。原方案引用的“6.1.2”和“26.1”应更新为精确 pin。

### H-5：遗漏 `ArrayAgg`/`JSONBAgg`/`StringAgg` 的 `ordering=` 移除 — 成立，且是原方案最实质的遗漏

Django 5.2 弃用 `ArrayAgg(ordering=...)`，**6.1 中该参数被忽略或移除**，旧拼写不再生效。这是一个硬性的运行时行为变更，不是废弃警告。原方案只覆盖了 `EMAIL_*` 设置废弃，没有覆盖 PostgreSQL 聚合函数的 `ordering=` 移除。LedgerSG 使用 PostgreSQL 且存在 GST/journal 的聚合查询，**必须在树级 grep 中显式搜索 `ArrayAgg(.*ordering=`、`JSONBAgg(.*ordering=`、`StringAgg(.*ordering=`**。

关于反馈 H-5 提到的 email API 移除：核实后，`fail_silently`、`auth_user`、`auth_password` 在 6.1 中是**弃用**，并且当它们与显式 `connection` 同时提供时会触发 `TypeError`。原方案确实没有把 email API 的**参数冲突 TypeError** 列为独立的运行时破坏类，反馈的补充是正确的。

### H-4：不能用 `disable_error_code` 把 stub 收紧当“噪声”压掉 — 方向成立，但需要加限定

反馈正确地指出，repo 的 mypy 纪律是 **shrink-only、fix-or-register**，每个现有 suppression 都是“有单一文档位置的、经核实的契约形状误报”（P30/P32/P170）。把 django-stubs 6.1 的类型收紧称为“已知噪声”并 blanket-disable，确实是对这条纪律的侵蚀。

但反馈在这一点上也有一个**过度一概而论**的倾向：django-stubs 6.1.x 对 `Manager`/`RelatedManager` 泛型的收紧**确实会产生一批在运行时无行为差异、纯粹是 stub 更精确造成的类型错误**。这类错误应该**修复**（收窄反向关系注解，或在插件能推断的场景下移除显式注解），**而不是**用 `disable_error_code` 压制——反馈的结论正确。但“所有 stub 收紧错误都是真实类型工作”这一绝对化表述需要打折扣：部分错误可能来自 django-stubs 与 `djangorestframework-stubs` 版本不配对（原方案遗漏了 drf-stubs 的配对），修复配对比修复类型更优先。

反馈还正确指出原方案“mypy 错误数应该接近 0”只适用于**产品 ratchet**；tests-tree ratchet 有独立的、数量级更大的基线。**baseline 必须同时记录两个 ratchet 的数字**，这一点应直接纳入升级 runbook 的阶段 0。

### M-6：`pytest.ini` 已有 `RemovedInDjango61Warning` 过滤器，blanket `-W error::DeprecationWarning` 会破坏零跳过套件 — 成立

原方案建议“加入 `-W error::DeprecationWarning`”确实与 repo 现有配置冲突。`pytest.ini` 已经携带 `error::django.utils.deprecation.RemovedInDjango61Warning`，并且 P265 笔记已经规定了向 `RemovedInNextVersionWarning` + `RemovedInDjango2028Warning` 的迁移路径。**6.1 中 `RemovedInDjango61Warning` 类本身已不存在**，保留该行会在 pytest 启动时因未知警告类别而失败。正确动作是**先移除/迁移这一行**，而不是在其上叠加 blanket error 过滤器。

---

## 二、反馈中需要打折扣或修正的部分

### M-5 关于 `django-timezone-field` 的传递依赖：提醒成立，但严重度被高估

`django-timezone-field 7.2.2` 确实声明支持 Django 6.1（PR #1042 确认），并且它的元数据中存在 `Django>=4.2,<6.2` 的上限（FreshPorts 的 port 依赖显示 `py312-django60>=4.2<6.2`）。这意味着 **pulse 和 beat-next 的 `<6.2` 上限不仅来自 fork 本身，还通过 timezone-field 传递**——反馈 M-5 的这个观察是正确的，而且比原方案更完整。

但反馈把它列为“missing dev-deps”需要修正：`django-timezone-field` 是 beat 的**运行时传递依赖**，不是 dev-dependency。它应该出现在依赖解析的说明中，而不是 dev 表里。原方案没有显式列出它，是因为它被 beat 的依赖树遮蔽；修正后的 runbook 应**显式记录这个传递上限**，但不需要在 `pyproject.toml` 中直接 pin 它。

### 关于“`migrate` 绕过 rung ladder”的严重度：反馈的推理成立，但有一个“Unverifiable”限定

两份反馈都把“执行 `python manage.py migrate`”定为 High，理由是它绕过 rung ladder、可能污染 `django_migrations`、`--fake` 会跳过 pulse 的 UNIQUE 约束。这个推理**在原则上是正确的**，但反馈自己标注了 **“Unverifiable here — 必须首先检查 `django_migrations` 状态”**。也就是说，反馈在**尚未确认 LedgerSG 的 `django_migrations` 表和 beat 表 DDL 实际状态**的情况下，就把原方案的 `migrate` 指令定为“最危险的一行”。

更准确的定级是：**`migrate` 指令在 LedgerSG 的 SQL-First 契约下是“条件性危险”——如果 `django_migrations` 为空或与 rung ledger 不一致，它确实会破坏契约；如果项目已经通过某种方式记录了 beat 的迁移状态，它可能是无害的。定级应降为“必须先将 `migrate` 替换为 rung，但 rung 的具体 DDL 需要在 inspect 后确定”**，而不是在 inspect 之前就断言它“会绕过 rung ladder”。

### 关于 `make typecheck` vs `make lint-mypy`：反馈的事实修正成立，但需要区分 CI 与本地

反馈指出 CI gate 是 `make lint-mypy`（ratchet），不是 bare `make typecheck`。这是事实性修正，应接受。但原方案中的“`make typecheck`”是作为**本地开发命令**使用的，如果 repo 的 `Makefile` 同时提供两者，本地跑 `typecheck` 以看到完整错误集、CI 跑 `lint-mypy` 以执行 ratchet，是合理的分工。反馈在这一点上**把“CI gate 的名称”与“本地验证命令”混为一谈**，修正应限定为：“阶段 0 的 baseline 记录应使用 CI 实际运行的 `make lint-mypy` 输出，本地可以用 `make typecheck` 获取完整诊断。”

---

## 三、反馈之间相互一致、应直接吸收的结论

两份反馈在以下判断上重合，且经核实成立：

| 结论 | 核实状态 |
|---|---|
| 6.0.11 与 6.1.4 携带同一组 7 个 CVE，6.0 安全支持至 2027-04 | 已核实 |
| 6.2 LTS 计划 2027-04 发布，pulse/beat-next/timezone-field 均 cap `<6.2` | 已核实 |
| pulse 添加 `0020–0023`，含不可逆 dedupe + UNIQUE；上游/beat-next 增量不同 | 已核实 |
| 切回上游前需 unapply 到 `0019` | 已核实（pulse 文档要求） |
| 不得同时安装 `django-celery-beat` 和 `django-celery-pulse`（同模块名） | 已核实 |
| `ArrayAgg(ordering=)` 在 6.1 中不再生效 | 已核实 |
| `SIGNED_COOKIE_LEGACY_SALT_FALLBACK` 默认 `False`，过渡设置将在 Django 2028 移除 | 已核实 |
| `django-stubs` 最新 `6.1.3`，`django-filter` 最新 `26.2` | 已核实 |

---

## 四、修正后的建议（替代原方案的核心动作）

**决策层维持“hold on 6.0.11”**。反馈没有提供任何 forcing function 推翻这个判断，反而用 CVE 对等性和支持窗口为它提供了更强的证据。但**执行层的 runbook 需要按以下修正重写**，才能在未来升级日直接运行：

1. **Pre-stage（现在，6.0.11 上）**：运行 tree-wide grep，覆盖 `ArrayAgg/JSONBAgg/StringAgg.*ordering=`、`fail_silently.*connection`、`auth_user.*connection`、`RawSQL(`、`.extra(`、`.union(`、`savepoint(`、`order_by().first()`。**审计在 bump 之前完成**，不是在之后。
2. **Schema 路径**：用**guarded idempotent rung** 替代 `migrate`，rung 的 DDL 在 inspect `django_migrations` 和 `database_schema.sql` 之后确定；pulse 场景需复制 `0020–0023` 的 index + dedupe + UNIQUE。
3. **Pin**：全部 `==`，包括 `django-stubs==6.1.3`、`djangorestframework-stubs==3.18.2`、`django-filter==26.2`、`django-debug-toolbar==9.0.0`（或经核实的精确版本）。
4. **签名 Cookie**：在升级 PR 中显式 `SIGNED_COOKIE_LEGACY_SALT_FALLBACK = True`，注释“6.1 过渡，6.2 升级前移除”。
5. **pytest 过滤器**：先按 P265 笔记把 `RemovedInDjango61Warning` 迁移到 `RemovedInNextVersionWarning` + `RemovedInDjango2028Warning`，**不要叠加 blanket `-W error::DeprecationWarning`**。
6. **mypy**：baseline 记录**两个 ratchet**（product 与 tests-tree）的数字；stub 收紧错误**修复**（收窄注解 / 配对 drf-stubs），不使用 `disable_error_code` 压制。如果确实存在经核实的 stub 误报，按 repo 既有格式在 overrides 中**逐模块**登记理由，而不是按错误类别 blanket 关闭。
7. **退出**：在 6.2 LTS 之前，按 pulse 文档的 **unapply-to-0019 → swap** 序列切回上游；同时确认 timezone-field 的 `<6.2` 上限已随 beat 的上游版本解除。

**原方案中值得保留的部分**：对 beat 2.9.0 硬阻塞的识别、pulse 与 beat-next 的选项集、`MAILERS` 迁移单独提交、staging beat 调度器观察、PG 版本非阻塞的判断——这些反馈均未推翻，且部分被明确认可。**需要撤回或重写的部分**：立即 fork 的默认动作、`migrate` 指令、`>=` 浮动 pin、blanket warning 过滤器、以及“用 `disable_error_code` 处理 stub 噪声”的建议。

**最终判断**：两份反馈的**方向性批评全部成立**——原方案在“是否需要升级”这一决策层缺乏证据支撑，在“如何升级”的执行层有一处会破坏 repo 契约的指令。反馈本身也有过度定级和一处事实混淆（`migrate` 的“Unverifiable”限定被忽略、`make typecheck` vs `make lint-mypy` 的语境混淆），但不影响其核心结论：**先 hold，先 audit，先修 runbook，等 6.2 LTS 或真正的 forcing CVE 再动。**
