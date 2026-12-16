# ruff: noqa: E501
"""P230 corpus bump — the honest arithmetic: 3998 + 19 = 4017;
badge 4017 + 1314 + 86 = 5417. NO schema rung (v1.2.72 holds — the
only database_schema.sql edit is the P230 §15 operator-warning
COMMENT). The manifest note carries the P230 tail."""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4017, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P230_TAIL = (
    "the seam-completion wave — the P229 cutoff extended to EVERY "
    "business view [the 12 view modules' 101 authentication_classes "
    "sites repointed from stock SimpleJWT JWTAuthentication to the "
    "project CORSJWTAuthentication — the P229 resource-layer check "
    "guarded only the auth namespace; a pre-cutoff access token "
    "authenticated on every business surface until its TTL; the "
    "refresh rotation now consults the cutoff too (the straddle race "
    "shrinks to the sub-second residual); the webauthn arm/remove "
    "revocations ride their atomic blocks; the change_password tail "
    "is atomic at the service seam; the out-of-range iat coercion "
    "guard; the six-event doc truth; tests/security/"
    "test_access_revocation_p230.py, 19 rows] + the Docker truth "
    "[the compose scripts mounts ../../scripts — the P229-claimed "
    "fix that never landed; the shell dispatch arg forwarding; the "
    "POSTGRES_TEST_DB stack_test wiring; the orchestrator v2.15.0; "
    "the exhaustive ten-privilege grant census in the health check "
    "and 02-test-db.sh]"
)
P230_NOTE = (
    "P230 moved backend 3998 \u2192 4017 (+19 "
    + P230_TAIL
    + "). Vitest holds at 1314; e2e holds at 86; the schema version HOLDS at v1.2.72 (comment-only edit); the census HOLDS at 42/141. Badge 5398 \u2192 5417. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P230 moved"):
        m["note"] = P230_NOTE + m["note"]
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
