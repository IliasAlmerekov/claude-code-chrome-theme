"""Draw the theme icons (16, 48 and 128 px) as exact pixel art.

Uses only the standard library. Each icon is a 16x16 character map built on the
same mascot map as the new tab scene, which follows the Claude Code SVG logo.

Usage:
    python3 tools/draw_icons.py light light/icons
    python3 tools/draw_icons.py dark dark/icons
"""

import argparse
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "pixelpng", Path(__file__).with_name("pixelpng.py")
)
pixelpng = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pixelpng)

GRID = 16
SIZES = (16, 48, 128)

# Map characters: "." transparent, "O" accent, "K" ink, "W" cream, "G" gray.
PALETTES = {
    "light": {"O": "C15F3C", "K": "1F1E1C", "W": "F4F3EE", "G": "B1ADA1"},
    "dark": {"O": "D97757", "K": "1F1E1C", "W": "F4F3EE", "G": "B1ADA1"},
}

# Light: awake, exactly the Claude Code logo.
LIGHT = [
    "................",
    "................",
    "................",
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
    "................",
    "................",
    "................",
]

# Dark: asleep with closed eyes, a "z" floating above.
DARK = [
    "................",
    "...........GGGG.",
    ".............G..",
    "............G...",
    "...........GGGG.",
    "................",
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

MAPS = {"light": LIGHT, "dark": DARK}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("theme", choices=sorted(MAPS))
    parser.add_argument("out_dir")
    args = parser.parse_args()

    palette = {k: pixelpng.hex_color(v, 255) for k, v in PALETTES[args.theme].items()}
    palette["."] = (0, 0, 0, 0)
    grid = [[palette[ch] for ch in line] for line in MAPS[args.theme]]
    assert len(grid) == GRID and all(len(row) == GRID for row in grid)
    for size in SIZES:
        path = Path(args.out_dir) / f"icon{size}.png"
        pixelpng.write_png(path, grid, size // GRID)
        print(path)

if __name__ == "__main__":
    main()
