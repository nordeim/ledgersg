"""P166 Leg E: the mechanical defs pass — AST-exact, position-aware.

The five files' untyped method params get their honest types:
  request -> Request · org_id/contact_id/etc -> UUID (the <uuid:> converter's
  runtime truth) · the special shapes handled by name.
"""
import ast
from pathlib import Path

FILES = [
    "apps/core/views/pdpa.py",
    "apps/core/views/organisations.py",
    "apps/core/views/fiscal.py",
    "apps/core/views/audit_log.py",
    "apps/peppol/views.py",
]

# per-def special annotations (name -> param type map), None = skip (returns only)
SPECIAL = {
    "_enforce_ip_ratelimit": {"request": "Request", "view_method": "Callable[..., object]"},
    "_csv_value": {"row": "AuditEventLog"},
    "_check_permission": {"request": "Request"},
}

PATH_PARAMS = {
    "org_id", "contact_id", "consent_id", "breach_id",
    "year_id", "period_id", "membership_id", "invitation_id",
}


def ann_str(node):
    return ast.unparse(node) if node else None


for path in FILES:
    src = Path(path).read_text()
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)
    edits = []  # (line_idx, old, new) applied bottom-up

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.name == "__init__":
            continue
        sig_line_idx = node.lineno - 1
        sig_line = lines[sig_line_idx]
        # only touch the def line if an untyped param sits on it
        changed = sig_line
        for a in list(node.args.args) + list(node.args.kwonlyargs):
            if a.arg == "self" or a.annotation is not None:
                continue
            ty = None
            if node.name in SPECIAL and a.arg in SPECIAL[node.name]:
                ty = SPECIAL[node.name][a.arg]
            elif a.arg == "request":
                ty = "Request"
            elif a.arg in PATH_PARAMS:
                ty = "UUID"
            elif a.arg == "key":
                ty = "str"
            if ty is None:
                continue
            # position-aware replace: the bare param name on this line
            old = f"def {node.name}(" if False else None
            changed = changed.replace(f" {a.arg},", f" {a.arg}: {ty},")
            changed = changed.replace(f" {a.arg})", f" {a.arg}: {ty})")
            changed = changed.replace(f",{a.arg},", f", {a.arg}: {ty},")
            changed = changed.replace(f",{a.arg})", f", {a.arg}: {ty})")
            # signature split across two lines: "def name(self,\n        request,"
            if changed == sig_line:
                # maybe the param sits on the NEXT line
                nxt_idx = node.lineno  # 0-based next
                if nxt_idx < len(lines):
                    nxt = lines[nxt_idx]
                    n2 = nxt
                    for a2 in list(node.args.args) + list(node.args.kwonlyargs):
                        if a2.arg == "self" or a2.annotation is not None:
                            continue
                        t2 = None
                        if node.name in SPECIAL and a2.arg in SPECIAL[node.name]:
                            t2 = SPECIAL[node.name][a2.arg]
                        elif a2.arg == "request":
                            t2 = "Request"
                        elif a2.arg in PATH_PARAMS:
                            t2 = "UUID"
                        if t2 and f"{a2.arg}," in n2 and f"{a2.arg}:" not in n2:
                            n2 = n2.replace(f"{a2.arg},", f"{a2.arg}: {t2},")
                    if n2 != nxt:
                        edits.append((nxt_idx, nxt, n2))
        if changed != sig_line:
            edits.append((sig_line_idx, sig_line, changed))

    for idx, old, new in sorted(edits, reverse=True):
        assert old in lines[idx], (path, idx, old)
        lines[idx] = new
    Path(path).write_text("".join(lines))
    print(f"{path}: {len(edits)} def lines annotated")
