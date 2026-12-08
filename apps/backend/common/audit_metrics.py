"""P134 / audit-2 M-02 rider: the audit-emit metrics registry.

The P132 classification table (DEPLOYMENT §12.7) made the
security-adjacent emissions fail-CLOSED (critical=True re-raises —
P126). The audit's remaining rider: "metric/alert on all emit
failures" — an emit failure (the silent fail-open drop) must become
an OPERATIONS-VISIBLE number.

THE DESIGN (the P134 plan §C — the observability-outage trap):

PROCESS-LOCAL counters + the health endpoint's ``audit_emit`` block.
NOT a DB-backed metric: a DB-backed counter dies with the DB outage
it measures (the emit failures cluster EXACTLY when the writer is
down — a DB-table metric would be unreachable at the moment it
matters). Process-local state read by the health surface is the
honest seam for this stack, which runs no Prometheus today; the
Docker healthcheck / any uptime poller already polls this endpoint
and can alarm on ``emit_failed`` growth > 0.

THE CONTRACT (single-writer arithmetic — only the emit path
increments; the reset is the test-isolation and boot-time seam):

- ``increment(name)`` — +1 on one of the three named counters
  (KeyError on any other name — the surface is closed, no ad-hoc
  metric sprawl);
- ``snapshot()`` — a COPY of the three counters (a read can never
  mutate the registry);
- ``reset()`` — zero all three (the test fixture and the boot path).

The emit wiring (apps/core/models/audit_event_log.py::emit): success
→ total +1; fail-open failure → total +1, failed +1; critical
failure → total +1, failed +1, failed_critical +1. The fail-open /
fail-closed doctrine itself is untouched (P126's contract stands).
"""

from __future__ import annotations

import threading

# The three closed-surface counters (P134 §C1). Keyed by name; the
# registry is a plain dict guarded by a lock — the increment path is
# a compound read-modify-write under the lock (emit bursts are
# low-rate; a lock-free counter would be design theater here).
_COUNTERS: dict[str, int] = {"emit_total": 0, "emit_failed": 0, "emit_failed_critical": 0}
_LOCK = threading.Lock()


def increment(name: str, amount: int = 1) -> None:
    """Increment one of the three named counters.

    Raises:
        KeyError: any other name — the surface is closed (three
            counters, no ad-hoc metric sprawl).
    """
    if name not in _COUNTERS:
        raise KeyError(
            f"unknown audit-emit metric: {name!r} "
            f"(the closed set: {sorted(_COUNTERS)})"
        )
    with _LOCK:
        _COUNTERS[name] += amount


def snapshot() -> dict[str, int]:
    """A COPY of the three counters at read time (monotonic between
    resets; the reset is the boot/test seam, never a read-side
    mutation)."""
    with _LOCK:
        return dict(_COUNTERS)


def reset() -> None:
    """Zero all three counters (the test-isolation fixture + the boot
    path; the health surface reads, never resets)."""
    with _LOCK:
        for name in _COUNTERS:
            _COUNTERS[name] = 0
