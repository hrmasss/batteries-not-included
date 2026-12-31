class_name Drills
extends RefCounted
## Measuring drills (US-37.6): scripted runs on a match that measure feel numbers the way a
## tuner would with a stopwatch. Tests use them to prove criteria; the tuning sandbox shows
## them (`all`). Each drill runs from the toy's current state and leaves the toy wherever it ends.

const MAX_SECONDS := 60.0
const UP := Vector2(0.0, 1.0)
const RIGHT := Vector2(1.0, 0.0)
## How far off the target of `time_to_pop` stands, u, and how long it may take, s.
const POP_DISTANCE := 150.0
const POP_PATIENCE := 20.0


static func _ticks(seconds: float) -> int:
	return roundi(seconds * SimClock.TICK_RATE)


static func _run(sim: MatchSim, toy: SimToy, intent: InputIntent, ticks: int) -> void:
	for i in ticks:
		sim.step({toy.toy_id: intent})


## Lets the toy settle on the ground with the stick let go.
static func settle(sim: MatchSim, toy: SimToy, seconds: float = 1.0) -> void:
	_run(sim, toy, InputIntent.idle(), _ticks(seconds))


## Holds the stick straight up from standing until the battery is empty. Returns the seconds
## spent thrusting (T-25 full-up flight).
static func full_up_flight(sim: MatchSim, toy: SimToy) -> float:
	var up := InputIntent.make(UP)
	var thrusting := 0
	for i in _ticks(MAX_SECONDS):
		sim.step({toy.toy_id: up})
		if toy.jetpack_on and toy.thrust > 0.0:
			thrusting += 1
		elif thrusting > 0:
			break
	return thrusting * SimClock.TICK


## Seconds from an empty battery to full, flying stopped, the stick let go.
static func refill_time(sim: MatchSim, toy: SimToy) -> float:
	var idle := InputIntent.idle()
	for i in _ticks(MAX_SECONDS):
		if toy.battery >= toy.battery_max:
			return i * SimClock.TICK
		sim.step({toy.toy_id: idle})
	return INF


## Holds the stick fully sideways for `seconds`; returns the highest sideways speed.
static func top_walk_speed(sim: MatchSim, toy: SimToy, seconds: float = 4.0, stick_x: float = 1.0) -> float:
	var walk := InputIntent.make(RIGHT * stick_x)
	var top := 0.0
	for i in _ticks(seconds):
		sim.step({toy.toy_id: walk})
		top = maxf(top, absf(toy.velocity.x))
	return top


## From walking at full speed, lets go; returns seconds until the toy is still (below 1 u/s).
static func stop_time(sim: MatchSim, toy: SimToy) -> float:
	top_walk_speed(sim, toy, 3.0)
	var idle := InputIntent.idle()
	for i in _ticks(MAX_SECONDS):
		if toy.speed() < 1.0:
			return i * SimClock.TICK
		sim.step({toy.toy_id: idle})
	return INF


## Taps the stick up for `hold` seconds, then lets go; returns how high the feet rose.
static func jump_height(sim: MatchSim, toy: SimToy, hold: float = 0.2) -> float:
	var start := toy.position.y
	var top := start
	var up := InputIntent.make(UP)
	var idle := InputIntent.idle()
	for i in _ticks(3.0):
		sim.step({toy.toy_id: up if i < _ticks(hold) else idle})
		top = minf(top, toy.position.y)
	return start - top


## Top flying speed: off the ground, then the stick held nearly sideways for `seconds`.
static func top_fly_speed(sim: MatchSim, toy: SimToy, seconds: float = 2.0) -> float:
	_run(sim, toy, InputIntent.make(UP), _ticks(0.6))
	var along := InputIntent.make(Vector2(0.97, 0.24))
	var top := 0.0
	for i in _ticks(seconds):
		sim.step({toy.toy_id: along})
		if toy.mode() == SimToy.Mode.FLYING:
			top = maxf(top, toy.speed())
	return top


## Seconds from the first shot (or swing) until a toy at full health pops, `distance` away and
## held in place, reloads included. INF when it never does.
static func time_to_pop(sim: MatchSim, weapon: StringName, distance: float = POP_DISTANCE) -> float:
	var def := sim.rules.weapons.get_def(weapon)
	var swings := def.kind == WeaponDef.MELEE
	var gap := minf(distance, def.melee_reach * 0.8) if swings else distance
	var feet := sim.map.spawn_points()[0].position
	var a := sim.combat.join(sim.spawn_toy(0, &"soldier", feet), 1, false)
	var b := sim.combat.join(sim.spawn_toy(0, &"soldier", feet + Vector2(gap, 0.0)), 2, false)
	a.weapons.clear()
	a.weapons.append(WeaponItem.fresh(def))
	a.held = 0
	var pull := InputIntent.make(Vector2.ZERO, false, RIGHT)
	var out := INF
	var first := -1
	for i in _ticks(POP_PATIENCE):
		pull.fire = not swings
		pull.set_button(InputIntent.Act.MELEE, swings and i % 2 == 0)
		sim.place_toy(a.toy, feet)
		sim.place_toy(b.toy, feet + Vector2(gap, 0.0))
		sim.step({a.id(): pull})
		if first < 0 and (a.swing_left > 0.0 or a.weapons.is_empty() or a.weapons[0].mag < def.mag):
			first = i
		if not b.alive:
			out = (i - maxi(first, 0)) * SimClock.TICK
			break
	sim.combat.leave(a.id())
	sim.combat.leave(b.id())
	return out


## A bare floor to measure on.
static func arena() -> GameMap:
	var m := GameMap.new()
	m.bounds = Rect2(0, -6000, 6000, 8000)
	var terrain := Terrain.new()
	terrain.name = "Terrain"
	terrain.draw_shapes = false
	var cs := CollisionShape2D.new()
	var floor_box := RectangleShape2D.new()
	floor_box.size = Vector2(6400, 200)
	cs.shape = floor_box
	cs.position = Vector2(3000, 1100)
	terrain.add_child(cs)
	m.add_child(terrain)
	var spawns := Node2D.new()
	spawns.name = "Spawns"
	var sp := SpawnPoint.new()
	sp.position = Vector2(600, 1000)
	spawns.add_child(sp)
	m.add_child(spawns)
	return m


## Every drill on `rules`, by name; weapons as `pop.<id>`. Each runs in a match of its own, on a
## bare floor in a world of its own. `host` only holds them while they run.
static func all(rules: Ruleset, host: Node) -> Dictionary:
	var out := {}
	for name: String in ["full_up_flight", "refill_time", "top_walk_speed", "top_fly_speed", "stop_time", "jump_height"]:
		out[name] = _alone(rules, host, func(sim: MatchSim) -> float:
			var toy := sim.spawn_toy(0)
			settle(sim, toy, 0.3)
			match name:
				"full_up_flight":
					return full_up_flight(sim, toy)
				"refill_time":
					toy.battery = 0.0
					return refill_time(sim, toy)
				"top_walk_speed":
					return top_walk_speed(sim, toy, 3.0)
				"top_fly_speed":
					return top_fly_speed(sim, toy)
				"stop_time":
					return stop_time(sim, toy)
			return jump_height(sim, toy))
	for id in rules.weapons.ids():
		out["pop." + String(id)] = _alone(rules, host, func(sim: MatchSim) -> float:
			sim.start_combat(1)
			return time_to_pop(sim, id))
	return out


static func _alone(rules: Ruleset, host: Node, drill: Callable) -> float:
	var box := SubViewport.new()
	box.world_2d = World2D.new()
	box.render_target_update_mode = SubViewport.UPDATE_DISABLED
	host.add_child(box)
	var sim := MatchSim.new()
	sim.setup(rules, arena())
	box.add_child(sim)
	var out: float = drill.call(sim)
	box.free()
	return out
