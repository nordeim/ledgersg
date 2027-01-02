# MFAA-05 — the renewable factor-less enrolment window: the triage baseline

> **Status:** TRIAGED — the register's named "first to triage" row (the 2026-12-30_2 / 2027-01-02_1 MFA audit, Low severity, "the auditor's most important"). Every seam below was **verified at HEAD `9966b2e8`** this wave (P348, session 701). No behavior changed; this document is the owner's decision baseline.
> **The report's claim:** "the 14-day `mfa_enrolment_deadline` grace window … is renewed whenever an org manager re-saves the MFA policy, so two factor-less managers can keep re-issuing each other's grace indefinitely; `REQUIRE_FILING_MFA=True` gates only filing, F7 amend and GST payment — payments, exports, role grants, org deactivation, GST registration, bank details and coverage corrections stay reachable to a factor-less privileged actor inside the window."

## 1. The mechanics (verified)

| Seam | Site | The verified behaviour |
|---|---|---|
| The login/refresh gate | `apps/core/services/org_policy_service.py::gate_login_enrolment` | A factor-less actor holding a knob-listed role in a knob-on org is refused with the typed `mfa_enrolment_required` — **unless the 14-day window is active**. The refusal's own copy names the rescue: *"past it, ask your organisation manager to re-save the MFA policy to re-issue the window."* |
| The seam gate | `org_policy_service.py::gate_seam_enrolment` (`require_step_up`'s factor-less branch) | Same rule at every step-up seam: within-window the seam passes silently; past-window the typed 403 `mfa_enrolment_required` with the enforcing orgs/roles and the remedy. |
| The rescue stamp | `org_policy_service.py::stamp_enrolment_windows` | A policy save re-stamps a **fresh 14-day** window on every accepted factor-less listed member whose deadline is NULL or **past**. An **ACTIVE** window is never moved — the never-weaken rule, test-pinned at `tests/core/../security/test_mfa_policy_p157.py::test_an_active_window_is_never_moved`. |
| The save gate | `apps/core/views/organisations.py` (the policies PUT, the P336/A2 step-up family) | A factor-**holding** actor needs an `org_policy` step-up window; a factor-**less** actor rides the P150 countdown — within-window the save passes, **past-window it is refused** (the seam gate above). |
| The grant guard | `org_policy_service.py::grant_refusal_if_listed_and_factorless` | Granting a listed role to a factor-less member is refused outright ("the member enrolls FIRST … No deadlock") — so every **new** listed member is already enrolled. The only factor-less listed members are the **grandfathers** from when the policy was first armed (or a role was added to the list). |
| The first arming | `apps/core/services/organisation_service.py:462-464` | Org creation arms a 14-day window for the factor-less creator when the org carries the MFA knob. |

## 2. The residual risk, precisely

**A sole factor-less manager cannot self-renew.** Their own active window is never moved by their own re-save (the never-weaken rule), and once it expires they can no longer save the policy at all (the past-window save refusal). The lockout bites.

**The loop needs two.** Managers A and B, both factor-less, both listed, with **staggered** windows: B (in-window) re-saves → A's *past* deadline is re-stamped fresh (B's own active window keeps its earlier date). Later A rescues B the same way. Alternating forever, neither ever enrolls — the report's "indefinitely" is real, but its preconditions are: ≥2 factor-less listed managers in the same org whose windows never overlap in expiry. A single-manager org — the common SMB shape — is not exposed.

**The blast radius inside the window.** `REQUIRE_FILING_MFA` (the production default) step-up-gates only the filing trio: `file_return`, the F7 amend and the GST payment seam. Within the grace window a factor-less privileged actor can still: receive/make payments, export data, grant unlisted roles, deactivate the org, change GST registration and bank details, and correct coverage. All of these are audit-logged and permission-gated — but none is step-up-gated.

## 3. The remediation options (the owner's ruling)

| Option | Mechanics | Kills the loop? | Tradeoff |
|---|---|---|---|
| **(a) Anchor the stamp to first-arming only** | `stamp_enrolment_windows` re-stamps only NULL deadlines — a PAST deadline is never re-issued | Yes — completely | The documented rescue dies: a legitimately-locked-out member (holiday, hospital) needs an **operator** unlock (`mfa_unlock_totp_device` exists for the device lane; a deadline-reset command would be the new remedy). The login refusal's copy must change. The strongest option for posture, the worst for the single-manager lockout story. |
| **(b) Require a factor on the re-scuer** | The policy save by a factor-**less** actor does not re-stamp OTHERS' past windows (the response's `stamped_enrolment_windows` reads 0) | Yes — the two-manager alternation dies (neither holds a factor) | The rescue survives for orgs with at least one factor-holding manager — the natural recovery path. A factor-less-only org loses the rescue (falls back to (a)'s operator remedy). The smallest change that closes the audit's exact loop. |
| **(c) Widen the step-up scope** | Keep the window mechanics; add the payments/export/bank-details seams to `REQUIRE_FILING_MFA`'s gated set | No — the loop survives, but its value collapses (a renewed window no longer buys the ungated actions) | A real UX weight for every factor-holding manager on every payment; the audit's blast-radius row closes without touching the rescue. Composable with (a) or (b). |

**The recommendation (this triage's):** **(b)** — it closes the reported loop with the smallest behavioral delta, keeps the rescue where a factor-holding manager exists, and composes with (c) later if the owner wants the blast radius narrowed. Any of the three is a policy decision, not a defect repair — hence this baseline, not a patch.

## 4. What is NOT at issue (verified sound)

- The never-weaken rule (an active window is never extended) — pinned.
- The grant guard (new listed members enroll first) — no deadlock.
- The past-window save refusal — the sole-manager lockout bites.
- MFAA-06/07 (the `is_active` re-check, the MFA-table CHECK constraints) — separate register rows, not triaged here.
