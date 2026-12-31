# Assets

Code-drawn art. Licence: CC BY-SA 4.0 ([LICENSE.md](LICENSE.md)).
Do not edit the files by hand: scripts in `art/` write them (see [art/README.md](../art/README.md)).

| Folder | What | Metadata |
|---|---|---|
| `toys/<toy>/` | Six toys, each with its looks as pictures (`.webp`) cut into parts, poses, and what flies out when it pops | `cast.json`, `toy.json`, `clips.json`, `bits.json`, `looks/*.json` ([format](../docs/art-in-game.md#toys-and-looks)) |
| `weapons/` | 7 toy blasters, the rocket, 4 grenades (gas, proximity and EMP wait for the next release) | `weapons.json` |
| `fx/` | Muzzle flash, thrust, smoke ring, tracer, frag blast, the pop | `fx.json` |
| `maps/<map>/` | Map kits for `bedroom`, `kitchen` and `backyard`: things to stand on, floors and walls that repeat, a muted backdrop, light | `kit.json` |
| `pickups/` | Health pack, battery pack, ammo crate | `pickups.json` |
| `audio/` | Every sound and the two tunes, made by `art/sound/ship.py` | `sounds.json` ([how it works](../docs/sound.md)) |
| `ui/` | The screens: buttons, plates, icons, sticks on one sheet, plus the logo, the results pieces and two rooms. Made by `art/ui/ship.py` | `ui.json` ([how it works](../docs/screens.md)) |

## Scale

| Unit | Value |
|---|---|
| Author px | 4 per game px at a 720 px tall screen |
| World unit `u` | 8 author px (a toy is about 45 u, 360 px) |
| Map kits | Same author px. A toy stands about 330 px tall |

Import scale in Godot: 0.25 for a 720 px tall view, 0.375 for 1080. Every file's pixel size
equals its viewBox, and every point in the json files is in px from the file's top-left, so
multiply by the import scale.

All files use only what Godot's SVG importer (ThorVG) renders the same as librsvg: paths,
basic shapes, linear and radial gradients, clip paths, opacity. No filters, text, masks or
blend modes. `python3 art/tools/check.py` enforces this and compares Godot's raster of every
file against librsvg.

## Weapons, pickups and effects

Pictures (`.webp`) drawn by `art/weapons/ship.py`, which also writes the json. Never edit either by hand.
Points and sizes are author px from the picture's top-left; `texels` is texture px per author px.

| Point | Meaning |
|---|---|
| `grip` | Middle of the trigger hand's fist. The same handle on every gun, so one hand pose fits all |
| `support` | Where the other hand holds it. Missing on guns made for one hand |
| `muzzle` | Where bullets and the flash leave |
| `shell` | Where spent cases fly out; the back end on the rocket launcher |
| `exhaust` | Where the rocket's flame goes |

`flash` names the gun's muzzle flash in `fx.json`. The pickups' `origin` is the floor contact.
In `fx.json`, `blend: add` is light on a transparent ground: draw it with `BLEND_MODE_ADD`. A flash starts at
the muzzle pointing right, a flame at the nozzle pointing down, a tracer's origin is its head.
A pop is the toy's own parts and stuffing flying apart (`toys/<toy>/bits.json`), plus `pop_snap`
at each joint, `pop_burst` and `pop_text`.

## Map kits (`maps/<map>/kit.json`)

Pictures and json are both written by `art/maps/ship.py`. Points are author px from the piece's top-left.

| Field | Meaning |
|---|---|
| `kind` | `prop` and `tile` are solid: crisp, inked, strong in colour. `backdrop` never blocks: hazed and soft. `light` is added |
| `layer` | How far back a backdrop or light piece sits: `far`, `mid`, `near`. The kit's `layers` gives the range of scroll speeds for each |
| `origin` | Floor contact at the left for things that stand, top-left for shelves and slabs, the mount for things that hang |
| `collision` | Solid polygons. Darker wood (table legs, struts, a head board) stands behind and does not block, and neither do ladders |
| `repeat` | `x`, `y` or `both` for pieces that tile. Their ends meet |
| `texels` | Texture px per author px in the file |
| `detail` | The share of the sheet's density a piece gets, 1 when missing. Lower for glows and the biggest furniture |

Texture memory with every piece loaded, front sheet plus backdrop sheet, on a 1080 px phone, mipmaps included. The limit is 27 MB per map.

| Map | Pieces | MB |
|---|---|---|
| bedroom | 36 | 26.5 |
| kitchen | 50 | 7.1 |
| backyard | 45 | 13.2 |

## In the game

Everything here is imported as "keep" (its `.import` file says so): the game builds its own sheets
from the files at load, see [docs/art-in-game.md](../docs/art-in-game.md). Add a new file with the
same three-line `.import` file.
