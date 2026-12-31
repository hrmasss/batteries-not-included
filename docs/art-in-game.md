# The art in the game

How the art lab's SVGs become the game's drawing (`src/art/`, `src/view/toy_view.gd`,
`src/view/combat_view.gd`). Specs: `docs/art/` in the workspace, US-03.1, US-03.4, US-11.5,
US-15.1, US-26.1, US-26.2, US-38.2, US-38.4, US-41.2.

## Sheets, not textures

| Step | What |
|---|---|
| Source | `assets/**/*.svg` and `.webp`, imported as **keep**: they ship as they are, Godot makes no texture of its own |
| Raster | On first use, `ArtAtlas` shrinks each picture and rasters each SVG with Godot's ThorVG at `texels_per_u` (2 to 4, picked from the screen height: 3 on a 1080 px phone) |
| Pack | One sheet per family: `actors` (soldier, weapons, effects, pickups), `bedroom` (props) and `bedroom_back` (backdrop, at 0.75 density). Edges are extruded into the gaps, then mipmaps |
| Draw | Callers draw pieces in author px (8 per u) with `ArtAtlas.draw()`; a toy, its gun and its flash share one texture, so they batch |

Measured on hapl-aux: actors sheet 664 x 672 in about 30 ms, bedroom sheet 2572 x 2680 in about
200 ms, both at density 3.

## Toys and looks

Six toys, each with its looks. A look is data: two files and one row, no code.

```
assets/toys/cast.json                  the toys, in picker order
assets/toys/<toy>/toy.json             title, size, and one row per look
assets/toys/<toy>/clips.json           poses and loops, shared by every look (made by ship.py)
assets/toys/<toy>/looks/<look>.webp    every piece on one picture, 2 px per author px (made by ship.py)
assets/toys/<toy>/looks/<look>.json    where the pieces are and how they hang together (made by ship.py)
```

The rows in `toy.json`, `base` first:

```json
"looks": [
	{"id": "base", "title": "Classic"},
	{"id": "pirate", "title": "Pirate"},
	{"id": "teal", "title": "Teal", "of": "base", "recolour": [{"hue": [285, 335], "to": 185}]}
]
```

### Add an outfit

1. `art/cast/outfits/<toy>_<look>.py` with a class `Look`, built on the toy:

   ```python
   from heroine import *

   class Look(Heroine):
       EXTRA = [dict(name='cape', z=.5, pivot=(520, 570), draw='cape', spring=dict(freq=1.6, damp=.35, drag=12, limit=[-20, 50], bend=.9))]
       def cape(s, pen): ...
       def draw_leg(s, pen, near, **k): ...      # draw any part differently
   ```
2. A row in the toy's `toy.json`.
3. `ship.py <toy> <look>` writes both files and checks them.

| Rule | Why |
|---|---|
| Keep `P`, `NECK`, `SN`, `SF`, `HN`, `HF`, `ARM_*`, `LEG_*` and `PACK` | The joints, poses and guns are shared. `ship.py` fails when a joint moves |
| Hanging things go in `EXTRA` with a `spring` | They swing by themselves. `parent` is `torso` or `head` |
| `z` of anything that hangs down the back is under 1 | The battery pack is 1. `ship.py` fails when a look shows under 95% of the batteries the base look shows (US-26.4) |
| Never draw on the batteries | The game tints them in the team colour |
| Draw order | `z` low first: hair 0, pack 1, far arm 2 to 4, legs 6 to 12, torso 15, gun 16, near arm 17 to 19, head 20 to 22 |

`spring`: `freq` swings per second; `damp` 1 stops dead, .2 swings on; `drag` degrees per 100 u/s of wind;
`limit` degrees either way; `bend` 0 turns stiff, 1 bends along its length.

### Add a colour variant

Only a row: `of` names the look it starts from, and each entry of `recolour` moves one band of colour.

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

## The soldier

| Part | How |
|---|---|
| Rig | `ToyRig` reads `rig.json`: parts, pivots, parents, z order. Forward kinematics in code |
| Arms | Two-bone IK to the weapon's `grip` (near hand) and `support` (far hand), the same maths as `art/tools/compose.py`. Off-hand guns take the far hand. `handless` floats the gun beside the body (US-11.5) |
| Aim | The gun angle is the fighter's aim exactly, whatever the lean; the grip swings about the chest |
| Poses | Stand and fly from `poses.json`; run is a cycle on distance travelled; jump, fall and crouch are set in `ToyAnimator` |
| Lean | T-17, from the ruleset (US-03.4): about the feet on the ground, the hips in the air |
| Acting | Recoil on every shot, a flinch away from the hit, faces: determined, cocky in flight or after a pop, hurt when hit, shocked near death or out of battery |
| Thrust | Flames from both nozzles along the push, light added on top, smoke puffs, a smoke ring on take-off (US-03.1) |
| Team | Greyscale battery layer tinted by `TeamPalette`, a pattern per team (plain, stripes, dots, chevrons), and `TeamOutline` around the toy. Free-for-all keeps the copper top (US-26.1, US-26.2) |
| Pop | Every part flies off from where it was and bounces on the terrain, the helmet highest; a snap at each joint, a burst and POP! (US-15.1) |
| Hitbox | The sim's T-18 shapes; the art never touches them (tested) |

## Effects

Each kind of gun has its own flash (`flash` in `weapons.json`): a star for the pistol and Uzi, a long jet for
the rifle, a fan for the shotgun, a cold beam for the sniper, goo for the SMG, a burst with smoke at both ends
for the launcher. Guns that spend cases throw one out at `shell`.

`FxField` holds world effects as plain data in two canvas items: shapes drawn as they are, and
light (`blend: add` in `fx.json`) added on top. Muzzle flashes, sparks on impact, hit flashes,
the frag blast (fireball, light, smoke, sparks), thrust smoke, the pop. `CombatView` draws
tracers (a warm core plus added light), rockets with exhaust, spinning grenades with a blinking
light, items on the floor as their own art, and spawn protection as a bubble.

## Performance (6 v 6 on the bedroom, `tools/shot/runs/art-perf-6v6.json`)

| What | Mean | Worst |
|---|---|---|
| Draw calls, world only (HUD hidden) | 15 | 32 |
| Draw calls, with the HUD | 127 | 208 |
| Canvas items | 564 | 912 |
| Toy views' script time per frame, 12 toys | 1.4 ms | |
| All art drawing callbacks per frame | under 1 ms | |

Frame time here comes from software GL (llvmpipe), so it says nothing about a phone; the
Android build is where to read it. Each toy's outline is a `CanvasGroup`: one offscreen pass
per toy, 12 in a full match. Bedroom sheet memory is about 27 MB plus mipmaps (RGBA8); VRAM
compression at load would cut it to a quarter.

## Under the bed and the desk

The kit draws the bed's foot post and the desk's right leg down to the floor, and its collision
did the same, which sealed the spaces under them with spawn points and a pickup inside.
`tools/make_bedroom.gd` lifts those two polygons 53 u off the floor (`FLOOR_GAPS`, the bed
rail's height, over a standing toy's 39.5 u), so toys walk in and out in front of the drawn leg.

## Tools

```sh
xvfb-run -a godot --path . --resolution 1600x900 -s tools/art/pose_sheet.gd -- out.png 3        # every rig state
xvfb-run -a godot --path . --resolution 2400x1000 -s tools/art/map_overview.gd -- res://maps/bedroom/bedroom.tscn out.png collision
tools/shot.sh tools/shot/runs/art-fight.json out/ --movie                                         # run, fly, shoot, pop
```
