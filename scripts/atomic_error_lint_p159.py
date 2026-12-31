#!/usr/bin/env python3
"""P159 / audit 1's L-10 — the atomic-error lint.

The rule (validated at source, documented in the PAD's Service Layer
Supremacy section + DEPLOYMENT §12.7):

  ``ATOMIC_REQUESTS=True`` opens one transaction per request and the
  custom exception handler returns a NORMAL ``Response`` for every handled
  ``LedgerSGException`` — the request transaction COMMITS on every typed
  domain error.  That is intentional for the lockout counters (the
  failed-attempt stamp must survive the 401), but a service that WRITES and
  then raises a typed refusal OUTSIDE its own ``transaction.atomic()``
  leaves the caller's partial state committed behind the refusal.

The lint (the audit's own named fix: "lint for writes preceding raises
outside ``atomic()``"): for every function in a service module, find each
``raise`` of a ``LedgerSGException`` subclass; walk BACKWARD over the
statements already executed in the same function; a DB-write call
(``.save(`` / ``.create(`` / ``.update(`` / ``.delete(`` / ``.bulk_create(``)
at the SAME ``atomic()`` depth as the raise — i.e. executed before it and
NOT inside a deeper ``with transaction.atomic():`` block — is a finding,
UNLESS the write line carries the ``# atomic-commit-intent:`` marker (the
documented escape hatch for the intentional commits the rule exists FOR).
P336/D2 (LINT-01): the write is recognised in EVERY shape — the bare
statement (``row.save()``) and the assigned shapes alike (``row =
Model.objects.create(...)``, ``obj, _ = Model.objects.get_or_create(...)``,
``row: T = Model.objects.create(...)``, the walrus ``if (row := ...):``);
the pre-P336 matcher saw the bare statement only, so an assigned write
bypassed the rule.
P338/C3 (the P337 audit's probe): two more shapes the walk was blind
to — ``return Model.objects.create(...)`` (a Return whose VALUE is the
write call) and writes inside comprehensions
(``[X.objects.create(...) for _ in y]`` — the statement's value is a
comprehension node, not a Call). Both are findings at depth 0 under the
same WRITE_METHODS set.

The follow-up audit's F1: the shape enumeration itself was the blind
spot — a write call riding any container the enumeration did not name
(a list literal of creates, a call argument, an ``IfExp`` body) was
invisible. Every write-method call among a statement's own expressions
is a write now, whatever carries it. ``select_for_update`` left
WRITE_METHODS (a locking read) and ``acreate``/``aupdate`` joined it.

The follow-up audit's F2: the depth walk. An atomic ``with`` nested
under an ``if`` (or a loop) was re-entered at the SAME depth — the
doctrine's own remedy read as a depth-0 write-then-raise — and
``Try.handlers`` was never entered, so an ``except`` body's raises and
writes were never linted. One uniform walk enters every nested statement
list at its parent's depth and raises the depth for an atomic ``with``
wherever it sits. One narrow exclusion keeps that walk honest: a raise
inside a handler that catches DATABASE errors alone is not preceded by
the writes of its own ``try`` body — the handler runs because one of
them failed, which dooms the request transaction (nothing commits behind
the refusal; see :func:`_failed_try_body`).

Exit codes: 0 = clean, 1 = violations (one line each, the file:line
the function name, and the offending write).

Usage:
  python3 scripts/atomic_error_lint_p159.py --check            # apps/*/services/
  python3 scripts/atomic_error_lint_p159.py --check <file>...  # explicit paths
"""
from __future__ import annotations

import argparse
import ast
import sys
from collections.abc import Iterator
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# the exception classes whose handled raise COMMITS the request (the
# common/exceptions.py ledger — every subclass of LedgerSGException;
# ValidationError is the LedgerSG subclass, the DRF shape never lives in
# the services tree's raises)
#
# P334/F1: the set is RESOLVED from the ledger by AST, never hand-copied.
# The literal it replaces named six of the twelve subclasses and four
# names that exist nowhere — DuplicateResource was absent, so the P333
# A1 defect (raise DuplicateResource after a create(), outside atomic())
# was never lintable. A new typed refusal joins the gate the moment it
# joins the ledger.
_EXCEPTION_LEDGERS = (
    REPO / "apps" / "backend" / "common" / "exceptions.py",
)
_TYPED_NAMES: set[str] | None = None


def typed_raise_names() -> set[str]:
    """Every transitive ``LedgerSGException`` subclass declared in the
    ledger (cached per process — the ledger is read, never imported)."""
    global _TYPED_NAMES
    if _TYPED_NAMES is not None:
        return _TYPED_NAMES
    names: set[str] = {"LedgerSGException"}
    # P335/A8a: a missing ledger used to degrade SILENTLY to the bare
    # base name — every typed raise in the tree invisible, the gate
    # printing OK. Refuse to run instead.
    present = [ledger for ledger in _EXCEPTION_LEDGERS if ledger.is_file()]
    if not present:
        raise SystemExit(
            "atomic_error_lint_p159: the exception ledger "
            "(apps/backend/common/exceptions.py) was not found at "
            + ", ".join(str(ledger) for ledger in _EXCEPTION_LEDGERS)
            + " — refusing to run with a vacuous name set"
        )
    for ledger in present:
        tree = ast.parse(ledger.read_text(encoding="utf-8"))
        classes = {
            node.name: [ast.unparse(base) for base in node.bases]
            for node in tree.body
            if isinstance(node, ast.ClassDef)
        }
        changed = True
        while changed:
            changed = False
            for name, bases in classes.items():
                if name not in names and any(
                    base.split(".")[-1] in names for base in bases
                ):
                    names.add(name)
                    changed = True
    _TYPED_NAMES = names
    return names


# the pre-P334 name, kept as an alias for any external importer
def __getattr__(name: str):  # noqa: D103 — module-level alias
    if name == "TYPED_RAISE_NAMES":
        return frozenset(typed_raise_names())
    raise AttributeError(name)

WRITE_METHODS = {
    "save",
    "create",
    "update",
    "delete",
    "bulk_create",
    "bulk_update",
    "get_or_create",
    "update_or_create",
    # the async pair (the follow-up audit's F1): an awaited ``acreate`` /
    # ``aupdate`` commits exactly like its sync twin
    "acreate",
    "aupdate",
    # NOT ``select_for_update``: a locking READ. It sat in this set from
    # the start, but the container matcher only ever saw a write that WAS
    # a statement's value — under the unified walk its 14 chained
    # ``select_for_update().get()`` reads (mfa_service, return_service)
    # would be reported as writes.
}

INTENT_MARKER = "atomic-commit-intent:"


def _import_aliases(tree: ast.AST) -> dict[str, str]:
    """P335/A8b: the module's ``from common.exceptions import X as Y``
    bindings, local name -> ledger name. The pre-P335 matcher read raise
    NAMES, so ``raise _Ve(...)`` after a write slipped past the gate."""
    aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom) or not node.module:
            continue
        if node.module.split(".")[-1] != "exceptions":
            continue
        for alias in node.names:
            local = alias.asname or alias.name
            if alias.name != local:
                aliases[local] = alias.name
    return aliases


def _is_typed_raise(node: ast.Raise, aliases: dict[str, str] | None = None) -> bool:
    """The raise names a typed LedgerSG exception class — directly, via
    an import alias, or via exc= Name/Call."""
    aliases = aliases or {}
    target = node.exc
    # `raise ValidationError(...)` — the Call's func
    if isinstance(target, ast.Call):
        target = target.func
    if isinstance(target, ast.Name):
        return target.id in typed_raise_names() or aliases.get(target.id) in typed_raise_names()
    if isinstance(target, ast.Attribute):
        return target.attr in typed_raise_names()
    return False


def _is_write_call(node: ast.AST) -> str | None:
    """The STATEMENT-VALUE shape matcher: the method name when ``node`` is
    a statement (or a walrus) whose VALUE is a write call — ``row.save()``,
    ``row = Model.objects.create(...)``, ``return Model.objects.create(...)``
    — else None.

    P336/D2 (LINT-01): the matcher used to accept the bare expression
    statement ONLY (``row.save()``), so a write BOUND TO A NAME bypassed
    the rule — ``row = Model.objects.create(...)``, the tuple-target
    ``obj, _ = Model.objects.get_or_create(...)``, the annotated
    ``row: Invoice = Model.objects.create(...)`` and the walrus
    ``if (row := Model.objects.create(...)):`` wrote, raised a typed
    refusal and left the caller's partial state committed with the gate
    silent. The same WRITE_METHODS set came to govern every shape whose
    VALUE is the write call: ``ast.Expr`` (the bare call), ``ast.Assign``,
    ``ast.AnnAssign``, ``ast.NamedExpr`` — and, since P338/C3 (the P337
    audit's probe), ``ast.Return`` (``return Model.objects.create(...)``
    — a returned write committed just the same).

    Since the follow-up audit's F1 this is no longer the gate's engine:
    :func:`_write_sites` reports EVERY write-method call among the
    statement's own expressions (the F1 rows of
    tests/security/test_atomic_request_typed_error_rule_p159.py pin the
    walk; its ``test_d2j`` rows pin this shape matcher)."""
    value: ast.AST | None
    if isinstance(node, (ast.Expr, ast.Return)):
        value = node.value
    elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
        value = node.value
    else:
        return None
    if (
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Attribute)
        and value.func.attr in WRITE_METHODS
    ):
        return value.func.attr
    return None


def _iter_own_exprs(stmt: ast.stmt) -> Iterator[ast.AST]:
    """Every node of ``stmt``'s OWN expressions — the statement's subtree
    minus the subtrees of its nested statements. Each nested statement is
    walked as its own predecessor by the caller (so its writes are
    reported at ITS line, never twice), and a nested ``with
    transaction.atomic():`` body is a deeper depth by construction — a
    walrus write inside it must never be read as the outer statement's
    depth-0 write."""
    stack: list[ast.AST] = [stmt]
    while stack:
        node = stack.pop()
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.stmt):
                continue
            stack.append(child)
            yield child


def _write_sites(stmt: ast.stmt) -> list[tuple[int, str]]:
    """Every DB-write site a depth-0 statement owns, as ``(lineno,
    method)``: ONE entry per write-method CALL among the statement's own
    expressions, whatever carries it — the bare call (``row.save()``), the
    assigned / annotated / returned call, a walrus write, a write inside a
    comprehension, a list literal, an ``IfExp`` body, an argument of
    another call. Each call node is yielded once by :func:`_iter_own_exprs`,
    so each is reported once, at its OWN line (the intent marker is read
    per write line).

    History. P336/D2 bound the write to a name (the assigned shapes); the
    P338/C3 rows added the returned and the comprehended shapes. Both
    enumerated CONTAINERS — the statement's value, the walrus, the
    comprehension — so a write riding any other container was invisible
    to the gate (the follow-up audit's F1: a list literal of creates,
    ``log.info("%s", X.objects.create(..))``, an ``IfExp`` create — each
    committed behind a depth-0 typed refusal, unflagged). The walk itself
    is the rule now."""
    sites: list[tuple[int, str]] = []
    for node in _iter_own_exprs(stmt):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in WRITE_METHODS
        ):
            sites.append((node.lineno, node.func.attr))
    return sites


def _atomic_depth(stmt: ast.stmt, depths: dict[int, int]) -> int:
    """The atomic() nesting depth a statement sits at (the function body
    = 0; each `with transaction.atomic():` block adds one)."""
    return depths.get(id(stmt), 0)


def _has_atomic_decorator(func: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """P334/F1: ``@transaction.atomic()`` (bare or called) on the function
    is an atomic block too — the depth walk only ever counted
    ``with transaction.atomic():`` blocks, so every decorated service
    method (``PaymentService.allocate`` among them) was reported as
    write-then-raise-outside-atomic the moment the raise set was
    completed. The whole body sits at depth 1 under the decorator."""
    for dec in func.decorator_list:
        target = dec.func if isinstance(dec, ast.Call) else dec
        if isinstance(target, ast.Attribute) and target.attr == "atomic":
            return True
        if isinstance(target, ast.Name) and target.id == "atomic":
            return True
    return False


def _is_atomic_with(stmt: ast.stmt) -> bool:
    """``with transaction.atomic():`` — the called or the bare form, the
    ``async with`` form included: an atomic block wherever it sits."""
    if not isinstance(stmt, (ast.With, ast.AsyncWith)):
        return False
    return any(
        (
            isinstance(item.context_expr, ast.Call)
            and isinstance(item.context_expr.func, ast.Attribute)
            and item.context_expr.func.attr == "atomic"
        )
        or (
            isinstance(item.context_expr, ast.Attribute)
            and item.context_expr.attr == "atomic"
        )
        for item in stmt.items
    )


def _nested_statements(stmt: ast.stmt) -> Iterator[ast.stmt]:
    """The statements nested inside ``stmt``'s own control flow — an
    ``if``/``else`` arm, a loop body, a ``try`` body, EACH ``except``
    body, the ``finally`` — at the depth of ``stmt`` itself. A nested
    ``def``/``class`` is not entered: it is linted as its own unit by
    :func:`check_file` (its raise is never read against the outer
    function's writes)."""
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return
    for child in ast.iter_child_nodes(stmt):
        if isinstance(child, ast.stmt):
            yield child
        elif isinstance(child, (ast.ExceptHandler, ast.match_case)):
            yield from child.body


def _build_depths(func: ast.FunctionDef | ast.AsyncFunctionDef) -> dict[int, int]:
    """Map statement-id -> atomic depth for the function's body (the
    function body = 0; each ``with transaction.atomic():`` block adds
    one).

    F2 (the follow-up audit of the P338 rows): the pre-F2 walker handled
    an atomic ``with`` only when it was the direct child of a walk it
    re-entered with ``depth + 1`` — nested under an ``if`` (or a loop, or
    another ``with``) the body came back at the SAME depth, so the
    doctrine's own remedy was reported as a depth-0 write-then-raise. And
    ``Try.handlers`` was never entered, so an ``except`` body's raises and
    writes were never linted. One uniform walk now: every nested
    statement list is entered at its parent's depth, and an atomic
    ``with`` raises the depth for its body wherever it sits."""
    depths: dict[int, int] = {}

    def walk(body: list[ast.stmt], depth: int) -> None:
        for stmt in body:
            depths[id(stmt)] = depth
            inner = depth + 1 if _is_atomic_with(stmt) else depth
            walk(list(_nested_statements(stmt)), inner)

    # P334/F1: a decorated method's whole body sits at depth 1
    walk(func.body, 1 if _has_atomic_decorator(func) else 0)
    return depths


def _statement_tree(body: list[ast.stmt]) -> Iterator[ast.stmt]:
    """Every statement under ``body`` — the list and, recursively, each
    member's own nested statements (never a nested ``def``/``class``)."""
    for stmt in body:
        yield stmt
        yield from _statement_tree(list(_nested_statements(stmt)))


def _parent_map(func: ast.FunctionDef | ast.AsyncFunctionDef) -> dict[int, ast.AST]:
    """node-id -> parent node, over the whole function subtree."""
    parents: dict[int, ast.AST] = {}
    for node in ast.walk(func):
        for child in ast.iter_child_nodes(node):
            parents[id(child)] = node
    return parents


# the Django database-error classes (``django.db.errors``) a handler may
# name — by class name, bare or attribute-qualified
_DB_ERROR_HANDLERS = frozenset(
    {
        "DatabaseError",
        "InterfaceError",
        "DataError",
        "OperationalError",
        "IntegrityError",
        "InternalError",
        "ProgrammingError",
        "NotSupportedError",
    }
)


def _handler_catches_db_errors_only(handler: ast.ExceptHandler) -> bool:
    """``except IntegrityError:`` — or a tuple of database-error classes
    alone. Such a handler can run only after a statement FAILED at the
    database, never with the request transaction intact. A bare
    ``except``, a non-database class or a mixed tuple may run with the
    transaction intact."""
    caught = handler.type
    if caught is None:
        return False
    for name in caught.elts if isinstance(caught, ast.Tuple) else [caught]:
        if isinstance(name, ast.Name):
            leaf = name.id
        elif isinstance(name, ast.Attribute):
            leaf = name.attr
        else:
            return False
        if leaf not in _DB_ERROR_HANDLERS:
            return False
    return True


def _failed_try_body(stmt: ast.Raise, parents: dict[int, ast.AST]) -> set[int]:
    """The statement ids of the ``try`` body whose database-error handler
    owns ``stmt`` — empty unless ``stmt`` sits in such a handler.

    Why the body's writes are not predecessors of that raise: the handler
    runs because one of them FAILED. ``Model.save_base`` wraps every save
    in ``transaction.mark_for_rollback_on_error`` (any exception inside
    an atomic block sets ``needs_rollback``) and the server has aborted
    the transaction besides — the request-level ATOMIC_REQUESTS block
    ROLLS BACK when the handled refusal becomes a normal response, so
    nothing commits behind it. Reporting the pair (the live tree's
    ``update_organisation``: ``org.save()`` then ``raise ValidationError``
    in its own ``except IntegrityError``) is a false positive against the
    rule's own premise. Writes BEFORE the ``try`` stay predecessors: the
    savepoint-recovered shape (the try's write inside its own
    ``transaction.atomic()``) leaves the transaction intact and commits
    them behind the refusal."""
    node: ast.AST | None = stmt
    while node is not None and not isinstance(node, ast.ExceptHandler):
        node = parents.get(id(node))
    if node is None or not _handler_catches_db_errors_only(node):
        return set()
    try_node = parents.get(id(node))
    if not isinstance(try_node, (ast.Try, ast.TryStar)):
        return set()
    return {id(inner) for inner in _statement_tree(try_node.body)}


def _line_has_marker(source_lines: list[str], lineno: int) -> bool:
    """The write line, or the comment line(s) immediately above it, carry
    the intent marker. A multi-line call puts ``.update(`` on the first
    line while the marker sits on the preceding comment line (the repo's
    own commenting convention). lineno is 1-based."""
    for cand in (lineno, lineno - 1, lineno - 2):
        if 1 <= cand <= len(source_lines):
            if INTENT_MARKER in source_lines[cand - 1]:
                return True
    return False


def check_file(path: Path) -> list[str]:
    """Lint one service module; return the violation report lines."""
    source = path.read_text(encoding="utf-8")
    source_lines = source.splitlines()
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"{path}: UNPARSEABLE ({exc})"]

    findings: list[str] = []
    aliases = _import_aliases(tree)
    for func in ast.walk(tree):
        if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        depths = _build_depths(func)
        parents = _parent_map(func)
        # the flat statement order; a write "precedes" the raise when it
        # appears earlier in the walk. A raise at depth >= 1 sits INSIDE a
        # transaction.atomic() block — the pair is atomic by construction,
        # never a finding (the doctrine's own remedy). Only a raise at the
        # function's depth 0 (outside ANY atomic) can leave the caller's
        # partial state committed behind it.
        body_stmts: list[ast.stmt] = []
        for node in ast.walk(func):
            if isinstance(node, ast.stmt) and id(node) in depths:
                body_stmts.append(node)
        ordered = sorted(body_stmts, key=lambda s: (s.lineno, s.col_offset))
        for stmt in ordered:
            if not isinstance(stmt, ast.Raise) or not _is_typed_raise(stmt, aliases):
                continue
            if _atomic_depth(stmt, depths) >= 1:
                continue  # the raise sits inside its own atomic() — safe
            # walk backward over the depth-0 predecessors
            idx = ordered.index(stmt)
            failed_body = _failed_try_body(stmt, parents)
            for prev in reversed(ordered[:idx]):
                if _atomic_depth(prev, depths) != 0 or id(prev) in failed_body:
                    continue
                for write_lineno, method in _write_sites(prev):
                    if _line_has_marker(source_lines, write_lineno):
                        continue  # the documented escape hatch
                    findings.append(
                        f"{path}:{write_lineno}: `{func.name}` — a .{method}() "
                        f"write precedes the typed raise at line {stmt.lineno} "
                        "outside transaction.atomic() — ATOMIC_REQUESTS commits "
                        "the partial state behind the refusal (audit 1's L-10); "
                        "wrap the write+raise pair in its own "
                        "transaction.atomic(), or mark the write line with "
                        f"`# {INTENT_MARKER} <why>` if the commit is intentional"
                    )
    return findings


def service_files(explicit: list[Path] | None = None) -> list[Path]:
    """The lint's scope: the service modules (apps/backend/apps/*/services/
    *.py), or the caller's explicit paths (the self-proof fixtures)."""
    if explicit:
        return [Path(p) for p in explicit]
    backend = REPO / "apps" / "backend"
    return sorted(
        p
        for p in (backend / "apps").glob("*/services/*.py")
        if p.is_file()
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check",
        nargs="*",
        metavar="PATH",
        help="lint the service tree, or the given files (the self-proof shape)",
    )
    args = parser.parse_args(argv)
    if args.check is None:
        parser.error("use --check [file ...]")

    paths = service_files(args.check or None)
    findings: list[str] = []
    for path in paths:
        findings.extend(check_file(path))

    if findings:
        print(f"ATOMIC-ERROR LINT — {len(findings)} finding(s):")
        for line in findings:
            print(f"  {line}")
        return 1
    print(f"ATOMIC-ERROR LINT OK — {len(paths)} service module(s) clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
