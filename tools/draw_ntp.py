"""Draw the new tab page scene as exact pixel art.

Uses only the standard library. The scene is a set of character maps, one
character per grid cell, so every edge lands on the grid and every color comes
from the theme palette. The mascot map follows the Claude Code SVG logo
(viewBox 0 0 24 24, one cell = 1.5 units).

The image keeps an empty margin on the left and bottom edges and is meant for
"ntp_background_alignment": "bottom left".

Usage:
    python3 tools/draw_ntp.py dark dark/images/ntp.png [--cell 14]
"""

import argparse
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "clean_ntp", Path(__file__).with_name("clean_ntp.py")
)
clean_ntp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(clean_ntp)

# Map characters: "." background, "O" accent, "G" gray, "S" screen, "W" light.
PALETTES = {
    "dark": {
        ".": "1F1E1C",
        "O": "D97757",
        "G": "B1ADA1",
        "S": "2B2A27",
        "W": "F4F3EE",
    },
}

# Every sprite stands on the same ground row: its last line is the bottom row.
MASCOT = [
    "..############..",
    "..############..",
    "..##.######.##..",
    "..##.######.##..",
    "################",
    "################",
    "..############..",
    "..############..",
    "...#.#....#.#...",
    "...#.#....#.#...",
]

LAPTOP = [
    ".GGGGGGGGGG.",
    ".GSSSSSSSSG.",
    ".GSOSSSSSSG.",
    ".GSSOSSSSSG.",
    ".GSOSSOOSSG.",
    ".GGGGGGGGGG.",
    "GGGGGGGGGGGG",
]

MUG = [
    "...G..",
    "..G...",
    "...G..",
    "WWWWWW",
    "WWWW.W",
    "WWWWWW",
    "WWWW..",
]

PLANT = [
    "...GG..",
    "GG.GG..",
    "GG.G.GG",
    ".G.G.GG",
    "..GGG..",
    "OOOOOOO",
    ".OOOOO.",
    ".OOOOO.",
    "..OOO..",
]

SCENE = [
    # (sprite, character that stands for the accent "O" in this sprite)
    (MASCOT, "#"),
    (LAPTOP, "O"),
    (MUG, "O"),
    (PLANT, "O"),
]

GAP = 1          # empty cells between sprites
MARGIN_LEFT = 6  # empty cells before the mascot
MARGIN_TOP = 2
MARGIN_BOTTOM = 7  # keeps the scene above Chrome's footer
MARGIN_RIGHT = 2


def compose():
    height = max(len(sprite) for sprite, _ in SCENE)
    width = (MARGIN_LEFT + MARGIN_RIGHT + GAP * (len(SCENE) - 1)
             + sum(len(sprite[0]) for sprite, _ in SCENE))
    rows = MARGIN_TOP + height + MARGIN_BOTTOM
    grid = [["."] * width for _ in range(rows)]

    x = MARGIN_LEFT
    ground = MARGIN_TOP + height - 1
    for sprite, accent in SCENE:
        top = ground - len(sprite) + 1
        for dy, line in enumerate(sprite):
            for dx, ch in enumerate(line):
                if ch != ".":
                    grid[top + dy][x + dx] = "O" if ch == accent else ch
        x += len(sprite[0]) + GAP
    return grid


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("theme", choices=sorted(PALETTES))
    parser.add_argument("out")
    parser.add_argument("--cell", type=int, default=14, help="size of one grid cell in px")
    args = parser.parse_args()

    palette = {k: clean_ntp.hex_rgb(v) for k, v in PALETTES[args.theme].items()}
    grid = compose()
    rows = []
    for line in grid:
        row = [palette[ch] for ch in line for _ in range(args.cell)]
        rows.extend([row] * args.cell)
    clean_ntp.write_rgb_png(args.out, rows)
    print(f"{args.out}: {len(rows[0])}x{len(rows)} px, grid {len(grid[0])}x{len(grid)}")
    for line in grid:
        print("  " + "".join(line))


if __name__ == "__main__":
    main()
