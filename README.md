![Cozy Claude new tab page in dark mode](docs/screenshot.png)

# Cozy Claude

**Cozy Claude Code, not only in your terminal but in your browser too.**

Chrome themes and a new tab page in Claude Code colors, with a small pixel mascot that lives in the corner.

- `light/` and `dark/`: two Chrome themes that color the frame, tabs and toolbar. Their new tab background is a static picture, since Chrome themes can't animate.
- `newtab/`: an animated new tab page with Google search and your shortcuts. This is the one in the screenshot: the mascot types, waves and naps, and a white cat drops by now and then.

Use a theme on its own for a still picture, or add `newtab/` on top to bring the scene to life.

## Preview

![The mascot types while the white cat walks in, sits and curls up for a nap](docs/demo.gif)

Light mode: the mascot sleeps, and the cat naps next to it.

![Cozy Claude new tab page in light mode](docs/screenshot-light.png)

## Install

1. Download or clone this repository.
2. Open `chrome://extensions` and turn on "Developer mode" in the top right corner.
3. Click "Load unpacked" and pick a folder:
   - `light/` or `dark/` for the theme (Chrome runs one theme at a time);
   - `newtab/` for the new tab page.
4. Open a new tab. Chrome asks once whether to keep the new page; answer "Keep it".

## Use

**Shortcuts.** The page shows sites from a bookmarks folder named `New Tab`:

1. Press `Ctrl+Shift+O` to open the bookmark manager.
2. Click ⋮ → "Add new folder" and name it exactly `New Tab`.
3. Bookmark a site with ☆ in the address bar and pick `New Tab` as the folder.

Up to 20 sites show up, in folder order.

**Light and dark.** The switch in the bottom right corner cycles through `auto`, `light` and `dark`. `auto` follows the system theme.

**Undo.** Turn the extension off in `chrome://extensions`, or click "Reset" in `chrome://settings/appearance` to remove the theme.

## Modify

After any change, click "Reload" on the extension's card in `chrome://extensions`.

| What | Where |
| --- | --- |
| Theme colors | `colors` in `light/manifest.json` and `dark/manifest.json` |
| New tab colors | CSS variables at the top of `newtab/newtab.css` |
| Sprites (mascot, cat, laptop, plant) | character maps in `newtab/scene.js`, one letter per cell |
| Timing and actions | `newtab/behavior.js` |
| Search engine, shortcut folder name | `newtab/newtab.html` and `FOLDER_TITLE` in `newtab/newtab.js` |

The theme icons and new tab pictures are drawn from character maps in `tools/`, one letter per cell. Edit a map, then rebuild (Python 3, nothing to install):

```sh
python3 tools/draw_icons.py light light/icons
python3 tools/draw_ntp.py light light/images/ntp.png
```

Use `dark` and the `dark/` paths for the dark theme.

## License and credits

Free to copy, change and share. See [LICENSE](LICENSE).
That covers the code only, not Anthropic's name or mascot.

This is an unofficial, free fan project. It is not affiliated with or endorsed by Anthropic.
Claude, Claude Code and the Claude Code mascot are trademarks and artwork of Anthropic.
If Anthropic asks for any of it to be removed, it will be.
