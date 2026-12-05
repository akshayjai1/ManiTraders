"""Generate the two solid-colour PWA launcher icons using only Python's stdlib."""
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "static" / "img"


def png_chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def render(size):
    forest = (23, 59, 53, 255)
    cream = (245, 243, 237, 255)
    copper = (214, 177, 143, 255)
    pixels = bytearray(forest * (size * size))
    def rect(x1, y1, x2, y2, color):
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(size, x2), min(size, y2)
        for y in range(y1, y2):
            start = (y * size + x1) * 4
            pixels[start:start + (x2 - x1) * 4] = bytes(color) * (x2 - x1)
    rect(size * 26 // 100, size * 25 // 100, size * 74 // 100, size * 39 // 100, cream)
    rect(size * 43 // 100, size * 37 // 100, size * 57 // 100, size * 76 // 100, cream)
    rect(size * 63 // 100, size * 62 // 100, size * 77 // 100, size * 76 // 100, (189, 200, 177, 255))
    rect(size * 63 // 100, size * 25 // 100, size * 77 // 100, size * 39 // 100, copper)
    rows = b"".join(b"\x00" + pixels[y * size * 4:(y + 1) * size * 4] for y in range(size))
    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header) + png_chunk(b"IDAT", zlib.compress(rows, 9)) + png_chunk(b"IEND", b"")


OUT.mkdir(parents=True, exist_ok=True)
for dimension in (192, 512):
    (OUT / f"app-icon-{dimension}.png").write_bytes(render(dimension))
