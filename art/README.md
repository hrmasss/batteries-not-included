# Art sources

The game's art is drawn in code: small Python scripts write what is in `assets/`. The toys
in `cast/` need Skia and numpy; the rest is Python 3 standard library only. The
Godot checks need Godot 4.7 and `xvfb-run`.

```sh
# regenerate every asset
(cd art/maps && uv run --no-project --python 3.12 --with skia-python --with numpy --with pillow python ship.py)
uv run --no-project --python 3.12 --with skia-python --with numpy --with pillow python art/weapons/ship.py

# checks: Godot-safe SVG features, json cross-references, Godot raster vs librsvg per file
python3 art/tools/check.py
```

| Path | What |
|---|---|
| `lib/bni_svg.py` | The drawing kit: smooth shapes, gradients, and `molded()`, the shading every playable thing shares (rim light, shadow band, lit body, gloss, one outline weight) |
| `maps/` | The three map kits: one file per map with its pieces and a scene, `parts.py` holds the shared drawing, `look.py` draws pieces while you work, `ship.py` writes `assets/maps/`, `scene.py` puts a room together with toys in it |
| `src/` | `bedroom.py`, the first bedroom kit, kept for reference. The game no longer uses it; running it would overwrite the new `kit.json` |
| `weapons/` | Guns, throwables, pickups and effects, drawn with `cast/ink.py`. `kit.py` holds the shared parts, `look.py` draws props while you work, `ship.py` writes the game's files |
| `tools/check.py` | The asset checks |
| `cast/` | The six toys, drawn with Python and Skia, and `ship.py`, which writes `assets/toys/` ([how](../docs/art-in-game.md#toys-and-looks)) |
| `ui/` | The screens' buttons, plates, icons and rooms, drawn with `cast/ink.py`. `look.py` draws pieces while you work, `ship.py` writes `assets/ui/` ([how](../docs/screens.md)) |
| `previews/` | Contact sheets of the first kit |

## Art lab result (2026-10-15)

Question: can code-drawn vector art carry the look? Scored against the reference sheet in the
private workspace (`docs/art/`), 1 to 5.

| Area | Score | Against | Gap |
|---|---|---|---|
| Soldier (the first one, since replaced) | 3 | refs 01, 09, 10 | Cel-shaded, not painted: less volume and light. Faces read big and at 2x; at 1x (90 px) the expression is a blur |
| Weapons | 4 | ref 02 | Close to the reference. Relative sizes are set by the soldier's short arms |
| Effects | 4 | refs 03, 11, 14 | Glow works on pale and dark ground. The pop is a still layout until the game animates it |
| Bedroom kit | 3 | refs 16, 18 | Clear and saturated against a pale backdrop, so you know what you can stand on. Flat light; real furniture scale makes big props read as walls, so toy-sized clutter (blocks, books) carries the mid-height cover |
| Battle frame | 3 | ref 05 | Readable and staged. Missing the painted light and depth; toys look smaller because ours uses the spec camera (toy an eighth of the screen) and ref 05 is closer |

Verdict: vector carries the toys, weapons, props and effects at game size. The gap is light
and atmosphere, which lives mostly in the backdrop. A painted raster backdrop plate behind the
vector props is the cheapest way to close it, and keeps the playable pieces crisp.

## In the game (2026-10-15)

The same assets drawn by the game (`docs/art-in-game.md`), scored against reference 05 from an
in-game 1280x720 frame of two teams fighting on the bedroom map: **2 of 5**. The grammar holds
(toys read as toys, team marks read, props crisp on a muted wall, light added on top); the
painted light, depth and staging of the reference do not. Toys are smaller than in the
reference because the game uses the spec camera.
