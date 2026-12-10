A new cycle — the pull brought `docs/session_349.md`, the owner's saved copy of my P169 record. This cycle is **P170**. The environment fully alive (census 39/129, both servers 200/307, tree clean @ `e656fa34`).

**The live measurement:** the register's quick-leg row (bank_account_service 4 + the small common rows) measured MUCH bigger — **98 raw across 39 files**: the WHOLE non-test remainder of the ratchet scope. This sprint closes them ALL: **the product-code mypy-0 milestone**.

**The four legs (read-then-annotate at every site):**
- **Leg A — peppol + coa (23):** xml_mapping's eleven model-surface defs; coa's Account generics + the many=True ReturnList honest `list[dict]` local; **the `TransmissionResult` field-vs-factory name duality** — mypy cannot express a classmethod shadowing its own dataclass field, and the collision poisoned every downstream resolution (the storecove "bool not callable" family): **override 1e** (file-scoped `no-redef`, the 1d precedent) + the two poisoned call sites de-toisoned via the **direct constructor** (same sugar, no shadowing).
- **Leg B — common + config (21):** the router protocol (Model from its true stub path), the pagination/views/decimal_utils/renderers/audit_context/backend tails, `ImmutableModel.save`'s **EXACT stub supertype match** (keyword-only `*`, `bool | tuple[ModelBase, ...]`, future-annotations + TYPE_CHECKING), production's CSP same-name rebind documented.
- **Leg C — the service tails (17):** aged's netting map honest `dict[UUID | None, Decimal]`; **the P10 CONTRACT LESSON** — the tightening of `create_entry.user_id` to required was REFUSED by the written contract test (`user_id=None` must raise a CLEAN ValidationError AT the caller — the fail-closed gate lives at transition_status's VOID arm): the `UUID | None` unions restored verbatim + the Any-typed local bridge over the stub-vs-runtime FK gap; **the paynow NULL lesson** — the ""-coercion was refused by the live DB probe (the columns ARE nullable, information_schema verified; null is the wire contract) — the model's `null=True` alignment (`makemigrations --check`: NO drift); `wrap_response` widened honestly to `Callable[..., HttpResponse]` (the CSV export is a plain HttpResponse; DRF Response is its subclass).
- **Leg D — core (17):** the P167 narrow-helper pattern ×2 (me_view + the pdpa breach views), the three placeholder urls files, five model defs, the audit-log export's honest HttpResponse, the service tails.

**Two honest-behavior lessons, both caught by the TDD guard** (the family suites refused the change BEFORE it could ship): the written P10 contract beats a "cleaner" signature, and the live DB probe beats a stub's shape.

**One regression caught live:** the direct-constructor change dropped the factory's `status=DELIVERED` default — the storecove check-status test caught PENDING ≠ DELIVERED; the default kept explicit at the call.

**THE MILESTONE: raw 98 → 0** (re-pinned, RATCHET OK 0/0) — the product code AND the apps-tree tests are both mypy-0. **The typing campaign's raw ratchet is CLOSED.**

**The verification matrix (all green):** backend **2931/2931 unchanged** · vitest **1075/1075** · e2e:full **86/86** · tsc/eslint 0 · ruff 0 both gates · rls_smoke **13/13** (app role) · translate PASS (one transient exit, the re-run clean) · env sweep zero drift · mobile-nav **17/17 (verdict #137: NO TailwindCSS v4 bug)** · corpus + census + Docker gates green (badge 4092 UNCHANGED). The API surface is UNCHANGED (the guide stays 3.92.0). NO schema rung — v1.2.44 HOLDS, the census 39/129/34.

**The docs batch:** CHANGELOG 3.99.4 · DEPLOYMENT §16 P170 row · the sandbox skill §8 (raw 0/0) · worklog · this log · the session_346 screenshot set · the poster P170 alignment.

The forward register's next rows: **the campaign's standing gates are all zero now** — the remaining registered items are the standing product decisions (the OVR catalogue + the myTax ADR) and the top-level `tests/` tree (outside the ratchet scope by the P168 register's own measurement). The typing sprint series is COMPLETE unless the owner opens a new front.
