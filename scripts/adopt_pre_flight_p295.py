#!/usr/bin/env python3
"""P295/Wave F2 — the 17 siblings adopt the shared ordered-history gate.

Per file: (1) the module-level import + sys.path shim; (2) the
RUNG_VERSION constant (the stamp literal hoisted — one source of
truth); (3) the DB loop rides gated_databases(...); (4) the stamp
reads RUNG_VERSION. Family-specific anchors verified before every
edit; the driver refuses (no write) on any anchor mismatch.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"

IMPORT_BLOCK = '''

# P295/Wave F2 (the register's standing row — the P289/L-2 class
# closed family-wide): the shared ordered-history pre-flight gate.
# The loop idiom rides gated_databases; an already-ahead volume is
# SKIPPED typed (the DDL never moves an object a newer rung governs),
# a refused volume is fatal, an all-ahead run answers exit 3 before
# any stamp.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import gated_databases  # noqa: E402
'''

# (script, rung_version, loop_old, loop_new, anchor_for_import_after)
PLANS: list[dict[str, str]] = []


def plan(script: str, version: str, family: str) -> None:
    PLANS.append(
        {"script": script, "version": version, "family": family}
    )


for s, v in (
    ("apply_p244_rung.py", "1.2.83"),
    ("apply_p245_rung.py", "1.2.84"),
    ("apply_p249_rung.py", "1.2.85"),
    ("apply_p251_rung.py", "1.2.86"),
):
    plan(s, v, "conf")
for s, v in (
    ("apply_p258_rung.py", "1.2.87"),
    ("apply_p264_rung.py", "1.2.88"),
    ("apply_p265_rung.py", "1.2.89"),
    ("apply_p278_rung.py", "1.2.92"),
    ("apply_p279_rung.py", "1.2.93"),
):
    plan(s, v, "dbs")
for s, v in (
    ("apply_p274_rung.py", "1.2.90"),
    ("apply_p275_rung.py", "1.2.91"),
    ("apply_p280_rung.py", "1.2.94"),
    ("apply_p281_rung.py", "1.2.95"),
    ("apply_p282_rung.py", "1.2.96"),
    ("apply_p285_rung.py", "1.2.97"),
    ("apply_p286_rung.py", "1.2.98"),
):
    plan(s, v, "inline")
plan("apply_p253_rung.py", "1.2.87", "p253")

changed: list[str] = []
for p in PLANS:
    script, version, family = p["script"], p["version"], p["family"]
    label = script.replace("_rung.py", "")
    path = SCRIPTS / script
    src = path.read_text(encoding="utf-8")

    # --- (1) the import block: after the LAST module-level import ---
    if "from _rung_pre_flight import gated_databases" in src:
        print(f"  {script}: already adopted (skip)")
        continue
    lines = src.splitlines(keepends=True)
    last_import = 0
    for i, ln in enumerate(lines):
        if re.match(r"^(import |from )[A-Za-z_.]", ln):
            last_import = i
    # insert after the import block (blank line follows imports)
    insert_at = last_import + 1
    # ensure `import sys` and `from pathlib import Path` exist
    needs_sys = not re.search(r"^import sys$", src, re.M)
    needs_path = not re.search(r"^from pathlib import Path$", src, re.M)
    prelude = ""
    if needs_sys:
        prelude += "import sys\n"
    if needs_path:
        prelude += "from pathlib import Path\n"
    block = prelude + IMPORT_BLOCK
    src = "".join(lines[:insert_at]) + block + "".join(lines[insert_at:])

    # --- (2) the RUNG_VERSION constant: before `def main` ---
    const = (
        f'RUNG_VERSION = "{version}"'
        "  # P295/F2: the one source of truth\n\n\n"
    )
    m = re.search(r"^def main\(", src, re.M)
    assert m, f"{script}: def main not found"
    src = src[: m.start()] + const + src[m.start() :]

    # --- (3) the loop wrap ---
    if family == "conf":
        old = 'for db in conf["databases"]:'
        new = (
            f'for db in gated_databases(\n'
            f'        conf["databases"], conf["psql"], env,\n'
            f'        RUNG_VERSION, "{label}",\n'
            f'    ):'
        )
        assert src.count(old) == 1, f"{script}: conf loop x{src.count(old)}"
        src = src.replace(old, new)
    elif family == "dbs":
        old = "for db in dbs:"
        new = (
            f"for db in gated_databases(\n"
            f"        dbs, psql, env, RUNG_VERSION, \"{label}\",\n"
            f"    ):"
        )
        assert src.count(old) == 1, f"{script}: dbs loop x{src.count(old)}"
        src = src.replace(old, new)
    elif family == "inline":
        # the multiline inline list: [ ... ]:
        m2 = re.search(
            r"for db in \[\n(.*?)\n    \]:", src, re.S
        )
        assert m2, f"{script}: inline loop not found"
        inner = m2.group(1)
        new = (
            f"for db in gated_databases(\n"
            f"{inner.rstrip()}\n"
            f"        ].__class__([  # placeholder never used"
        )
        # simpler: wrap the existing list expression
        old_block = m2.group(0)
        list_expr = "[" + inner + "\n    ]"
        new_block = (
            f"for db in gated_databases(\n"
            f"        {list_expr},\n"
            f"        psql, env, RUNG_VERSION, \"{label}\",\n"
            f"    ):"
        )
        src = src.replace(old_block, new_block)
    elif family == "p253":
        old = "for db in dbs:"
        new = (
            f"for db in gated_databases(\n"
            f"        dbs, _psql_args()[0], dict(os.environ),\n"
            f"        RUNG_VERSION, \"{label}\",\n"
            f"    ):"
        )
        assert src.count(old) == 1, f"{script}: p253 loop x{src.count(old)}"
        src = src.replace(old, new)

    # --- (4) the stamp literal reads the constant ---
    old_stamp = f'"--rung-version", "{version}"],'
    new_stamp = '"--rung-version", RUNG_VERSION],'
    assert src.count(old_stamp) == 1, (
        f"{script}: stamp literal x{src.count(old_stamp)}"
    )
    src = src.replace(old_stamp, new_stamp)

    path.write_text(src, encoding="utf-8")
    changed.append(script)

print(f"{len(changed)} siblings adopted the shared gate:")
for s in changed:
    print(f"  {s}")
sys.exit(0)
