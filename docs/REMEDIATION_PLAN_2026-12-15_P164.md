# REMEDIATION PLAN — P164 (2026-12-15, session 337)
## The serializers typing slice — invoicing (7) · journal (6) · gst (4) · organisation (5) = 22 normalized / 85 raw — the typing-sprint family's third rung

| Item | Value |
|---|---|
| Input | The P163 plan's §7 forward register (row 1: "the serializers slice (invoicing 7 · journal 6 + the tail)" — the next typing rung) + the session-337 record (the owner's saved P163 log at `25a17fcf`, pushed and verified). No new owner file this pull; the poster ask resolves to a P163-alignment check (the poster is already P162-stamped and was fully verified last cycle — the standing ask's iterative update) |
| Base | `a5f1f605` (the owner's session-337 commit over the pushed `25a17fcf`) |
| Doctrine | The P162/P163 typing doctrine, unchanged: an annotation is a claim about EXISTING code, never a behavior change — the 2931-test suite is the proof, and it polices the sprint live (the P120 counter + the P159 atomic-commit lint were last cycle's catches). All fixes at the source, never `# type: ignore`; the honest guard over the fabricated sentinel; the assert-narrow convention where a typed raise would trip the P159 lint. The ratchet's own rule: shrink-only, re-pin AFTER via the script's `--update-baseline`. `skills/` excluded. NO schema rung: **v1.2.44 HOLDS, the census stays 39/129/34** |
| Standing gate at base | pytest **2931** (re-verified this session, first-run clean) · vitest **1075/1075** (138 files) · tsc 0 · eslint 0 · ruff 0 (both gates) · mypy ratchet **raw 440 / normalized 327** (the P163 bases) · mobile-nav **17/17 (verdict #128: NO TailwindCSS v4 bug)** · e2e:full 86/86 (the P163 record) · rls_smoke 13/13 (the P163 record) |

---

## 0. The slice's honest scope (measured at `a5f1f605`)

The four files' 22 normalized classes (85 raw): the dominant family is the
**generic-Serializer parameters** — 25 `Serializer` + 19 `ModelSerializer`
type-args (44 raw). The stubs' shape verified live at planning time:
`djangorestframework-stubs` 3.16.8 sees `Serializer[_IN]` /
`ModelSerializer[_MT]` — the single instance-type parameter — and the
codebase's OWN convention already exists (core/serializers/auth.py's
`Serializer[dict[str, Any]]` classes + organisation.py's
`ModelSerializer[UserOrganisation]`). The tail: 16 no-untyped-defs
(the `validate()` methods + `_masked_or_true` + `ensure_uen_available`
+ the create/update signatures), 9 dict type-args, the 5-site
`_masked_or_true` untyped-call chain (its def typed kills all five),
the `mask_email`/`mask_phone` str|None seams, 2 DecimalField default
arg-types, a date-vs-str return, a None-vs-dict return.

## 1. Leg A — apps/invoicing/serializers.py (7 normalized)

The type-arg pass first (the mechanical family, the established
convention): every `ModelSerializer` subclass gets its model, every
plain `Serializer` gets `dict[str, Any]` (the attrs shape DRF passes).
Then `_masked_or_true(value: str | None, context: dict[str, Any]) -> str | None`
— its def typing kills the 5-site no-untyped-call chain + the
no-any-return family in one move (the P102/M-03 read rule: masked
unless `pii_visible`). The `validate(self, attrs)` defs get
`attrs: dict[str, Any]` (the DRF contract). The status_history list
type-arg.

## 2. Leg B — apps/journal/serializers.py (6)

The same two families: the six class heads (JournalLine/Entry List,
Detail, Create, Reversal) + the validate defs. The line serializers'
Decimal fields are the money contract — annotations only, zero
arithmetic change.

## 3. Leg C — apps/gst/serializers.py (4)

The class heads + the returns. The box-value serializers speak the
_declaration_value contract (the exact 4dp string — P153) — the
annotations must not widen it.

## 4. Leg D — apps/core/serializers/organisation.py (5)

`ensure_uen_available(uen: str, exclude_org: Organisation | None = None)`
— its def typing kills the no-untyped-call; the MembershipSerializer
family's remaining type-args; the 2 DecimalField default arg-types
(the `default=Decimal("0.00")` claim, not an int).

## 5. The ratchet re-pin + the register

After the legs: the full raw + normalized counts re-measured; the
`scripts/.mypy_baseline` re-pin at the raw count via the script's own
`--update-baseline` (after, never before); the skill §8 line carries
both bases with the P164 note.

## 6. Forward (registered, not executed)

1. **core/views/auth.py 14** — the biggest single file; its own sprint
   (the MFA/auth surface — highest blast radius).
2. **The core/views tail** (pdpa 5 · organisations 4) — the views rung
   after the auth sprint.
3. **The test-file remainder** (peppol test_ap_adapter 9 · payment
   truth 6 · dashboard tdd 5 · the lxml-importing test family) — typing
   them changes no production surface, deferred by design.
4. **The standing product decisions** (the OVR catalogue + myTax ADR
   rows — unchanged).

## 7. The verification matrix (the sprint's standing gate)

pytest **2931 unchanged** · vitest **1075/1075 unchanged** · tsc 0 ·
eslint 0 · ruff 0 both gates · mypy raw + normalized **re-pinned at the
measured counts** · e2e:full **86/86** · rls_smoke 13/13 · translate
PASS · env sweep zero drift · mobile-nav 17/17 (verdict #129) · the
corpus gate 8/8 (the manifest + badge **4092 unchanged** — the typing
slice adds zero tests by design) · the Docker batch gates PASS · the
fresh-load honest (NO schema rung — v1.2.44 HOLDS, the census
39/129/34).
