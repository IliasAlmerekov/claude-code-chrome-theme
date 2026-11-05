"""Write pixel-art grids as PNG files with the standard library only.

A grid is a list of rows; each row is a list of colors. Colors are RGB or RGBA
tuples, and every cell becomes a square of `cell` by `cell` pixels with no
smoothing.
"""

import struct
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def hex_color(value, alpha=None):
    """Turn "RRGGBB" into an RGB tuple, or RGBA when alpha is given."""
    rgb = tuple(bytes.fromhex(value.lstrip("#")))
    return rgb if alpha is None else rgb + (alpha,)


def write_png(path, grid, cell=1):
    channels = len(grid[0][0])
    color_type = {3: 2, 4: 6}[channels]
    width, height = len(grid[0]) * cell, len(grid) * cell

    raw = bytearray()
    for row in grid:
        line = bytearray(b"\0")
        for color in row:
            line.extend(bytes(color) * cell)
        raw.extend(bytes(line) * cell)

    def chunk(kind, body):
        crc = zlib.crc32(kind + body) & 0xFFFFFFFF
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", crc)

    header = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    Path(path).write_bytes(
        PNG_SIGNATURE
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )
    return width, height
