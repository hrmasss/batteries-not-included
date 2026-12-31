class_name InputTake
extends RefCounted
## A recording of what one player pressed, tick by tick, that can be played again on another
## ruleset: two tunings on the very same run (US-37.4). Each replay is a match of its own, in a
## world of its own, with nobody else in it.

const VERSION := 1

var map_path: String = ""
var seed_value: int = 0
## Where and how the toy started.
var start: Dictionary = {}
var intents: Array[InputIntent] = []


class Run:
	extends RefCounted
	## The body's place after every tick.
	var path: PackedVector2Array = []
	var top_speed: float = 0.0
	## Highest rise over the start, u.
	var top_rise: float = 0.0
	## Length of the way, u.
	var distance: float = 0.0
	## Seconds thrusting, and what the battery held at its lowest.
	var flown: float = 0.0
	var battery_low: float = 0.0
	var shots: int = 0


static func begin(toy: SimToy, map: String, match_seed: int = 0) -> InputTake:
	var t := InputTake.new()
	t.map_path = map
	t.seed_value = match_seed
	t.start = {"at": [toy.position.x, toy.position.y], "speed": [toy.velocity.x, toy.velocity.y], "battery": toy.battery, "jetpack": toy.jetpack_on, "airtime": toy.airtime}
	return t


func add(intent: InputIntent) -> void:
	intents.append(intent.sanitized())


func seconds() -> float:
	return intents.size() * SimClock.TICK


## Plays the recording on `rules`. `host` only holds the match while it runs.
func replay(rules: Ruleset, host: Node, map: GameMap = null) -> Run:
	var box := SubViewport.new()
	box.world_2d = World2D.new()
	box.render_target_update_mode = SubViewport.UPDATE_DISABLED
	host.add_child(box)
	var sim := MatchSim.new()
	sim.setup(rules, map if map != null else (load(map_path) as PackedScene).instantiate() as GameMap)
	box.add_child(sim)
	var toy := sim.spawn_toy(0)
	toy.position = Vector2(start.at[0], start.at[1])
	toy.prev_position = toy.position
	toy.velocity = Vector2(start.speed[0], start.speed[1])
	toy.battery = minf(float(start.battery), toy.battery_max)
	toy.jetpack_on = bool(start.jetpack)
	toy.airtime = float(start.airtime)
	var combat := sim.start_combat(seed_value)
	var me := combat.join(toy)
	var run := Run.new()
	run.battery_low = toy.battery
	combat.event.connect(func(e: Dictionary) -> void:
		if e.type == &"shot" and e.toy == me.id():
			run.shots += 1)
	var from := toy.position
	for i in intents:
		var before := toy.position
		sim.step({toy.toy_id: i})
		run.path.append(toy.position)
		run.top_speed = maxf(run.top_speed, toy.speed())
		run.top_rise = maxf(run.top_rise, from.y - toy.position.y)
		run.distance += before.distance_to(toy.position)
		run.battery_low = minf(run.battery_low, toy.battery)
		if toy.thrust > 0.0:
			run.flown += SimClock.TICK
	box.free()
	return run


func to_json() -> String:
	return JSON.stringify({"version": VERSION, "map": map_path, "seed": seed_value, "start": start, "intents": intents.map(func(i: InputIntent) -> Dictionary: return i.to_dict())})


## A take from its text, or null when it is not one.
static func from_json(text: String) -> InputTake:
	var d: Variant = JSON.parse_string(text)
	if not d is Dictionary or int(d.get("version", 0)) != VERSION or not d.get("start") is Dictionary or not d.get("intents") is Array:
		return null
	var t := InputTake.new()
	t.map_path = str(d.get("map", ""))
	t.seed_value = int(d.get("seed", 0))
	t.start = d.start
	for i: Variant in d.intents:
		if i is Dictionary:
			t.intents.append(InputIntent.from_dict(i))
	return t
