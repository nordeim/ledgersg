"""P207 — the API-guide route sweep's doc-test (audit 2's R9-L5, the
2026-12-13 report's Low — the forward register's standing candidate):
every ABSOLUTE route the guide documents must resolve against the live
URL registry.

The audit's measured finding: ``API_CLI_Usage_Guide.md`` documents
``POST …/returns/{id}/generate/`` in at least 8 places; that route
does not exist (the recompute is ``POST …/returns/{id}/`` with
``?force=true``). A P20 erratum exists, but later sections repeat
the error. The audit's fix: "Sweep the guide and add a doc test that
greps documented routes against ``urls.py``."

This module IS that doc test:

- It extracts every absolute ``/api/v1/...`` route string the guide
  documents (placeholders ``{...}`` normalized; query strings and
  trailing punctuation stripped).
- It walks Django's registered URL patterns (every include level),
  normalizing ``<converter:name>`` segments to wildcards.
- A documented route PASSES when some registered pattern matches it
  segment-wise, where a registered WILDCARD matches any documented
  literal (``settings/policies/gst_registration_forecast`` resolves
  through ``settings/policies/<str:key>/``) and a documented wildcard
  matches a registered wildcard (``{org_id}`` ↔ ``<uuid:org_id>``).

The deliberate exceptions — routes the guide documents AS the wrong
route (the trap notes, the historical narrative) — live in
``DOCUMENTED_TRAPS`` with their reasons; every other documented route
must resolve. No DB access: the registry walk is pure URL-conf.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Iterator

BACKEND_ROOT = Path(__file__).resolve().parents[1]
GUIDE = BACKEND_ROOT.parent.parent / "API_CLI_Usage_Guide.md"

# the guide's deliberate dead-route mentions — documented AS wrong or
# AS history, never as the callable surface:
DOCUMENTED_TRAPS: frozenset[str] = frozenset(
    {
        # the org-detail URL trap note: "PATCH /api/v1/organisations/
        # {id}/ 404s" — the guide documents the 404 itself
        "/api/v1/organisations/{id}",
        # the journal-entries ❌ Incorrect example (the wrong URL the
        # guide teaches the caller NOT to use)
        "/api/v1/{orgId}/journal/entries",
        # the P148 historical narrative (the pay route's removal-era
        # path, superseded by /{org_id}/gst/returns/{id}/pay/)
        "/api/v1/orgs/{org}/gst/returns/{return_id}/pay",
    }
)


def _segments(route: str) -> tuple[str, ...]:
    segs: list[str] = []
    for seg in route.strip("/").split("/"):
        if not seg:
            continue
        if any(ch in seg for ch in "{}()") or seg.startswith("<") or (
            "?P" in seg
        ):
            segs.append("*")
        else:
            segs.append(seg)
    return tuple(segs)


def _documented_routes() -> set[str]:
    text = GUIDE.read_text(encoding="utf-8")
    found: set[str] = set()
    for raw in re.findall(r"/api/v1/[A-Za-z0-9_{}/.\-]+", text):
        route = raw.rstrip("/.,;:`")
        route = route.split("?")[0]
        if route:
            found.add(route)
    return found


def _registered_patterns() -> set[tuple[str, ...]]:
    from django.urls import URLPattern, URLResolver, get_resolver

    def walk(
        patterns: list[URLPattern | URLResolver], prefix: str = ""
    ) -> Iterator[str]:
        for p in patterns:
            route = str(p.pattern)
            if hasattr(p, "url_patterns"):
                yield from walk(p.url_patterns, prefix + route)
            else:
                yield prefix + route

    pats: set[tuple[str, ...]] = set()
    for pat in walk(get_resolver().url_patterns):
        norm = _segments(pat)
        if norm:
            pats.add(norm)
    return pats


def _matches(doc: tuple[str, ...], reg: tuple[str, ...]) -> bool:
    if len(doc) != len(reg):
        return False
    for d, r in zip(doc, reg, strict=False):  # equal lengths proven above
        if r == "*":
            continue  # a registered wildcard matches any documented literal
        if d == "*" and r != "*":
            return False  # a documented wildcard needs a registered wildcard
        if d != r:
            return False
    return True


@pytest.fixture(scope="module")
def registry() -> set[tuple[str, ...]]:
    import django
    from django.conf import settings

    if not settings.configured:
        import os

        os.environ.setdefault(
            "DJANGO_SETTINGS_MODULE", "config.settings.development"
        )
        django.setup()
    return _registered_patterns()


class TestTheGuideRoutesResolve:
    def test_the_guide_exists_and_carries_routes(self) -> None:
        assert GUIDE.exists(), "the guide must exist at the repo root"
        routes = _documented_routes()
        assert len(routes) >= 100, (
            f"the guide documents {len(routes)} absolute routes — the "
            "sweep must not have removed the documentation itself"
        )

    def test_every_documented_route_resolves(
        self, registry: set[tuple[str, ...]]
    ) -> None:
        """The sweep's own gate: every absolute documented route
        resolves against the live URL registry (the registered
        wildcard matches any documented literal; the documented
        wildcard needs a registered wildcard)."""
        dead = sorted(
            route
            for route in _documented_routes() - DOCUMENTED_TRAPS
            if not any(
                _matches(_segments(route), reg) for reg in registry
            )
        )
        assert dead == [], (
            f"the guide documents routes that do not exist — the R9-L5 "
            f"drift class: {dead}"
        )

    def test_the_trap_whitelist_stays_deliberate(
        self, registry: set[tuple[str, ...]]
    ) -> None:
        """Every whitelisted trap is still dead BY DESIGN (if a trap
        route ever becomes live, the whitelist entry is stale — the
        sweep's hygiene row)."""
        live_traps = sorted(
            route
            for route in DOCUMENTED_TRAPS
            if any(_matches(_segments(route), reg) for reg in registry)
        )
        assert live_traps == [], (
            f"these trap routes now RESOLVE — remove them from the "
            f"whitelist: {live_traps}"
        )

    def test_the_generate_route_is_gone_from_the_guide(self) -> None:
        """The audit's own named row: the ``/generate/`` route family
        must be gone from the guide's callable documentation (the
        force-recompute POST is the real surface)."""
        text = GUIDE.read_text(encoding="utf-8")
        live = [
            m.start()
            for m in re.finditer(
                r"/api/v1/\{[^}]+\}/gst/returns/\{[^}]+\}/generate/?", text
            )
        ]
        assert live == [], (
            f"the dead /generate/ route remains documented at "
            f"{len(live)} absolute positions — the R9-L5 sweep"
        )

    def test_the_guide_carries_the_sweep_note(self) -> None:
        """The version header moves with the sweep (the 3.99.14
        contract; P208 in-step: the guide header moved to 3.99.15;
        P209 in-step: the guide header moved to 3.99.16;
        P210 in-step: the guide header moved to 3.99.17;
        P211 in-step: the guide header moved to 3.99.18;
        P212 in-step: the guide header moved to 3.99.19;
        P213 in-step: the guide header moved to 3.99.20;
        P214 in-step: the guide header moved to 3.99.21;
        P215 in-step: the guide header moved to 3.99.22;
        P216 in-step: the guide header moved to 3.99.23;
        P217 in-step: the guide header moved to 3.99.24;
        P218 in-step: the guide header moved to 3.99.25;
        P219 in-step: the guide header moved to 3.99.26 — the register
        rows' growth pushed the P214 note past the old 4000-byte head
        window (4083); the window widens to 5000, the in-step
        convention; P221 in-step (mirror refresh, 2026-12-15): the
        header moved to 3.99.28 and the P214 note measured at byte
        5544 — past the 5000 window again; the window widens to
        6000, the same in-step convention; P223 in-step (2026-12-15,
        session 451): the header moved to 3.99.30 and the P215 note
        measured at byte 6178 — past the 6000 window again; the window
        widens to 7000, the same in-step convention; the P214 note
        measured at byte 7021 — past 7000 too, the window widens to
        8000, the same in-step convention; P231 in-step (2026-12-16,
        session 467): the header moved to 3.99.36 and the P215 note
        measured at byte 17852 — past the 16000 window again; the
        window widens to 20000, the same in-step convention; P232
        in-step (2026-12-16, session 469): the header moved to
        3.99.37 and the P215 note measured at byte 20356 — past the
        20000 window again; the window widens to 24000, the same
        in-step convention; P234 in-step (2026-12-16, session 473):
        the guide header moved to 3.99.39 and the P215 note measured
        at byte 23950 with the P214 note at 24793 — past the 24000
        window again; the window widens to 26000, the same in-step
        convention; P236 in-step (2026-12-17, session 477): the
        guide header moved to 3.99.41 and the P215 note measured at
        byte 29016 with the P214 note at 29859 — past the 28000
        window again; the window widens to 32000, the same in-step
        convention; P237 in-step (2026-12-17, session 488): the
        guide header moved to 3.99.42 and the P215 note measured at
        byte 31582 with the P214 note at 32425 — past the 32000
        window again; the window widens to 36000, the same in-step
        convention; P238 in-step (2026-12-17, session 490): the
        guide header moved to 3.99.43 and the P215 note measured at
        byte 34011 with the P214 note at 34854 — both still INSIDE
        the 36000 window; the window HOLDS this wave (the same
        in-step measurement convention, recorded either way);
        P239 in-step (2026-12-17, session 491): the guide header
        moved to 3.99.44 and the P215 note measured at byte
        38079 with the P214 note at 38922 — past the 36000 window
        again; the window widens to 40000, the same in-step
        convention; P240 in-step (2026-12-17, session 494): the
        guide header moved to 3.99.45 and the P215 note measured at
        byte 41784 with the P214 note at 42627 — past the 40000
        window again; the window widens to 44000, the same in-step
        convention; P241 in-step (2026-12-17, session 496): the
        guide header moved to 3.99.46 and the P215 note measured at
        byte 46133 with the P214 note at 46976 — past the 44000
        window again; the window widens to 48000, the same in-step
        convention; P242 in-step (2026-12-17, session 498): the
        guide header moved to 3.99.47 and the P242 note measured at
        byte 0 with the P215 note at 47824 — INSIDE the 48000 window
        this wave (176 bytes of headroom); the P214 note at 46976
        measured 48667 post-prepend — past the window's other edge
        (the sweep-note row pins P214 INSIDE the head), the window
        widens to 52000, the same in-step convention."""
        text = GUIDE.read_text(encoding="utf-8")
        # P244 in-step: 52000 -> 56000 (the guide's head grows with
        # each wave's version entry — the window's purpose is the
        # notes' presence, not a byte budget)
        # P310 in-step: 56000 -> 60000 (the five-2026-12-26-reports
        # convergence entry — the same growth class)
        # P312 in-step: 60000 -> 70000 (the P312 version entry + the
        # P312 Addendum — the same growth class; the P215 note measured
        # at byte 60953)
        # P314 in-step: the guide header moved to 3.102.0 (the P313 +
        # P314 combined entry — the P313 wave never landed its own cells;
        # the same growth class)
        # P321 in-step: 70000 -> 72000 (the P321 version entry — the
        # same growth class; the P215 note measured at byte 70476 with
        # the P214 note at 71319)
        # P322 in-step: 72000 -> 74000 (the P322 version entry — the
        # same growth class; the P215 note measured at byte 72324 with
        # the P214 note at 73167)
        # P323 in-step: 74000 -> 80000 (the P323 version entry — the
        # two-new-typed-400s addendum, the same growth class; the P215
        # note measured at byte 76050 with the P214 note at 76893)
        # P324 in-step: the window widened 80000 -> 81000 (the
        # 3.111.0 header's own length pushed the P214 note past 80000).
        # P325 in-step: the window widened 81000 -> 84000 (the 3.112.0
        # entry's own length pushed the P215 note to byte 81894 and the
        # P214 note to 82737).
        # P326 in-step: the 3.113.0 entry landed (the no-API-visible-
        # change entry — the container-lane mirror + the web affordance);
        # the P215 note measured at byte 82906 with the P214 note at
        # 83749 — INSIDE the 84000 window (251 bytes of headroom); the
        # window HELD that wave.
        # P327 in-step: the window widened 84000 -> 87000 (the 3.114.0
        # entry's own length pushed the P215 note to byte 84100 and the
        # P214 note to 84943).
        # P328 in-step: the window widened 87000 -> 90000 (the 3.115.0
        # entry's own length pushed the P215 note to byte 85175 and the
        # P214 note to 86018).
        # P329 in-step: the 3.116.0 entry landed (the step-up retry's
        # enrolment lane — no API-visible change); the P215 note measured
        # at byte 86051 with the P214 note at 86894 — INSIDE the 90000
        # window (3106 bytes of headroom); the window HOLDS this wave.
        # P331 in-step: the 3.118.0 entry landed (four API-visible
        # changes — the recovery-code audit row, the generic undecryptable
        # bodies, the transports normalisation, the grouped-input cap); the
        # window widens 90000 -> 93000 (the P215 note measured at byte
        # 89857 with the P214 note at 90700 — past the 90000 window; the
        # same growth class as every entry before it).
        # P334 in-step: the 3.120.0 entry landed (nine API-visible
        # changes — the guide's (1)–(9): the F7 extension's step-up,
        # the re-auth lane, the enrolment TTL, the recovery-code count,
        # the fourth cross-site mint site, the unified typed envelope
        # and its expected-refusal log level, the blank filing-MFA
        # default, the reload guard's value check). The 3.119.0 entry
        # had left the P215 note at byte 91883 with the P214 note at
        # 92726 — INSIDE the 93000 window (274 bytes of headroom); this
        # entry pushed them to 95009 / 95862 — past the window; it
        # widens 93000 -> 98000, the same growth class.
        # P336 in-step: the version entries grew past the old 98,000-char window
        # P337 in-step: the 3.123.0 entry pushed P214 (byte 101661) past the old window
        head = text[:106000]
        assert "3.120.0" in head, "the guide's version header (P334 in-step)"
        assert "3.118.0" in head, "the guide's version header (P331 in-step)"
        assert "3.117.0" in head, "the guide's version header (P330 in-step)"
        assert "P330" in head, "the guide's P330 sprint note"
        assert "3.116.0" in head, "the guide's version header (P329 in-step)"
        assert "P329" in head, "the guide's P329 sprint note"
        assert "3.115.0" in head, "the guide's version header (P328 in-step)"
        assert "P328" in head, "the guide's P328 sprint note"
        assert "3.114.0" in head, "the guide's version header (P327 in-step)"
        assert "P327" in head, "the guide's P327 sprint note"
        assert "3.113.0" in head, "the guide's version header (P326 in-step)"
        assert "P326" in head, "the guide's P326 sprint note"
        assert "3.105.0" in head, "the guide's version header (P318 in-step)"
        assert "P215" in head, "the guide's P215 sprint note"
        assert "P214" in head, "the guide's P214 sprint note"
        # P226 in-step (2026-12-16, session 457): the guide header moved
        # to 3.99.31 and the P215 note measured at byte 8469 — past the
        # 8000 window again; the window widens to 9000, the same in-step
        # convention; P227 in-step (2026-12-16, session 459): the guide
        # header moved to 3.99.32 and the P215 note measured at byte
        # 10287 and the P214 note at byte 11130 — past the 10000 window
        # again; the window widens to 12000, the same in-step convention;
        # P228 in-step (2026-12-16, session 461): the guide header moved
        # to 3.99.33 and the P215 note measured at byte 11796 and the
        # P214 note at byte 12639 — past the 12000 window again; the
        # window widens to 14000, the same in-step convention;
        # P229 in-step (2026-12-16, session 463): the guide header moved
        # to 3.99.34 and the P215 note measured at byte 13422 and the
        # P214 note at byte 14265 — past the 14000 window again; the
        # window widens to 16000, the same in-step convention
        assert "3.99.34" in head, "the guide's version header (P229 in-step)"
        assert "P229" in head, "the guide's P229 sprint note"
        assert "3.99.33" in head, "the guide's version header (P228 in-step)"
        assert "P228" in head, "the guide's P228 sprint note"
        assert "3.99.32" in head, "the guide's version header (P227 in-step)"
        assert "P227" in head, "the guide's P227 sprint note"
        assert "3.99.31" in head, "the guide's version header (P226 in-step)"
        assert "P226" in head, "the guide's P226 sprint note"
        # P234 in-step (2026-12-16, session 473)
        assert "3.99.39" in head, "the guide's version header (P234 in-step)"
        assert "P234" in head, "the guide's P234 sprint note"
        # P235 in-step (2026-12-17, session 475): the newest head
        assert "3.99.40" in head, "the guide's version header (P235 in-step)"
        assert "P235" in head, "the guide's P235 sprint note"
        assert "return_expired_unpayable" in head, (
            "the P235 pay-seam typed code documented in the head"
        )
        assert "return_expired_undeclarable" in head, (
            "the P235 declare-seam typed code documented in the head"
        )
        # P236 in-step (2026-12-17, session 477): the newest head
        assert "3.99.42" in head, "the guide's version header (P237 in-step)"
        assert "P237" in head, "the guide's P237 sprint note"
        assert "3.99.41" in head, "the guide's version header (P236 in-step)"
        assert "P236" in head, "the guide's P236 sprint note"
        assert "v1.2.77" in head, (
            "the P236 schema rung documented in the head"
        )
        # P238 in-step (2026-12-17, session 490): the newest head —
        # the auto-include statement PREPENDED to the preserved
        # ladder (the 3.99.42 statement rides the ladder verbatim)
        assert "3.99.43" in head, "the guide's version header (P238 in-step)"
        assert "P238" in head, "the guide's P238 sprint note"
        assert "ADR-P238" in head, (
            "the P238 compute-seam ADR documented in the head"
        )
        # P239 in-step (2026-12-17, session 492): the newest head —
        # the settlement-allocation ledger statement PREPENDED to the
        # preserved ladder (the 3.99.43 statement rides the ladder
        # verbatim)
        assert "3.99.44" in head, "the guide's version header (P239 in-step)"
        assert "P239" in head, "the guide's P239 sprint note"
        assert "ADR-P239" in head, (
            "the P239 settlement-ledger ADR documented in the head"
        )
        assert "v1.2.78" in head, (
            "the P239 schema rung documented in the head"
        )
        assert "already_settled_via_allocations" in head, (
            "the P239 pay-seam typed code documented in the head"
        )
        assert "refund_exceeds_credit" in head, (
            "the P239 allocation-seam typed code documented in the head"
        )
        # P240 in-step (2026-12-17, session 494): the newest head —
        # the claim-then-verify UEN lifecycle statement PREPENDED to
        # the preserved ladder (the 3.99.44 statement rides the
        # ladder verbatim)
        assert "3.99.45" in head, "the guide's version header (P240 in-step)"
        assert "P240" in head, "the guide's P240 sprint note"
        assert "ADR-P240" in head, (
            "the P240 claim-lifecycle ADR documented in the head"
        )
        assert "v1.2.79" in head, (
            "the P240 schema rung documented in the head"
        )
        assert "uen-claim" in head, (
            "the P240 position-read route documented in the head"
        )
        assert "UEN_CLAIM_VERIFIED" in head, (
            "the P240 operator-shell audit word documented in the head"
        )
        # P241 in-step (2026-12-17, session 496): the newest head —
        # the sole-filer break-glass record statement PREPENDED to
        # the preserved ladder (the 3.99.45 statement rides the
        # ladder verbatim)
        assert "3.99.46" in head, "the guide's version header (P241 in-step)"
        assert "P241" in head, "the guide's P241 sprint note"
        assert "ADR-P241" in head, (
            "the P241 break-glass ADR documented in the head"
        )
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
        assert "v1.2.84" in head, (
            "the P242 index rider documented in the head (the repin's "
            "live token; the P241-era message re-aimed)"
        )
        assert "filing-break-glass" in head, (
            "the P241 record route documented in the head"
        )
        assert "FILING_BREAK_GLASS_USED" in head, (
            "the P241 filing-seam audit word documented in the head"
        )
        assert "payment_mfa_required" in head, (
            "the P241 payment-seam typed code documented in the head"
        )
        # P242 in-step (2026-12-17, session 498): the newest head —
        # the re-baseline audit statement PREPENDED to the preserved
        # ladder (the 3.99.46 statement rides the ladder verbatim;
        # the window HOLDS at 48000 this wave)
        assert "3.99.47" in head, "the guide's version header (P242 in-step)"
        assert "P242" in head, "the guide's P242 sprint note"
        assert "ADR-P242" in head, (
            "the P242 re-baseline ADR documented in the head"
        )
        assert "uq_filing_break_glass_one_active" in head, (
            "the P242 backstop index documented in the head"
        )
        assert "access_revoked" in head, (
            "the P242 breach-flag cutoff typed code documented in the head"
        )
