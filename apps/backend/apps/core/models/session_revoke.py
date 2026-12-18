"""SessionRevoke model for LedgerSG.

Maps to core.session_revoke — the P251 logout access-token scoping
artifact (the register's last design row; the audit family: the five
2026-12-18 reports' "access token survives logout" rows — LSG18-M01
et al).

The design contract (docs/REMEDIATION_PLAN_2026-12-18_P251.md §1,
ADR-P251-0):

- one row per revoked session LINEAGE, keyed by the P149 ``sid``
  claim — minted once per login (``generate_tokens``) and preserved
  by the refresh rotation, so every access token in the lineage
  carries it. The row needs NO new claims and NO migration of
  outstanding tokens.
- the logout seam writes the row (``logout_user`` — the sid rides
  the refresh token's own payload); the resource layer
  (``CORSJWTAuthentication.get_user``, beside the P243 ``tv`` epoch
  check) refuses every ``tv``-carrying access token whose sid names
  a revoked lineage with the typed 401 ``access_revoked``; the
  rotation refuses a revoked-lineage refresh token (the
  cross-artifact fence).
- exactly the logged-out lineage dies — the other devices' sessions
  (a DIFFERENT sid) keep working (the P105 sessions-console
  doctrine: logout is a per-session act, never logout-everywhere —
  that is the change-password/MFA-event semantics via
  ``token_version``).
- UNIQUE (user_id, sid) — the get_or_create-calm idempotence; NO
  DELETE (immutable evidence, the P239/P240/P241 precedent).

The table carries the three-policy RLS set user-scoped on
``core.current_user_id()`` (SELECT/INSERT/UPDATE — NO DELETE) and
the P133-class audit trigger. The model maps on ``models.Model``
(managed=False, the SQL-First schema is the single source of truth).
"""

import uuid

from django.db import models
from django.utils import timezone


def _now() -> object:
    """The insert-time default (the SQL DEFAULT NOW() mirror for the
    ORM path — a managed=False model never generates the column, so
    the Python default keeps the insert honest)."""
    return timezone.now()


class SessionRevoke(models.Model):
    """One logged-out session lineage's revocation row — the sid-keyed
    artifact that scopes the access-token kill to the signed-out
    device alone."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        "core.AppUser",
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="session_revokes",
    )
    sid = models.CharField(max_length=64)
    reason = models.CharField(max_length=30, default="LOGOUT")
    revoked_at = models.DateTimeField(default=_now)
    created_at = models.DateTimeField(default=_now)

    class Meta:
        managed = False
        # The repo's schema-qualified convention (filing_break_glass /
        # uen_claim precedent): Django has no db_schema, so the escaped
        # quote renders "core"."session_revoke" — never the single
        # identifier "core.session_revoke" the unescaped form produces.
        db_table = 'core"."session_revoke'
        constraints = [
            models.UniqueConstraint(
                fields=["user", "sid"], name="session_revoke_user_sid_key"
            ),
        ]
        indexes = [
            models.Index(
                fields=["user", "sid"], name="idx_session_revoke_lookup"
            ),
        ]

    def __str__(self) -> str:
        return f"SessionRevoke(sid={self.sid!r}, reason={self.reason!r})"
