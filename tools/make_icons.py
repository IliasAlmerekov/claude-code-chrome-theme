"""Cut a pixel-art PNG drawn on a 16x16 grid into Chrome theme icons.

Uses only the standard library. Reads an 8-bit, non-interlaced RGB or RGBA PNG
whose width and height are a multiple of 16, takes the color at the center of
each grid cell, and writes icon16.png, icon48.png and icon128.png with
nearest-neighbor scaling.

Usage:
    python3 tools/make_icons.py SOURCE.png OUT_DIR [--key RRGGBB]

--key makes every cell of that exact color transparent. Use it when the source
has an opaque background instead of real transparency.
"""

import argparse
import struct
import sys
import zlib
from pathlib import Path

GRID = 16
SIZES = (16, 48, 128)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png(path):
    data = Path(path).read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        sys.exit(f"{path}: not a PNG file")

    pos = len(PNG_SIGNATURE)
    idat = b""
    header = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        kind = data[pos + 4 : pos + 8]
        body = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat += body
        elif kind == b"IEND":
            break

    width, height, depth, color_type, _, _, interlace = header
    if depth != 8 or interlace != 0 or color_type not in (2, 6):
        sys.exit(
            f"{path}: need an 8-bit non-interlaced RGB or RGBA PNG, "
            f"got depth={depth} color_type={color_type} interlace={interlace}"
        )

    channels = 4 if color_type == 6 else 3
    stride = width * channels
    raw = zlib.decompress(idat)
    rows = []
    prev = bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        filter_type = raw[start]
        line = bytearray(raw[start + 1 : start + 1 + stride])
        unfilter(line, prev, filter_type, channels)
        rows.append(line)
        prev = line

    pixels = []
    for line in rows:
        row = []
        for x in range(width):
            px = tuple(line[x * channels : (x + 1) * channels])
            row.append(px if channels == 4 else px + (255,))
        pixels.append(row)
    return width, height, pixels, channels == 4


def unfilter(line, prev, filter_type, bpp):
    for i in range(len(line)):
        left = line[i - bpp] if i >= bpp else 0
        up = prev[i]
        up_left = prev[i - bpp] if i >= bpp else 0
        if filter_type == 1:
            line[i] = (line[i] + left) & 0xFF
        elif filter_type == 2:
            line[i] = (line[i] + up) & 0xFF
        elif filter_type == 3:
            line[i] = (line[i] + (left + up) // 2) & 0xFF
        elif filter_type == 4:
            p = left + up - up_left
            pa, pb, pc = abs(p - left), abs(p - up), abs(p - up_left)
            pred = left if pa <= pb and pa <= pc else up if pb <= pc else up_left
            line[i] = (line[i] + pred) & 0xFF


def write_png(path, grid, size):
    scale = size // GRID
    raw = bytearray()
    for y in range(size):
        raw.append(0)
        for x in range(size):
            raw.extend(grid[y // scale][x // scale])
    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)

    def chunk(kind, body):
        crc = zlib.crc32(kind + body) & 0xFFFFFFFF
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", crc)

    Path(path).write_bytes(
        PNG_SIGNATURE
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def sample_grid(width, height, pixels):
    if width != height or width % GRID:
        sys.exit(f"source is {width}x{height}, need a square multiple of {GRID}")
    cell = width // GRID
    grid = []
    uneven = 0
    for gy in range(GRID):
        row = []
        for gx in range(GRID):
            x0, y0 = gx * cell, gy * cell
            center = pixels[y0 + cell // 2][x0 + cell // 2]
            inset = max(1, cell // 8)
            probes = [
                pixels[y0 + inset][x0 + inset],
                pixels[y0 + inset][x0 + cell - 1 - inset],
                pixels[y0 + cell - 1 - inset][x0 + inset],
                pixels[y0 + cell - 1 - inset][x0 + cell - 1 - inset],
            ]
            if any(p != center for p in probes):
                uneven += 1
            row.append(center)
        grid.append(row)
    return grid, uneven


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source")
    parser.add_argument("out_dir")
    parser.add_argument("--key", help="hex color to turn transparent, e.g. FFFFFF")
    args = parser.parse_args()

    width, height, pixels, has_alpha = read_png(args.source)
    grid, uneven = sample_grid(width, height, pixels)

    if args.key:
        key = tuple(bytes.fromhex(args.key))
        grid = [[(0, 0, 0, 0) if px[:3] == key else px for px in row] for row in grid]

    colors = sorted({px for row in grid for px in row})
    print(f"{args.source}: {width}x{height}, alpha channel: {has_alpha}")
    print(f"  cells with uneven color: {uneven} of {GRID * GRID}")
    for px in colors:
        print(f"  #{px[0]:02X}{px[1]:02X}{px[2]:02X} alpha={px[3]}")

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for size in SIZES:
        write_png(out / f"icon{size}.png", grid, size)
    print(f"  wrote icon16.png, icon48.png, icon128.png to {out}")


if __name__ == "__main__":
    main()
