#!/usr/bin/env python3
"""P198 — the session-402 screenshot verifier (the p197/session-400 shape).

Each capture must exist, be non-trivially sized, and carry REAL
pixels (not a blank/white frame — the renderer's own proof). The
uniqueness check (each hash distinct — the session-400 lesson: six
login-page repeats failed the identical-hash test) rides along.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from PIL import Image

SHOTS = (
    Path(__file__).resolve().parents[1] / "docs" / "screenshots"
)
SERIES = [
    (2285, "login"),
    (2286, "dashboard"),
    (2287, "reports"),
    (2288, "invoices"),
    (2289, "banking"),
    (2290, "ledger"),
    (2291, "settings"),
    (2292, "mobile_nav"),
    (2293, "mobile_nav_open"),
]


def main() -> int:
    failures: list[str] = []
    hashes: dict[str, str] = {}
    for slot, surface in SERIES:
        name = f"{slot}_{surface}_session402.png"
        path = SHOTS / name
        if not path.exists():
            failures.append(f"{name}: MISSING")
            continue
        size = path.stat().st_size
        if size < 20_000:
            failures.append(f"{name}: too small ({size} bytes)")
            continue
        with Image.open(path) as img:
            width, height = img.size
            small = img.convert("L").resize((160, 100))
            pixels = list(small.getdata())
            non_white = sum(1 for p in pixels if p < 245) / len(pixels)
            if non_white < 0.02:
                failures.append(
                    f"{name}: blank/near-blank (non-white {non_white:.3%}, "
                    f"{width}x{height})"
                )
                continue
            if surface.startswith("mobile_nav") and width != 375:
                failures.append(
                    f"{name}: mobile viewport expected 375 wide — got {width}"
                )
                continue
            digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
            if digest in hashes.values():
                failures.append(
                    f"{name}: IDENTICAL to a prior frame ({digest}) — the "
                    "session-400 repeat lesson"
                )
                continue
            hashes[name] = digest
        print(f"  OK {name} ({size // 1024} KB)")
    if failures:
        print("FAILURES:")
        for f in failures:
            print(f"  {f}")
        return 1
    print("9/9 pixel-verified (each frame distinct) — the session-402 surfaces stand.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
