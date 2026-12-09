# REMEDIATION PLAN — P151 (2026-12-09, session 312)
## H-02 + M-02 — the structured filing declaration + the filing checklist UI (schema rung v1.2.40)

| Item | Value |
|---|---|
| Input | The P150 plan's §3 forward register (the #1 lane) + audit report 2; this session's fresh source validation below |
| Base | `e476c358` (the user's session-311 record; P150 landed at `402e71c0`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking |
| Standing gate at base | pytest **2642** · vitest **1013/1013** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (684/823) · e2e:full **86/86** · rls_smoke 13/13 · mobile-nav 17/17 (verdict #110: no TailwindCSS v4 bug) · translate PASS · the corpus gate 4/4 (manifest 2642/1013/86, badge 3741) |

---

## 0. The validation ledger (this session's source-verified status)

| ID | Sev | Status | The evidence (re-read at `e476c358`) |
|---|---|---|---|
| **H-02** — No IRAS myTax submission integration; filing is record-then-transcribe | High | **OPEN — this sprint (Leg A)** | The short-term fix is the structured declaration: *"JSONB: boxes filed, filer, timestamp, myTax confirmation, hash of the computed snapshot"* — the cryptographic proof of what was submitted vs what the subledger computed (disputes resolve to receipts, not screenshots). The seam: `file_return` (`return_service.py:445-741`) already snapshots the computed boxes BEFORE the overrides (`computed_snapshot`, :616-619), then persists the override trail as a formatted STRING into `notes` (:718-721) with `iras_confirmation` a free operator string. **The design (rung v1.2.40, COLUMN-ONLY): `core.gst_return.filing_declaration JSONB NULL` — written once at the FILED transition: `{filer, filed_at, boxes (all 21 as filed), computed_snapshot (all 21 pre-override), snapshot_sha256 (SHA-256 of the canonical computed-snapshot JSON — sorted keys, 2dp strings), overrides ([{box, computed, filed, reason, filer, at}] — M-02's own shape), filing_reference (the myTax confirmation), amendments ([])}`. The notes line is RETAINED (the human-readable display, per M-02's own wording); the declaration is the query/hash surface.** |
| **M-02** — Override and amendment evidence lives in free-text `notes` | Med | **OPEN — this sprint (Leg A)** | The audit's fix: *"a JSONB evidence column capturing `{box, computed, filed, reason, filer, at}`; retain the human-readable notes line"* + the amendment trail. The declaration's `overrides` array carries the filing deltas; **`amend_return` (:743-781) appends a structured entry `{reason, filer, at, previous_status}` to `declaration.amendments`** (the current seam: a timestamped string append to notes, with the docstring's own "a dedicated column requires a versioned schema change; see the deferred debt register" — this rung retires that debt entry). |
| **The filing checklist UI** — the H-02 phase-3 | Info | **OPEN — this sprint (Leg B)** | The P145 filing-confirm dialog (`reports-client.tsx:685-760`) already discloses the myTax boundary + the optional acknowledgement input. **The design: the dialog gains the checklist panel — (1) the transcribe step (the myTax boundary, already present), (2) the confirmation step (the acknowledgement input — the label sharpened to the declaration's own field), (3) the receipt step (the disclosure: after filing, the return's detail carries the computed-snapshot hash — the tamper-evidence the operator can verify against myTax). The F5BoxesPanel/detail surface shows the hash + the declaration's blocks.** |
| H-01 residual — the enrolled privileged actors' step-up | High | **CLOSED (P150)** | The enrolment gate landed (the typed 403 + the 14-day grandfather); the live proof happened mid-session. |
| H-03 (DNC parity CI) · M-04 (F7 assist) · M-05 (parity CI) · M-06 (the corpus gauge) | Med | **FORWARD (§3)** | The CI-shaped pair + the two feature rows — unchanged from the P150 register. |

---

## 1. Leg A — the structured filing declaration (schema rung v1.2.40, the JSONB column)

1. **The schema:** `core.gst_return` gains `filing_declaration JSONB NULL` — column-only (the census UNCHANGED at 39/129/34); the rung section + the changelog row + the header 1.2.39 → 1.2.40; NO seed (the column starts NULL — every pre-v1.2.40 FILED return keeps NULL, honestly: no declaration exists for it; new filings write it).
2. **The model:** `filing_declaration = models.JSONField(null=True)` on `GSTReturn`.
3. **The write (file_return):** after the FILED stamps, build the declaration: all 21 boxes as filed (the FILING_BOX_FIELDS order), the computed snapshot (all 21 as they stood pre-override — capture BEFORE the setattr loop), the canonical-hash (SHA-256 over `json.dumps(snapshot, sort_keys=True)`), the overrides array (the deltas + the reason + the filer + the timestamp), `filing_reference`, `amendments: []`. The notes line is RETAINED unchanged.
4. **The write (amend_return):** append `{reason, filer, at, previous_status: "FILED"}` to `declaration.amendments` (the declaration must exist — the pre-rung rows keep NULL; a NULL-declaration amendment falls back to the notes-only trail, disclosed).
5. **The read:** the detail serializer surfaces `filing_declaration` (read-only); the list stays lean.
6. **The tests (RED first):** (1) a plain filing writes the declaration (the boxes, the filer, the timestamp, the hash); (2) the snapshot hash is verifiable (recompute from the declaration's own snapshot → the same SHA-256); (3) an override filing carries the overrides array (the M-02 shape: box/computed/filed/reason/filer/at); (4) the amendments append (amend after file → the entry); (5) a pre-rung row (NULL declaration) amends without a crash (the fallback); (6) the detail serializer surfaces it; (7) the rung pins (the column + the header + the ladder row + the census unchanged).

## 2. Leg B — the filing checklist UI (the H-02 phase-3)

1. **The dialog:** the P145 filing-confirm dialog gains the three-step checklist (transcribe → confirm → the receipt disclosure) — the myTax acknowledgement input's label tied to the declaration's own field; a post-filing disclosure line ("the filed record now carries the computed-snapshot hash — the tamper evidence").
2. **The detail:** the F5BoxesPanel (or the row's expanded panel) shows the declaration's hash + the myTax confirmation when a FILED return's declaration exists.
3. **The tests:** a vitest suite (the checklist renders, the steps, the hash disclosure) + the existing e2e payment flow's fixture already files → the declaration lands (no e2e change needed unless the panel's render is asserted; extend the flow with a light assertion if cheap).

## 3. Forward (registered, not executed)

1. **H-03** (DNC parity CI) · **M-04** (F7 assist) · **M-05** (parity CI) · **M-06** (the corpus gauge).
2. The myTax integration ADR (the H-02 medium-term evaluation).
3. M-03 — the email-verification gate on invitation claims (the audit's "Reasoned" row).

## 4. The verification matrix (the sprint's standing gate)

pytest green (2642 + ~7 the Leg A suite ≈ **2649**) · vitest green (1013 + 2-3 the Leg B suite ≈ **1015-1016**) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK · the corpus gate 4/4 (the manifest + badge surfaces) · e2e:full **86/86** (the P150 flow's fixture now writes a declaration — a light assertion extension if cheap) · rls_smoke 13/13 · the mobile-nav 17/17 + translate probes · the screenshots (session 312: the canonical 8 at **1600-1607** + the sprint's own surface **1608** the filing checklist dialog) · the API guide **3.84.0** (the declaration's consumer-visible shape: the detail's `filing_declaration` block + the hash verification recipe) · both posters · `docs/session_312.md` + the worklog entry.
