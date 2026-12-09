# REMEDIATION PLAN — P157 (2026-12-09, session 324)
## M-12 (audit 1) — the per-org MFA policy (`require_mfa_for_roles`): the organisation_setting policy surface + the login/refresh/seam/grant enforcement fan-out (+ Leg B: the reg-34 org-classification rider on the same surface)

| Item | Value |
|---|---|
| Input | The P156 plan's §4 forward register + the session-322/323 records + audit reports 1/2/3 + this session's fresh source validation below |
| Base | `85f64ab1` (the user's session-323 record; P156 landed at `2cb7e1d5`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking/testing/compilation; the refusal-to-invent doctrine — no new schema rung (the `core.organisation_setting` key-value table exists, staged at the original schema; the census HOLDS at 39/129/34) |
| Standing gate at base | pytest **2765** · vitest **1057/1057** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (701/823) · e2e:full **86/86** · rls_smoke 13/13 · the corpus gate 4/4 (the manifest 2765/1057/86, badge **3908**) · mobile-nav **17/17** (verdict #115) · translate PASS · env sweep zero drift |

---

## 0. The validation ledger (this session's source-verified status — the register re-validated at `85f64ab1`)

### The register's top open item, re-read at source this session

**M-12 (audit 1)** — "MFA is optional everywhere; no organisation policy can require it for
privileged roles" (`require_step_up`'s factor-less early return). The audit's own fix text:
"Add an org setting `require_mfa_for_roles` enforced at login/refresh and at `can_file_gst`
seams." The platform's own MFA spine (all validated this session at source):

1. **The P150 global privileged-role enforcement** (`mfa_service._gate_privileged_enrolment`,
   `require_step_up`'s factor-less branch): the seven-CONTROL-flag class + the 14-day
   `app_user.mfa_enrolment_deadline` window; past it — or without one — the typed
   `MfaEnrolmentRequired` 403 **at the seams only** (filing/payments/exports/role grants).
   Login is NEVER blocked by P150 (the P150 doctrine: "a brand-new user cannot have a second
   factor yet" — the bootstrap org-creation stamps the window at
   `organisation_service.py:303-305`).
2. **The P139 grant-seam hard gate** (`membership_service.change_member_role:408-426`): a
   member escalated into the privileged class must ALREADY carry a confirmed second factor
   (`privileged_mfa_required`); the P154 email-verified gate sits after it.
3. **The login gates** (`auth_service.authenticate_user:190-220`): a confirmed TOTP device →
   the typed `mfa_required` (401, AFTER the password verdict — never a password oracle); a
   live passkey with no TOTP → `webauthn_required`; a **factor-less user falls through both
   silently** — the opt-in zero-regression contract M-12 names.
4. **The refresh rotation** (`auth_service.refresh_access_token:274-380`): the token checks +
   the sid/org-claim preservation; NO second-factor consult of any kind — the refresh is
   M-12's second named enforcement point.
5. **The seam call sites** (five today): filing (`return_service:674`), gst_payment
   (`return_service:1578`), payments (`payment_service:628`), role_grants
   (`membership_service:392`), exports (`audit_log.py:164`) — all ride `require_step_up`,
   whose factor-less branch is the audit's named location.
6. **The `core.organisation_setting` table** (schema:560, UNIQUE(org_id, setting_key),
   JSONB value, its own DB audit trigger at schema:2963, RLS at §17b): validated this session
   to have **ZERO app-code consumers** — the model exists (`OrganisationSetting`,
   managed=False), the `OrganisationSettingsView` at `organisations.py:263` is the
   organisation-table PATCH (a different surface). The knob is a SETTING KEY, not a schema
   rung — the P156 ledger's find, re-confirmed.

### The design decisions (the open questions, resolved — this session's judgment, recorded for the plan's reviewers)

1. **The enforcement shape — login/refresh refuse past-window; the window is the P150
   grandfather shape.** The audit's text demands login/refresh enforcement; the platform's own
   enrolment flow (JWT-gated `POST /auth/mfa/enroll/`) makes a hard immediate refusal a
   LOCKOUT with no self-serve remedy. The resolution: the **14-day enrolment window**
   (`app_user.mfa_enrolment_deadline`, the P150 column) is stamped at the policy-save seam
   for every covered factor-less member; within it, login/refresh pass (the countdown);
   past it — or without one — login/refresh refuse with the typed `mfa_enrolment_required`
   (401, after the password verdict — the P136 no-oracle doctrine). **The rescue runbook:**
   the org manager re-saves the policy (PUT) — the save re-stamps a fresh window for
   NULL/past-deadline covered members (an ACTIVE future window is never pushed later — the
   never-weaken rule). The runbook rides the refusal message + the API guide.
2. **The seams close the stale-access-token gap.** A past-window actor's live ACCESS token
   keeps working up to its expiry after the refresh dies; the seam consult (the factor-less
   branch of `require_step_up`, after the P150 privileged check) refuses past-window listed
   actors with the same `MfaEnrolmentRequired` 403 family, its `details` naming the
   enforcing orgs + roles + the enrolment remedy. Within-window the seam passes (the
   countdown — the P150 seam semantics exactly).
3. **The grant seam is the P139 hard-gate mirror, not a window.** Granting a knob-listed
   role in a knob-on org to a factor-less member refuses with `mfa_required_for_role` — the
   member enrolls FIRST (they can still log in: they hold no listed role yet), THEN receives
   the grant. No deadlock, the `privileged_mfa_required` copy class.
4. **The cross-org question — the session-level doctrine.** A listed-role member of ANY
   knob-on org is factor-gated at login/refresh (login has no org context; MFA is an
   account-level identity credential on this platform — a password-only identity is the
   weaker identity org A's policy rejects). The gates consult the actor's accepted memberships
   across ALL orgs; the refusal names each enforcing org + role (the refusal IS the
   disclosure).
5. **The policy surface is generic (the validator-registry shape).** `GET /settings/policies/`
   + `PUT /settings/policies/{key}/`: an unknown key is a typed 400; each known key carries
   its own serializer/validator. The register's #2 (the reg-34 org classification) rides the
   SAME surface in this sprint's Leg B — the P156 forward register's own design ("the same
   organisation_setting surface"), and the surface stays open for the register's later keys.
6. **Roles are name-keyed, validated at save.** The value `{"roles": ["Owner", ...]}`; each
   name must exist in the org's role catalogue (the RoleListView scoping: `org_id IS NULL OR
   org_id = org`); enforcement compares the membership's role name against the list
   (case-exact — the catalogue's own convention). Roles have no rename surface (validated);
   a role deleted at the membership tier is a knob-on org's membership-changing event, not
   the policy's.
7. **The policy write is `CanManageOrg`-gated** (the P7/F-10 settings precedent: PATCH
   manager-only, GET member-readable). No fifth step-up seam is added — the audit names
   login/refresh/can_file_gst only; the knob-write is an org-management mutation whose actor
   is by definition privileged (can_manage_org is one of the seven flags — the P150/P137
   gates already bind them).
8. **No e2e churn.** The login refusal branch is the `password_reset_required` copy class
   (a typed terminal notice — its e2e coverage is the existing 86's login family); the
   corpus gate's e2e count HOLDS at 86.

### The P156 forward register, re-validated at source this session

| ID | Sev | Status | The evidence (re-read at `85f64ab1`) |
|---|---|---|---|
| **M-12** (audit 1) — the per-org MFA knob | Med | **OPEN — this sprint (Leg A)** | The audit's fix text names login/refresh + the can_file_gst seams; the six-point spine above is the validated gap map. `organisation_setting` has zero app consumers (the surface must be minted). |
| **The reg-34 org-classification setting** (the P156 register's #2) | Med | **OPEN — this sprint (Leg B)** | The P156 workings carry the STATIC caveat (`serializers.py:525`) + the forward register's own remedy: "until then the reg-33 disclosure carries the caveat". The same-surface rider: the classification setting + the LIVE disclosure. |
| L-04 — quarterly anchor consistency | Low | FORWARD (§4) | Unchanged. |
| L-07/L-08 — the RC direct-attribution seam; the debit-note sign | Low | FORWARD (§4) | Unchanged; L-08 still needs the IRAS-form domain confirmation first. |
| I-02 (both) — docs index + pre-P100 archive | Info | FORWARD (§4) | Unchanged. |
| L-10/I-01 — the ATOMIC_REQUESTS doc rule; the metric reconciliation | Low/Info | FORWARD (§4) | Unchanged. |
| The turnover monitor's prospective refinement | Info | FORWARD (§4) | The operator-declared projections — a design call, still open. |

**The honest conclusion:** M-12 is the register's top open item — the last MEDIUM from audit 1
with a concrete remedy in the audit's own text, the session-323 record's first-named candidate
("the register's next candidate tasks is M-12's per-org require_mfa_for_roles setting"), and
the PDPA s24 evidence finding the audit itself cites. Leg B rides the surface Leg A mints.

---

## 1. Leg A — the per-org MFA policy (M-12; NO schema rung — the census HOLDS at 39/129/34)

1. **The policy service** (`apps/core/services/org_policy_service.py`, the new seam):
   - `get_policy(org, key) -> dict | None` + `list_policies(org) -> [rows]` — thin typed
     readers over `OrganisationSetting` (org-scoped by the TenantModel base convention).
   - `set_policy(org, key, value: dict)` — the upsert on the UNIQUE(org_id, setting_key)
     (the `OrganisationSetting.objects.update_or_create` shape); the DB audit trigger lands
     the evidence row automatically (theorganisation_setting trigger, schema:2963).
   - `enforced_mfa_bindings(user_id) -> list[{org_id, org_name, role}]` — the enforcement
     query: the user's ACCEPTED memberships whose role name is listed in their org's
     `require_mfa_for_roles` row (the knob-on orgs only; empty list = no bindings).
   - `MFA_ENROLMENT_REQUIRED_MESSAGE` — the actionable copy (the enrolment remedy + the
     admin re-save rescue; the P141/P136 message conventions: actionable, never a lockout
     mask).
   - `stamp_enrolment_windows(org, role_names)` — the save-time grandfather: for each
     accepted member holding a listed role and lacking a confirmed factor
     (no confirmed TOTP device, no live WebAuthn credential — the P150 factor query):
     `deadline = now + 14d` when the member's deadline is NULL or past; an ACTIVE future
     deadline is never moved (the never-weaken rule). One bulk
     `AppUser.objects.filter(pk__in=...).update(mfa_enrolment_deadline=...)`.
2. **The policy API** (mounted under the existing `settings/` namespace,
   `apps/core/urls/__init__.py`):
   - `GET /api/v1/{org_id}/settings/policies/` — `IsOrgMember`: the list envelope
     `{results: [{setting_key, setting_value, updated_at}], count}` (the P21 convention).
   - `PUT /api/v1/{org_id}/settings/policies/{key}/` — `IsOrgMember + CanManageOrg`:
     the per-key validator registry. `require_mfa_for_roles` → the typed serializer
     `{"roles": [str, ...]}` (non-empty strings, ≤ 50 chars each, ≤ 32 items; each name
     must exist in the org's catalogue — `Role.objects.filter(Q(org_id__isnull=True) |
     Q(org_id=org_id))`; duplicates rejected typed; unknown key → the typed 400
     `unknown_policy_key`; the happy 200 returns the stored row + the stamped-window
     count). The stamping runs on save when the list is non-empty; an empty list is the
     knob-OFF shape (accepted, no stamping).
3. **The login gate** (`auth_service.authenticate_user`, after the P139 passkey branch,
   before the breach screen — the factor-less fall-through):
   `if factorless and (bindings := org_policy_service.enforced_mfa_bindings(user.pk)):` →
   the deadline consult: active window → fall through (the countdown); NULL/past →
   `ValidationError(MFA_ENROLMENT_REQUIRED_MESSAGE, code="mfa_enrolment_required")`
   (rendered 401 by the login view's existing envelope; AFTER the password verdict — the
   no-oracle pin). A confirmed-TOTP or passkey user never reaches the consult (the P136/P139
   branches own them).
4. **The refresh gate** (`auth_service.refresh_access_token`, after the blacklist checks,
   before the successor mint): the same consult on `refresh["user_id"]` — active window →
   mint; NULL/past + bindings non-empty → the typed `mfa_enrolment_required` (the rotation
   refuses; the 401 shape rides the refresh view's existing ValidationError envelope).
5. **The seam gate** (`mfa_service.require_step_up`'s factor-less branch, after
   `_gate_privileged_enrolment`): the same consult + window check; past/NULL →
   `MfaEnrolmentRequired(details={scope, orgs: [{name, role}], enrolment, deadline?})`
   (the 403 class — the authenticated-actor doctrine). Within-window → the silent pass
   (the P150 seam semantics).
6. **The grant-seam gate** (`membership_service.change_member_role`, after the P139
   privileged gate, before the P154 email gate): if the org's knob lists the NEW role's
   name and the TARGET lacks a confirmed factor → `ValidationError(..., code=
   "mfa_required_for_role")` (the `privileged_mfa_required` copy class: the remedy in the
   message — enroll first, then the grant).
7. **The tests (RED first)** — `tests/security/test_mfa_policy_p157.py` (the gate fan-out;
   the P136/P139/P150 suite family) + `tests/integration/test_org_policy_settings_p157.py`
   (the surface):
   - Login (7): the factor-less listed-role refusal (NULL deadline); within-window pass;
     past-window refusal; the wrong-password oracle pin (the same user, a wrong password →
     `invalid_credentials`, never the enrolment code); the enrolled user unaffected (the
     P136 path); the passkey user unaffected (`webauthn_required`); the knob-off org
     unaffected.
   - Refresh (3): past-window refusal (the 401 envelope + the code); within-window mint;
     the knob-off org mint.
   - Seam (3): past-window `MfaEnrolmentRequired` 403 with the orgs/roles in `details`;
     within-window silent pass; the P150 precedence pin (a privileged+listed actor's
     refusal carries the P150 scope copy first).
   - Grant (4): the listed-role + factor-less refusal (`mfa_required_for_role`); the
     unlisted role passes; the enrolled target passes; the knob-off org passes.
   - Surface (8): GET lists the row (member-readable); PUT happy path (the stored row +
     the audit-row landing via the DB trigger); the unknown-key 400; the unknown-role 400;
     the duplicate-role 400; the CanManageOrg 403 on PUT; the GET 200 for a plain member;
     the empty-list knob-off shape.
   - Stamping (3): factor-less covered members get `now+14d`; an ACTIVE future deadline is
     kept (never weakened); the knob-off save stamps nothing.
   - **~28 backend tests.** The P136/P139/P150/P137/P149 suites must stay GREEN UNTOUCHED
     (the additive contract: their fixtures carry no knob rows — validated at write time).
8. **The web half**:
   - `src/hooks/use-policies.ts` — the policies list + the mfa-policy mutation (the
     `use-members` query-key convention; the toast on save).
   - The Settings page's **MfaPolicyCard** (`settings/components/mfa-policy-card.tsx`):
     the org's roles as checkboxes (the roles-list hook's data), the save → PUT, the
     stamped-window notice on the 200 (the coverage count), the typed-400 surfacing; the
     card renders for every member, the save button gated on `canManageOrg` (the
     MembersCard's own convention).
   - The login page: the `mfa_enrolment_required` branch — the terminal actionable notice
     (the `password_reset_required` copy class: the enrolment window story + the
     manager-rescue remedy).
   - The vitest suite: `mfa-policy-card.test.tsx` (~5: renders the roles, the toggle+save
     flow, the coverage notice, the 403/400 surfacing, the manager gate) + the login branch
     (2, extending `login-mfa-step.test.tsx`'s family) + the hook suite (~2) —
     **~9 web tests**.

## 2. Leg B — the reg-34 org-classification rider (the P156 register's #2; the SAME surface; DISCLOSURE-ONLY)

1. **The policy key**: `gst_org_classification` → `{"classification": "standard" |
   "regulation_34_business"}` (the typed validator rides Leg A's registry; the two-value
   vocabulary — the P11/M-5 ChoiceField convention; the description carries IRAS para 5.1's
   category list: banks, insurers, pawnbrokers, debt factors and the like).
2. **The consumed disclosure** (`apps/gst/serializers.py`'s `get_apportionment`): the
   workings block gains the additive `org_classification` field (the org's setting,
   `"standard"` when absent) and the `reg34_caveat` becomes LIVE: a regulation-34 business
   reads "This organisation is classified as a regulation 34 business — the regulation-33
   numerator treatment does not apply (IRAS para 5.1); override Box 7 through the REVIEWED
   box-override path."; the standard org keeps the P156 generic caveat (the classification
   is an org-managed fact, never a compute input — the P156 decision holds: the REVIEWED
   box-override path is the reg-34 remedy; the refusal-to-invent doctrine).
3. **The tests (RED first)** — `tests/integration/test_org_classification_policy_p157.py`
   (~6): the PUT validation (the happy path + the out-of-vocabulary 400); the GET lists both
   rows; the serializer's standard default (no row); the regulation-34 live notice + the
   `org_classification` field; the apportionment card's payload contract (the additive-key
   pin); the unknown-key non-interference (Leg A's registry pin).
4. **The web half**: the apportionment card renders the classification note row when
   `org_classification === "regulation_34_business"` (a quiet line on the P156 card — the
   provisional-note pattern; ~2 vitest) + the MfaPolicyCard-adjacent **classification
   control**: the simplest honest surface is the SAME policy surface (a second card or a
   select within a small "GST classification" card — the settings page gains
   `gst-classification-card.tsx`, ~2 vitest). **~4 web tests.**

## 3. Forward (registered, not executed)

1. **L-04** — the quarterly anchor consistency. **L-07/L-08** — the RC direct-attribution
   seam; the debit-note sign (the IRAS-form check first).
2. **I-02** — the docs index + the pre-P100 archive. **L-10/I-01** — the ATOMIC_REQUESTS
   documentation rule; the metric reconciliation.
3. The turnover monitor's prospective refinement (the operator-declared projections — a
   design call).
4. The policy surface's future keys ride Leg A's registry (the P156 register's own design:
   the reg-34 setting is the first rider; any later org-level knob is a validator + a
   consumer).

## 4. The verification matrix (the sprint's standing gate)

pytest green (2765 + ~28 Leg A + ~6 Leg B ≈ **~2799**) · vitest green (1057 + ~13 ≈ **~1070**) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (**701, never grown** — the line-shift trap: the normalized-class diff is the truth; the new service/views typed at the source) · e2e:full **86/86** (no e2e churn — the login-refusal copy class needs no new journey; the runner re-proves the family) · rls_smoke 13/13 (the dev-parity password — NEVER rotate in the sandbox) · the corpus gate 4/4 (the manifest + badge — computed by Python, the bump script per the P155 ordering lessons) · mobile-nav **17/17** (verdict **#116**) · translate PASS · env sweep zero drift (no new env keys this sprint) · the vitest + playwright configs re-verified against the suite layout (the new suites ride the standing include patterns) · the Docker batch: NO schema rung — the four backend-Docker files re-verified (the p110 ON_ERROR_STOP gate + the p141 census-coherence gate re-prove the cluster; any genuine drift fixed in-place) · the screenshots (session 324: the canonical 8 + the sprint's own surface — the MFA policy card with the stamped-window notice, a real PUT over a real substrate) · the API guide **3.90.0** (the policy pair + the `mfa_enrolment_required` / `mfa_required_for_role` refusals + the rescue runbook) + the P157 addendum · both posters · the CHANGELOG 3.90.0 · the DEPLOYMENT §16 P157 row (NO §13 ladder note — no rung) · the sandbox skill's §8 counts + the §8a lessons entry · `docs/session_324.md` + the worklog entry.
