# Session 273 / P130 — the PDPA hard-erase payments pre-check + the tax-point filed-period typed warning + the rate-limit proxy fail-closed

Continuing the standing sprint — **session 273 / P130**, executing the
P129 forward register's first two legs + the audit-2 rider (TDD
RED-first). The workspace survived the recycle (the servers were
already up); all baselines were reproduced before any change (pytest
2112 · vitest 930 · tsc 0 · eslint 0/0 · mobile-nav 17/17 — the 86th
verdict · mypy 684≤823 · env sweep zero drift).

**F-04 (audit 1, Medium)** — the PDPA hard-erase payments pre-check:
the unallocated-deposit row (a payment referencing the contact with no
documents, no allocations) reproduced the audit's exact evidence live —
Django's `RestrictedError` from `contact.delete()` surfacing as the
opaque **500**. The GREEN: the `Payment.objects.filter(contact=…)`
pre-check in `_hard_delete`, after the two document gates and before
the atomic delete — the typed **409** with `blocked_reason="payments"`
+ `payment_count` + `payment_dates` + the same "5 years after the
year of transaction" derivation from the earliest payment (payments
are financial records). The view carries the payment payload (the DPO
sees exactly the blockers — fail-CLEAN). The stale "journal entries
SET_NULL" comment corrected to the actual semantics (the entries
survive with a plain `source_id` UUID — no FK, the immutability
doctrine's own design). +5 backend tests.

**F-01 (audit 1, Medium)** — the tax-point filed-period typed
warning: the allocate response now carries the additive `warnings`
array when the earlier-of rule moves a document's tax point into an
already-FILED/AMENDED return's period (`tax_point_crosses_filed_return`
+ the document + the moved-to date + the filed period; a no-warning
envelope is byte-identical); an `audit.event_log` row lands on the
whitelisted live payment entity (`TAX_POINT_MOVE_INTO_FILED_PERIOD` —
invoicing.document is not an emission-whitelisted table, and this leg
is app-level: NO schema change); the web `useAllocatePayment` fires
the warning toast per entry (the payment-UI surface the audit asked
for). The move itself is NEVER blocked (the P108 doctrine pinned).
+7 backend tests + 2 vitest.

**M-04 (audit 2, Medium)** — the rate-limit proxy fail-closed: the
new `TRUSTED_PROXIES` setting + the per-request trust gate in the
rightmost-XFF resolver (the chain is honoured ONLY when the request's
REMOTE_ADDR is in the list; anything else — or an empty list — keys
on its own REMOTE_ADDR; a spoofed chain is ignored) + the production
boot check refusing `RATELIMIT_IP_META_KEY` with an empty list (the
SECRET_KEY fail-fast precedent's form). The knob is templated in
`apps/backend/.env.example` (the env sweep's own contract); the P101
resolver tests updated to the gated contract. +10 backend tests.

**The Docker-stack review round:** the four deployment files
re-reviewed against the P93–P129 posture — intact (the P128 colour
codes byte-verified; 58/58 static gates; no new defect).

**The verification matrix (all green):** backend **2134 ×2** · vitest
**932/932** · tsc 0 · eslint 0/0 · ruff 0 · mypy ratchet **682≤823 —
SHRUNK from 684** (the typed `RetentionFloorBlockedError` retired the
untyped-call class at the source) · e2e:full **81/81 ×2** · rls_smoke
**13/13 as `ledgersg_app`** · corpus gate green (badge **3147**) ·
the Docker static gates 58/58 · the doc-truth gates green (re-run
after the doc batch) · env sweep zero drift (the ONE deliberate new
key: `TRUSTED_PROXIES`) · mobile-nav **17/17 — the EIGHTY-SIXTH
consecutive verdict: NO TailwindCSS v4 bug** (re-proven post-change)
· screenshots **1288-1295 — all DOM-truths OK**.

**The docs batch:** the P130 plan · CHANGELOG · the manifest + the
corpus surfaces (incl. the README Frontend Unit row's stale 924 cell
re-bumped to 932) · the AGENTS/CLAUDE heads (CLAUDE 2.127.0) ·
DEPLOYMENT (the P130 revision preamble + the reverse-proxy section's
`TRUSTED_PROXIES` requirement) · the API guide 3.64.0 (the erase
409's payments reason + the allocate response's warnings key) · both
posters (2134/932/3147, 119 remediation sprints) · the Docker
review-round note in README/AGENTS/CLAUDE · the worklog + the
session_273 log.

**The forward register (P131 candidates):** audit 1's F-06 (the
historical rate bands, schema v1.2.27) · audit 2's M-03 (the
period-lock override audit/alert seam) · M-01's ladder · M-06 · M-07 ·
M-02 · F-01's option (2) — the stronger blocking semantics · F-05 ·
F-08 · F-09 · I-01's remainder · I-03 · the dev host-split cookie
alignment · H-01's live half (the sandbox DELIVERED receipt — needs a
daemon/network-equipped host) · the long-term H-02 MFA register · the
live Docker build proof · IRAS API filing.
