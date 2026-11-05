# Cozy Claude

Two Chrome themes in Claude Code colors: a light one in `light/` and a dark one in `dark/`.

This is an unofficial fan project, not affiliated with Anthropic. Claude and the Claude Code mascot belong to Anthropic.

## Install

1. Open `chrome://extensions`.
2. Turn on "Developer mode" in the top right corner.
3. Click "Load unpacked" and pick the `light/` or `dark/` folder.

Chrome runs one theme at a time. A new theme replaces the previous one.
To get the default look back, click "Reset" in `chrome://settings/appearance`.

After you edit `manifest.json`, click "Reload" on the theme's card in `chrome://extensions`.

## Palette

| Role | Light | Dark |
| --- | --- | --- |
| Frame, new tab background | `#F4F3EE` | `#1F1E1C` |
| Active tab, toolbar | `#FFFFFF` | `#2B2A27` |
| Main text | `#1F1E1C` | `#F4F3EE` |
| Inactive tab text | `#6B675E` | `#B1ADA1` |
| Toolbar icons | `#C15F3C` | `#D77757` |
| New tab links | `#A9512F` | `#D77757` |

Every text and background pair has a WCAG contrast of at least 4.5:1.
`#B1ADA1` on `#F4F3EE` reaches only 2.02:1, so the light theme uses a darker `#6B675E` for inactive text.
For the same reason, links in the light theme are `#A9512F` instead of `#C15F3C` (3.8:1).

Themes don't touch incognito windows: Chrome draws those in its own colors.
A Chrome theme can't change fonts.

## Icons

The sources are drawn on a 16×16 grid, 64×64 px per cell, 1024×1024 in total:

- `light/icons/claude_coffee_16x16.png`: the Claude Code mascot with a cup of coffee;
- `dark/icons/claude_code_sleeping_16x16.png`: the mascot asleep, with a "z" next to it.

`tools/make_icons.py` builds `icon16.png`, `icon48.png` and `icon128.png` from them.
The script takes the color from the center of each cell and scales without smoothing.
It runs on the Python standard library, so there is nothing to install.

```sh
python3 tools/make_icons.py light/icons/claude_coffee_16x16.png light/icons
python3 tools/make_icons.py dark/icons/claude_code_sleeping_16x16.png dark/icons
```

The script reports how many cells are filled unevenly and prints the list of colors.
If more than zero cells are uneven, the source has slipped off the grid.
If the source has no transparency, pass the background color: `--key FFFFFF`.

## New tab background

Each theme puts a pixel scene in the bottom left corner of the new tab page (`images/ntp.png`).
The left and bottom edges of the image are empty, so the theme sets `"ntp_background_alignment": "bottom left"`.

### Dark theme: drawn by a script

The mascot sits at a laptop with `>` on the screen, next to a steaming mug and a potted plant.
`tools/draw_ntp.py` draws the scene from character maps, one letter per grid cell.
The mascot's map follows the Claude Code SVG logo, with one cell equal to 1.5 units of `viewBox 0 0 24 24`.
That keeps every edge on the grid, and every color comes straight from the theme palette.

```sh
python3 tools/draw_ntp.py dark dark/images/ntp.png --cell 14
```

`--cell` sets the cell size in pixels. The generated image `dark/images/Dark Pixel Art Workspace Vignette.png` served as the reference for the layout.
It isn't used directly: the image model drew each object with its own "pixel" size, from 8 to 16 px, so there is no shared grid.

### Light theme: cleaned up from a generated image

The mascot sleeps next to a laptop, a mug and floating "z" letters. The source `light/images/Pixel Mascot Workspace Vignette.png` was drawn for a dark background.
`tools/clean_ntp.py` snaps pixels to the palette, removes specks along the edges, swaps the background for the theme color, recolors details and crops the empty margin:

```sh
python3 tools/clean_ntp.py "light/images/Pixel Mascot Workspace Vignette.png" light/images/ntp.png \
  --src-bg 1F1E1C --bg F4F3EE --palette D97757 2B2A27 B1ADA1 F4F3EE \
  --map D97757:C15F3C F4F3EE:2B2A27 --eyes D97757:1F1E1C
```

`--bg` must match `ntp_background` in `manifest.json`.

## Custom new tab page: `newtab/`

A separate extension replaces the new tab page. The theme still colors the frame and the tabs.

The page has:

- a search box that sends the query to Google;
- shortcuts from the "New Tab" bookmarks folder, with site icons;
- an animated pixel scene in the bottom left corner;
- an `auto / light / dark` switch in the bottom right corner.

In dark mode the mascot sits at the laptop. It blinks, a cursor blinks on the screen, and steam rises from the mug.
Every 10 to 25 seconds it does one thing: looks around, types (characters appear on the screen), jumps or waves.
After 2 minutes without mouse or keyboard input it falls asleep. On the next mouse move it wakes up with a jump.

In light mode the mascot sleeps and breathes, and "z" letters float above it.

Now and then a white cat walks in from beyond the left edge of the screen. It sits next to the mascot, swishes its tail, blinks and leaves.
Sometimes it lies down for a nap of one to three minutes, more often when the mascot is asleep too.
In light mode the cat has a gray outline, since it would vanish against the cream background otherwise.

Hover over the mascot and it jumps or waves; asleep, it opens its eyes and looks around.
Hover over the cat and a heart pops up above it.

"auto" mode follows the system theme. The choice is saved in `localStorage`.
If the system has "reduce motion" turned on, all animation stops.

### Install

1. `chrome://extensions` → "Load unpacked" → the `newtab/` folder.
2. Open a new tab. Chrome asks once whether to keep the change; answer "Keep it".

Turn the extension off to get the default Google new tab back, with its shortcuts.

### Shortcuts

Chrome doesn't let extensions read the shortcuts of the default new tab page.
So the page shows a bookmarks folder named `New Tab` instead. Create it anywhere and put sites in it:

1. Press `Ctrl+Shift+O` to open the bookmark manager.
2. Click ⋮ → "Add new folder" and name it exactly `New Tab`.
3. Bookmark a site with the ☆ in the address bar and pick `New Tab` as the folder, or drag existing bookmarks into it.

The page shows up to 20 bookmarks from the folder, in folder order. Changes show up right away, with no reload needed.

### How it works

- `scene.js` keeps sprites as character maps, one letter per cell, and builds an SVG from them. Cell colors come from CSS variables.
- `behavior.js` brings the scene to life: the mascot's loops, the cat's visits, reactions to the mouse. Each action switches frames from `scene.js`.
- `newtab.css` sets the palette for both modes and the simple CSS animations: steam, cursor, "z" letters, heart. Everything moves in whole cells, so edges stay crisp.
- `newtab.js` switches the mode and draws the shortcuts through `chrome.bookmarks` and `_favicon`.
