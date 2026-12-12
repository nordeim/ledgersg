#!/usr/bin/env python3
"""P196 — the session-399 screenshot verifier (the p195 shape).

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
    (2267, "login"),
    (2268, "dashboard"),
    (2269, "reports"),
    (2270, "invoices"),
    (2271, "banking"),
    (2272, "ledger"),
    (2273, "settings"),
    (2274, "mobile_nav"),
    (2275, "mobile_nav_open"),
]


def main() -> int:
    failures: list[str] = []
    for slot, surface in SERIES:
        name = f"{slot}_{surface}_session399.png"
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
            print(
                f"  OK {name} — {width}x{height}, {size:,} bytes, "
                f"non-white {non_white:.1%}"
            )
    if failures:
        print("\nFAILURES:")
        for f in failures:
            print(f"  {f}")
        return 1
    print(f"\nall {len(SERIES)} session-399 captures pixel-verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
