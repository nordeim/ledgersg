# Meta-Review & Independent Assessment of `nordeim/ledgersg`

**Review date:** 19 December 2026  
**Inputs reviewed:** Three AI-generated assessment reports on `github.com/nordeim/ledgersg` at milestone **P250** (schema `v1.2.85`):
- **Report G** (`_g.md`, ChatGPT)
- **Report D** (`_d.md`, DeepSeek)
- **Report Q** (`_q.md`, Qwen)

> **Evidence boundary:** I cannot directly clone `nordeim/ledgersg` or execute its test suites, and the repository was not indexed in web search at the time of this review. Accordingly, this assessment strictly separates: (1) **externally verified ecosystem and Singapore regulatory facts**, (2) **claims corroborated across multiple reports**, and (3) **single-report source findings** treated as credible leads requiring direct repo verification rather than proven runtime facts.

---

## 1. Executive Summary of the Three Reports

Taken together, the three reports paint a remarkably consistent core picture of LedgerSG: **an unusually disciplined, database-integrity-first Singapore accounting platform whose engineering maturity outpaces its operational proof, deployment posture, maintainability, and external security assurance.**

However, **none of the three reports is complete or error-free on its own**:

| Report | Access / Evidence Depth | Biggest Strength | Biggest Flaw / Blind Spot | Overall Reliability |
|---|---|---|---|---|
| **Report Q** (Qwen) | **Broadest static code review** (config, middleware, DB backend, schema, CI, manifests, governance docs, tree census) | Explicit confidence labeling (`Verified`/`Reasoned`/`Reported`), spotted real infra/hardening gaps (`F-1`, `F-2`), god modules, repo bloat, version drift, AGPL-3.0, and dual auth seams | **Technical error on PgBouncer + `SET LOCAL`**; didn't inspect `banking/` or `peppol/` services, missing G's accounting-logic bugs; dated timeline tension (`~28 days` vs created `2026-02-24`) | **Highest (A−)** |
| **Report G** (ChatGPT) | **Targeted domain-service review** (`journal`, `reconciliation`, `coverage`, `celery`, `production`, `schema`) | Best **domain/accounting logic audit** (`reconcile()` S$1.00 unexplained tolerance, concurrent CSV import race, InvoiceNow classification/channel/deadline/immutability gaps) | **Clearly stitched from two responses** (duplicate `## 14`, flipped severities for A01/A02, duplicated A04/A07); missed IRAS's *actual* InvoiceNow deadline rule; missed live dev/demo posture, `"100% secure"` title, Django EOL, god modules, and repo bloat | **Medium-High (B)** |
| **Report D** (DeepSeek) | **Docs & prior-audit-only** (README, architecture doc, claims registry, 2026-12-12 audit reports) | Sharpest **executive framing** of the code-vs-deployment gap; called out `"100% secure"` title and non-LTS Django risk immediately | **Date-math error** (calls Apr 2027 "eight months" from Dec 2026 instead of ~4.4); **poor Django 5.2 downgrade advice**; zero original source inspection; stale reliance on a Dec 12 audit without checking Dec 12–18 deltas | **Medium (C+)** |

---

## 2. Critical Fact-Check & Evaluation of Specific Claims

### 2.1 Errors & Weak Claims Caught Across the Reports

#### Errors in Report D
1. **Timeline math error on Django 6.0 EOL:** Report D states *"extended support ending April 2027 — roughly **eight months** after the date of this assessment."* From 18 December 2026 to 30 April 2027 is **~4.4 months**, not 8. (It almost certainly subtracted from August 2026, when mainstream support ended.)
2. **Poor Django upgrade recommendation (downgrade instead of forward upgrade):** Report D recommends *"a migration to Django 5.2 LTS"*. In December 2026, that is backward-looking advice:
   - **Django 6.0.11** (released 2 Dec 2026) is security-only until **30 Apr 2027**.
   - **Django 6.1.4** (series released 5 Aug 2026) is *already out* and supported until **31 Dec 2027**.
   - **Django 6.2 LTS** lands in **April 2027** and is supported until **April 2030**.
   - **Django 5.2 LTS** (latest `5.2.20`) is already in security-only mode until **April 2028**.
   - Additionally, under **DEP 20**, Django is transitioning to an annual CalVer cycle starting with `Django 2028` (Jan 2028), retiring the separate LTS label with 3 years of support per release.
   - **Verdict:** Migrating *down* to 5.2 LTS adds regression risk for a shorter runway. The prudent path is **6.0 → 6.1 now, then 6.2 LTS in April 2027**.
3. **Reliance on Dec 12 audit without verifying P250 live state:** Report D treats the 2026-12-12 findings (`config.settings.development`, `demo@ledgersg.sg`, `M-03` cookie bounce) as live on Dec 18 without inspecting deployment configs or runtime headers. That said, Report Q independently corroborates via **P242** that the public dev/demo mirrors *are* an explicitly owner-accepted risk — so **D's substantive concern holds**, even though its evidence path was indirect.
4. **Over-simplified critique of Next.js App Router:** Questioning RSC complexity for an interactive finance SPA is reasonable, but D ignores concrete operational benefits Next.js provides here (e.g., `proxy.ts` network boundary in Next 16, nonce-CSP injection, standalone production build).
5. **Unfair dismissal of AI-agent positioning:** D calls it purely marketing without verifying whether agent tooling exists; Q verified real agent-facing surfaces (CLI/API guide, TTY-agnostic orchestrator, skills), though that same feature also drove significant repo bloat.

#### Errors & Gaps in Report G
1. **Stitched-report editorial defects & severity contradictions:** Report G is visibly two concatenated responses (two `## 14` headings). More importantly, it **contradicts itself on severity**:
   - `LSG-A01` (supply classification): **High** in §8 → **Medium** in §14.5 table.
   - `LSG-A02` (Peppol channel): **Medium** in §8 → **High review priority** in §14.5 table.
   - `LSG-A04` and `LSG-A07` duplicate the same core issue (append-only claim vs. `UPDATE` grant/RLS policy + cascade-delete risk).
2. **Missed the statutory IRAS rule in `LSG-A05` (InvoiceNow deadline):** Report G rightly noticed an *internal inconsistency* — automatic materialization uses `_earlier_of(doc.due_date, gst_return.filing_due_date)` while manual declaration uses `_earlier_of(document_date, gst_return.filing_due_date)`. **What G missed is far more important:** per the **IRAS e-Tax Guide (*Adopting GST InvoiceNow Requirement for GST-Registered Businesses*, 3rd Edition, 7 Dec 2026, §8.3)**, invoice data must be submitted by the **earlier of: (a) the date the relevant GST return is filed, and (b) the filing due date of that return**. Document/invoice date (§8.4) determines *which GST return period* the transaction belongs to — **neither `doc.due_date` (payment due date) nor `document_date` is the statutory submission deadline**. If G's verbatim snippets reflect the live code, **both** paths are legally misaligned with IRAS (especially when a return is filed *early*, before the due date).
3. **Major omissions:** Completely missed the public dev/demo posture, `"100% secure"` title claim, Django 6.0 lifecycle window, god modules, ~180 MB repo bloat, version drift across manifests, dual auth seams, `BrowsableAPIRenderer` in prod, and the DB-backend DDL fallback.
4. **Generic checklist padding in Part 1:** Recommending a full transactional outbox, hash-chained audit checkpoints, mutation testing, and formal RPO/RTO targets is textbook enterprise guidance — sensible as a long-term roadmap, but slightly premature relative to P0 operational gaps (like fixing dev-profile exposure and verifying backup restores).

#### Errors & Subtle Issues in Report Q
1. **Technical error on PgBouncer transaction pooling (`A2`):** Report Q writes:
   > *"Also note: session-GUC tenancy is **incompatible with transaction-mode pooling (pgbouncer)** — deployment must use session/direct pooling."*
   **That is backwards for LedgerSG.** Q itself verified in §3.1 and §4.1 that `TenantContextMiddleware` uses **`SET LOCAL` inside request-spanning transactions**. `SET LOCAL` (or `set_config(..., true)`) is **specifically the pattern that makes RLS compatible with PgBouncer transaction-mode pooling**, because the GUC is cleared automatically at `COMMIT`/`ROLLBACK` when PgBouncer returns the connection.
   - *Actual caveats for PG 17 + PgBouncer transaction mode:* (i) any *session-level* `SET` (e.g., `SET search_path` rather than `ALTER ROLE ... SET search_path` or `SET LOCAL` — PG 17 does not auto-track `search_path` like PG 18 + PgBouncer 1.26), (ii) `psycopg 3` prepared statements require PgBouncer ≥ 1.21 with `max_prepared_statements > 0` (default `200` since 1.24) or `prepare_threshold=None`, and (iii) server-side cursors must be disabled (`DISABLE_SERVER_SIDE_CURSORS = True`).
   - *Meanwhile, the first half of `A2` IS completely valid:* holding an open DB transaction across WeasyPrint PDF rendering ties up connections and increases idle-in-transaction pressure.
2. **Misframing Django 6.0 / DRF 3.18 as "near-bleeding-edge / `.0`-series":** While choosing non-LTS 6.0 carried lifecycle risk, as of Dec 2026 **Django 6.0.11 is over a year old** (launched 3 Dec 2025) — its real risk is **approaching EOL (30 Apr 2027)**, not `.0` immaturity. Likewise, **DRF 3.18.3** (6 Oct 2026) is simply the current stable release supporting Django 5.2, 6.0, and 6.1.
3. **Unreconciled timeline detail:** Q describes the repo as *"built through ~250 micro-sprints ('P1–P250') in ~28 days"* while also noting *"created 2026-02-24"* (~10 months prior to Dec 2026). That gap is unexplained (possibly 28 active sprint days after an earlier start).
4. **Domain-service blind spot:** Q did not audit `banking/` or `peppol/` services (or `auth_service.py`), so it missed G's accounting/InvoiceNow findings (`reconcile()` tolerance, CSV import TOCTOU, supply/channel/deadline/append-only bugs).
5. **Minor nuance on Next.js 16 version:** Q noticed `next ^16.4.6` vs `eslint-config-next 16.1.6` (corroborated by G), and as of 17 Dec 2026 the latest patch is **`16.5.3`**, right after Vercel's **December 2026 Security Release** (10–15 Dec 2026). Caret-pinned `^16.4.6` may lag current security patches depending on the lockfile.

---

### 2.2 Findings Synthesis: Corroborated vs. Single-Source Leads

#### Strongly Corroborated Across Multiple Reports
- **Project state:** Milestone **P250**, schema **`v1.2.85`**, census **47/154**, **5,817** reported tests (`4,388` backend + `1,343` Vitest + `86` Playwright E2E) — arithmetic checks out across all three; **green execution remains externally unverified** (none of the reviewers ran the suite).
- **Strong DB-integrity design:** SQL-first PostgreSQL DDL, `NUMERIC(19,4)` / `Decimal` / `decimal.js` monetary discipline, exact balance enforcement with explicit FX rounding line (no silent tolerance), `FORCE RLS` + `SET LOCAL` transaction-scoped tenant context, sorted-order account locking (`journal_service.py`), append-only `audit.event_log`, fail-closed boot guards.
- **Honest RLS architectural limit:** All three note the trusted application role cannot defend against arbitrary SQL / compromised app processes — making any **"100% secure"** repo title indefensible.
- **Documentation / dependency drift:** `eslint-config-next` lagging `next`; stale census (`47/151` vs `47/154`) and PostgreSQL version references; documentation heavily skewed toward sprint logs.
- **Accepted-risk / unverified operational posture:** Public dev/demo exposure (D + Q), no independent human penetration test, no verified backup-restore/DR drill or realistic multi-tenant load benchmarks, and honest regulatory scoping (F5-preparation-ready, not IRAS-certified or live C5/AP-activated).

#### High-Signal Single-Source Findings (Verify Directly in Repo)
| Source | ID / Area | Claim | Assessment of Plausibility & Impact |
|---|---|---|---|
| **G** | `A08` — `reconciliation_service.py` | `reconcile()` accepts up to `S$1.00` discrepancy without generating an adjustment journal | **High impact if true.** Matching tolerance belongs in *suggestions*, not silent auto-reconciliation. |
| **G** | `A01`, `A02`, `A05` — `coverage_service.py` | Binary supply classification (vs. 4 SG types); failed/pending Peppol marked non-Peppol; `doc.due_date` vs `document_date` deadline mismatch | **High compliance impact if true.** Directly touches IRAS GST F5 supply categories (SR/ZR/ES/OOS) and §8.3 InvoiceNow deadlines. |
| **G** | `A03`, `A04`/`A07`, `A06`, `A09` | TOCTOU races on manual declarations & CSV bank imports; `UPDATE` grant contradicting append-only comment; scattered validation | **Medium impact, very typical** in rapidly iterated service layers. |
| **Q** | `F-1` — `production.py` | `BrowsableAPIRenderer` remains enabled in production | **Credible, trivial P0/P1 fix.** Unnecessary attack surface on an API-only backend. |
| **Q** | `F-2` — `common/db/backend/base.py` | `get_new_connection` catches *any* exception and attempts `CREATE SCHEMA` + `GRANT USAGE ... TO PUBLIC` | **Credible, high-signal hardening catch.** Masks real DB connection errors and violates SQL-First doctrine (even if blocked by prod privileges). |
| **Q** | `A1`, `A3`, Repo Hygiene | `return_service.py` 4,934 LOC (`file_return()` 1,004 LOC); dual JWT auth seams (middleware + DRF); ~180 MB repo with 4,503 `skills/` files & 2,000 PNGs; 5 conflicting version strings; AGPL-3.0; HS256 JWT coupled to `SECRET_KEY`; PBKDF2 default; `-p no:warnings` | **Credible and deeply characteristic** of high-velocity AI-agent-driven development. |

---

## 3. Honest Independent Analysis & Assessment of LedgerSG

### 3.1 Verified Technology Stack & Lifecycle Reality (as of Dec 2026)

Overall, the stack choices are **sound, boring in the right places, and well-matched to an SMB double-entry accounting platform** — with two version-hygiene items and one licensing caveat:

| Component | Version / Detail | Lifecycle Status (Dec 2026) | Independent Verdict |
|---|---|---|---|
| **Django** | `6.0.11` (non-LTS) | Security-only; **EOL 30 Apr 2027** (~4.4 mos) | **Upgrade forward**, not back: move to `6.1.x` now (EOL Dec 2027) → **`6.2 LTS` in Apr 2027** (EOL Apr 2030). |
| **DRF** | `3.18.3` | Latest stable (Oct 2026); supports Django 5.2/6.0/6.1 | **Good.** Mature and appropriate. |
| **PostgreSQL** | `17` (schema says `16+`) | Released Sep 2024; `17.12` current; **EOL 8 Nov 2029** | **Excellent.** Plenty of runway (PG 18/19 exist, no rush). |
| **SQL-First + RLS** | Unmanaged Django models + `FORCE RLS` + `SET LOCAL` | Architectural pattern | **Strong for integrity; real maintenance tax.** Hand-writing Django/JWT/Celery-Beat internal tables guarantees manual diffing on upgrades. |
| **Next.js** | `^16.4.6` (React 19, Tailwind v4) | Latest is **`16.5.3`** (17 Dec 2026); Dec 2026 security release shipped; Next 17 not yet out | **Good, check lockfile.** Align `eslint-config-next` and audit for `16.5.3` security patches. *(Note minor tracker discrepancy: `endoflife.date` marks Active LTS ended Oct 2026 / Maintenance LTS to Oct 2027, while Vercel's Support Policy lists 16.x as Active LTS and mentions extended 16 LTS; either way, 16.x is supported.)* |
| **WeasyPrint** | `70.0` | Latest stable (Sep 2026); patches **CVE-2026-55073** | **Good.** Appropriate for invoices/reports; keep PDF rendering outside DB transactions and off web worker pools. |
| **Celery + Redis** | Standard async stack | Mature | **Good.** Proportionate; avoid premature Kafka/microservices. |
| **License** | `AGPL-3.0` (per Q) | Network copyleft | **Strategic constraint.** Fine for open-source philosophy, but a friction point for commercial SMB SaaS/integrator adoption unless dual-licensed. |

### 3.2 Architecture & The "AI-Agent-Built Codebase" Pattern

LedgerSG exhibits every classic signature — both positive and negative — of an **exceptionally well-steered, AI-agent-built codebase**:

- **Where it shines (genuinely above typical SMB SaaS):**
  - Enforcing accounting invariants *inside PostgreSQL* (`NUMERIC(19,4)`, exact balance + explicit FX rounding line, period-lock triggers, immutable posted lines, append-only audit).
  - Real concurrency awareness (sorted-order `SELECT FOR UPDATE`, `select_for_update` on GST return rows).
  - Fail-closed production boot checks and an executable claims-to-proof registry that fights documentation hallucination.
  - Honest *internal* engineering candor (documenting RLS's trusted-role limit, distinguishing F5-preparation from IRAS certification, distinguishing AP config from C5 activation).

- **Where the process shows strain:**
  - **Self-attestation echo chamber:** ~50 "Independent Code Review" reports written by AI models against code written by AI models do **not** equal independent human security review, chartered-accountant sign-off, or executed runtime QA.
  - **Accretive complexity over decomposition:** Huge monolithic service methods (`return_service.py` at ~4,934 lines / `file_return()` at ~1,004 lines per Q) happen naturally when agents optimize for "make the next test green without breaking existing contracts."
  - **Workspace residue in the product repo:** ~180 MB dominated by thousands of unrelated skill files, screenshots, and sprint logs (per Q), plus five conflicting version vocabularies and archaeology-dependent comments (`P96`, `P208`, etc.).
  - **Muted signal:** `-p no:warnings` + `filterwarnings ignore::DeprecationWarning` (per Q) blinds the team right as Django 6.0 approaches EOL and 6.1/6.2 arrive.

### 3.3 Singapore Regulatory & Accounting Fitness

In Singapore, **compliance correctness is existential**, not a nice-to-have. As of December 2026:
- **GST InvoiceNow is already mandatory** for newly incorporated voluntary GST registrants (since **1 Nov 2025**) and **all new voluntary GST registrants** (since **1 Apr 2026**), and COS 2026 confirmed the phased rollout to **all GST-registered businesses between 1 Apr 2028 and 1 Apr 2031** (≤S$200k Apr 2028, ≤S$1M Apr 2029, ≤S$4M Apr 2030, >S$4M & GST groups Apr 2031; overseas/OVR and reverse-charge-only excluded).
- That makes Report G's InvoiceNow findings **even more urgent than G framed them**:
  1. **Verify the deadline rule against IRAS §8.3** — `earlier_of(actual_filing_date, return_filing_due_date)`, *not* `doc.due_date` or `document_date`.
  2. **Fix all four GST supply classifications** (Box 1 standard-rated 9%, Box 2 zero-rated, Box 3 exempt, out-of-scope) — misclassifying exempt vs. zero-rated directly alters input-tax recoverability (and de minimis / partial-exemption math).
  3. **Close the reconciliation tolerance gap** — silently marking a bank transaction and payment reconciled with up to `S$1.00` unexplained variance undermines statutory tie-out integrity.
  4. **Enforce genuine evidence retention & immutability** — Singapore requires keeping tax/accounting records for **at least 5 years**, which conflicts with `ON DELETE CASCADE` or unversioned `UPDATE`s on statutory compliance evidence.
  5. **Keep regulatory claims razor-sharp:** LedgerSG is wisely scoping itself as **F5-preparation-ready** rather than IRAS-certified or live-transmitting. A real sandbox round-trip with an IMDA-accredited Access Point and a Singapore Chartered Accountant (CA) review of edge cases (reverse charge, partial exemption, BCRS, F7/F8) are essential before live customer books.

### 3.4 Operational Production-Readiness & Security Verdict

It is important to separate **three distinct claims** that get conflated in README badges and titles:

1. **Application architecture & production settings profile:** **Strong / near-ready** (with small concrete fixes: `F-1`, `F-2`, dual auth seam, `Next.js 16.5.x` check, HS256 dedicated signing key consideration).
2. **Live deployment posture & marketing truthfulness:** **Not acceptable for real books** *if* the public instance still runs `config.settings.development`, exposes published demo credentials, or suffers split-host cookie bounces. And regardless of deployment state, **the `"100% secure"` repository title must be removed** — it directly contradicts LedgerSG's own documented architectural limit (trusted DB app role).
3. **Enterprise operational assurance:** **Unproven.** There is no independently reproduced CI test run, no human penetration test, no documented load/soak benchmark on concurrent multi-tenant posting, and no executed backup-restore drill tying out trial balance and GST F5 totals post-restore.

### 3.5 Independent Scorecard

| Dimension | Grade | Assessment |
|---|---|---|
| **Tech-stack choices** | **A−** | Coherent, modern, well-suited. Minor deductions: Django 6.0 nearing EOL (needs 6.1→6.2 LTS path), Next.js/eslint version lag, SQL-first internal-table tax. |
| **Database & integrity design** | **A** | Standout layer: `NUMERIC(19,4)`, exact balance + FX rounding, `FORCE RLS` + `SET LOCAL`, period locks, append-only audit. |
| **Accounting & SG domain correctness** | **B** | Impressive scope & honesty about IRAS/AP boundaries, but G's flagged `reconcile()` tolerance & InvoiceNow logic (`A01`/`A02`/`A05`/`A08`) need verification and CA review. |
| **Security engineering (code)** | **B+** | Deep controls (MFA/WebAuthn, revocation, fail-closed boot guards), tempered by `F-1`/`F-2`, dual auth seams, HS256/SECRET_KEY coupling, PBKDF2 default. |
| **Security & ops posture (live)** | **D+ / C−** | Accepted-risk dev/demo posture, `"100% secure"` overclaim, no human pentest, no load/HA/DR drill proof. *(Provisional until live host is re-verified.)* |
| **Testing & QA governance** | **A−** | Claims-to-proof registry and DB-invariant gates are genuinely innovative; penalized by muted warnings and lack of externally reproducible CI proof. |
| **Maintainability & repo hygiene** | **C+** | God modules (`return_service.py`), 180 MB agent-process clutter, 5 version strings, sprint-archaeology comments. |

---

## 4. Recommended Prioritized Action Plan

### P0 — Before Any Real Tenant Data or Statutory Books
1. **Verify and lock down deployment posture:** Confirm the public host runs `production` settings (not `development`), rotate/isolate any demo Owner credentials, verify `E096` boot guard triggers, and fix any split-host cookie bounce (`M-03`). Remove **`"100% secure"`** from the repo title/marketing and replace it with a scoped threat-model statement.
2. **Verify and fix the domain-logic findings (Report G):**
   - Check `reconciliation_service.py`: move S$1.00 tolerance to *match suggestions only*; require exact match or an explicit adjustment journal entry for bank fees/rounding.
   - Check `coverage_service.py`: align deadline logic to **IRAS e-Tax Guide §8.3** (`earlier_of(actual_filing_date, return_filing_due_date)`), support all 4 supply classifications (SR/ZR/ES/OOS) from authoritative tax codes, separate Peppol channel from delivery outcome, handle unique races with typed errors, and separate refreshable snapshots from immutable statutory evidence (reviewing `ON DELETE CASCADE` vs. 5-year retention).
   - Add a DB-backed import identity constraint for concurrent bank CSV imports.
3. **Fix Report Q's hardening findings:**
   - **`F-1`:** Drop `BrowsableAPIRenderer` in `production.py`.
   - **`F-2`:** Remove or strictly dev-gate the `CREATE SCHEMA` / `GRANT USAGE ... TO PUBLIC` fallback in `common/db/backend/base.py` so real connection errors surface loudly.
4. **Independent assurance:** Commission a **human-led penetration test** plus a **Singapore CA / GST specialist review** of F5/F7/F8/InvoiceNow edge cases (and publish reproducible CI test/coverage artifacts).

### P1 — Next 1–2 Months (Lifecycle, Reliability & Security Hygiene)
5. **Framework lifecycle & security patches:**
   - Upgrade **Django `6.0.11` → `6.1.x` immediately**, then plan **`6.2 LTS` in April 2027** (do *not* downgrade to 5.2 LTS).
   - Audit frontend lockfile against **Next.js `16.5.3` (Dec 2026 security release)** and align `eslint-config-next`.
   - Re-enable deprecation warnings under a shrink-only ratchet before the Django 6.1/6.2 upgrades.
6. **Operational proof:** Execute and document (a) a **full backup + restore drill** with post-restore trial-balance and GST F5 tie-out, (b) a **multi-tenant concurrency/load test** (monitoring long request-spanning transactions during PDF rendering), and (c) explicit **PgBouncer compatibility verification** (PG 17 `search_path` set via `ALTER ROLE` or `SET LOCAL`, `max_prepared_statements > 0` or `prepare_threshold=None`, `DISABLE_SERVER_SIDE_CURSORS = True`).
7. **Consolidate auth & crypto isolation:** Collapse dual JWT parsing/revocation checks (middleware vs. DRF) into one shared seam; evaluate a dedicated JWT signing key (separate from `SECRET_KEY`) and activating `Argon2id`.

### P2 — Structural Maintainability
8. **Decompose god modules:** Break `return_service.py` (especially `file_return()`) into staged, unit-testable components while the regression suite anchors behavior.
9. **Clean the repository boundary:** Move `skills/`, screenshots, and historical session logs out of the product repo (separate repo or orphan branch); unify versioning to a single manifest-driven source of truth; add a concise, stable `ARCHITECTURE.md` separate from the sprint changelog.
10. **Longer-term resilience:** Consider a transactional outbox for Peppol/email dispatch once live AP integration begins, plus formal OpenAPI-to-Zod contract tests and an ADR documenting the SQL-First internal-table upgrade runbook (and licensing stance if targeting commercial SaaS).

---

### Bottom Line

**LedgerSG is genuinely impressive engineering at the database-invariant and governance layer — not hype, and not a toy.** At the same time, **it is not yet proven production-safe for unsupervised statutory books.** Treat the three reports as complementary lenses (Q for architecture/ops/hygiene, G for accounting/InvoiceNow logic, D for deployment posture/narrative framing), correct their factual mistakes (especially Django 5.2 downgrade advice, the PgBouncer/`SET LOCAL` misconception, and the missed IRAS §8.3 InvoiceNow deadline rule), and prioritize **external verification, accounting-logic fixes, and operational discipline** over shipping more features.
