"""Clean and recolor a generated new tab page image for a Chrome theme.

Uses only the standard library. Steps:

1. Snap every pixel to the nearest color of --src-bg and --palette. This removes
   the noise and compression artifacts that image models leave behind. Then
   repaint stray pixels left by anti-aliased edges.
2. Recolor. Background pixels connected to the image border become --bg.
   Background pixels enclosed by a shape (eye slits, a mug handle hole) also
   become --bg, unless --eyes says to keep them. Other colors follow --map,
   and --touching overrides --map for shapes that touch the outer background.
3. Crop the empty area above and to the right of the scene. The left and
   bottom edges stay, so the theme should use
   "ntp_background_alignment": "bottom left".

Usage:
    python3 tools/clean_ntp.py SOURCE.png OUT.png --src-bg F4F3EE --bg 1F1E1C \
        --palette C15F3C B1ADA1 1F1E1C FFFFFF \
        --map C15F3C:D97757 FFFFFF:F4F3EE --touching 1F1E1C:B1ADA1

Colors are hex without "#". --src-bg defaults to --bg, which only cleans
the image without recoloring it.
"""

import argparse
import importlib.util
import struct
import zlib
from collections import deque
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "make_icons", Path(__file__).with_name("make_icons.py")
)
make_icons = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(make_icons)


def hex_rgb(value):
    return tuple(bytes.fromhex(value.lstrip("#")))


def color_pairs(values):
    return {hex_rgb(a): hex_rgb(b) for a, b in (v.split(":") for v in values or [])}


def nearest(px, palette, cache):
    hit = cache.get(px)
    if hit is None:
        hit = min(palette, key=lambda c: sum((a - b) ** 2 for a, b in zip(px, c)))
        cache[px] = hit
    return hit


def despeckle(grid, rounds=5):
    """Repaint pixels with fewer than 3 same-colored 8-neighbors.

    Anti-aliased edges snap to stray single pixels and 1 px lines. A pixel that
    barely touches its own color takes the most common color around it.
    """
    height, width = len(grid), len(grid[0])
    for _ in range(rounds):
        changed = 0
        nxt = [row[:] for row in grid]
        for y in range(1, height - 1):
            for x in range(1, width - 1):
                me = grid[y][x]
                around = [grid[y + dy][x + dx]
                          for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]
                if around.count(me) >= 3:
                    continue
                best = max(set(around), key=around.count)
                if best != me:
                    nxt[y][x] = best
                    changed += 1
        grid = nxt
        if not changed:
            break
    return grid


def components(grid, color):
    """Yield 4-connected regions of one color as lists of (x, y)."""
    height, width = len(grid), len(grid[0])
    seen = [[False] * width for _ in range(height)]
    for sy in range(height):
        for sx in range(width):
            if seen[sy][sx] or grid[sy][sx] != color:
                continue
            seen[sy][sx] = True
            region, queue = [], deque([(sx, sy)])
            while queue:
                x, y = queue.popleft()
                region.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < width and 0 <= ny < height and not seen[ny][nx] \
                            and grid[ny][nx] == color:
                        seen[ny][nx] = True
                        queue.append((nx, ny))
            yield region


def neighbors_of(region, grid):
    height, width = len(grid), len(grid[0])
    inside = set(region)
    found = set()
    touches_border = False
    for x, y in region:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not (0 <= nx < width and 0 <= ny < height):
                touches_border = True
            elif (nx, ny) not in inside:
                found.add(grid[ny][nx])
    return found, touches_border


def write_rgb_png(path, rows):
    height, width = len(rows), len(rows[0])
    raw = bytearray()
    for row in rows:
        raw.append(0)
        for px in row:
            raw.extend(px)

    def chunk(kind, body):
        crc = zlib.crc32(kind + body) & 0xFFFFFFFF
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", crc)

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    Path(path).write_bytes(
        make_icons.PNG_SIGNATURE
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source")
    parser.add_argument("out")
    parser.add_argument("--bg", required=True, help="theme ntp_background")
    parser.add_argument("--src-bg", help="background color of the source image")
    parser.add_argument("--palette", nargs="+", required=True, help="scene colors in the source")
    parser.add_argument("--map", nargs="*", help="recolor everywhere, FROM:TO")
    parser.add_argument("--touching", nargs="*",
                        help="recolor shapes of FROM that touch the outer background, FROM:TO")
    parser.add_argument("--eyes",
                        help="BODY:FILL keeps enclosed background bordered only by BODY, painted FILL")
    parser.add_argument("--margin", type=int, default=32, help="empty px kept around the scene")
    args = parser.parse_args()

    bg = hex_rgb(args.bg)
    src_bg = hex_rgb(args.src_bg or args.bg)
    palette = [src_bg] + [hex_rgb(c) for c in args.palette]
    recolor = color_pairs(args.map)
    touching = color_pairs(args.touching)
    eyes = tuple(hex_rgb(c) for c in args.eyes.split(":")) if args.eyes else None

    width, height, pixels, _ = make_icons.read_png(args.source)
    cache = {}
    snapped = [[nearest(px[:3], palette, cache) for px in row] for row in pixels]
    snapped = despeckle(snapped)
    out = [[recolor.get(px, px) for px in row] for row in snapped]

    outer = set()
    for region in components(snapped, src_bg):
        found, at_border = neighbors_of(region, snapped)
        keep = eyes and not at_border and found == {eyes[0]}
        fill = eyes[1] if keep else bg
        for x, y in region:
            out[y][x] = fill
        if at_border:
            outer.update(region)

    for color, target in touching.items():
        for region in components(snapped, color):
            if any((nx, ny) in outer
                   for x, y in region
                   for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                for x, y in region:
                    out[y][x] = target

    xs, ys = [], []
    for y, row in enumerate(out):
        for x, px in enumerate(row):
            if px != bg:
                xs.append(x)
                ys.append(y)
    if not xs:
        raise SystemExit("no scene found: every pixel ended up as the background")

    right = min(width, max(xs) + 1 + args.margin)
    top = max(0, min(ys) - args.margin)
    cropped = [row[:right] for row in out[top:]]
    write_rgb_png(args.out, cropped)

    counts = {}
    for row in cropped:
        for px in row:
            counts[px] = counts.get(px, 0) + 1
    print(f"{args.source}: {width}x{height} -> {right}x{height - top}, saved {args.out}")
    print(f"  scene box: x {min(xs)}..{max(xs)}, y {min(ys)}..{max(ys)}")
    for px, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"  #{px[0]:02X}{px[1]:02X}{px[2]:02X}: {n} px")


if __name__ == "__main__":
    main()
