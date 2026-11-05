"""Draw the new tab page scene as exact pixel art.

Uses only the standard library. The scene is a set of character maps, one
character per grid cell, so every edge lands on the grid and every color comes
from the theme palette. The mascot map follows the Claude Code SVG logo
(viewBox 0 0 24 24, one cell = 1.5 units).

The image keeps an empty margin on the left and bottom edges and is meant for
"ntp_background_alignment": "bottom left".

Usage:
    python3 tools/draw_ntp.py dark dark/images/ntp.png [--cell 14]
    python3 tools/draw_ntp.py light light/images/ntp.png [--cell 14]
"""

import argparse
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "pixelpng", Path(__file__).with_name("pixelpng.py")
)
pixelpng = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pixelpng)

# Map characters: "." background, "O" accent, "G" gray, "S" screen,
# "W" mug, "K" ink, "Z" sleeping letters.
PALETTES = {
    "dark": {
        ".": "1F1E1C",
        "O": "D97757",
        "G": "B1ADA1",
        "S": "2B2A27",
        "W": "F4F3EE",
        "K": "1F1E1C",
        "Z": "B1ADA1",
    },
    "light": {
        ".": "F4F3EE",
        "O": "C15F3C",
        "G": "B1ADA1",
        "S": "2B2A27",
        "W": "2B2A27",
        "K": "1F1E1C",
        "Z": "6B675E",
    },
}

# Every sprite stands on the same ground row: its last line is the bottom row.
MASCOT_AWAKE = [
    "..OOOOOOOOOOOO..",
    "..OOOOOOOOOOOO..",
    "..OO.OOOOOO.OO..",
    "..OO.OOOOOO.OO..",
    "OOOOOOOOOOOOOOOO",
    "OOOOOOOOOOOOOOOO",
    "..OOOOOOOOOOOO..",
    "..OOOOOOOOOOOO..",
    "...O.O....O.O...",
    "...O.O....O.O...",
]

MASCOT_ASLEEP = [
    "..OOOOOOOOOOOO..",
    "..OOOOOOOOOOOO..",
    "..OOOOOOOOOOOO..",
    "..OKKOOOOOOKKO..",
    "OOOOOOOOOOOOOOOO",
    "OOOOOOOOOOOOOOOO",
    "..OOOOOOOOOOOO..",
    "..OOOOOOOOOOOO..",
    "...O.O....O.O...",
    "...O.O....O.O...",
]

LAPTOP_OPEN = [
    ".GGGGGGGGGG.",
    ".GSSSSSSSSG.",
    ".GSOSSSSSSG.",
    ".GSSOSSSSSG.",
    ".GSOSSOOSSG.",
    ".GGGGGGGGGG.",
    "GGGGGGGGGGGG",
]

LAPTOP_CLOSED = [
    ".SSSSSSSSSS.",
    "GGGGGGGGGGGG",
]

MUG_STEAM = [
    "...G..",
    "..G...",
    "...G..",
    "WWWWWW",
    "WWWW.W",
    "WWWWWW",
    "WWWW..",
]

MUG = MUG_STEAM[3:]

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

LETTER_Z = ["ZZZZ", "..Z.", ".Z..", "ZZZZ"]

# Each scene is a row of sprites. A sprite may carry floating layers placed at
# (dx, dy) from its top-left corner, like the "z" letters over the sleeper.
SCENES = {
    "dark": [
        (MASCOT_AWAKE, []),
        (LAPTOP_OPEN, []),
        (MUG_STEAM, []),
        (PLANT, []),
    ],
    "light": [
        (MASCOT_ASLEEP, [(LETTER_Z, 17, -3), (LETTER_Z, 20, -8), (LETTER_Z, 23, -13)]),
        (LAPTOP_CLOSED, []),
        (MUG, []),
    ],
}

GAP = 1          # empty cells between sprites
MARGIN_LEFT = 6  # empty cells before the mascot
MARGIN_TOP = 2
MARGIN_BOTTOM = 7  # keeps the scene above Chrome's footer
MARGIN_RIGHT = 2


def compose(scene):
    ground_height = max(len(sprite) for sprite, _ in scene)
    # Room above the tallest sprite for floating layers.
    lift = max([0] + [-(dy) - (ground_height - len(sprite))
                      for sprite, layers in scene for _, _, dy in layers])
    height = ground_height + lift
    width = (MARGIN_LEFT + MARGIN_RIGHT + GAP * (len(scene) - 1)
             + sum(len(sprite[0]) for sprite, _ in scene))
    rows = MARGIN_TOP + height + MARGIN_BOTTOM
    grid = [["."] * width for _ in range(rows)]

    def paint(sprite, left, top):
        for dy, line in enumerate(sprite):
            for dx, ch in enumerate(line):
                if ch != ".":
                    grid[top + dy][left + dx] = ch

    x = MARGIN_LEFT
    ground = MARGIN_TOP + height - 1
    for sprite, layers in scene:
        top = ground - len(sprite) + 1
        paint(sprite, x, top)
        for layer, dx, dy in layers:
            paint(layer, x + dx, top + dy)
        x += len(sprite[0]) + GAP
    return grid


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("theme", choices=sorted(SCENES))
    parser.add_argument("out")
    parser.add_argument("--cell", type=int, default=14, help="size of one grid cell in px")
    args = parser.parse_args()

    palette = {k: pixelpng.hex_color(v) for k, v in PALETTES[args.theme].items()}
    grid = compose(SCENES[args.theme])
    width, height = pixelpng.write_png(args.out, [[palette[ch] for ch in line] for line in grid], args.cell)
    print(f"{args.out}: {width}x{height} px, grid {len(grid[0])}x{len(grid)}")
    for line in grid:
        print("  " + "".join(line))


if __name__ == "__main__":
    main()
