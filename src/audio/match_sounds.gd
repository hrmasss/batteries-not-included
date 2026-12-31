class_name MatchSounds
extends Node
## What the fight sounds like (US-27): listens to the match's events and watches the toys, and
## plays each thing where it happens. Reads the match, changes nothing (rule A1), so it works the
## same for bootcamp, lessons and a LAN copy. `PlayerHud` owns one.

## A foot falls every this many u walked: twice per loop of the run.
const STRIDE := ToyAnimator.STRIDE * 0.5
## Falling faster than this lands with a sound, and at this speed it is at its loudest, u/s; at
## most one landing a second (US-03.5).
const LAND_FROM := 150.0
const LAND_FULL := 520.0
const LAND_REST := 1.0
## Damage at which a hit is quietest and loudest (US-27.3), HP, and the dB between.
const HIT_SOFT := 5.0
const HIT_HARD := 80.0
const HIT_QUIET_DB := -9.0
const HIT_LOUD_DB := 5.0
## A hit this hard adds a thud under the toy's own sound, HP.
const HIT_BIG := 30.0
const YELP_FROM := 12.0
const YELP_REST := 0.7
## Others' small noises sit this far under the player's own, dB.
const OTHERS_DB := -4.0
## A grenade whose speed jumps by this much in a frame hit something, u/s.
const BOUNCE_FROM := 45.0
const BOUNCE_FULL := 420.0
## Jetpack loudness from the lightest to the hardest push, dB.
const JET_QUIET_DB := -8.0
## The motor hums this much lower on a nearly empty battery (US-03.2).
const JET_TIRED := 0.62
const FEET_REACH := 14.0
const STREAK := 3
## The last seconds of the clock count down aloud; one warning before that.
const COUNT_FROM := 5
const WARN_AT := 30


class Ears:
	extends RefCounted
	## What one toy was doing last frame.
	var walked: float = 0.0
	var x: float = 0.0
	var grounded: bool = true
	var fall: float = 0.0
	var landed_ago: float = 10.0
	var since_jump: float = 100.0
	var jet: Node = null
	var jetting: bool = false
	var empty_told: bool = false
	var yelp_ago: float = 10.0
	## Weapon being reloaded to [its voice, rounds in it at the start].
	var reloads: Dictionary = {}


var combat: CombatSim
var me: Fighter
var pool: SoundPool

var _toys: Dictionary = {}
var _map_id: String = ""
## Hits since the last frame, by victim: a shotgun's pellets sound as one hit.
var _hits: Dictionary = {}
var _nades: Dictionary = {}
var _rockets: Dictionary = {}
var _streak: int = 0
var _zoom: int = 0
var _fired: bool = false
var _was_empty: bool = false
var _clock_said: int = -1


func _init(combat_sim: CombatSim, local: Fighter, map_id: String = "") -> void:
	name = "MatchSounds"
	combat = combat_sim
	me = local
	_map_id = map_id
	pool = SoundPool.new()
	add_child(pool)
	combat.event.connect(_on_event)
	_zoom = me.zoom_level if me != null else 0


func _notification(what: int) -> void:
	if what == NOTIFICATION_DISABLED:
		pool.hold(true)
	elif what == NOTIFICATION_ENABLED:
		pool.hold(false)


func _process(delta: float) -> void:
	_play_hits()
	for f in combat.fighters:
		_watch_toy(f, delta)
	_watch_grenades()
	_watch_rockets()
	if me != null and me.zoom_level != _zoom:
		_zoom = me.zoom_level
		pool.play(&"ui_step")


## The player's own tick: a trigger pulled on nothing clicks (US-27.2).
func on_intent(intent: InputIntent) -> void:
	if me == null or not me.alive:
		_fired = false
		return
	var w := me.main_weapon()
	var empty := w != null and w.def.shoots() and w.is_empty() and not combat.rules.batteries_included
	if intent.fire and empty and (not _fired or not _was_empty):
		_at_toy(StringName("empty_%s" % w.id()), me)
	_fired = intent.fire
	_was_empty = empty


## The match clock, once a frame; negative is no clock.
func clock(left: float) -> void:
	var s := ceili(left)
	if left <= 0.0 or s == _clock_said:
		return
	var first := _clock_said < 0
	_clock_said = s
	if s <= COUNT_FROM:
		pool.play(&"ui_count", 0.0, 1.0 + 0.06 * (COUNT_FROM - s))
	elif s == WARN_AT and not first:
		pool.play(&"ui_low_clock")


func match_started() -> void:
	pool.play(&"ui_whistle", -4.0)


## `outcome`: win, lose or tie.
func match_over(outcome: StringName) -> void:
	pool.play(&"ui_whistle", -4.0)
	pool.play(StringName("ui_%s" % outcome))


# --- events ---

func _on_event(e: Dictionary) -> void:
	match e.type:
		&"shot":
			var f := combat.fighter(e.toy)
			_at(StringName("fire_%s" % e.weapon), e.pos, _own(f) * 0.5, 1.07 if e.off_hand else 1.0)
		&"hit":
			var h: Dictionary = _hits.get_or_add(e.toy, {"amount": 0.0, "mine": false, "head": false, "pos": e.pos})
			h.amount += float(e.amount)
			h.pos = e.pos
			if me != null and e.attacker == me.id() and e.toy != me.id():
				h.mine = true
				h.head = h.head or bool(e.head)
		&"pop":
			_pop(e)
		&"blast":
			var id := StringName("blast_%s" % e.weapon)
			_at(id if SoundBank.has(id) else &"blast_rocket" if String(e.weapon).begins_with("rocket") else &"blast_frag", e.pos)
		&"impact":
			_at(&"impact", e.pos)
		&"blocked":
			_by(e.toy, &"blocked")
		&"swing":
			_by(e.toy, &"swing")
		&"throw":
			_by(e.toy, &"throw")
		&"spawn":
			_at(&"spawn", e.pos, _own(combat.fighter(e.toy)))
		&"switch":
			_by(e.toy, &"switch")
		&"drop":
			_at(&"item_drop", e.pos, OTHERS_DB)
		&"item_spawn":
			_at(&"item_new", e.pos)
		&"pickup":
			_by(e.toy, pickup_sound(e.item))


static func pickup_sound(item: StringName) -> StringName:
	match item:
		CombatSim.HEALTH_PACK:
			return &"get_health"
		CombatSim.BATTERY_PACK:
			return &"get_battery"
		&"ammo":
			return &"get_ammo"
	return &"get_grenade" if WeaponTable.GRENADES.has(item) else &"get_gun"


## Each toy pops in its own way (US-27.1); the player hears a mark for their own (US-15.4).
func _pop(e: Dictionary) -> void:
	var f := combat.fighter(e.toy)
	if f == null:
		return
	_at(StringName("pop_%s" % ToyCast.toy_or_default(f.toy.toy_type)), e.pos)
	if me == null:
		return
	if e.toy == me.id():
		_streak = 0
	elif e.killer == me.id():
		_streak += 1
		pool.play(&"ui_pop_mark")
		if _streak >= STREAK:
			pool.play(&"ui_streak", -2.0, 1.0 + 0.03 * mini(_streak - STREAK, 6))
		_say(me, &"cheer")


## Louder and lower as the damage grows (US-27.3).
static func hit_gain(amount: float) -> float:
	return remap(clampf(amount, HIT_SOFT, HIT_HARD), HIT_SOFT, HIT_HARD, HIT_QUIET_DB, HIT_LOUD_DB)


func _play_hits() -> void:
	for id: int in _hits:
		var h: Dictionary = _hits[id]
		var f := combat.fighter(id)
		if f == null:
			continue
		var gain := hit_gain(h.amount)
		_at(StringName("hit_%s" % ToyCast.toy_or_default(f.toy.toy_type)), h.pos, gain, 1.06 - 0.16 * clampf(h.amount / HIT_HARD, 0.0, 1.0))
		if h.amount >= HIT_BIG:
			_at(&"hit_big", h.pos, gain - HIT_LOUD_DB)
		if h.amount >= YELP_FROM and f.alive and _ears(f).yelp_ago > YELP_REST:
			_ears(f).yelp_ago = 0.0
			_say(f, &"hurt")
		if h.mine:
			pool.play(&"ui_head_mark" if h.head else &"ui_hit_mark", gain * 0.4)
	_hits.clear()


# --- what goes on between events ---

func _ears(f: Fighter) -> Ears:
	var s: Ears = _toys.get(f.id())
	if s == null:
		s = Ears.new()
		s.x = f.toy.position.x
		_toys[f.id()] = s
	return s


func _watch_toy(f: Fighter, delta: float) -> void:
	var s := _ears(f)
	var t := f.toy
	s.landed_ago += delta
	s.yelp_ago += delta
	_watch_jet(f, s)
	_watch_reload(f, s)
	if not f.alive:
		s.grounded = true
		s.fall = 0.0
		s.x = t.position.x
		s.since_jump = t.since_jump
		return
	if t.since_jump < s.since_jump and t.velocity.y < 0.0:
		_at_toy(&"jump", f)
	s.since_jump = t.since_jump
	if t.foot_contact:
		if not s.grounded and s.fall > LAND_FROM and s.landed_ago > LAND_REST:
			s.landed_ago = 0.0
			_at_toy(StringName("land_%s" % _surface_under(t)), f, lerpf(-9.0, 2.0, clampf(inverse_lerp(LAND_FROM, LAND_FULL, s.fall), 0.0, 1.0)))
		s.fall = 0.0
		if t.mode() == SimToy.Mode.WALKING:
			s.walked += absf(t.position.x - s.x)
			if s.walked >= STRIDE:
				s.walked = fmod(s.walked, STRIDE)
				_at_toy(StringName("step_%s" % _surface_under(t)), f)
		else:
			# The next step comes soon after setting off.
			s.walked = STRIDE * 0.6
	else:
		s.fall = maxf(s.fall * 0.98, t.velocity.y)
	s.grounded = t.foot_contact
	s.x = t.position.x


func _watch_jet(f: Fighter, s: Ears) -> void:
	var t := f.toy
	var on := f.alive and t.mode() == SimToy.Mode.FLYING and t.thrust > 0.0
	if on:
		if not s.jetting:
			_at_toy(&"jet_start", f)
		if not pool.playing(s.jet, &"jet_loop"):
			s.jet = _at_toy(&"jet_loop", f)
		if s.jet != null:
			(s.jet as AudioStreamPlayer2D).volume_db = SoundBank.family(&"jet_loop").gain + _own(f) + lerpf(JET_QUIET_DB, 0.0, t.thrust)
			(s.jet as AudioStreamPlayer2D).pitch_scale = jet_pitch(t)
		s.empty_told = false
	else:
		if s.jet != null:
			pool.stop(s.jet, &"jet_loop")
			s.jet = null
		# The stick still asks but the battery is flat.
		if f.alive and t.jetpack_on and t.stick_held and t.battery <= 0.0 and not s.empty_told:
			s.empty_told = true
			_at_toy(&"jet_empty", f)
	s.jetting = on


## The hum drops as the battery drains, faster near the end, so an ear tells how much is left.
static func jet_pitch(t: SimToy) -> float:
	var left := clampf(t.battery / t.battery_max, 0.0, 1.0) if t.battery_max > 0.0 else 1.0
	return lerpf(JET_TIRED, 1.0, sqrt(left))


func _watch_reload(f: Fighter, s: Ears) -> void:
	for w: WeaponItem in s.reloads.keys():
		if not f.alive or not w.reloading() or not f.weapons.has(w):
			# A finished one rings out; one cut short stops, the rest of it would be a lie.
			if not f.alive or w.mag <= int(s.reloads[w][1]):
				pool.stop(s.reloads[w][0], StringName("reload_%s" % w.id()))
			s.reloads.erase(w)
	if not f.alive:
		return
	for w in f.weapons:
		if w.reloading() and not s.reloads.has(w):
			s.reloads[w] = [_at_toy(StringName("reload_%s" % w.id()), f), w.mag]


func _watch_grenades() -> void:
	var seen := {}
	for g in combat.grenades:
		seen[g.uid] = g.vel
		if _nades.has(g.uid):
			var jump := (g.vel - (_nades[g.uid] as Vector2)).length()
			if jump > BOUNCE_FROM:
				_at(&"bounce", g.pos, lerpf(-10.0, 0.0, clampf(jump / BOUNCE_FULL, 0.0, 1.0)))
	_nades = seen


func _watch_rockets() -> void:
	var seen := {}
	for r in combat.rockets:
		var v: AudioStreamPlayer2D = _rockets.get(r.uid)
		if not pool.playing(v, &"rocket_loop"):
			v = _at(&"rocket_loop", r.pos)
		if v != null:
			v.global_position = r.pos
		seen[r.uid] = v
	for uid: int in _rockets:
		if not seen.has(uid):
			pool.stop(_rockets[uid], &"rocket_loop")
	_rockets = seen


## What is under a toy's feet, from the terrain shape a short ray finds.
func _surface_under(t: SimToy) -> StringName:
	var from := t.position
	var q := PhysicsRayQueryParameters2D.create(from, from + Vector2(0.0, FEET_REACH - combat.rules.body_bottom), 1 << (SimToy.TERRAIN_LAYER - 1))
	var hit := t.get_world_2d().direct_space_state.intersect_ray(q)
	if hit.is_empty() or not hit.collider is CollisionObject2D:
		return SoundBank.DEFAULT_SURFACE
	var body := hit.collider as CollisionObject2D
	var shape := body.shape_owner_get_owner(body.shape_find_owner(hit.shape)) as Node
	return SoundBank.surface(shape.name if shape != null else body.name, _map_id)


# --- playing ---

func _own(f: Fighter) -> float:
	return 0.0 if f == me else OTHERS_DB


func _say(f: Fighter, what: StringName) -> void:
	_at_toy(StringName("voice_%s_%s" % [ToyCast.toy_or_default(f.toy.toy_type), what]), f)


func _by(toy_id: int, id: StringName) -> void:
	var f := combat.fighter(toy_id)
	if f != null:
		_at_toy(id, f)


func _at_toy(id: StringName, f: Fighter, gain: float = 0.0) -> AudioStreamPlayer2D:
	return pool.play_at(id, f.toy.global_position, gain + _own(f), 1.0, f.toy)


func _at(id: StringName, pos: Vector2, gain: float = 0.0, pitch: float = 1.0) -> AudioStreamPlayer2D:
	return pool.play_at(id, pos, gain, pitch)
