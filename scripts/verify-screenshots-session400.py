#!/usr/bin/env python3
"""P197 — the session-400 screenshot verifier (the p195/p196 shape).

Each capture must exist, be non-trivially sized, and carry REAL
pixels (not a blank/white frame — the renderer's own proof).
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

SHOTS = (
    Path(__file__).resolve().parents[1] / "docs" / "screenshots"
)
SERIES = [
    (2276, "login"),
    (2277, "dashboard"),
    (2278, "reports"),
    (2279, "invoices"),
    (2280, "banking"),
    (2281, "ledger"),
    (2282, "settings"),
    (2283, "mobile_nav"),
    (2284, "mobile_nav_open"),
]


def main() -> int:
    failures: list[str] = []
    for slot, surface in SERIES:
        name = f"{slot}_{surface}_session400.png"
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
        print(f"  OK {name} ({size // 1024} KB)")
    if failures:
        print("FAILURES:")
        for f in failures:
            print(f"  {f}")
        return 1
    print("9/9 pixel-verified — the session-400 surfaces stand.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
