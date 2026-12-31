class_name ToyView
extends Node2D
## Draws one toy from its sim state, between the last two ticks: one of the six toys in one of
## its looks (US-41.1), posed by `ToyAnimator`, its guns in its hands (US-11.5), thrust and smoke
## from both battery nozzles against the push (US-03.1), the body lean (US-03.4), team colour and
## pattern on the batteries and a thin team outline (US-26.1, US-26.2), and its own pop (US-15.1).
##
## Everything a toy draws is a piece of the one `actors` sheet, drawn straight onto this node, so
## toys that are drawn after one another go to the GPU as one batch.
##
## Reads `SimToy`, its `Fighter` and combat events; changes nothing. The hitbox is the sim's
## (T-18); the art never changes it.

const HITBOX := Color(1.0, 0.1, 0.3)
const HITBOX_HEAD := Color(1.0, 0.85, 0.1)
const SHADOW := Color(0.08, 0.06, 0.1, 0.32)
## How far below the feet a contact shadow still shows, u.
const SHADOW_REACH := 90.0
## Thrust smoke puffs per second per nozzle at full thrust.
const PUFF_RATE := 9.0
## A dead battery coughs this many times, this far apart, s (US-03.3).
const COUGHS := 3
const COUGH_GAP := 0.13
## Toys this far outside the screen are not posed or drawn, u.
const OFF_SCREEN := 70.0
const PX := 1.0 / ArtAtlas.AUTHOR_PX_PER_U

var toy: SimToy
var rules: Ruleset
## The match's combat, for the toy's fighter and its events; may be null (movement only).
var combat: CombatSim:
	set(c):
		if combat != null and combat.event.is_connected(_on_event):
			combat.event.disconnect(_on_event)
		combat = c
		if combat != null:
			combat.event.connect(_on_event)
var show_hitboxes: bool = false
## A fighter to draw with when there is no combat (sheets, tests).
var fixed_fighter: Fighter
var animator: ToyAnimator
var frame: ToyAnimator.Frame

## Time all toys spent on posing and drawing, microseconds, for `PerfLog`.
static var spent_usec: int = 0

var _atlas: ArtAtlas
var _glow: Node2D
var _front: Node2D
var _team: int = -99
var _team_color: Color = Color.WHITE
var _edge_color: Color = Color.WHITE
var _pattern: StringName = &""
var _flicker: float = 0.0
var _puff_debt: float = 0.0
var _was_thrusting: bool = false
var _coughs: int = 0
var _cough_in: float = 0.0
var _last_pos: Vector2
var _vel: Vector2 = Vector2.ZERO
var _shadow_y: float = -1.0
var _shadow_k: float = 0.0
## Posed this frame, so drawn.
var _shown: bool = false


func _init(sim_toy: SimToy = null, ruleset: Ruleset = null, combat_sim: CombatSim = null) -> void:
	toy = sim_toy
	rules = ruleset
	z_index = 10
	_atlas = ArtLibrary.actors()
	animator = ToyAnimator.new(ToyRig.of(toy.toy_type, toy.toy_look) if toy != null else null, ruleset)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_glow = Node2D.new()
	_glow.name = "Glow"
	# One step up, so all toys batch together and all glows after them.
	_glow.z_index = 1
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow.material = add
	_glow.draw.connect(_draw_glow)
	add_child(_glow)
	_front = Node2D.new()
	_front.name = "Debug"
	_front.draw.connect(_draw_debug)
	add_child(_front)
	if combat_sim != null:
		combat = combat_sim


func fighter() -> Fighter:
	if fixed_fighter != null:
		return fixed_fighter
	return combat.fighter(toy.toy_id) if combat != null else null


## Shows the toy between its last two ticks, `alpha` of the way.
func sync(alpha: float, delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	_sync(alpha, delta)
	spent_usec += Time.get_ticks_usec() - t0


func _sync(alpha: float, delta: float) -> void:
	var at := toy.prev_position.lerp(toy.position, alpha)
	if delta > 0.0:
		_vel = _vel.lerp((at - _last_pos) / delta, clampf(delta * 20.0, 0.0, 1.0))
	if (at - _last_pos).length() > 200.0:
		_vel = toy.velocity
	_last_pos = at
	position = at
	var f := fighter()
	_set_team(f.team if f != null else Fighter.NO_TEAM)
	if animator.rig.toy != toy.toy_type or animator.rig.look != toy.toy_look:
		_wear()
	if not toy.active or not _on_screen():
		animator.rest(delta)
		_was_thrusting = toy.thrust > 0.0
		# Nothing drawn until it is seen again. The last frame stays, for a pop off screen.
		if _shown:
			_shown = false
			_redraw()
		return
	_shown = true
	frame = animator.update(toy, f, toy.velocity, delta)
	_flicker += delta * 30.0
	if delta > 0.0:
		_emit_smoke(delta)
	_update_shadow()
	_redraw()


func _redraw() -> void:
	queue_redraw()
	_glow.queue_redraw()
	_front.queue_redraw()


func _on_screen() -> bool:
	if not is_inside_tree() or frame == null:
		return true
	var xf := get_viewport().get_canvas_transform()
	var margin := OFF_SCREEN * xf.get_scale().x
	return get_viewport_rect().grow(margin).has_point(xf * global_position)


func _wear() -> void:
	var rig := ToyRig.of(toy.toy_type, toy.toy_look)
	if rig != animator.rig:
		animator.wear(rig)


func _set_team(team: int) -> void:
	if team == _team:
		return
	_team = team
	_team_color = TeamLook.battery_color(team)
	_edge_color = TeamLook.outline_color(team)
	_pattern = TeamLook.pattern(team)


func _on_event(e: Dictionary) -> void:
	var mine: bool = e.get("toy", -1) == toy.toy_id
	match e.type:
		&"shot":
			if mine and frame != null:
				animator.kick(bool(e.get("off_hand", false)))
				var i := 1 if bool(e.get("off_hand", false)) and frame.muzzles.size() > 1 else 0
				if i < frame.muzzles.size():
					var big := 1.4 if e.weapon in [&"rocket_launcher", &"pump_shotgun", &"sniper_rifle"] else 1.0
					FxField.of(self).muzzle_flash(global_transform * frame.muzzles[i], big, e.weapon, toy.velocity)
		&"hit":
			if mine:
				var a := combat.fighter(e.get("attacker", 0))
				var from_x := toy.position.x + 1.0
				if a != null and a.toy != toy:
					from_x = a.toy.position.x
				animator.flinch(from_x, toy.position.x)
		&"pop":
			if mine:
				_pop()
			elif e.get("killer", -1) == toy.toy_id:
				animator.scored()


func _emit_smoke(delta: float) -> void:
	var thrusting := toy.thrust > 0.0
	var field := FxField.of(self)
	if thrusting and not _was_thrusting and frame != null:
		for n in frame.nozzles:
			field.smoke_ring(to_global(n), frame.thrust_dir)
	if frame != null:
		_sputter(thrusting, delta, field)
	_was_thrusting = thrusting
	if not thrusting or frame == null:
		return
	_puff_debt += delta * PUFF_RATE * (0.4 + 0.6 * toy.thrust)
	while _puff_debt >= 1.0:
		_puff_debt -= 1.0
		for n in frame.nozzles:
			field.thrust_puff(to_global(n) + frame.thrust_dir * 10.0, frame.thrust_dir, _vel, toy.thrust)


## The battery ran out in the air with the stick still asking: a few coughs of smoke and sparks
## from the nozzles, and nothing more (US-03.3).
func _sputter(thrusting: bool, delta: float, field: FxField) -> void:
	if thrusting or toy.foot_contact:
		_coughs = 0
	elif _was_thrusting and toy.battery <= 0.0:
		_coughs = COUGHS
		_cough_in = 0.0
	if _coughs <= 0:
		return
	_cough_in -= delta
	if _cough_in > 0.0:
		return
	_cough_in = COUGH_GAP
	_coughs -= 1
	for n in frame.nozzles:
		field.smoke_ring(to_global(n), Vector2.DOWN)
		field.thrust_puff(to_global(n) + Vector2(0.0, 5.0), Vector2.DOWN, _vel, 0.8)
		field.sparks(to_global(n), Vector2.DOWN, 3, 0.7)


func _update_shadow() -> void:
	_shadow_k = 0.0
	if not is_inside_tree() or not toy.active:
		return
	var feet := global_position + Vector2(0, -rules.body_bottom)
	var q := PhysicsRayQueryParameters2D.create(feet + Vector2(0, -2), feet + Vector2(0, SHADOW_REACH), 1)
	var hit := get_world_2d().direct_space_state.intersect_ray(q)
	if hit.is_empty() or hit.normal.y > -0.5:
		return
	var d: float = hit.position.y - feet.y
	_shadow_y = hit.position.y - global_position.y
	_shadow_k = clampf(1.0 - d / SHADOW_REACH, 0.0, 1.0)


# ---------------------------------------------------------------- drawing

func _draw() -> void:
	if not _shown:
		return
	var t0 := Time.get_ticks_usec()
	# Contact shadow on whatever is under the feet, smaller and lighter the higher the toy.
	if _shadow_k > 0.0:
		var w := 15.0 * (0.55 + 0.45 * _shadow_k)
		var src: Rect2 = _atlas.regions[ArtLibrary.SHADOW]
		draw_texture_rect_region(_atlas.texture, Rect2(-w, _shadow_y - w * 0.26, w * 2.0, w * 0.52), src, Color(SHADOW, SHADOW.a * _shadow_k * 1.6))
	# Thrust flames from both nozzles, under the body, along the push (US-03.1).
	if toy.thrust > 0.0:
		var piece := ArtLibrary.fx_piece("thrust_flame" if fmod(_flicker, 2.0) < 1.0 else "thrust_flame_b")
		var origin := _fx_origin(piece)
		var len := (0.7 + 0.6 * toy.thrust) * (0.88 + 0.12 * sin(_flicker * 1.7))
		for i in frame.nozzles.size():
			var n: Vector2 = frame.nozzles[i]
			var rot := frame.thrust_dir.angle() - PI * 0.5
			var s := Vector2(0.7, len * (1.0 if i == 0 else 0.9)) * PX
			draw_set_transform_matrix(Transform2D(rot, s, 0.0, n) * Transform2D(0.0, -origin))
			_atlas.draw(self, piece)
	draw_frame(self, _atlas, animator.rig, frame, _team_color, _edge_color, _pattern, TeamLook.has_marks(_team))
	spent_usec += Time.get_ticks_usec() - t0


## Draws a posed toy onto `ci`: the team outline, then the pieces back to front, the battery
## layers over the pack. Also for a toy in a menu.
static func draw_frame(ci: CanvasItem, atlas: ArtAtlas, rig: ToyRig, f: ToyAnimator.Frame, battery: Color = Color.WHITE, edge: Color = Color.WHITE, pattern: StringName = &"", marks: bool = false) -> void:
	var item := ci.get_canvas_item()
	var tex := atlas.texture.get_rid()
	if marks:
		for i in f.pieces.size():
			var p := f.pieces[i]
			if p.edge_src.size.x > 0.0:
				_put(item, tex, f.xfs[i], p.edge_rect, p.edge_src, edge, f.sways[i])
	for i in f.pieces.size():
		var p := f.pieces[i]
		_put(item, tex, f.xfs[i], p.rect, p.src, Color.WHITE, f.sways[i])
		if marks and i == f.pack:
			var layer: ToyRig.Piece = rig.team[&"team"]
			_put(item, tex, f.xfs[i], layer.rect, layer.src, battery, 0.0)
			if pattern != &"":
				layer = rig.team[pattern]
				_put(item, tex, f.xfs[i], layer.rect, layer.src, Color.WHITE, 0.0)
	RenderingServer.canvas_item_add_set_transform(item, Transform2D.IDENTITY)


## One piece. A bending one is drawn in slices, each slid sideways along the one above it, so it
## curves with no gaps and still batches.
static func _put(item: RID, tex: RID, xf: Transform2D, rect: Rect2, src: Rect2, color: Color, sway: float) -> void:
	if absf(sway) < 0.01:
		RenderingServer.canvas_item_add_set_transform(item, xf)
		RenderingServer.canvas_item_add_texture_rect_region(item, rect, tex, src, color)
		return
	# The slip grows with the square of the distance from the pivot, to either side of it.
	var tip := maxf(rect.end.y, -rect.position.y)
	var h := rect.size.y / ToyRig.SLICES
	var src_h := src.size.y / ToyRig.SLICES
	for k in ToyRig.SLICES:
		var y0 := rect.position.y + h * k
		var y1 := y0 + h
		var x0 := -sway * y0 * absf(y0) / tip
		var slope := (-sway * y1 * absf(y1) / tip - x0) / h
		RenderingServer.canvas_item_add_set_transform(item, xf * Transform2D(Vector2.RIGHT, Vector2(slope, 1.0), Vector2(x0 - slope * y0, 0.0)))
		RenderingServer.canvas_item_add_texture_rect_region(item, Rect2(rect.position.x, y0, rect.size.x, h), tex, Rect2(src.position.x, src.position.y + src_h * k, src.size.x, src_h), color)


func _draw_glow() -> void:
	if not _shown or toy.thrust <= 0.0:
		return
	var piece := ArtLibrary.fx_piece("thrust_glow")
	var origin := _fx_origin(piece)
	var s := (0.35 + 0.3 * toy.thrust) * (0.9 + 0.1 * sin(_flicker * 2.3))
	var mid := (frame.nozzles[0] + frame.nozzles[frame.nozzles.size() - 1]) * 0.5
	_glow.draw_set_transform_matrix(Transform2D(frame.thrust_dir.angle() - PI * 0.5, Vector2(s, s) * PX, 0.0, mid) * Transform2D(0.0, -origin))
	_atlas.draw(_glow, piece, Vector2.ZERO, Color(1, 1, 1, 0.85))
	_glow.draw_set_transform_matrix(Transform2D.IDENTITY)


func _draw_debug() -> void:
	if not show_hitboxes or not _shown:
		return
	for cs: CollisionShape2D in toy.hit_shapes():
		if cs.shape is CircleShape2D:
			_front.draw_arc(cs.position, (cs.shape as CircleShape2D).radius, 0.0, TAU, 32, HITBOX_HEAD, 1.0)
		else:
			var r := cs.shape.get_rect()
			r.position += cs.position
			_front.draw_rect(r, HITBOX, false, 1.0)
	_front.draw_circle(Vector2.ZERO, 1.5, HITBOX)


func _fx_origin(piece: StringName) -> Vector2:
	var d: Dictionary = ArtLibrary.fx().get(String(piece).trim_prefix("fx/"), {})
	return Vector2(float(d.origin[0]), float(d.origin[1])) if d.has("origin") else Vector2.ZERO


# ---------------------------------------------------------------- the pop

## The toy's own pop (US-15.1, US-41.2): its parts fly off from where they were, and its own
## stuff bursts out: the robot's gears and springs, the bunny's stuffing, the monster's goo. How
## it all flies is `pop` in the toy's `toy.json`.
func _pop() -> void:
	if frame == null:
		return
	var field := FxField.of(self)
	var g := global_transform
	var centre := g * Vector2(0, -6)
	var rig := animator.rig
	var how: Dictionary = ToyCast.info(rig.toy).get("pop", {})
	var way: Dictionary = how.get("parts", {})
	# Parts drawn on one another fly as one.
	var together := {&"face": &"head", &"hip_lines": &"pelvis"}
	if how.get("high", "") != "hair_front":
		together[&"hair_front"] = &"head"
	var flight := {}
	for i in frame.pieces.size():
		var name := frame.names[i]
		var piece := frame.pieces[i]
		if name == &"face":
			piece = rig.parts[rig.index[&"face"]].swap[&"ko"]
		var xf := g * frame.xfs[i] * Transform2D(0.0, piece.rect.position)
		var key: StringName = together.get(name, name)
		if not flight.has(key):
			var c := xf * (piece.rect.size * 0.5)
			var away := (c - centre).normalized() if (c - centre).length() > 0.5 else Vector2.UP
			flight[key] = _flight(way, away)
			if name == StringName(how.get("high", "")):
				flight[key].vel = Vector2(randf_range(-60, 60), -420.0)
				flight[key].life += 0.6
		var p := field.spawn_xf(piece.name, xf, flight[key].life)
		_send(p, way, flight[key])
		if name == &"pack" and TeamLook.has_marks(_team):
			for layer: StringName in [&"team", _pattern]:
				if layer != &"":
					var q := field.spawn_xf(rig.team[layer].name, g * frame.xfs[i] * Transform2D(0.0, rig.team[layer].rect.position), flight[key].life)
					_send(q, way, flight[key])
					q.tint = _team_color if layer == &"team" else Color.WHITE
	for b: Dictionary in how.get("bits", []):
		var size: Array = b.get("scale", [0.8, 1.2])
		for i in int(b.count):
			var dir := Vector2.from_angle(randf() * TAU)
			var fly := _flight(b, dir)
			var p := field.spawn(rig.bits[StringName(b.piece)], centre + dir * randf_range(2.0, 9.0), randf() * TAU, rig.scale * randf_range(size[0], size[1]), fly.life)
			_send(p, b, fly)
	if how.has("sparks"):
		field.sparks(centre, Vector2.UP, int(how.sparks), 1.6)
	for j in frame.joints:
		var s := field.spawn(ArtLibrary.fx_piece("pop_snap"), g * j, randf() * TAU, 0.7 + randf() * 0.3, 0.28)
		s.grow = 2.0
		s.fade = 0.6
	var burst := field.spawn(ArtLibrary.fx_piece("pop_burst"), centre + Vector2(0, -34), randf_range(-0.2, 0.2), 1.1, 0.8)
	burst.grow = 0.7
	burst.fade = 0.35
	var word := field.spawn(ArtLibrary.fx_piece("pop_text"), centre + Vector2(0, -34), randf_range(-0.18, 0.08), 1.05, 0.9)
	word.grow = 0.5
	word.fade = 0.3
	word.vel = Vector2(0, -16)
	var flash := field.spawn(ArtLibrary.fx_piece("frag_blast_glow"), centre, 0.0, 0.6, 0.25)
	flash.fade = 0.8


## Speed, spin and life for one flying thing, from its row in `pop`.
func _flight(way: Dictionary, away: Vector2) -> Dictionary:
	var speed: Array = way.get("speed", [120, 240])
	var up: Array = way.get("up", [140, 260])
	var life: Array = way.get("life", [1.6, 2.1])
	var spin := float(way.get("spin", 12.0))
	return {"vel": away * randf_range(speed[0], speed[1]) + Vector2(randf_range(-40, 40), -randf_range(up[0], up[1])) + _vel * 0.3,
		"spin": randf_range(-spin, spin), "life": randf_range(life[0], life[1])}


func _send(p: FxField.P, way: Dictionary, fly: Dictionary) -> void:
	p.vel = fly.vel
	p.spin = fly.spin
	p.gravity = float(way.get("gravity", 520.0))
	p.drag = float(way.get("drag", 0.0))
	p.grow = float(way.get("grow", 0.0))
	p.bounce = float(way.get("bounce", 0.35))
	p.collide = true
	p.fade = 0.3
