# REMEDIATION PLAN — 2026-12-18, P248: the break-glass record web surface (the web UI trio's LAST row — audit 3's LSG17-M04 productization, executed TDD-first)

**The state at the start of this wave:** P247's certification stands
(vitest 1330/1330 · backend 4377/4377 · e2e 86/86 the 47th proof ·
badge 5793 · schema v1.2.84 · census 46/151). The trio's LAST row:
**the sole-filer break-glass record** — the P241 backend family's
member surface productized (audit 3's LSG17-M04: "cannot invoke or
inspect sole-filer break-glass records in the UI"; the recommended
fix: "P241 break-glass dialog when filing under strict four-eyes").

## The scope decision (ADR-P248-0)

The backend is rich — `get_break_glass_position` (the honest state
read: NONE / ACTIVE / EXPIRED / REVIEWED / REVOKED, the lazy expiry
materialised at the read) + `FilingBreakGlassView`
(`/api/v1/{org_id}/filing-break-glass/` — GET member-open per the
P210 read doctrine; POST the explicit record, CanFileGST + the
"filing" step-up window, the typed refusals: knob off / not
sole-filer / one live record) + the filing refusal's own remedy copy
(`code="reviewer_filer_same"` — the four-eyes sole-filer flavour
names the break-glass POST). The web app has NO surface: `grep
filing-break-glass apps/web/src` is empty.

This wave lands **the BreakGlassCard** — the settings page's
org-identity section, beside the UenClaimCard (the P247 family) —
plus **the File flow's refusal link** (the wiring that makes the
card findable at the moment it is needed):

1. **The posture badge** — NONE (the honest default: no emergency
   recorded) / ACTIVE (the explicit grant: the reason, the window
   countdown) / EXPIRED (the past-window record: the re-record
   path) / REVIEWED (the operator's review record: reviewed_by +
   review_note) / REVOKED.
2. **The reason + the window** — the record's own words (the
   explicit emergency) + `days_remaining` / `expires_at`.
3. **The record action** — the POST (the typed reason textarea,
   the confirm shape) with the honest gates surfaced: the filing
   step-up (the P175 StepUpPrompt family), the typed 400s
   (`four_eyes_disabled` / `not_sole_filer` / `active_record_exists`
   — the service's own refusal codes, surfaced inline).
4. **The File refusal's link** — the reports page's File action's
   typed `reviewer_filer_same` refusal (the four-eyes sole-filer
   flavour) surfaces the remedy: the error panel names the
   break-glass path and links the settings card (the P175
   typed-refusal pattern; no new dialog — the card IS the surface).

The register after this wave: **the web UI trio is COMPLETE**
(P246 the settlement ledger · P247 the UEN claim position · P248
the break-glass record).

## THE CLIENT SEAMS

### The endpoint (src/lib/api-client.ts — the organisations family)

- `filingBreakGlass: (id) => /api/v1/${id}/filing-break-glass/`
  (the `uenClaim` row's sibling).

### The hooks (src/hooks/use-organisation.ts — beside useUenClaimPosition)

- `useBreakGlassPosition(orgId)` — the GET query.
- `useRecordBreakGlass(orgId)` — the POST mutation (the reason;
  the typed 400s surfaced through the ApiError family; the
  mfa_step_up_required code returns to the caller — the card's
  own StepUpPrompt contract, the P175 pattern).

### The card (src/app/(dashboard)/settings/components/break-glass-card.tsx)

The settings card family's shape (the shared Card primitives, the
compiled-in Tailwind utility family only — the v4 discipline): the
badge + the reason + the window + the record action (the textarea
+ the confirm; disabled without canFileGST — the POST's own gate)
+ the typed refusals inline. The review/revocation stay on the
operator shell (the P210 doctrine — the card says so).

### The File flow's link (src/hooks/use-reports.ts + the file panel)

The `reviewer_filer_same` error branch: no duplicate toast — the
panel's own message carries the remedy link (the settings page's
break-glass card). The sole-filer four-eyes flavour only (the
message's own words distinguish: "sole filer must … record the
explicit sole-filer break-glass").

## THE TDD MODULE (RED first — `src/app/(dashboard)/settings/__tests__/break-glass-card.test.tsx`)

- **r1**: the NONE posture — the honest default + the record
  action (the reason textarea + the confirm, disabled without
  canFileGST).
- **r2**: the ACTIVE posture — the badge + the reason + the
  window countdown (days_remaining).
- **r3**: the record flow — the typed reason POSTs through the
  mutation; the typed 400 (e.g. `four_eyes_disabled`) surfaces
  inline, never a bare toast.
- **r4**: the REVIEWED posture — the review record (reviewed_by +
  review_note) + the operator-shell copy (the review/revocation
  ride the shell).
- **r5**: the loading/absent states — the skeleton, never a
  fabricated posture.
- **r6** (the File link): the `reviewer_filer_same` branch — the
  typed refusal surfaces the remedy link, no duplicate toast.

## The gates + the corpus

- The four web gates (tsc / eslint / vitest run / the standalone
  build); the settings family's mock blocks extended in-step
  (the P247 lesson: reproduce the auto-mock's own shape with the
  new hooks' honest defaults).
- The corpus: vitest 1330 → 1330+N; badge 5793 → 5793+N; the
  manifest P248/session_505; the corpus-gate family green (the
  full sweep).
- e2e holds 86; the 48th mobile-nav proof at the wave's close.
- Backend untouched (the docs ring only); the full recert at the
  close (the counts must read 4377).

## The deliverables (the wave's tail)

The screenshots (the session-505 set — the settings page's new
card among them), the `.env.example` zero-drift sweep, the doc
ring (CHANGELOG 3.99.81, the API guide 3.99.53 note, the
z-refresh P248 entry, the version cells), the worklog, the
session_505b walk, the completion report, the commit + the SSH
push.

## The register after this wave

- **CLOSED this wave**: the break-glass record web surface (the
  trio's LAST row — **the web UI trio is COMPLETE**).
- **REGISTERED (unchanged)**: the InvoiceNow purchases/non-Peppol
  C5 coverage wave (H03); the logout scoping design.
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction — no z_sandbox env changes).
