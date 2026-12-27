"""PR-4/FIX-3 — the standing gate: no unseamed DB-reach host/psql
literals in the tests tree (P307/Wave B).

The repo's own doctrine (the p66/p67/p69/p70/p71 gate family): a
defect class closed must be pinned shut. The gate is AST-based (the
p213 lesson — a substring gate false-positives on docstrings).

**The four DB-reach rules** (the discrimination the PR-4's own
naive sketch needed — the live tree carries ~60 files with
``127.0.0.1``/``localhost`` string constants in ASSERTION--data
roles: REMOTE_ADDR/X-Forwarded-For client-IP spoofing headers,
WebAuthn ``rp_id``/``origin`` fixtures, ALLOWED_HOSTS settings
assertions, compose-bind assertions; none of them reach a
database):

1. **the argv host form** — a host literal (``127.0.0.1`` /
   ``localhost``) immediately adjacent to a ``"-h"`` element in a
   list/tuple (the subprocess argv shape ``[psql, "-h", host,
   ...]`` — the p244/p263/p285/p286/p287 class);
2. **the bin-dir form** — a string constant that IS the sandbox
   psql bin dir ``/home/z/my-project/pg/root/usr/
   lib/postgresql/17/bin`` (the ``PGBIN``/``PSQL`` const and the
   ``PG_BIN`` dict-value shapes);
3. **the DSN-prefix form** — a string constant carrying
   ``host=127.0.0.1`` or ``host=localhost`` (the DSN literal
   shape the p226/p227/p236/p244/p245 class carried);
4. **the env-dict host default form** (P308/Wave A — the fresh-eyes
   audit's F-2) — a host literal that is the second argument of a
   ``.setdefault(...)`` call whose first argument names a
   host-family env knob (``PGHOST``/``PGHOSTADDR``): the env dict
   is the hand-off surface the machinery files pass to SPAWNED
   scripts (the stamper, the era scripts — all reading
   ``os.environ.get("PGHOST", ...)``); a bare literal there is
   the seam family's own last hardcoded lane (the split-brain:
   with ``TEST_PG_HOST`` exported, the direct psql argv rides the
   seam while every spawned script still dials loopback);
5. **the bin FILE form** (P309/Wave A — the register's own row)
   — a string constant that is the sandbox bin dir + ``/``
   prefix (the psql binary FILE, ``…/17/bin/psql`` — the class
   rule 2's exact-DIR match never saw; the offender is the
   literal OUTSIDE a default position — the p294 ``or``-arm
   class; the default-position forms wear the sanctioned
   exemptions below).

The gate also answers a syntax-broken file with a clean offender
row (the parse guard — P308/Wave A's F-4e rider: a future
syntax error is a verdict, never a collection crash).

**The sanctioned exemptions** (the shapes a literal may legally
wear): the default argument of an env read (``os.environ.get`` /
``os.getenv`` — the p294/p296/p297/p298 shapes; the DEFAULT
argument only — a DSN-shaped default is NOT sanctioned, the
P309 narrowing: the registered swallow lane closed) or the
fallback argument of a seam resolution call (``pg_test_host`` /
``psql_binary`` / ``require_psql`` — the seam's own fallbacks,
byte-identical when unset; ``args[0]`` IS the fallback for the
seam calls — the P309 fix for the docstring-vs-code mismatch the
fresh-eyes audit's F-5 caught); the ALLOWED file set
(assertion-data surfaces, each with its own justification below).

The ALLOWED set (assertion data, never runtime):
* ``tests/_pg_seams.py`` — the seam module itself (the sanctioned
  home of the defaults);
* ``p215`` — the seam contract's own pinned parity literals;
* ``p95`` — the compose bind-IP assertion;
* ``p306`` — the t2-t6/t8 monkeypatched fixtures (inert fakes per
  V-6; the t7 live site rides the seam — its re-vert residual is
  pinned by the call-site pin family in
  ``test_pg_seam_completeness_p308.py`` (P308/Wave B — the pin
  this annotation claimed from the start), the PR-4's own
  scope-honesty decision);
* ``p110`` — the V-8 env-first multi-candidate psql fallback
  (verified unpatched and green on the VPS);
* this gate + the seam-resolution pins — their own contract data.

RED-first: the pre-FIX-2 tree answers the three rules with exactly
the FIX-2 register — proven against HEAD's pristine copies (the
sampled 28 literals across the p244/p263/p285 files: the argv
hosts, the PSQL/PGBIN consts, the PG_BIN dict values) before the
seam landed. GREEN after FIX-2 (this file).
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
TESTS = BACKEND / "tests"

RUNTIME_LITERALS = ("127.0.0.1", "localhost")
SANDBOX_BIN_DIR = "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin"
# P309/Wave A (rule 5 — the register's bin FILE row): the sandbox
# psql BINARY file form — any constant under the bin dir (the
# …/psql class); the offender is the literal OUTSIDE a default
# position (the p294 ``or``-arm class — the default-position
# forms ride the env-read/seam-call exemptions).
BIN_FILE_PREFIX = SANDBOX_BIN_DIR + "/"
DSN_HOST_RE = re.compile(r"host=(127\.0\.0\.1|localhost)\b")

# P308/Wave A (rule 4 — the audit's F-2): the host-family env knobs
# whose setdefault defaults are DB-reach (the spawned-script
# hand-off lane). PGHOST is libpq's own knob; PGHOSTADDR its
# address form.
HOST_ENV_KNOBS = ("PGHOST", "PGHOSTADDR")

ALLOWED = {
    "tests/_pg_seams.py": "the seam module itself (the sanctioned defaults home)",
    "tests/security/test_host_adaptation_env_seams_p215.py": (
        "the seam contract's own parity literals (assertion data)"
    ),
    "tests/security/test_docker_backend_stack_p95.py": (
        "the compose bind-IP assertion (assertion data)"
    ),
    "tests/security/test_era_pre_flight_p306.py": (
        "the t2-t6/t8 monkeypatched fixtures — inert fakes per V-6 "
        "(the t7 live site rides the seam)"
    ),
    "tests/security/test_docker_backend_stack_p110.py": (
        "the V-8 env-first multi-candidate psql fallback (the psql "
        "candidate paths are the deliberate fallback after the env check)"
    ),
    "tests/security/test_no_unseamed_host_literals_pr4.py": (
        "this gate's own contract data"
    ),
    "tests/security/test_pg_seam_resolution_pr4.py": (
        "the seam resolution contract's own parity data"
    ),
    "tests/security/test_pg_seam_parity_pr4.py": (
        "the eleven seam'd files' own parity-pinned DSN literals "
        "(assertion data — the p215 idiom extended)"
    ),
}


def _single_pass_maps(
    tree: ast.Module,
) -> tuple[set[int], set[int], set[int], list[tuple[ast.Constant, str]]]:
    """One walk per file (the O(n) form — the per-constant re-walk
    was O(n^2) and answered in ~60s over the tests tree):
    ``h_argv_ids`` — the ids of host-literal Constants immediately
    adjacent to a ``"-h"`` element in a list/tuple (rule 1);
    ``env_host_ids`` — the ids of host-literal Constants that are
    the second argument of a ``.setdefault`` call naming a
    host-family env knob (rule 4, P308/Wave A);
    ``exempt_ids`` — the ids of Constant defaults of env reads
    (``os.environ.get`` / ``os.getenv`` — args[1:], the env var NAME
    is args[0]; a DSN-shaped default is NOT exempt — the P309
    narrowing) or of seam resolution calls (args[0:] — the
    FALLBACK is args[0] for the seam calls, the P309 F-5 fix);
    ``constants`` — every
    string Constant in the tree, as (node, value) pairs (the value
    narrowed to ``str`` at the collection site — the walk's own
    isinstance guard). Identity-keyed (per-OCCURRENCE),
    not value-keyed: an env-read default at one line never exempts
    a runtime literal of the same value at another."""
    h_argv_ids: set[int] = set()
    env_host_ids: set[int] = set()
    exempt_ids: set[int] = set()
    constants: list[tuple[ast.Constant, str]] = []
    for parent in ast.walk(tree):
        if isinstance(parent, ast.Constant) and isinstance(parent.value, str):
            constants.append((parent, parent.value))
        elif isinstance(parent, (ast.List, ast.Tuple)):
            elts = list(parent.elts)
            for i, elt in enumerate(elts):
                if (
                    isinstance(elt, ast.Constant)
                    and elt.value == "-h"
                ):
                    for j in (i - 1, i + 1):
                        if 0 <= j < len(elts):
                            sib = elts[j]
                            if (
                                isinstance(sib, ast.Constant)
                                and isinstance(sib.value, str)
                                and sib.value in RUNTIME_LITERALS
                            ):
                                h_argv_ids.add(id(sib))
        elif isinstance(parent, ast.Call):
            func = parent.func
            name = None
            if isinstance(func, ast.Name):
                name = func.id
            elif isinstance(func, ast.Attribute):
                name = func.attr
            if name is None:
                continue
            env_read = (
                name == "getenv"
                and isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Name)
                and func.value.id == "os"
            ) or (
                name == "get"
                and isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Attribute)
                and func.value.attr == "environ"
                and isinstance(func.value.value, ast.Name)
                and func.value.value.id == "os"
            )
            seam_call = name in ("pg_test_host", "psql_binary", "require_psql")
            if env_read:
                for arg in parent.args[1:]:
                    if (
                        isinstance(arg, ast.Constant)
                        and isinstance(arg.value, str)
                        and not DSN_HOST_RE.search(arg.value)
                    ):
                        # the P309 narrowing: a DSN-shaped env-read
                        # default is NOT sanctioned (the registered
                        # swallow lane) — the bare-host defaults keep
                        # the exemption.
                        exempt_ids.add(id(arg))
            elif seam_call:
                for arg in parent.args:
                    if (
                        isinstance(arg, ast.Constant)
                        and isinstance(arg.value, str)
                        and not DSN_HOST_RE.search(arg.value)
                    ):
                        # the P309 F-5 fix: the seam call's FALLBACK
                        # is args[0] — the docstring's own sanctioned
                        # exemption, now code-true. P310/F2 (the
                        # fresh-eyes A-2 row): the DSN guard mirrors
                        # the env-read narrowing — a DSN-shaped
                        # constant under a seam call is NOT exempt
                        # (the two lanes' asymmetry closed; the
                        # sanctioned seam fallbacks are bare hosts
                        # and FILE paths, never DSN strings).
                        exempt_ids.add(id(arg))
            elif (
                name == "setdefault"
                and isinstance(func, ast.Attribute)
                and len(parent.args) >= 2
                and isinstance(parent.args[0], ast.Constant)
                and isinstance(parent.args[0].value, str)
                and parent.args[0].value in HOST_ENV_KNOBS
                and isinstance(parent.args[1], ast.Constant)
                and isinstance(parent.args[1].value, str)
                and parent.args[1].value in RUNTIME_LITERALS
            ):
                # rule 4's collection: the env-dict host default
                env_host_ids.add(id(parent.args[1]))
    return h_argv_ids, env_host_ids, exempt_ids, constants


class TestNoUnseamedHostLiteralsPr4:
    """The standing gate: every DB-reach host/psql literal in the
    tests tree goes through the TEST_PG_HOST / PGBIN_PSQL / PG_BIN
    seams (or wears one of the sanctioned exemption shapes)."""

    def test_no_unseamed_runtime_host_literals(self) -> None:
        offenders: list[str] = []
        for path in TESTS.rglob("*.py"):
            rel = str(path.relative_to(BACKEND))
            if rel in ALLOWED:
                continue
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except (SyntaxError, UnicodeDecodeError) as exc:
                # the parse guard (P308/Wave A's F-4e rider; the
                # P312/D5 widening: a non-UTF-8 file raises
                # UnicodeDecodeError, the same clean-verdict lane): a
                # syntax-broken or undecodable file answers a clean
                # offender row — a verdict, never a collection crash.
                line_no = getattr(exc, "lineno", 0)
                message = getattr(exc, "msg", str(exc))
                offenders.append(
                    f"{rel}:{line_no} -> unparseable "
                    f"({type(exc).__name__}: {message}) — "
                    "the gate requires a clean verdict"
                )
                continue
            h_argv_ids, env_host_ids, exempt_ids, constants = (
                _single_pass_maps(tree)
            )
            for node, value in constants:
                if id(node) in exempt_ids:
                    continue
                flagged = False
                if value in RUNTIME_LITERALS:
                    # rule 1: the argv host form; rule 4: the
                    # env-dict host default form (P308/Wave A)
                    flagged = (
                        id(node) in h_argv_ids
                        or id(node) in env_host_ids
                    )
                if not flagged and value == SANDBOX_BIN_DIR:
                    # rule 2: the bin-dir form
                    flagged = True
                if not flagged and DSN_HOST_RE.search(value):
                    # rule 3: the DSN-prefix form
                    flagged = True
                if not flagged and value.startswith(BIN_FILE_PREFIX):
                    # rule 5 (P309/Wave A): the bin FILE form — the
                    # sandbox psql binary file literal OUTSIDE a
                    # default position (the p294 or-arm class)
                    flagged = True
                if flagged:
                    offenders.append(f"{rel}:{node.lineno} -> {value[:60]}")
        assert offenders == [], (
            "runtime DB-reach host/psql literals must go through the "
            "TEST_PG_HOST / PGBIN_PSQL / PG_BIN seams "
            "(docs/independent_PR4_to_merge_after_careful_validation_"
            "against_current_codebase.md FIX-2/FIX-3): " + ", ".join(offenders)
        )

    def test_the_allowed_set_is_exact(self) -> None:
        """The ALLOWED set itself is pinned: a new allowance needs a
        justification entry in the dict (assertion data or a
        V-8-class verified env-first pattern — never a bare runtime
        host)."""
        for rel, note in ALLOWED.items():
            assert note, f"the allowed file must carry its justification: {rel}"
            assert (BACKEND / rel).exists(), f"the allowed file must exist: {rel}"
        assert len(ALLOWED) == 8, (
            "the allow-set is the PR-4's own five-file validation "
            "(p215/p95/p306/p110/_pg_seams) plus this gate's three pin "
            "files — a ninth file needs its own justified row here"
        )
