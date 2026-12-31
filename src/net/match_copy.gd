class_name MatchCopy
extends RefCounted
## One phone's copy of the match a match server runs (rules A1, A3, A5). It is a `MatchSim` and
## `CombatSim` like the server's, so the view, the HUD and bots read it the same way, but it
## decides nothing:
##
## - The player's own toy moves at once from their input (US-33.1). A second, hidden toy (the
##   ghost) runs the real rules ahead of the server; each snapshot says where the server had it,
##   the ghost is put right and the inputs since are run again. What is drawn eases over to it
##   (US-33.2).
## - Everyone else is drawn a moment in the past, between two known places, sliding along walls
##   and never through them (US-33.3).
## - Events (shots, hits, pops) play at that same moment, or at once when they are the player's.
## - The last full copy, the events since and the newest places are what a new host starts from
##   (US-31.1).

const TICK := SimClock.TICK
## How far behind the newest word the others are drawn, in ticks: at least a snapshot and its
## spare, more while the network is uneven.
const DELAY_MIN := 4.0
const DELAY_MAX := 11.0
## Others keep going on their own this many ticks when nothing new comes in.
const GUESS := 6.0
## The drawn toy closes this share of its error per tick, and never moves more than this many u
## to do it.
const EASE := 0.18
const EASE_MAX := 4.0
## Own toy further off than this is simply put there: it respawned or was thrown.
const JUMP := 220.0
## Another toy this far from its place, or stuck behind something this long, is put there.
const LOST_U := 150.0
const LOST_TICKS := 15
## A drawn toy that is off its place closes in by at most this many u a tick.
const CATCH_UP := 5.0
const HISTORY := 240
const SAMPLES := 24
## The ghost is set to the server's exact state this often even when it agrees, ticks.
const EXACT_EVERY := 60

var config: MatchConfig
var ruleset: Ruleset
var codec: NetCodec
var sim: MatchSim
var combat: CombatSim
var scores := Scoreboard.new()
var rules: MatchRules
var my_id: int = 0
var me: Fighter
var match_id: int = 0
## The newest tick heard of, and the moment the others are drawn at.
var newest_tick: int = 0
var view_tick: float = 0.0
var delay: float = DELAY_MIN
var seq: int = 0
## Inputs the server says it has waiting; the clock runs a hair faster or slower to keep a few.
var waiting: int = 2
## How far off the prediction was, for tests and the overlay: the last fix, and the biggest
## step the drawn toy took to follow one, u.
var last_fix: float = 0.0
var biggest_ease: float = 0.0
var fixes: int = 0
var starved_ticks: int = 0
## Holds what the host says about its own toy against the rules.
var watch: HostWatch

var _ghost_sim: MatchSim
var _ghost: Fighter
var _truth: Fighter
var _offset: Vector2 = Vector2.ZERO
## Inputs the server has not confirmed: {seq, input, view, pos, vel, mag, battery}
var _history: Array[Dictionary] = []
var _samples: Dictionary = {}
var _stuck: Dictionary = {}
var _queue: Array[Dictionary] = []
var _early: Array[Dictionary] = []
var _log: Array[Dictionary] = []
var _next_event: int = 1
var _state: PackedByteArray = []
var _state_tick: int = -1
var _state_due: bool = false
var _self_bytes: PackedByteArray = []
var _now: float = 0.0
## Newest tick heard less local time, over the last while; the largest is the fastest packet.
var _offsets: Array[float] = []
var _ahead: float = 0.0
var _calm: int = 0
var _since_exact: int = 0


func _init(applied_rules: Ruleset, match_config: MatchConfig, map: GameMap, toy_id: int) -> void:
	ruleset = applied_rules
	config = match_config
	codec = NetCodec.new(ruleset)
	my_id = toy_id
	sim = MatchSim.new()
	sim.name = "MatchCopy"
	sim.setup(ruleset, map)
	combat = sim.start_combat(randi())
	combat.authority = false
	combat.team_spawns = config.is_teams()
	rules = MatchRules.new(config, scores)
	_ghost_sim = MatchSim.new()
	_ghost_sim.name = "Prediction"
	_ghost_sim.rules = ruleset
	_ghost_sim.map = map
	_ghost_sim.refresh_env()
	sim.add_child(_ghost_sim)
	var gc := _ghost_sim.start_combat(randi())
	gc.authority = false
	gc.points.clear()
	_ghost = Fighter.new()
	_ghost.toy = _ghost_sim.spawn_toy()
	_ghost.toy.toy_id = my_id
	_ghost.alive = false
	gc.fighters.append(_ghost)
	_truth = Fighter.new()
	_truth.toy = SimToy.new()
	_truth.toy.build(ruleset)
	_ghost_sim.add_child(_truth.toy)
	_truth.toy.process_mode = Node.PROCESS_MODE_DISABLED


## Starts, or starts over after hosting moved, from a full copy. `sim` must be in the tree.
func rebase(state: PackedByteArray) -> bool:
	if not codec.read_state(state, sim, scores):
		return false
	_state = state
	_state_tick = sim.tick
	_state_due = false
	newest_tick = sim.tick
	view_tick = sim.tick
	_offsets.clear()
	_samples.clear()
	_stuck.clear()
	_queue.clear()
	_early.clear()
	_log.clear()
	_history.clear()
	_next_event = 1
	delay = DELAY_MIN
	me = combat.fighter(my_id)
	if me == null:
		return false
	var b := StreamPeerBuffer.new()
	codec.put_fighter(b, me)
	b.seek(0)
	codec.get_fighter(b, _ghost)
	_ghost.toy.battery_max = sim.env.battery_full
	_ghost_sim.combat._update_weight(_ghost)
	_offset = Vector2.ZERO
	_self_bytes = b.data_array
	for f in combat.fighters:
		f.toy.prev_position = f.toy.position
	return true


## The events a joiner or a rejoiner already has in its state copy end at this index.
func events_from(index: int) -> void:
	_next_event = index


func acked_event() -> int:
	return _next_event - 1


## Real time passing, for telling how late the server's word is.
func pass_time(dt: float) -> void:
	_now += dt * SimClock.TICK_RATE


## How fast this phone's clock should run, 1 being true time: a little faster when the match
## server is about to run out of this player's inputs, slower when they pile up.
func pace() -> float:
	return 1.0 + clampf((1 - waiting) * 0.015, -0.04, 0.04)


## The match clock as the server has it now.
func server_time() -> float:
	return maxf(newest_tick, _now + _ahead if not _offsets.is_empty() else 0.0) * TICK


func time_left() -> float:
	return rules.time_left(minf(server_time(), newest_tick * TICK + 0.5))


# --- one tick -------------------------------------------------------------------------------

func tick(raw: InputIntent) -> void:
	seq += 1
	var input := NetCodec.quantized(raw)
	_move_view()
	_run_events()
	if _state_due and _state_tick <= view_tick:
		_use_state()
	for f in combat.fighters:
		if f != me:
			_move_other(f)
			f.swing_left = maxf(0.0, f.swing_left - TICK)
		if not f.alive:
			f.respawn_left = maxf(0.0, f.respawn_left - TICK)
	_predict(input)
	combat.step_copy(TICK)
	sim.tick = int(view_tick)
	combat.time = server_time()


## Others are drawn `delay` behind the fastest word from the server, gliding there.
func _move_view() -> void:
	view_tick += 1.0
	if _offsets.is_empty():
		return
	var goal := _now + _ahead - delay
	var gap := goal - view_tick
	if absf(gap) > 40.0:
		view_tick = goal
	else:
		view_tick += clampf(gap * 0.1, -0.3, 0.5)
	if view_tick > newest_tick + 1:
		starved_ticks += 1
		_calm = 0
		delay = minf(delay + 0.25, DELAY_MAX)
	else:
		_calm += 1
		if _calm > 240:
			delay = maxf(delay - 0.01, DELAY_MIN)


# --- the player's own toy -------------------------------------------------------------------

func _predict(input: InputIntent) -> void:
	if _ghost.alive:
		_step_ghost(input)
		_pass_on()
	_history.append({"seq": seq, "input": input, "view": view_tick, "pos": _ghost.toy.position, "vel": _ghost.toy.velocity,
		"mag": _mag(_ghost), "battery": _ghost.toy.battery})
	if _history.size() > HISTORY:
		_history.pop_front()
	var step := _offset * EASE
	step = step.limit_length(EASE_MAX)
	if _offset.length() < 0.05:
		step = _offset
	biggest_ease = maxf(biggest_ease, step.length())
	_offset -= step
	_show_me()


func _step_ghost(input: InputIntent) -> void:
	ToyMotor.step(_ghost.toy, input, ruleset, _ghost_sim.env, TICK)
	_ghost_sim.combat.predict(_ghost, input, TICK)


## What the ghost just did, shown at once: its shots fly on this copy and hurt nobody.
func _pass_on() -> void:
	var gc := _ghost_sim.combat
	for b in gc.bullets:
		combat.bullets.append(b)
	for r in gc.rockets:
		r.uid = -seq
		combat.rockets.append(r)
	for g in gc.grenades:
		g.uid = -seq
		combat.grenades.append(g)
	_clear_ghost_shots()
	for e: Dictionary in gc.events.duplicate():
		if e.type in [&"shot", &"swing", &"throw", &"switch", &"protection_end"]:
			_show_me()
			combat.event.emit(e)


func _clear_ghost_shots() -> void:
	var gc := _ghost_sim.combat
	gc.bullets.clear()
	gc.rockets.clear()
	gc.grenades.clear()


func _show_me() -> void:
	if me == null:
		return
	var a := _ghost.toy
	var t := me.toy
	t.prev_position = t.position
	t.position = a.position + _offset
	for k: StringName in [&"velocity", &"battery", &"battery_max", &"jetpack_on", &"thrust", &"airtime", &"since_thrust", &"since_jump",
			&"since_foot", &"foot_contact", &"stick", &"stick_held", &"facing"]:
		t.set(k, a.get(k))
	t.set_crouched(a.crouched)
	me.aim = _ghost.aim
	me.weapons = _ghost.weapons
	me.held = _ghost.held
	me.grenades = _ghost.grenades
	me.grenade_type = _ghost.grenade_type
	me.zoom_level = _ghost.zoom_level
	me.lunge_meter = _ghost.lunge_meter
	me.swing_left = _ghost.swing_left
	me.swing_dir = _ghost.swing_dir
	me.protect_left = _ghost.protect_left
	me.battery_pack_left = _ghost.battery_pack_left


static func _mag(f: Fighter) -> int:
	var n := f.held * 100000 + f.grenade_count() * 1000000
	for w in f.weapons:
		n += w.mag * 7 + w.reserve
	return n


## The server's word on the player's toy after input `ack`.
func _correct(ack: int, bytes: PackedByteArray) -> void:
	_self_bytes = bytes
	var b := NetCodec.buffer(bytes)
	codec.get_fighter(b, _truth)
	var then := {}
	while not _history.is_empty() and _history[0].seq <= ack:
		then = _history.pop_front()
	if ack >= seq:
		# This phone fell behind the server's count: skip ahead so its inputs count again.
		seq = ack + 3
		_history.clear()
	me.toy.health = _truth.toy.health
	me.respawn_left = _truth.respawn_left
	me.popped_by = _truth.popped_by
	me.popped_with = _truth.popped_with
	me.offer = _truth.offer
	me.pack_pending = _truth.pack_pending
	me.last_damager = _truth.last_damager
	me.alive = _truth.alive
	me.toy.active = _truth.alive
	_since_exact += 1
	var t := _truth.toy
	if _ghost.alive and _truth.alive and not then.is_empty() and _since_exact < EXACT_EVERY \
			and t.position.distance_to(then.pos) < 0.05 and t.velocity.distance_to(then.vel) < 0.5 \
			and absf(t.battery - float(then.battery)) < 0.05 and _mag(_truth) == int(then.mag):
		return
	_since_exact = 0
	var was_alive := _ghost.alive
	var before := _ghost.toy.position
	b.seek(0)
	codec.get_fighter(b, _ghost)
	_ghost.toy.battery_max = sim.env.battery_full
	_ghost_sim.combat._update_weight(_ghost)
	if _ghost.alive:
		for h in _history:
			_step_ghost(h.input)
			h.pos = _ghost.toy.position
			h.vel = _ghost.toy.velocity
			h.mag = _mag(_ghost)
			h.battery = _ghost.toy.battery
		_clear_ghost_shots()
	var off := before - _ghost.toy.position
	if not was_alive or not _ghost.alive or off.length() > JUMP:
		_offset = Vector2.ZERO
		_show_me()
		me.toy.prev_position = me.toy.position
	else:
		last_fix = off.length()
		if last_fix > 0.05:
			fixes += 1
			if OS.has_environment("BNI_NET_DEBUG"):
				print("LOG fix ", last_fix, " ack ", ack, " seq ", seq, " waiting ", waiting, " truth ", t.position, t.velocity, " then ", then)
		_offset += off


# --- the others -----------------------------------------------------------------------------

func _move_other(f: Fighter) -> void:
	var list: Array = _samples.get(f.id(), [])
	var t := f.toy
	t.prev_position = t.position
	if list.is_empty() or not f.alive:
		return
	var a: NetCodec.ToySample = null
	var b: NetCodec.ToySample = null
	for s: NetCodec.ToySample in list:
		if s.flags & NetCodec.F.ACTIVE == 0:
			continue
		if s.tick <= view_tick:
			a = s
		else:
			b = s
			break
	if a == null and b == null:
		return
	if a != null and b != null and a.deaths != b.deaths:
		if a.deaths == (f.deaths & 255):
			b = null
		else:
			a = null
	var to: Vector2
	if a == null:
		to = b.pos
	elif b == null:
		to = a.pos + a.vel * minf(view_tick - a.tick, GUESS) * TICK
	else:
		to = a.pos.lerp(b.pos, (view_tick - a.tick) / float(b.tick - a.tick))
	var s: NetCodec.ToySample = a if a != null else b
	# A far toy's rare word can put it somewhere unexpected: glide there, a few u a tick more
	# than it moves by itself.
	var ahead := t.position + s.vel * TICK
	var next := ahead + (to - ahead).limit_length(CATCH_UP)
	t.set_crouched(s.flags & NetCodec.F.CROUCHED != 0)
	_slide(t, next, to)
	wear(f, s)


## Moves a drawn toy to `to` along the walls, as a real one would go.
## `place` is where it really is, for when the walls are in the way for too long.
func _slide(t: SimToy, to: Vector2, place: Vector2) -> void:
	var way := to - t.position
	if t.position.distance_to(place) > LOST_U:
		_put(t, place)
		return
	for k in SimToy.SLIDE_ITERATIONS:
		if way.length_squared() < 1e-6:
			break
		var hit := t.move_and_collide(way, false, SimToy.SAFE_MARGIN, true)
		if hit == null:
			break
		way = hit.get_remainder().slide(hit.get_normal())
	if t.position.distance_to(to) > 2.0:
		_stuck[t.toy_id] = int(_stuck.get(t.toy_id, 0)) + 1
		if _stuck[t.toy_id] > LOST_TICKS:
			_put(t, place)
	else:
		_stuck.erase(t.toy_id)


func _put(t: SimToy, to: Vector2) -> void:
	t.position = to
	t.prev_position = to
	_stuck.erase(t.toy_id)


## Gives a toy the look a sample says: how it moves, aims, and what it holds.
func wear(f: Fighter, s: NetCodec.ToySample) -> void:
	var t := f.toy
	t.velocity = s.vel
	t.foot_contact = s.flags & NetCodec.F.FOOT != 0
	t.jetpack_on = s.flags & NetCodec.F.JET != 0
	t.stick_held = s.flags & NetCodec.F.HELD != 0
	t.stick = s.stick
	t.thrust = s.thrust
	t.airtime = 0.0 if t.foot_contact else t.airtime + TICK
	t.health = s.health
	t.battery = s.battery * sim.env.battery_full
	t.battery_max = sim.env.battery_full
	f.aim = s.aim
	t.facing = Vector2(s.aim.x, -s.aim.y)
	f.battery_pack_left = 1.0 if s.flags & NetCodec.F.PACK != 0 else 0.0
	if s.flags & NetCodec.F.PROTECTED == 0:
		f.protect_left = 0.0
	elif f.protect_left <= 0.0:
		f.protect_left = TICK
	arm(f, codec.item_at(s.w0), codec.item_at(s.w1))
	f.held = 1 if s.flags & NetCodec.F.SECOND != 0 and f.weapons.size() > 1 else 0
	var main := f.main_weapon()
	if main != null:
		main.reload_left = 0.0 if s.flags & NetCodec.F.RELOADING == 0 else maxf(main.reload_left - TICK, TICK) if main.reload_left > 0.0 else main.def.reload


## Holds exactly these weapons; one it already has keeps its rounds.
func arm(f: Fighter, first: StringName, second: StringName) -> void:
	var want: Array[StringName] = []
	for id in [first, second]:
		if ruleset.weapons.has(id):
			want.append(id)
	if f.weapons.size() == want.size():
		var same := true
		for i in want.size():
			same = same and f.weapons[i].id() == want[i]
		if same:
			return
	var had := f.weapons.duplicate()
	var now: Array[WeaponItem] = []
	for id in want:
		var w: WeaponItem = null
		for x: WeaponItem in had:
			if x.id() == id:
				w = x
				had.erase(x)
				break
		now.append(w if w != null else WeaponItem.fresh(ruleset.weapons.get_def(id)))
	f.weapons = now


# --- the server's word ----------------------------------------------------------------------

## A snapshot, after its kind byte.
func on_snapshot(b: StreamPeerBuffer) -> void:
	var at := b.get_u32()
	var ack := b.get_u32()
	waiting = b.get_8()
	var late := at < newest_tick
	newest_tick = maxi(newest_tick, at)
	_offsets.append(at - _now)
	if _offsets.size() > 60:
		_offsets.pop_front()
	_ahead = _offsets.max()
	var index := b.get_u32()
	for k in b.get_u8():
		var size := b.get_u8()
		if index + k < _next_event:
			b.seek(b.get_position() + size)
			continue
		var e := codec.get_event(b, at)
		_next_event = index + k + 1
		if not e.is_empty():
			_take_event(e)
	var own := b.get_u8()
	if own > 0:
		var bytes: PackedByteArray = b.get_data(own)[1]
		if not late:
			_correct(ack, bytes)
	for k in b.get_u8():
		var s := codec.get_toy(b, at)
		if s.id == my_id:
			continue
		var list: Array = _samples.get_or_add(s.id, [])
		if not list.is_empty() and list.back().tick >= at:
			continue
		list.append(s)
		if watch != null:
			watch.on_sample(s)
		if list.size() > SAMPLES:
			list.pop_front()


static func _score(board: Scoreboard, e: Dictionary) -> void:
	if e.type == &"leave":
		board.remove(e.toy)
	else:
		board.on_event(e)


func _is_mine(e: Dictionary) -> bool:
	for k in ["toy", "attacker", "killer", "owner"]:
		if int(e.get(k, 0)) == my_id:
			return true
	return false


func _take_event(e: Dictionary) -> void:
	_log.append(e)
	if watch != null:
		watch.on_event(e)
	_score(scores, e)
	if e.type == &"pop":
		NetCodec.count_fighters(combat, scores)
	if not _is_mine(e):
		_queue.append(e)
		return
	match e.type:
		&"shot", &"switch", &"swing":
			# Already shown when the player did it. A rocket learns its real number.
			if e.get("uid", 0) != 0:
				_name_shot(combat.rockets, e.uid)
		&"throw":
			_name_shot(combat.grenades, e.uid)
		_:
			_early.append(e)
			_play(e)


## The oldest of the player's own unnamed grenades or rockets is the one the server means.
func _name_shot(list: Array, uid: int) -> void:
	for x: Object in list:
		if x.get("owner") == my_id and int(x.get("uid")) < 0:
			x.set("uid", uid)
			return


func _run_events() -> void:
	while not _queue.is_empty() and _queue[0].tick <= view_tick:
		_play(_queue.pop_front())
	while not _early.is_empty() and _early[0].tick <= view_tick:
		_early.pop_front()


## Makes an event true on this copy, then tells whoever draws it.
func _play(e: Dictionary) -> void:
	apply(sim, e, my_id)
	combat.event.emit(e)
	if e.type == &"leave":
		var f := combat.fighter(e.toy)
		if f != null:
			combat.fighters.erase(f)
			sim.remove_toy(f.toy)
			_samples.erase(e.toy)


## What an event changes on a copy. `mine` is a toy whose own state comes from elsewhere.
static func apply(s: MatchSim, e: Dictionary, mine: int = 0) -> void:
	var c := s.combat
	var f := c.fighter(int(e.get("toy", 0)))
	match e.type:
		&"spawn":
			if f != null and f.id() != mine:
				c._equip(f, true)
				f.toy.position = e.pos
				f.toy.prev_position = e.pos
				f.toy.velocity = Vector2.ZERO
				f.toy.jetpack_on = false
				f.toy.thrust = 0.0
				f.toy.battery = s.env.battery_full
		&"leave":
			if f != null:
				f.alive = false
				f.toy.active = false
		&"protection_end":
			if f != null:
				f.protect_left = 0.0
		&"shot":
			_fly(c, e)
		&"swing":
			if f != null:
				f.swing_left = c.rules.melee_swing
				f.swing_dir = e.dir
		&"throw":
			var g := CombatSim.Grenade.new()
			g.uid = e.uid
			g.owner = e.toy
			g.type = e.grenade
			g.pos = e.pos
			g.vel = e.vel
			c.grenades.append(g)
		&"blast":
			c.grenades = c.grenades.filter(func(x: CombatSim.Grenade) -> bool: return x.uid != e.uid)
			c.rockets = c.rockets.filter(func(x: CombatSim.Rocket) -> bool: return x.uid != e.uid)
		&"pop":
			if f != null:
				f.alive = false
				f.toy.active = false
				f.popped_by = e.killer
				f.popped_with = e.weapon
				f.respawn_left = c.rules.respawn_wait
				var w := f.main_weapon()
				if w != null and f.id() != mine:
					f.weapons.erase(w)
		&"drop":
			var it := CombatSim.FloorItem.new()
			it.uid = e.item
			it.item = e.weapon
			it.pos = e.pos
			it.vel = e.vel
			it.weapon = WeaponItem.fresh(c.rules.weapons.get_def(e.weapon))
			it.weapon.mag = e.mag
			it.weapon.reserve = e.reserve
			it.lifetime = c.rules.empty_gun_lifetime if it.weapon.is_empty() else c.rules.dropped_gun_lifetime
			c.items.append(it)
		&"pickup":
			c.items = c.items.filter(func(x: CombatSim.FloorItem) -> bool: return x.uid != e.uid)
		&"item_spawn":
			if c.item(e.uid) == null:
				var it := CombatSim.FloorItem.new()
				it.uid = e.uid
				it.item = e.item
				it.pos = e.pos
				it.lifetime = e.lifetime
				it.point = e.point
				it.resting = true
				if c.rules.weapons.has(e.item):
					it.weapon = WeaponItem.fresh(c.rules.weapons.get_def(e.item))
				c.items.append(it)


static func _fly(c: CombatSim, e: Dictionary) -> void:
	var def := c.rules.weapons.get_def(e.weapon)
	if def == null:
		return
	for v: Vector2 in e.vels:
		if def.kind == WeaponDef.ROCKET:
			var r := CombatSim.Rocket.new()
			r.uid = e.uid
			r.owner = e.toy
			r.weapon = e.weapon
			r.pos = e.pos
			r.vel = v
			c.rockets.append(r)
		else:
			var b := CombatSim.Bullet.new()
			b.owner = e.toy
			b.weapon = e.weapon
			b.pos = e.pos
			b.vel = v
			b.damage = def.damage
			b.range = def.range
			c.bullets.append(b)


## A new full copy of the match (rule A5). It takes effect when the drawn moment reaches it.
func on_state(data: PackedByteArray) -> void:
	var at := NetCodec.state_tick(data)
	if at <= _state_tick:
		return
	_state = data
	_state_tick = at
	_state_due = true
	_log = _log.filter(func(e: Dictionary) -> bool: return e.tick > at)


func _use_state() -> void:
	_state_due = false
	var kept := {}
	for f in combat.fighters:
		kept[f.id()] = [f.toy.position, f.toy.prev_position]
	codec.read_state(_state, sim, scores, my_id)
	for f in combat.fighters:
		if f != me and kept.has(f.id()) and f.alive:
			f.toy.position = kept[f.id()][0]
			f.toy.prev_position = kept[f.id()][1]
	# What has been heard since the copy was taken still holds.
	for e in _log:
		_score(scores, e)
	NetCodec.count_fighters(combat, scores)
	for e in _early:
		if e.tick > _state_tick and (e.type in [&"pickup", &"blast"] or e.type in [&"pop", &"spawn"] and int(e.get("toy", 0)) != my_id):
			apply(sim, e, my_id)


# --- what goes out --------------------------------------------------------------------------

## The inputs the server has not confirmed yet, newest last, and the moment this player was
## looking at when they made the newest (US-34.2).
func input_bytes() -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.put_u8(NetProtocol.Msg.INPUT)
	b.put_u32(acked_event())
	b.put_u32(seq)
	b.put_u32(roundi(maxf(view_tick, 0.0) * 16.0))
	var n := mini(_history.size(), NetProtocol.INPUT_REPEAT)
	b.put_u8(n)
	for i in range(_history.size() - n, _history.size()):
		NetCodec.put_input(b, _history[i].input)
	return b.data_array


## Everything a new host starts from: the last full copy, what happened since, the newest
## place of every toy, and this player's own toy exactly (US-31.1).
func handover() -> Dictionary:
	var places := {}
	for id: int in _samples:
		if not _samples[id].is_empty():
			places[id] = _samples[id].back()
	return {"state": _state, "events": _log.duplicate(), "places": places, "me": my_id, "self": _self_bytes, "tick": newest_tick}


## Rebuilds the match from a handover on a fresh sim that will be the match server's.
static func restore(h: Dictionary, s: MatchSim, into: Scoreboard, codec: NetCodec) -> bool:
	if not codec.read_state(h.state, s, into):
		return false
	for e: Dictionary in h.events:
		if e.tick <= s.tick:
			continue
		apply(s, e)
		_score(into, e)
		var f := s.combat.fighter(int(e.get("toy", 0)))
		if e.type == &"pop" and f != null:
			f.respawn_left -= (h.tick - e.tick) * TICK
		elif e.type == &"item_spawn" and e.point < s.combat.points.size():
			var p := s.combat.points[e.point]
			var every: float = p.point.interval if p.point.interval > 0.0 else s.combat.rules.pickup_interval
			p.next_at = e.tick * TICK + every
			p.item_uid = e.uid
	for e: Dictionary in h.events:
		if e.type == &"leave":
			var gone := s.combat.fighter(e.toy)
			if gone != null:
				s.combat.fighters.erase(gone)
				s.remove_toy(gone.toy)
	for id: int in h.places:
		var f := s.combat.fighter(id)
		var p: NetCodec.ToySample = h.places[id]
		if f == null or p.tick < s.tick or p.flags & NetCodec.F.ACTIVE == 0 or not f.alive:
			continue
		f.toy.position = p.pos
		f.toy.velocity = p.vel
		f.toy.health = p.health
		f.toy.battery = p.battery * s.env.battery_full
		f.toy.jetpack_on = p.flags & NetCodec.F.JET != 0
		f.toy.foot_contact = p.flags & NetCodec.F.FOOT != 0
		f.toy.set_crouched(p.flags & NetCodec.F.CROUCHED != 0)
		f.aim = p.aim
	var mine := s.combat.fighter(h.me)
	if mine != null and not (h.self as PackedByteArray).is_empty():
		codec.get_fighter(NetCodec.buffer(h.self), mine)
	for f in s.combat.fighters:
		f.toy.prev_position = f.toy.position
		f.offer = -1
	NetCodec.count_fighters(s.combat, into)
	s.tick = h.tick
	s.combat.time = h.tick * TICK
	return true
