"""P178 (session 365) screenshot pixel verification — the 2017-series.

The repo convention (P86/F-13 T3, the P141 decoder fix): every capture
must be a real, non-blank image (per-pixel variance above 30) AND
md5-unique across the set (the P141-era duplicate catch). The 9
surfaces are the session_361 set's own shape (the next numbering
slot).
"""
import hashlib
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
SHOTS = [
    "2017_login_session365.png",
    "2018_dashboard_session365.png",
    "2019_reports_session365.png",
    "2020_invoices_session365.png",
    "2021_banking_session365.png",
    "2022_ledger_session365.png",
    "2023_settings_session365.png",
    "2024_mobile_nav_session365.png",
    "2025_mobile_nav_open_session365.png",
]


def decode_png(data: bytes):
    """Minimal PNG decoder for 8-bit RGB/RGBA (color types 2/6)."""
    pos = 8
    width = height = bit_depth = color_type = None
    raw = b""
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            width, height, bit_depth, color_type = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            raw += chunk
        pos += 12 + length
    if width is None:
        raise ValueError("no IHDR")
    if bit_depth != 8 or color_type not in (2, 6):
        raise ValueError(f"unsupported png shape: depth={bit_depth} color={color_type}")
    stride = width * (4 if color_type == 6 else 3)
    expected = stride * height
    flat = zlib.decompress(raw)
    if len(flat) < expected:
        raise ValueError(f"truncated pixel data: {len(flat)} < {expected}")
    return width, height, flat, stride


def main() -> int:
    md5s: dict[str, str] = {}
    for name in SHOTS:
        path = OUT / name
        if not path.exists():
            print(f"MISSING {name}")
            return 1
        data = path.read_bytes()
        if len(data) < 1000:
            print(f"SUSPICIOUSLY SMALL {name}: {len(data)} bytes")
            return 1
        width, height, flat, stride = decode_png(data)
        # the variance gate (the non-blank proof): sample every 7th pixel
        n = 0
        acc = 0.0
        acc2 = 0.0
        for y in range(0, height, 3):
            base = y * stride
            for x in range(0, width * 3, 21):
                acc += flat[base + x]
                acc2 += flat[base + x] ** 2
                n += 1
        mean = acc / n
        variance = acc2 / n - mean * mean
        if variance < 30:
            print(f"BLANK-LOOKING {name}: variance={variance:.1f}")
            return 1
        md5 = hashlib.md5(data).hexdigest()
        md5s[name] = md5
        print(f"OK {name}: {width}x{height}, variance={variance:.0f}")
    if len(set(md5s.values())) != len(md5s):
        print("DUPLICATES in the set:")
        seen: dict[str, str] = {}
        for name, md5 in md5s.items():
            if md5 in seen:
                print(f"  {name} == {seen[md5]}")
            seen[md5] = name
        return 1
    print(f"VERIFIED — {len(SHOTS)}/{len(SHOTS)} real, unique captures (the session 365 set)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
