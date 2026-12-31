class_name Hud
extends Control
## The in-match HUD (US-25): health and battery together, ammo and reserve, grenades by type, the
## clock and scores, the kill feed, the respawn panel, radar edge arrows and hit direction.
## Draws what its `HudSource` gives it; decides nothing.
##
## Lay it over the whole screen in a CanvasLayer. Everything sits clear of the thumbs (US-25.5):
## the face, meters, scores and clock along the top, the feed under the clock, the gun and grenades
## at the bottom between the two inner buttons. No letter is smaller than 13 units, which is 2.2 mm
## on a 5-inch phone. Pictures come from the screens' sheet (`UiSkin`) and the match's own art.

## Room for the weapon between two names in the kill feed.
const FEED_PICTURE := 38.0
const HIT_LIFE := 1.0
## Below this share a meter flashes.
const LOW := 0.3
## The clock turns to the danger colour for the last seconds.
const LAST_SECONDS := 30.0
const FACE_TEXELS := 7.0
## The bottom row: the ammo plate's width, a plate's height, the gap, and the room between the
## grenade and melee buttons on the narrowest screen.
const AMMO_WIDTH := 96.0
const BOX := Vector2(36, 42)
const GAP := 4.0
const BOTTOM_ROOM := 172.0

var source: HudSource
var state := HudState.new()
var radar: Radar
## The visible world rect this frame, from the camera, for the radar.
var view_rect: Rect2 = Rect2()

## Hit markers: direction (y down) and age.
var _hits: Array[Dictionary] = []
var _t: float = 0.0
var _at: Dictionary = {}
var _face: ToyPreview = null


func setup(hud_source: HudSource, view_rules: ViewRules) -> void:
	source = hud_source
	radar = Radar.new(view_rules)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _process(dt: float) -> void:
	if source == null:
		return
	_t += dt
	source.read(state, dt)
	if view_rect.size != Vector2.ZERO:
		radar.step(dt, state.my_position, view_rect, state.my_team, state.contacts)
	for from in state.hits_from:
		var d := from - state.my_position
		if d.length_squared() > 1e-6:
			_hits.append({"dir": d.normalized(), "age": 0.0})
	for h in _hits:
		h.age += dt
	_hits = _hits.filter(func(h: Dictionary) -> bool: return h.age < HIT_LIFE)
	queue_redraw()


## Where each plate sits on a screen of `area`, so a test can hold them clear of the thumbs
## (US-25.5) and of each other.
static func plates(area: Vector2, scores: int = 2, grenade_kinds: int = 1) -> Dictionary:
	var w := area.x
	var kinds := maxi(grenade_kinds, 1)
	var box := minf(BOX.x, (BOTTOM_ROOM - AMMO_WIDTH) / kinds - GAP)
	var row := AMMO_WIDTH + (box + GAP) * kinds
	var out := {
		"portrait": Rect2(8, 4, 54, 54), "health": Rect2(46, 6, 124, 25), "battery": Rect2(46, 30, 116, 25),
		"scores": Rect2(w * 0.5 - (scores * 34.0 + 16.0) * 0.5, 3, scores * 34.0 + 16.0, 47),
		"clock": Rect2(w - 232, 9, 88, 28), "kills": Rect2(w - 130, 9, 74, 28),
		"ammo": Rect2(w * 0.5 - row * 0.5, area.y - BOX.y - 5.0, AMMO_WIDTH, BOX.y),
		"feed": Rect2(w - 270, 51, 206, HudState.FEED_MAX * 20.0),
	}
	for i in kinds:
		out["grenade%d" % i] = Rect2(w * 0.5 - row * 0.5 + AMMO_WIDTH + GAP + (box + GAP) * i, area.y - BOX.y - 5.0, box, BOX.y)
	return out


func _draw() -> void:
	_at = plates(size, maxi(state.scores.size(), 1), state.grenades.size())
	_draw_radar()
	_draw_hits()
	_draw_vitals()
	# A lesson has no clock and no score.
	if state.clock >= 0.0:
		_draw_scores()
		_draw_clock()
	_draw_ammo()
	_draw_feed()
	if state.popped:
		_draw_respawn()
	elif state.missed_pickup > 0.0:
		_words(Rect2(size.x * 0.5 - 120.0, size.y * 0.5 + 34.0, 240.0, 20.0), Say.line("hud.too_late"), 16, Color(HudStyle.AMMO, minf(1.0, state.missed_pickup * 3.0)))


## The player's own face in the ring beside the meters.
func show_face(toy: StringName, look: StringName, rules: Ruleset) -> void:
	if _face == null:
		_face = ToyPreview.new(rules, true, FACE_TEXELS)
		_face.name = "Face"
		var ring: Rect2 = plates(size).portrait
		_face.position = ring.position + Vector2(3, 1)
		_face.size = ring.size - Vector2(6, 6)
		add_child(_face)
	_face.show_toy(toy, look)


func _plate(name: String, r: Rect2) -> void:
	UiSkin.frame(get_canvas_item(), "frame/" + name, r)


func _words(r: Rect2, s: String, font_size: int, color: Color = HudStyle.TEXT) -> void:
	# Centred both ways on capitals and digits.
	HudStyle.text(self, Vector2(r.position.x, r.get_center().y + font_size * 0.35), s, font_size, color, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)


# --- health and battery (US-25.1, US-25.2) ---

func _draw_vitals() -> void:
	var hp := clampf(state.health / maxf(state.health_max, 1.0), 0.0, 1.0)
	var low := hp < LOW
	var share := 1.0 if state.batteries_included else clampf(state.battery / maxf(state.battery_max, 0.001), 0.0, 1.0)
	for name: String in ["health", "battery"]:
		_plate("meter", _at[name])
	var health := _tube(_at.health)
	_bar(health, hp, "frame/bar_red" if low and fmod(_t, 0.5) < 0.3 else HudStyle.health_bar())
	_words(health, "%d" % ceili(state.health), 14)
	var battery := _tube(_at.battery)
	_bar(battery, share, "frame/bar_red" if share < LOW and fmod(_t, 0.5) < 0.3 else HudStyle.battery_bar())
	if state.batteries_included:
		# US-25.2: it never runs down, so it says so instead of a number.
		UiSkin.put(self, "icon/infinity", battery.get_center(), 34.0)
	else:
		_words(battery, Say.line("common.percent", {"n": roundi(share * 100.0)}), 14)
	UiSkin.put(self, "round/ring", (_at.portrait as Rect2).get_center(), _at.portrait.size.x)
	var beat := 1.0 + (0.16 * absf(sin(_t * 6.0)) if low and state.health > 0.0 else 0.0)
	UiSkin.put(self, "icon/heart", Vector2(health.position.x - 1.0, health.get_center().y), 30.0 * beat)
	UiSkin.put(self, "icon/bolt", Vector2(battery.position.x - 1.0, battery.get_center().y), 30.0)


## Where a capsule's tube runs, right of its icon.
func _tube(plate: Rect2) -> Rect2:
	return Rect2(plate.position + Vector2(25, 5), plate.size - Vector2(32, 10))


func _bar(r: Rect2, share: float, name: String) -> void:
	_plate("bar_back", r)
	if share > 0.0:
		var w := maxf(r.size.x * share, minf(r.size.y * 0.6, r.size.x))
		UiSkin.frame(get_canvas_item(), name, Rect2(r.position, Vector2(w, r.size.y)))


# --- clock and scores ---

func _draw_clock() -> void:
	var r: Rect2 = _at.clock
	_plate("meter", r)
	UiSkin.put(self, "icon/stopwatch", Vector2(r.position.x + 9.0, r.get_center().y - 2.0), 40.0)
	var s := ceili(state.clock)
	var words := "%d:%02d" % [s / 60, s % 60]
	var low := state.clock <= LAST_SECONDS
	var beat := 2 if low and fmod(state.clock, 1.0) > 0.75 else 0
	_words(Rect2(r.position + Vector2(24, 0), r.size - Vector2(30, 0)), words, 19 + beat, HudStyle.danger().lightened(0.25) if low else HudStyle.TEXT)
	if state.team_mode:
		var k: Rect2 = _at.kills
		_plate("meter", k)
		UiSkin.put(self, "icon/star", Vector2(k.position.x + 9.0, k.get_center().y - 1.0), 36.0)
		_words(Rect2(k.position + Vector2(22, 0), k.size - Vector2(28, 0)), str(state.my_kills), 19)


## Each team's shape and kills, or the player's kills and the best of the others.
func _draw_scores() -> void:
	if state.scores.is_empty():
		return
	var r: Rect2 = _at.scores
	_plate("meter_gold", r)
	var x := r.position.x + 8.0
	for sc in state.scores:
		var c := Vector2(x + 17.0, r.position.y + 16.0)
		if sc.mine:
			UiSkin.frame(get_canvas_item(), "frame/slot", Rect2(x + 1.0, r.position.y + 5.0, 32.0, r.size.y - 10.0), Color(1.9, 1.7, 1.2))
		if sc.team >= 0:
			TeamPalette.draw_shape(self, sc.team, c, 7.5)
		else:
			UiSkin.put(self, "icon/star" if sc.mine else "icon/crown", c, 27.0)
		_words(Rect2(x, r.position.y + 24.0, 34.0, 18.0), str(sc.kills), 17, HudStyle.AMMO if sc.mine else HudStyle.TEXT)
		x += 34.0


# --- ammo and grenades ---

func _draw_ammo() -> void:
	var r: Rect2 = _at.ammo
	_plate("meter_gold", r)
	var picture := Rect2(r.position + Vector2(7, 6), Vector2(41, r.size.y - 12.0))
	if not UiSkin.prop(self, ArtLibrary.weapon_piece(state.weapon), picture):
		UiSkin.put(self, "icon/melee", picture.get_center(), 32.0)
	var right := Rect2(r.position + Vector2(48, 0), Vector2(r.size.x - 53.0, r.size.y))
	if state.reloading:
		draw_set_transform(right.get_center(), _t * 9.0)
		UiSkin.put(self, "icon/reload", Vector2.ZERO, 36.0)
		draw_set_transform(Vector2.ZERO)
	elif state.ammo_infinite:
		UiSkin.put(self, "icon/infinity", right.get_center(), 36.0)
	else:
		var empty := state.magazine <= 0 and state.off_magazine <= 0
		_words(Rect2(right.position + Vector2(0, 4), Vector2(right.size.x, 19)), str(state.magazine) if state.off_magazine < 0 else "%d+%d" % [state.magazine, state.off_magazine], 20 if state.off_magazine < 0 else 18, HudStyle.danger().lightened(0.2) if empty else HudStyle.TEXT)
		_words(Rect2(right.position + Vector2(0, 21), Vector2(right.size.x, 14)), "/ %d" % state.reserve, 13, HudStyle.PLASTIC_SHADE)
	# Grenades by type with their counts, the one thrown next first and lit (US-12.4).
	for i in state.grenades.size():
		var g: HudState.Grenade = state.grenades[i]
		var b: Rect2 = _at["grenade%d" % i]
		var tint := Color.WHITE if g.count > 0 and i == 0 else Color(0.62, 0.62, 0.66)
		_plate("meter_gold", b)
		UiSkin.prop(self, grenade_art(g.kind), b.grow(-7.0), tint)
		HudStyle.text(self, Vector2(b.position.x, b.end.y - 6.0), Say.line("hud.count", {"n": g.count}), 14, tint, HORIZONTAL_ALIGNMENT_RIGHT, b.size.x - 5.0)


static func grenade_art(kind: StringName) -> StringName:
	return ArtLibrary.weapon_piece(StringName("%s_grenade" % kind))


# --- kill feed ("popped") ---

func _draw_feed() -> void:
	var r: Rect2 = _at.feed
	var y := r.position.y
	for l in state.feed:
		var a := clampf((HudState.FEED_LIFE - l.age) / 0.6, 0.0, 1.0)
		var font_size := 13
		var left := HudStyle.text_width(l.killer, font_size) if not l.suicide else 0.0
		var right := HudStyle.text_width(l.victim, font_size)
		var teams := 12.0 if l.victim_team >= 0 else 0.0
		var total := left + right + FEED_PICTURE + teams * (1.0 if l.suicide else 2.0)
		var x := r.end.x - total - 7.0
		UiSkin.frame(get_canvas_item(), "frame/slot", Rect2(x - 7.0, y, total + 14.0, 19.0), Color(1, 1, 1, 0.82 * a))
		if not l.suicide:
			x = _name(l.killer, l.killer_team, x, y, font_size, a)
		# What did it between the two names, on a burst: a toy popped (US-15.3).
		var mid := Vector2(x + FEED_PICTURE * 0.5, y + 9.0)
		var tint := Color(1, 1, 1, a)
		UiSkin.put(self, "icon/burst", mid, 25.0, Color(1, 1, 1, a * 0.75))
		if not UiSkin.prop(self, feed_picture(l.weapon_id), Rect2(mid - Vector2(17.0, 9.5), Vector2(34.0, 19.0)), tint) and l.weapon_id == CombatSim.BARE_HANDS:
			UiSkin.put(self, "icon/melee", mid, 20.0, tint)
		_name(l.victim, l.victim_team, x + FEED_PICTURE, y, font_size, a)
		y += 20.0


static func feed_picture(id: StringName) -> StringName:
	return grenade_art(id) if WeaponTable.GRENADES.has(id) else ArtLibrary.weapon_piece(id)


func _name(who: String, team: int, x: float, y: float, font_size: int, a: float) -> float:
	if team >= 0:
		TeamPalette.draw_shape(self, team, Vector2(x + 5.0, y + 9.0), 3.6, a)
		x += 12.0
	HudStyle.text(self, Vector2(x, y + 14.0), who, font_size, Color(_name_color(team), a))
	return x + HudStyle.text_width(who, font_size)


func _name_color(team: int) -> Color:
	return TeamPalette.color(team).lightened(0.35) if team >= 0 else HudStyle.TEXT


# --- respawn countdown ---

## As wide as its longest line needs.
static func respawn_width(by: String) -> float:
	return maxf(260.0, HudStyle.text_width(by, 15) + 32.0)


func _draw_respawn() -> void:
	var by := Say.line("hud.by_floor")
	if state.popped_by != "":
		by = Say.line("hud.by_with" if state.popped_with != "" else "hud.by", {"who": state.popped_by, "what": state.popped_with})
	var wide := respawn_width(by)
	var r := Rect2(size * 0.5 + Vector2(-wide * 0.5, -46.0), Vector2(wide, 104.0))
	_plate("meter_gold", r)
	UiSkin.put(self, "icon/burst", r.position + Vector2(34, 26), 52.0)
	UiSkin.put(self, "icon/burst", Vector2(r.end.x - 34, r.position.y + 26), 52.0)
	_words(Rect2(r.position + Vector2(0, 9), Vector2(r.size.x, 34)), Say.line("hud.popped"), 30, HudStyle.AMMO)
	_words(Rect2(r.position + Vector2(0, 46), Vector2(r.size.x, 18)), by, 15, _name_color(state.popped_by_team))
	_words(Rect2(r.position + Vector2(0, 70), Vector2(r.size.x, 22)), Say.line("hud.back_in", {"n": ceili(state.respawn_in)}), 18)


# --- radar arrows (US-25.3) and hit direction (US-25.4) ---

func _draw_radar() -> void:
	if radar == null:
		return
	var c := size * 0.5
	var ring := radar.ring(size.y)
	for a in radar.visible():
		var p := c + a.dir * ring
		var side := Vector2(-a.dir.y, a.dir.x)
		var col: Color
		if a.enemy:
			# Enemy: a solid red arrowhead.
			col = Color(HudStyle.danger(), a.alpha)
			var pts := PackedVector2Array([p + a.dir * 10.0, p - a.dir * 6.0 + side * 8.0, p - a.dir * 6.0 - side * 8.0])
			var rim := PackedVector2Array([p + a.dir * 12.5, p - a.dir * 7.5 + side * 10.0, p - a.dir * 7.5 - side * 10.0])
			draw_colored_polygon(rim, Color(HudStyle.INK, a.alpha))
			draw_colored_polygon(pts, col)
		else:
			# Teammate: an open chevron in the team colour, so the two differ by shape too.
			col = Color(TeamPalette.color(state.my_team), a.alpha)
			var pts := PackedVector2Array([p - a.dir * 6.0 + side * 8.0, p + a.dir * 8.0, p - a.dir * 6.0 - side * 8.0])
			draw_polyline(pts, Color(HudStyle.INK, a.alpha), 6.0, true)
			draw_polyline(pts, col, 3.0, true)


func _draw_hits() -> void:
	var c := size * 0.5
	var ring := size.y * 0.26
	for h in _hits:
		var a: float = 1.0 - float(h.age) / HIT_LIFE
		var dir: Vector2 = h.dir
		var ang := dir.angle()
		draw_arc(c, ring, ang - 0.32, ang + 0.32, 16, Color(HudStyle.INK, 0.6 * a), 9.0, true)
		draw_arc(c, ring, ang - 0.3, ang + 0.3, 16, Color(HudStyle.danger(), 0.9 * a), 5.0, true)
		var tip := c + dir * (ring + 12.0)
		var side := Vector2(-dir.y, dir.x)
		draw_colored_polygon(PackedVector2Array([tip, c + dir * (ring + 2.0) + side * 7.0, c + dir * (ring + 2.0) - side * 7.0]), Color(HudStyle.danger(), 0.9 * a))
