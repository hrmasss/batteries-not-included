# The art in the game

How the art becomes the game's drawing (`src/art/`, `src/view/toy_view.gd`,
`src/view/combat_view.gd`). Specs: `docs/art/` in the workspace, US-03.1, US-03.4, US-11.5,
US-15.1, US-26.1, US-26.2, US-38.2, US-38.4, US-41.2.

## Sheets, not textures

| Step | What |
|---|---|
| Source | `assets/**/*.svg` and `*.webp`, imported as **keep**: they ship as they are, Godot makes no texture of its own |
| Raster | On first use, `ArtAtlas` rasters each SVG with Godot's ThorVG, or resizes each picture, at `texels_per_u` (2 to 4, picked from the screen height: 3 on a 1080 px phone) |
| Pack | One sheet per family: `actors` (the toys in the match, weapons, effects, pickups), and two per map kit, such as `bedroom` (things to stand on) and `bedroom_back` (backdrop and light, at half density). Edges are extruded into the gaps, then mipmaps |
| Draw | Callers draw pieces in author px (8 per u) with `ArtAtlas.draw()`; a toy, its gun and its flash share one texture, so they batch |

Measured on hapl-aux: actors sheet 2048 x 692 in about 300 ms, bedroom sheet 2572 x 2680 in about
200 ms, both at density 3.

## Toys and looks

Six toys, each with its looks. A look is data: two files and one row, no code.

```
assets/toys/cast.json                  the toys, in picker order
assets/toys/<toy>/toy.json             title, size, how it pops, and one row per look
assets/toys/<toy>/clips.json           poses and loops, shared by every look (made by ship.py)
assets/toys/<toy>/bits.webp, .json     what flies out when it pops, shared by every look (made by ship.py)
assets/toys/<toy>/looks/<look>.webp    every piece on one picture, 2 px per author px (made by ship.py)
assets/toys/<toy>/looks/<look>.json    where the pieces are and how they hang together (made by ship.py)
```

The rows in `toy.json`, `base` first:

```json
"looks": [
	{"id": "base", "title": "Classic"},
	{"id": "pirate", "title": "Pirate"},
	{"id": "teal", "title": "Teal", "of": "base", "recolour": [{"hue": [285, 335], "to": 185}]},
	{"id": "mint", "title": "Mint", "of": "base", "dye": {"PUR": "#9adbb8"}}
]
```

### Add an outfit

1. `art/cast/outfits/<toy>_<look>.py` with a class `Look`, built on the toy:

   ```python
   from outfits.kit import *
   import heroine as H

   class Look(dress(H.Heroine, PUR=RED)):            # every part made of PUR is now RED
       EXTRA = [dict(name='cape', z=.5, pivot=(520, 570), draw='cape', spring=dict(freq=1.6, damp=.35, drag=12, limit=[-20, 50], bend=.9))]
       def cape(s, pen): ...
       def draw_leg(s, pen, near, **k): ...      # draw any part differently
   ```
2. A row in the toy's `toy.json`.
3. `ship.py <toy> <look>` writes both files and checks them.

| Rule | Why |
|---|---|
| Keep `P`, `NECK`, `SN`, `SF`, `HN`, `HF`, `ARM_*`, `LEG_*` and `PACK` | The joints, poses and guns are shared. `ship.py` fails when a joint moves |
| Hanging things go in `EXTRA` with a `spring` | They swing by themselves. `parent` is `torso`, `head`, or a limb (`near_thigh`, `far_thigh`, `near_upper_arm`, `far_upper_arm`) for a pocket or a holster |
| Set `HAND` yourself when sleeves and hands share a material | `dress` swaps every use of a material, bare hands too |
| `z` of anything that hangs down the back is under 1 | The battery pack is 1. `ship.py` fails when a look shows under 95% of the batteries the base look shows (US-26.4) |
| Never draw on the batteries | The game tints them in the team colour |
| Draw order | `z` low first: hair 0, pack 1, far arm 2 to 4, legs 6 to 12, torso 15, gun 16, near arm 17 to 19, head 20 to 22 |

`spring`: `freq` swings per second; `damp` 1 stops dead, .2 swings on; `drag` degrees per 100 u/s of wind;
`limit` degrees either way; `bend` 0 turns stiff, 1 bends along its length;
`up` for what stands up from its joint (ears).

`outfits/kit.py` has what outfits share: `dress`, cloth, fleece, stitches, trim, buttons, epaulettes, flowers.
The monster has no clothes, so its outfits are coats: `outfits/monster_coat.py` keeps the shapes, a coat paints `skin()`.

### Add a colour variant

Only a row: `of` names the look it starts from. Use `dye` when a material should change colour, `recolour` when a
band of colour should.

`dye` draws the base toy again with some of its materials (the names at the top of `art/cast/<toy>.py`) in a new
middle tone; shadow and light follow. Each entry of `recolour` moves one band of colour in the finished picture:

| Key | Meaning |
|---|---|
| `hue`: [from, to] | Which hues, degrees. All of them when left out |
| `sat`: [from, to] | Only colours this strong, 0 to 1 |
| `to` | The hue the middle of the band moves to |
| `sat_x`, `sat_add`, `val_x`, `val_add` | Stronger or paler, lighter or darker |
| `parts` / `not` | Only these parts, or all but these (`face`, `head`, `near_hand`...) |

The batteries never change. `ship.py <toy> <look>` writes the picture; the rig is the other look's.

### Commands

```sh
cd art/cast
alias py='uv run --no-project --python 3.12 --with skia-python --with numpy python'
py ship.py heroine pirate                           # write and check one look (py ship.py: everything)
py ship.py --sheet /tmp/heroine.png heroine         # every look: poses, faces, team marks, 90 px
```

`tests/art/test_toy_looks.gd` checks every row in the game.

### The pop

`pop` in `toy.json` says how a toy comes apart. `parts` is for its own parts, `high` names the one
that goes straight up, `sparks` adds sparks, and each row of `bits` throws `count` of one piece from
`art/cast/bits.py`.

| Key | Meaning |
|---|---|
| `speed`, `up`: [from, to] | Outward and upward speed, u/s |
| `life`: [from, to], `scale`: [from, to] | Seconds, size |
| `spin`, `gravity`, `drag`, `grow`, `bounce` | Turns, falls, slows, swells (or shrinks under 0), bounces off the ground |

## The toys in a match

| Part | How |
|---|---|
| Choice | `SimToy.toy_type` and `toy_look`, picked in My toy and kept in `user://app.cfg` (US-41.1). The sim reads neither (US-41.3). `ToyCast.deal` gives the bots all six toys |
| Rig | `ToyRig.of(toy, look)`: parts, pieces on the `actors` sheet, springs, sockets. `ToyRig.big` is the same on a sharper sheet, for menus |
| Poses | Clips from `clips.json`: stand, crouch, rise, drop, a run loop that follows the distance covered (backwards when backing off), a flying loop with the legs trailing |
| Arms | Two-bone reach to the gun. Both hands hold every gun: the far one on its `support` point or, when that is out of reach, as far along as it gets. A second gun takes the far hand. `handless` floats the gun (US-11.5) |
| Aim | The gun angle is the fighter's aim exactly, whatever the lean. Aimed up, the gun moves in front of the face to one side of it |
| Lean | T-17, from the ruleset (US-03.4) |
| Acting | Recoil, a flinch away from the hit, faces: happy, angry for 2 s after a shot, hurt when hit or under a quarter health, knocked out with a flat battery in the air and in the pop |
| Springs | Hair, ears, skirts and capes: one damped spring each, pushed by wind, tilt and thighs. A bending piece is drawn in 6 slanted slices, so it curves and still batches |
| Thrust | Flames from both nozzles along the push, light added on top, smoke puffs, a smoke ring on take-off (US-03.1) |
| Team | Batteries tinted by `TeamPalette` under a pattern per team (plain, stripes, dots, chevrons). The outline is every piece's own grown silhouette, laid under all of them (US-26.1, US-26.2). Free-for-all keeps the copper top and no outline |
| Head | The toys are drawn at .92 so the head fills the head circle (T-18). The whole drawing shifts to keep the head over it: sideways always, upright too in the air. The hitbox never moves |

## Effects

Each kind of gun has its own flash (`flash` in `weapons.json`): a star for the pistol and Uzi, a long jet for
the rifle, a fan for the shotgun, a cold beam for the sniper, goo for the SMG, a burst with smoke at both ends
for the launcher. Guns that spend cases throw one out at `shell`.

`FxField` holds world effects as plain data in two canvas items: shapes drawn as they are, and
light (`blend: add` in `fx.json`) added on top. Muzzle flashes, sparks on impact, hit flashes,
the frag blast (fireball, light, smoke, sparks), thrust smoke, the pop. `CombatView` draws
tracers (a warm core plus added light), rockets with exhaust, spinning grenades with a blinking
light, items on the floor as their own art, and spawn protection as a bubble.

## Performance

Twelve toys on screen at once, all running, flying and firing (2027-01-01, one desktop, the old soldier's
code and today's run one after the other):

| What | The old soldier | Six toys |
|---|---|---|
| Draw calls for 12 toys, their guns and flames | 37 | 8 |
| Script time to pose 12 toys, per frame | 1.6 ms | 1.8 ms |
| Whole frame on the CPU | 6.0 ms | 4.3 ms |
| `actors` sheet, with mipmaps | 664 x 672, 2.3 MB | 2048 x 692, 7.2 MB |
| Sheet and rigs ready in | 40 ms | 300 ms |

A 6 v 6 bot match, two teams, all six toys (`tools/shot/plans/toys-6v6.json`; `[debug] perf=true` in
`user://app.cfg` prints these every 5 s):

| What | Desktop, 1280 x 720 | Android emulator, 2400 x 1080 |
|---|---|---|
| Toys, posing and drawing, per frame | 0.8 to 1.5 ms | 1.3 to 2.6 ms |
| Draw calls, HUD included | 90 to 125, worst 165 | 170 to 208, worst 242 |
| Video memory | 66 MB | 86 to 91 MB |
| Memory | 96 MB | 102 to 107 MB |

Before, the HUD included, a 6 v 6 took 127 draw calls, 208 at worst (`tools/shot/runs/art-perf-6v6.json`);
the same scene now takes 123, 207 at worst. Nearly all of them are the HUD's. The outline needs no pass
of its own any more, and toys off screen are neither posed nor drawn. The emulator draws with software GL
(10 to 15 frames a second), so its frame rate says nothing about a phone. Bedroom sheet memory is about
27 MB plus mipmaps (RGBA8); VRAM compression at load would cut it to a quarter.

## Under the bed and the desk

The kit draws the bed's foot post and the desk's right leg down to the floor, and its collision
did the same, which sealed the spaces under them with spawn points and a pickup inside.
`tools/make_bedroom.gd` lifts those two polygons 53 u off the floor (`FLOOR_GAPS`, the bed
rail's height, over a standing toy's 39.5 u), so toys walk in and out in front of the drawn leg.

## Tools

```sh
xvfb-run -a godot --path . --resolution 1600x900 -s tools/art/pose_sheet.gd -- out.png all soldier,robot   # every state; also a list of cells, and `all` looks
xvfb-run -a godot --path . --resolution 2400x1000 -s tools/art/map_overview.gd -- res://maps/bedroom/bedroom.tscn out.png collision
tools/shot.sh tools/shot/runs/toys-lineup.json out/ --size 1920x1080                               # the six toys at game size
tools/shot.sh tools/shot/runs/art-fight.json out/ --movie                                         # run, fly, shoot, pop
```
