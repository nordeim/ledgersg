# ruff: noqa: E501
"""P229 corpus bump — the honest arithmetic: 3980 + 18 = 3998;
badge 3998 + 1314 + 86 = 5398. Schema rung v1.2.72 (the
access-revocation cutoff column + the four §15 reference-grant
REVOKEs). The manifest note carries the P229 tail."""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3998, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P229_TAIL = (
    "the register-retirement wave — schema rung v1.2.72 [ONE ADDITIVE "
    "COLUMN + GRANT EDITS: core.app_user.access_revoked_before — the "
    "resource-layer revocation cutoff (the standing register V10 / R3 "
    "LSG9-L01, the smallest next candidate per session 462: the four "
    "security-lifecycle events [the MFA arm/disarm, the password "
    "change, the email-token reset] now kill the outstanding ACCESS "
    "tokens too, not just the refresh rotation; the second-boundary "
    "trade — a same-second mint survives, the residual window shrinks "
    "from the TTL to under one second; tests/security/"
    "test_access_revocation_p229.py, 12 rows] + the four §15 REVOKEs "
    "[LSG10-I04 retired: no DELETE on core.app_user; the three "
    "reference tables read-only to ledgersg_app; tests/security/"
    "test_reference_table_grants_p229.py, 6 rows])"
)
P229_NOTE = (
    "P229 moved backend 3980 \u2192 3998 (+18 "
    + P229_TAIL
    + "). Vitest holds at 1314; e2e holds at 86; the schema version moves v1.2.71 \u2192 v1.2.72; the census HOLDS at 42/141. Badge 5380 \u2192 5398. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P229 moved"):
        m["note"] = P229_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "e2e_always": 15,
            "e2e_gated": 71,
            "badge_total": BADGE,
            "generated_at": "2026-12-16",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"MANIFEST BUMPED: backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
