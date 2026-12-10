"""P164: the serializers type-arg pass — AST-based, position-aware.

The mechanical family: `class X(serializers.ModelSerializer):` ->
`class X(serializers.ModelSerializer[TheModel]):` and
`class X(serializers.Serializer):` ->
`class X(serializers.Serializer[dict[str, Any]]):` — the codebase's own
convention (core/serializers/auth.py + organisation.py), with the model
inferred from the class's Meta.model or an explicit map.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path


def class_def_for(source: str, line: int) -> ast.ClassDef | None:
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.lineno == line:
            return node
    return None


def model_name_of(node: ast.ClassDef) -> str | None:
    """Extract Meta.model's name (the class's own declaration)."""
    for stmt in node.body:
        if isinstance(stmt, ast.ClassDef) and stmt.name == "Meta":
            for sub in stmt.body:
                if isinstance(sub, ast.Assign):
                    for t in sub.targets:
                        if isinstance(t, ast.Name) and t.id == "model":
                            if isinstance(sub.value, ast.Name):
                                return sub.value.id
                            if isinstance(sub.value, ast.Attribute):
                                return ast.unparse(sub.value)
    return None


def patch_file(path: str, extra_model: dict[str, str] | None = None) -> int:
    extra_model = extra_model or {}
    p = Path(path)
    src = p.read_text()
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)
    # collect (line_index, replacement) edits from the BOTTOM up
    edits: list[tuple[int, str]] = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        for base in node.bases:
            # the un-parameterized bases: ModelSerializer / Serializer
            if (
                isinstance(base, ast.Attribute)
                and isinstance(base.value, ast.Name)
                and base.value.id == "serializers"
                and base.attr in ("ModelSerializer", "Serializer")
            ):
                model = model_name_of(node) or extra_model.get(node.name)
                if base.attr == "ModelSerializer":
                    param = model  # must be known
                else:
                    param = "dict[str, Any]"
                # the class line: append [param] to the base
                cls_line = lines[node.lineno - 1]
                old = f"serializers.{base.attr}):"
                new = f"serializers.{base.attr}[{param}]):"
                assert old in cls_line, f"{path}:{node.lineno}: {cls_line!r}"
                edits.append((node.lineno - 1, cls_line.replace(old, new, 1)))
                break
    for idx, newline in reversed(edits):
        lines[idx] = newline
    p.write_text("".join(lines))
    return len(edits)


if __name__ == "__main__":
    target = sys.argv[1]
    extras = {}
    for pair in sys.argv[2:]:
        k, v = pair.split("=", 1)
        extras[k] = v
    n = patch_file(target, extras)
    print(f"{target}: {n} class heads parameterized")
