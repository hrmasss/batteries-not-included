extends SceneTree
## What every map generator shares: tools/make_<map>.gd extends this, lists its layout in
## `layout()`, and this writes maps/<map>/<map>.tscn. Each prop is drawn from the map's kit
## (assets/maps/<map>/kit.json) and its collision comes from the same kit entry, so what is
## drawn is what is solid (US-38.4). The page for map makers is docs/map-format.md.
##
## World units: 8 author px per u, a toy about 40 u tall. The floor's walking line is y = 0 and
## up is negative, so a shelf 300 u up sits at y = -300.

const FLOOR_DEPTH := 23.0
const WALL := 64.0
## Half of what the screen shows at the normal zoom: a layer scrolls from the screen's corner.
const HALF_VIEW := Vector2(320, 180)
const FAR := Vector2(0.84, 0.9)
const MID := Vector2(0.92, 0.95)

var map: String
var _root: GameMap
var width: float
var height: float

var _kit: Dictionary
var _solids: Array[PackedVector2Array] = []
var _holders := {}
var _counts := {}


func _init() -> void:
	layout()
	var out := "res://maps/%s/%s.tscn" % [map, map]
	var packed := PackedScene.new()
	var err := packed.pack(_root)
	if err == OK:
		DirAccess.make_dir_recursive_absolute(out.get_base_dir())
		err = ResourceSaver.save(packed, out)
	print("saved %s: %s" % [out, error_string(err)])
	_root.free()
	quit(0 if err == OK else 1)


## The map's own list, in its generator.
func layout() -> void:
	pass


## Starts a map `w` by `h` u from its kit: bounds, floor, side walls and a lid, all solid.
func begin(id: String, title: String, w: float, h: float) -> void:
	map = id
	width = w
	height = h
	_kit = ArtLibrary.kit(id)
	_root = GameMap.new()
	_root.name = id.to_pascal_case()
	_root.display_name = title
	_root.bounds = Rect2(0, -h, w, h + FLOOR_DEPTH)
	for n: String in ["Backdrop", "Behind", "Props"]:
		_holder(n, Node2D.new())
	_holders["Backdrop"].z_index = -10
	_holders["Behind"].z_index = -2
	var t := Terrain.new()
	t.draw_shapes = false
	_holder("Terrain", t)
	for n: String in ["Front", "Spawns", "Pickups", "Bases"]:
		_holder(n, Node2D.new())
	_rect("Floor", Rect2(-WALL, 0, w + WALL * 2.0, 96))
	_rect("WallLeft", Rect2(-WALL, -h - WALL, WALL, h + WALL + 96))
	_rect("WallRight", Rect2(w, -h - WALL, WALL, h + WALL + 96))
	_rect("Ceiling", Rect2(-WALL, -h - WALL, w + WALL * 2.0, WALL))


# --- behind the play --------------------------------------------------------------------

## A layer of the backdrop that scrolls at `scroll` of the play's speed.
func layer(id: String, scroll: Vector2) -> Parallax2D:
	var p := Parallax2D.new()
	p.name = id
	p.scroll_scale = scroll
	_add(_holders["Backdrop"], p)
	return p


## Tiles in a row along a backdrop layer, as wide as any screen sees. Their foot is at `y` when
## the camera is as low as it goes.
func row(on: Parallax2D, piece: String, y: float, opt: Dictionary = {}) -> KitTiles:
	var o := opt.duplicate()
	o.along_x = true
	var lowest := FLOOR_DEPTH - HALF_VIEW.y * 2.0
	return tiles(on, piece, Rect2(-500, y - lowest * (1.0 - on.scroll_scale.y) - 40, width + 1000, 40), o)


## A backdrop piece whose origin is seen at (x, y) by a camera centred there.
## opt: k size, flip, tint.
func back(on: Parallax2D, piece: String, x: float, y: float, opt: Dictionary = {}) -> KitProp:
	return _piece(on, piece, Vector2(x, y) * on.scroll_scale + HALF_VIEW * (Vector2.ONE - on.scroll_scale), opt)


## Tiles over an area, on a backdrop layer or any holder. opt: along_x, k, tint, wash_top,
## wash_bottom, side_line.
func tiles(on: Node, piece: String, area: Rect2, opt: Dictionary = {}) -> KitTiles:
	var t := KitTiles.new()
	t.name = _name(piece)
	t.kit = map
	t.piece = piece
	t.area = area
	t.along_x = opt.get("along_x", false)
	t.size_scale = opt.get("k", 1.0)
	t.tint = opt.get("tint", Color.WHITE)
	t.wash_top = opt.get("wash_top", Color(0, 0, 0, 0))
	t.wash_bottom = opt.get("wash_bottom", Color(0, 0, 0, 0))
	t.side_line = opt.get("side_line", 0.0)
	_add(on, t)
	return t


## Decoration at the play's own speed that never blocks: ladders, plants, posts, light.
func behind(piece: String, x: float, y: float, opt: Dictionary = {}) -> KitProp:
	return _piece(_holders["Behind"], piece, Vector2(x, y), opt)


## A ladder leaning behind the toys from a surface at `foot` up to `top`, as many lengths as it
## takes. For the eye only: it shows where a climb goes.
func ladder(x: float, top: float, foot: float, k: float = 1.2) -> void:
	var one := (float(_kit.ladder.origin[1]) - 14.0) * KitProp.PX
	var n := maxi(1, roundi((foot - top) / (one * k)))
	var fit := (foot - top) / (one * n)
	for i in n:
		behind("ladder", x, top + one * fit * (i + 1), {"k": fit})


## A post holding something up, from `top` down to `foot`.
func post(x: float, top: float, foot: float, k: float = 1.4) -> void:
	tiles(_holders["Behind"], "post", Rect2(x, top, 19.5 * k, foot - top), {"k": k})


func in_front(piece: String, x: float, y: float, opt: Dictionary = {}) -> KitProp:
	return _piece(_holders["Front"], piece, Vector2(x, y), opt)


# --- solid ------------------------------------------------------------------------------

## A solid piece with its origin at (x, y): shelves, things that hang. opt: k, flip.
func hang(piece: String, x: float, y: float, opt: Dictionary = {}) -> KitProp:
	var p := _piece(_holders["Props"], piece, Vector2(x, y), opt)
	var xf := Transform2D(0.0, p.position) * KitProp.image_xf_for(piece, p.flip, p.size_scale, map)
	var n := 0
	for c: Dictionary in _kit[piece].get("collision", []):
		var poly := PackedVector2Array()
		for pt: Array in c.poly:
			poly.append(xf * Vector2(float(pt[0]), float(pt[1])))
		n += 1
		var cp := CollisionPolygon2D.new()
		cp.name = "%s_%d" % [p.name, n]
		cp.polygon = poly
		_add(_holders["Terrain"], cp)
		_solids.append(poly)
	return p


## A solid piece standing on the first surface under (its middle, from): furniture, clutter.
func stand(piece: String, x: float, from: float = -1.0, opt: Dictionary = {}) -> KitProp:
	return hang(piece, x, surface(x + _middle(piece) * float(opt.get("k", 1.0)), from), opt)


## Solid tiles: a hill of `fill` with a `cap` along its top, both from the kit.
func hill(id: String, r: Rect2, fill: String = "soil", cap: String = "turf") -> void:
	_rect(id, r)
	tiles(_holders["Props"], fill, r, {"side_line": 1.2, "k": 1.7})
	tiles(_holders["Props"], cap, Rect2(r.position.x - 1.5, r.position.y - 8.0, r.size.x + 3.0, 8.0), {"along_x": true})


# --- the match --------------------------------------------------------------------------

func spawn(id: String, x: float, from: float = -10.0) -> void:
	var p := SpawnPoint.new()
	p.name = id
	p.position = Vector2(x, surface(x, from))
	_add(_holders["Spawns"], p)


## An own `interval` of -1 uses the match's.
func pickup(id: String, x: float, from: float, items: Array, interval: float = -1.0) -> void:
	var p := PickupPoint.new()
	p.name = id
	p.position = Vector2(x, surface(x, from))
	p.items = PackedStringArray(items)
	p.interval = interval
	_add(_holders["Pickups"], p)


func base(team: int, x: float, from: float = -10.0) -> void:
	var b := TeamBase.new()
	b.name = "BaseTeam%d" % team
	b.position = Vector2(x, surface(x, from))
	b.team = team
	_add(_holders["Bases"], b)


## The first solid surface below (x, from).
func surface(x: float, from: float) -> float:
	var best := INF
	for poly in _solids:
		for i in poly.size():
			var a := poly[i]
			var b := poly[(i + 1) % poly.size()]
			if (a.x - x) * (b.x - x) > 0.0 or a.x == b.x:
				continue
			var y := lerpf(a.y, b.y, (x - a.x) / (b.x - a.x))
			if y >= from and y < best:
				best = y
	if best == INF:
		push_error("no surface under %s, %s" % [x, from])
		return 0.0
	return snappedf(best, 0.25)


# --- inside -----------------------------------------------------------------------------

func _piece(on: Node, piece: String, at: Vector2, opt: Dictionary) -> KitProp:
	if not _kit.has(piece):
		push_error("%s has no piece %s" % [map, piece])
	var p := KitProp.new()
	p.name = _name(piece)
	p.kit = map
	p.piece = piece
	p.flip = opt.get("flip", false)
	p.size_scale = opt.get("k", 1.0)
	p.tint = opt.get("tint", Color.WHITE)
	p.cast_shadow = _kit[piece].kind == "prop"
	p.position = at
	_add(on, p)
	return p


## The middle of a piece's solid part, u from its origin.
func _middle(piece: String) -> float:
	var lo := INF
	var hi := -INF
	for c: Dictionary in _kit[piece].get("collision", []):
		for pt: Array in c.poly:
			lo = minf(lo, float(pt[0]))
			hi = maxf(hi, float(pt[0]))
	return ((lo + hi) * 0.5 - float(_kit[piece].origin[0])) * KitProp.PX


func _rect(id: String, r: Rect2) -> void:
	var cs := CollisionShape2D.new()
	cs.name = id
	var shape := RectangleShape2D.new()
	shape.size = r.size
	cs.shape = shape
	cs.position = r.get_center()
	_add(_holders["Terrain"], cs)
	_solids.append(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]))


func _name(piece: String) -> String:
	_counts[piece] = int(_counts.get(piece, 0)) + 1
	return piece.to_pascal_case() + str(_counts[piece])


func _holder(id: String, n: Node) -> void:
	n.name = id
	_holders[id] = n
	_add(_root, n)


func _add(parent: Node, child: Node) -> void:
	parent.add_child(child)
	child.owner = _root
