class_name ToyRig
extends RefCounted
## One look of one toy, ready to pose: its parts (pivots, parents, draw order), its pieces on
## the sheet, its springs and sockets, from the files `ToyCast` reads (docs/art-in-game.md,
## "Toys and looks"). Also the two-bone reach that puts the hands on a gun.
##
## Everything here is in author px (8 per u) in the rig's own frame: the root is the ground
## point between the feet, facing right, y down, angles in degrees clockwise.

class Piece:
	var name: StringName
	## On the sheet, texels, and where it is drawn from its pivot, author px.
	var src: Rect2
	var rect: Rect2
	## The same piece grown, in white: the team outline. Empty for pieces that need none.
	var edge_src: Rect2
	var edge_rect: Rect2


class Part:
	var name: StringName
	var parent: int = -1
	var pos: Vector2
	## What it draws: one piece, or one of several by kind (faces, hands, boots).
	var piece: Piece
	var swap: Dictionary = {}
	var spring: Spring


## How a hanging part moves (docs/art-in-game.md, `spring`).
class Spring:
	var freq: float
	var damp: float
	var drag: float
	var low: float
	var high: float
	var bend: float
	## Stands up from its pivot instead of hanging (ears).
	var up: bool = false
	## Skirts are pushed by the thighs: 1 by the front one, -1 by the back one.
	var leg: int = 0
	var rest: float = 0.0
	var slot: int = 0


## Slices a bending piece is drawn in.
const SLICES := 6
const EDGE_GROW := 6.0

static var _rigs: Dictionary = {}
static var _guns: Dictionary = {}

var toy: StringName
var look: StringName
var atlas: ArtAtlas
var parts: Array[Part] = []
var index: Dictionary = {}
## Parent-first order for solving, and back-to-front orders for drawing: as listed, and with
## the gun arm over the head for aiming up.
var solve_order: PackedInt32Array = []
var draw_order: PackedInt32Array = []
var draw_order_up: PackedInt32Array = []
## Where the gun goes in each order.
var gun_at: int = 0
var gun_at_up: int = 0
var springs: Array[Spring] = []
## Battery layers: team, stripes, dots, chevrons.
var team: Dictionary = {}
## What flies out when it pops (`bits.json`): piece names on the sheet by bit.
var bits: Dictionary = {}
var nozzles: PackedVector2Array = []
var near_grip: Vector2
var far_grip: Vector2
## The shared head circle's centre on the drawn head, in the head's frame (T-18).
var head_spot: Vector2
var scale: float = 1.0
var near_reach: Vector2
var far_reach: Vector2


## The rig of a look, its pieces on the match's `actors` sheet. Unknown names fall back.
static func of(toy_id: StringName, look_id: StringName = ToyCast.BASE) -> ToyRig:
	return _make(toy_id, look_id, ArtLibrary.actors(), "")


## The rig of a look at `texels` per u on a sheet of its own, for a toy shown big in a menu.
static func big(toy_id: StringName, look_id: StringName, texels: float) -> ToyRig:
	return _make(toy_id, look_id, null, "big%d" % int(texels), texels)


## Lets go of the menu's big toys.
static func drop_big() -> void:
	for k: String in _rigs.keys():
		if k.contains("/big"):
			_rigs.erase(k)


static func _make(toy_id: StringName, look_id: StringName, sheet: ArtAtlas, kind: String, texels: float = 0.0) -> ToyRig:
	var t := ToyCast.toy_or_default(toy_id)
	var l := ToyCast.look_or_base(t, look_id)
	var key := "%s/%s/%s" % [t, l, kind]
	var found: ToyRig = _rigs.get(key)
	# The sheets may have been dropped for another density since.
	if found != null and (sheet == null or found.atlas == sheet):
		return found
	var r := ToyRig.new()
	r.toy = t
	r.look = l
	if sheet == null:
		sheet = ArtAtlas.new()
		sheet.density = texels
	r.atlas = sheet
	r._read(ToyCast.rig_data(t, l), ToyCast.picture(t, l))
	_rigs[key] = r
	return r


## A weapon as a piece whose pivot is the grip, or null for one with no art.
static func gun(id: StringName) -> Piece:
	var a := ArtLibrary.actors()
	var found: Piece = _guns.get(id)
	if found != null and _guns.get(&"") == a:
		return found
	if _guns.get(&"") != a:
		_guns = {&"": a}
	var w := ArtLibrary.weapon(id)
	if w.is_empty():
		return null
	var name := ArtLibrary.weapon_piece(id)
	var p := Piece.new()
	p.name = name
	p.src = a.regions[name]
	p.rect = Rect2(-ArtLibrary.weapon_grip(w), a.size_of(name))
	var edge := StringName(String(name) + ":edge")
	if not a.has(edge):
		var img := ArtAtlas.raster(ArtLibrary.weapon_source(w), a.density * 2.0)
		if img != null:
			var pad := ceili(EDGE_GROW * a.density * 2.0 / ArtAtlas.AUTHOR_PX_PER_U) + 2
			var e := _grown(img, pad)
			a.add([[edge, e, a.size_of(name) + Vector2.ONE * pad * 8.0 / a.density]])
	if a.has(edge):
		p.edge_src = a.regions[edge]
		p.edge_rect = Rect2(p.rect.position - (a.size_of(edge) - p.rect.size) * 0.5, a.size_of(edge))
	_guns[id] = p
	return p


## A white silhouette of `img` grown by nearly `pad` pixels, at half its size.
static func _grown(img: Image, pad: int) -> Image:
	var out := Image.create_empty((img.get_width() + pad * 2 + 1) / 2 * 2, (img.get_height() + pad * 2 + 1) / 2 * 2, false, Image.FORMAT_RGBA8)
	var white := Image.create_empty(img.get_width(), img.get_height(), false, Image.FORMAT_RGBA8)
	white.fill(Color.WHITE)
	var all := Rect2i(Vector2i.ZERO, img.get_size())
	for i in 20:
		out.blit_rect_mask(white, img, all, Vector2i.ONE * pad + Vector2i((Vector2.from_angle(TAU * i / 20.0) * (pad - 2) * (1.0 if i % 2 == 0 else 0.98)).round()))
	out.blit_rect_mask(white, img, all, Vector2i.ONE * pad)
	out.resize(out.get_width() / 2, out.get_height() / 2, Image.INTERPOLATE_BILINEAR)
	return out


func _read(d: Dictionary, picture: Image) -> void:
	var pieces := _load_pieces(d, picture)
	for p: Dictionary in d.parts:
		var part := Part.new()
		part.name = StringName(p.name)
		part.pos = _v(p.pos)
		part.piece = pieces[p.piece]
		for k: String in p.get("swap", {}):
			part.swap[StringName(k)] = pieces[p.swap[k]]
		index[part.name] = parts.size()
		parts.append(part)
	for i in parts.size():
		parts[i].parent = index.get(StringName(d.parts[i].parent), -1)
	for n: String in d.get("springs", {}):
		var q: Dictionary = d.springs[n]
		var s := Spring.new()
		s.freq = float(q.freq)
		s.damp = float(q.damp)
		s.drag = float(q.drag)
		s.low = float(q.limit[0])
		s.high = float(q.limit[1])
		s.bend = float(q.get("bend", 0.0))
		s.up = bool(q.get("up", false))
		s.leg = {"back": -1, "front": 1}.get(q.get("leg", ""), 0)
		s.rest = float(q.get("rest", 0.0))
		s.slot = springs.size()
		springs.append(s)
		parts[index[StringName(n)]].spring = s
	for k: String in d.team:
		team[StringName(k)] = pieces[d.team[k]]
	_order(d)
	bits = _load_bits()
	for n: Dictionary in d.sockets.thrust:
		nozzles.append(_v(n.pos))
	near_grip = _v(d.sockets.weapon_grip.pos)
	far_grip = _v(d.sockets.weapon_support.pos)
	head_spot = _v(d.head.spot)
	scale = float(ToyCast.info(toy).get("scale", 1.0))
	near_reach = Vector2(parts[index[&"near_forearm"]].pos.length(), parts[index[&"near_hand"]].pos.length())
	far_reach = Vector2(parts[index[&"far_forearm"]].pos.length(), parts[index[&"far_hand"]].pos.length())


func _order(d: Dictionary) -> void:
	var ids := range(parts.size())
	ids.sort_custom(func(a: int, b: int) -> bool: return float(d.parts[a].z) < float(d.parts[b].z))
	var hand: int = index[&"near_hand"]
	var fore: int = index[&"near_forearm"]
	for i: int in ids:
		if i == hand:
			gun_at = draw_order.size()
		draw_order.append(i)
		if i != hand and i != fore:
			draw_order_up.append(i)
	gun_at_up = draw_order_up.size()
	# The hand goes over the gun, the forearm over the hand, as in the low order.
	draw_order_up.append(hand)
	draw_order_up.append(fore)
	var done := {-1: true}
	while solve_order.size() < parts.size():
		for i in parts.size():
			if not done.has(i) and done.has(parts[i].parent):
				done[i] = true
				solve_order.append(i)


func _load_pieces(d: Dictionary, picture: Image) -> Dictionary:
	var out := {}
	var add: Array = []
	var base := "toys/%s/%s/" % [toy, look]
	for n: String in d.pieces:
		var q: Dictionary = d.pieces[n]
		add.append(_cut(StringName(base + n), picture, q))
		if q.has("edge"):
			add.append(_cut(StringName(base + n + ":edge"), picture, q.edge))
	if not atlas.has(add[0][0]):
		atlas.add(add)
	for n: String in d.pieces:
		var q: Dictionary = d.pieces[n]
		var p := Piece.new()
		p.name = StringName(base + n)
		p.src = atlas.regions[p.name]
		p.rect = Rect2(-_v(q.pivot), _v(q.size))
		if q.has("edge"):
			p.edge_src = atlas.regions[StringName(base + n + ":edge")]
			p.edge_rect = Rect2(-_v(q.edge.pivot), _v(q.edge.size))
		out[n] = p
	return out


func _load_bits() -> Dictionary:
	var out := {}
	var add: Array = []
	var d := ToyCast.bits(toy)
	var picture: Image = null
	for n: String in d.pieces:
		var name := StringName("toys/%s/bits/%s" % [toy, n])
		out[StringName(n)] = name
		if not atlas.has(name):
			if picture == null:
				picture = ToyCast.load_picture(ToyCast.DIR + "%s/bits.webp" % toy)
			add.append(_cut(name, picture, d.pieces[n]))
	atlas.add(add)
	return out


## One piece cut from the look's picture and brought to the sheet's density.
func _cut(name: StringName, picture: Image, q: Dictionary) -> Array:
	var img := picture.get_region(Rect2i(int(q.rect[0]), int(q.rect[1]), int(q.rect[2]), int(q.rect[3])))
	img.fix_alpha_edges()
	var size := _v(q.size)
	var want := (size * atlas.density / ArtAtlas.AUTHOR_PX_PER_U).ceil().max(Vector2.ONE)
	if want.x < img.get_width():
		img.resize(int(want.x), int(want.y), Image.INTERPOLATE_LANCZOS)
	return [name, img, size]


static func _v(a: Array) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))


## Two-bone reach for a limb hanging along +y at rest, from `shoulder` to `target`, both in rig
## space. Returns the world angles (degrees) of the upper and lower piece; the elbow falls
## below and behind the line.
static func reach(shoulder: Vector2, target: Vector2, bones: Vector2) -> Vector2:
	var d := target - shoulder
	var dist := clampf(d.length(), absf(bones.x - bones.y) + 0.01, bones.x + bones.y - 0.01)
	var along := atan2(d.y, d.x)
	var a := acos(clampf((bones.x * bones.x + dist * dist - bones.y * bones.y) / (2.0 * bones.x * dist), -1.0, 1.0))
	var b := acos(clampf((bones.x * bones.x + bones.y * bones.y - dist * dist) / (2.0 * bones.x * bones.y), -1.0, 1.0))
	var upper := along + a
	return Vector2(rad_to_deg(upper) - 90.0, rad_to_deg(upper - PI + b) - 90.0)
