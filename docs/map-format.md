# Map format

A map is a Godot scene whose root is a `GameMap` node (`src/maps/game_map.gd`). Everything a
match needs from a map is a node in that scene, found by name and type. Maps are data: add a
scene, no code. Our maps are our own; only the classic's way of describing a map (points,
pools, bases) is reused, never a layout.

Units are world units `u` (1/64 of a tile; a toy is about 45 u tall). Positions are Godot's 2D
space: x right, **y down**. The standard view shows 640 × 360 u of map on a 16:9 screen at 1X.

## Layout

```
maps/<name>/<name>.tscn
Kitchen           GameMap    display_name, battery_full, item_gravity, bounds
├─ Backdrop       Node2D     anything drawn behind; no collision
├─ Terrain        Terrain    StaticBody2D; children are its solid shapes
│  ├─ Floor       CollisionShape2D (RectangleShape2D) or CollisionPolygon2D
│  └─ ...
├─ Spawns         Node2D
│  └─ Spawn1      SpawnPoint team
├─ Pickups        Node2D
│  └─ PickupBed   PickupPoint items, interval
└─ Bases          Node2D
   └─ BaseTeam0   TeamBase team, kind
```

A map is a folder: `maps/<name>/<name>.tscn` puts it in the game, and `picture.webp` beside it
(480 × 270) puts it on the setup screens. A map without a picture still loads, but is only
offered when it is already chosen. Other nodes, such as `Props`, `Behind` and `Front` on our maps,
are drawing only and need no fixed name.

## Root properties (`GameMap`)

| Property | Type | Meaning |
|---|---|---|
| `display_name` | text | Shown in menus |
| `battery_full` | number | Full battery on this map (T-20). `-1` keeps the ruleset's. The classic's two ice maps use 15 |
| `item_gravity` | number | Gravity factor for loose items: grenades, dropped guns. Never for toys. The classic's moon map uses 0 |
| `bounds` | Rect2 | Leaving this box hurts (T-34). Also the camera's limits |

A match's battery size comes from, in order: the `battery_size` modifier, the map's
`battery_full`, the ruleset's `battery_full` (US-02.9).

## Terrain

`Terrain` nodes are solid: toys stand on them, bullets stop at them. Their child
`CollisionShape2D` (rectangles) and `CollisionPolygon2D` (any convex or concave outline) nodes
are the solids. A map may hold several `Terrain` nodes. Contact bounce and friction come from
the ruleset (`surfaces.cfg`), not the map. Until real art lands, `Terrain` draws its shapes as
dark blockout fills; art maps turn `draw_shapes` off and draw their own.

Terrain sits on physics layer 1. Toys sit on layer 2 and collide only with layer 1, so toys pass
through each other, as in the classic.

## Spawn points (`SpawnPoint`)

| Property | Meaning |
|---|---|
| position | Where the toy's feet go |
| `team` | Team that may spawn here in team modes; `-1` for any team and free-for-all |

Spawn choice (T-71) scores points by distance from enemies, skips the ones used in the last few
seconds, and never takes one within `spawn_clear` (200 u, `match.cfg`) of an enemy while a clear
one is free. For that to work a map needs room: at least 16 points for 12 players, 200 u or more
apart where it can, some at every height and in every corner.

Our maps give no point to a team. The rule above keeps a team together by itself, and a group of
three or four points per team is easy to camp. A team with points of its own only uses those.

## Pickup points (`PickupPoint`)

| Property | Meaning |
|---|---|
| position | Where the item appears |
| `items` | Item ids that may appear here; one is drawn at random each time (T-76). Weapons by their id in the weapon table, plus `frag`, `health_pack`, `battery_pack` |
| `interval` | Own respawn interval in seconds; `-1` uses the match's setting (T-76) |

## Team bases (`TeamBase`)

| Property | Meaning |
|---|---|
| position | The base |
| `team` | Owning team, from 0 |
| `kind` | `flag` (capture the flag) or `bomb_site` (plant the bomb); R2 |

## The launch maps

| Map | Size, u | Plays like | Look for |
|---|---|---|---|
| Kitchen | 1500 × 760 | Small and close | The stove island in the middle; two hanging cabinets split the air into three rooms |
| Bedroom | 1920 × 1200 | Medium and vertical | Three floors: under the furniture, the shelves, the loft bed. The default map |
| Backyard | 3520 × 1060 | Large and open | Long shots over the lawn, tunnels under two hills, roads of ledges and rope bridges |

`bedroom_blockout` stays for tests and old shot runs.

Each is built by a script from its kit in `assets/maps/`
([format](../assets/README.md#map-kits-mapsmapkitjson)). `tools/make_<map>.gd` lists the layout,
`tools/make_map_base.gd` holds what they share. A prop is a `KitProp` that draws its kit piece, and
its collision comes from the same kit entry, so what is drawn is what is solid. `KitProp` and
`KitTiles` take the map's name in `kit`.

| In a layout | Does |
|---|---|
| `stand(piece, x, from)` | A solid piece on the first surface under `from` |
| `hang(piece, x, y)` | A solid piece at a height: shelves, cabinets, ledges |
| `hill(name, rect)` | Solid soil under a cap of turf |
| `layer`, `back`, `row` | The backdrop: layers that scroll slower than the play, pieces and rows on them |
| `behind`, `in_front`, `ladder`, `post` | Drawing at the play's own speed. Never solid, so it only uses the kit's muted pieces |
| `spawn`, `pickup`, `base` | The match's points, dropped on to the first surface under them |

Rules that kept bots and people from getting stuck:

- No gap between 24 u (a toy's width) and 40 u wide at floor level, and nothing that blocks one way out of a crawl space.
- Crawl spaces are 53 u high or more. A toy is 40 u tall.
- Neighbouring tops are level. A lip of 3 u stops a walking toy.
- Every place has two ways out.

## Making a map

1. Copy a `tools/make_<map>.gd`, or open the Godot editor and make a scene with a `GameMap` root,
   the four holder nodes and a `Terrain` with rectangles and polygons as its children.
2. Build it, and look at it whole and at the normal zoom:

   ```sh
   godot --headless --path . -s tools/make_kitchen.gd
   tools/map_shot.sh kitchen out/ views marks            # marks: solid shapes, spawns, pickups
   tools/map_shot.sh kitchen out/ picture=750,-330,1000  # the setup screens' picture: x, y, width
   ```

3. Let the bots play it, six against six. This says if a bot got stuck, a toy left the bounds, or
   a toy came back beside an enemy while a clear point was free:

   ```sh
   godot --headless --path . -s tools/sim/map_check.gd -- kitchen 1 1 0 run1.json   # map, first seed, matches, seconds (0: full), out
   tools/sim/map_sum.py heat.json run1.json run2.json                                # adds runs up
   tools/map_shot.sh kitchen out/ heat=heat.json                                     # where toys go (blue to white), get hit (orange) and pop (red)
   ```

   Move spawns and pickups until no corner is dark and no spawn is ringed in red.
4. Add its name to `MAPS` in `tests/maps/test_launch_maps.gd`.
