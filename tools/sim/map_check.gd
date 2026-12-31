extends SceneTree
## Plays full bot matches on a map, headless, and says whether the map plays well: is any bot
## stuck, does any toy leave the bounds, does a toy come back beside an enemy while a safer
## point was free, and which places nobody uses.
##
##   godot --headless --path . -s tools/sim/map_check.gd -- <map> [first seed] [matches] [seconds] [out.json] [mode tdm|ffa]
##
## Twelve bots, six against six. The JSON holds the heat map tools/map_shot.sh draws; run several
## seeds at once in separate processes and add them up with tools/sim/map_sum.py.

const CELL := 32.0
## A bot is stuck when it lives inside STILL_RADIUS u for longer than STILL_LIMIT s
## (tests/bots/test_us36_bots_play.gd uses the same).
const STILL_RADIUS := 50.0
const STILL_LIMIT := 25.0
const SAMPLE := 15
## A spawn is beside an enemy within this many u: a third of the screen's width.
const BESIDE := 200.0

var went := {}
var hits := {}
var pops := {}
var shots := {}
var spawns := {}
var taken := {}
var bad: Array[String] = []
var unsafe := 0
var spawn_count := 0
var trapped := 0
## Which spawn the ones popped within 3 s had.
var trapped_at := {}
var born_at := {}
var kills := 0
var stuck := 0
var longest := 0.0
var unstick := 0


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var map := a[0]
	var first := int(a[1]) if a.size() > 1 else 1
	var n := int(a[2]) if a.size() > 2 else 1
	var length := float(a[3]) if a.size() > 3 else 0.0
	var mode := MatchConfig.Mode.FFA if a.size() > 5 and a[5] == "ffa" else MatchConfig.Mode.TDM
	for s in range(first, first + n):
		await _match("res://maps/%s/%s.tscn" % [map, map], s, length, mode)
	var out := {
		"map": map, "matches": n, "cell": CELL, "went": went, "hits": hits, "pops": pops, "spawns": spawns, "taken": taken,
		"bad": bad, "unsafe": unsafe, "spawn_count": spawn_count, "trapped": trapped, "trapped_at": trapped_at, "kills": kills, "stuck": stuck, "longest": longest, "unstick": unstick,
	}
	if a.size() > 4:
		var f := FileAccess.open(a[4], FileAccess.WRITE)
		f.store_string(JSON.stringify(out))
	print("%s seeds %d to %d: %d pops, %d stuck (longest still %.1f s, %d nudges), %d of %d spawns beside an enemy with a safer point free, %d popped within 3 s" % [map, first, first + n - 1, kills, stuck, longest, unstick, unsafe, spawn_count, trapped])
	for b in bad:
		print("  ", b)
	quit(0 if bad.is_empty() else 1)


func _match(path: String, seed_value: int, length: float, mode: MatchConfig.Mode) -> void:
	var loaded := RulesetLoader.load_standard()
	var cfg := MatchConfig.defaults(loaded.ruleset)
	cfg.mode = mode
	cfg.bots = 12
	cfg.seed_value = seed_value
	cfg.map_path = path
	if length > 0.0:
		cfg.length = length
	var sim := MatchSim.new()
	sim.setup(cfg.apply(loaded.ruleset), (load(path) as PackedScene).instantiate())
	root.add_child(sim)
	await process_frame
	var combat := sim.start_combat(seed_value)
	var runner := MatchRunner.new(sim, cfg)
	var born := {}
	combat.event.connect(_event.bind(sim, runner, born))
	runner.spawn_bots()
	var anchor := {}
	var still := {}
	var ticks := 0
	var limits := sim.map.bounds.grow(1.0)
	while not runner.is_over():
		runner.step()
		ticks += 1
		if ticks % SAMPLE != 0:
			continue
		for b in runner.bots:
			var p := b.fighter.toy.position
			if not b.fighter.alive:
				anchor.erase(b.id())
				continue
			_add(went, p)
			if not limits.has_point(p):
				bad.append("seed %d, %.0f s: bot %d outside the bounds at %s" % [seed_value, combat.time, b.id(), p])
			if not anchor.has(b.id()) or p.distance_to(anchor[b.id()]) > STILL_RADIUS:
				anchor[b.id()] = p
				still[b.id()] = 0.0
			else:
				var was: float = still[b.id()]
				still[b.id()] = was + SAMPLE * SimClock.TICK
				longest = maxf(longest, still[b.id()])
				if was <= STILL_LIMIT and still[b.id()] > STILL_LIMIT:
					stuck += 1
					bad.append("seed %d, %.0f s: bot %d stuck at %s, wants %s to %s" % [seed_value, combat.time, b.id(), p, Bot.Goal.keys()[b.goal], b.goal_pos])
	for b in runner.bots:
		unstick += b.stuck_events
	sim.queue_free()
	await process_frame


func _event(e: Dictionary, sim: MatchSim, runner: MatchRunner, born: Dictionary) -> void:
	var now := sim.combat.time
	if e.type == &"spawn":
		born[e.toy] = now
		born_at[e.toy] = e.pos
		if not runner.bots.is_empty():
			_spawned(sim, e)
	elif e.type == &"hit":
		_add(hits, e.pos)
	elif e.type == &"pop":
		kills += 1
		_add(pops, e.pos)
		if now - float(born.get(e.toy, -99.0)) < 3.0:
			trapped += 1
			var point := _spawn_name(sim, born_at.get(e.toy, e.pos))
			trapped_at[point] = int(trapped_at.get(point, 0)) + 1
	elif e.type == &"pickup":
		var at := sim.combat.fighter(e.toy).toy.position
		var near := "dropped"
		var best := 60.0
		for p in sim.map.pickup_points():
			var d := p.position.distance_to(at)
			if d < best:
				best = d
				near = p.name
		taken[near] = int(taken.get(near, 0)) + 1


func _spawn_name(sim: MatchSim, at: Vector2) -> String:
	var near: SpawnPoint = null
	for p in sim.map.spawn_points():
		if near == null or p.position.distance_to(at) < near.position.distance_to(at):
			near = p
	return String(near.name)


## Beside an enemy, while another point the match could have used had none near it.
func _spawned(sim: MatchSim, e: Dictionary) -> void:
	spawn_count += 1
	var f := sim.combat.fighter(e.toy)
	var gap := func(at: Vector2) -> float:
		var best := INF
		for o in sim.combat.fighters:
			if o != f and o.alive and not f.is_teammate(o):
				best = minf(best, at.distance_to(o.toy.position))
		return best
	var safest := 0.0
	var near: SpawnPoint = null
	for p in sim.map.spawn_points():
		if near == null or p.position.distance_to(e.pos) < near.position.distance_to(e.pos):
			near = p
	for p in sim.map.spawn_points():
		if p != near and sim.combat.time - float(sim.combat._spawn_used.get(p.get_instance_id(), -INF)) >= sim.rules.spawn_reuse_block:
			safest = maxf(safest, gap.call(p.position))
	var here: float = gap.call(near.position)
	spawns[String(near.name)] = int(spawns.get(String(near.name), 0)) + 1
	if here < BESIDE and safest >= BESIDE:
		unsafe += 1
		bad.append("%.0f s: spawned at %s, %d u from an enemy; the safest free point was %d u away" % [sim.combat.time, near.name, here, safest])


func _add(into: Dictionary, p: Vector2) -> void:
	var k := "%d,%d" % [floori(p.x / CELL), floori(p.y / CELL)]
	into[k] = int(into.get(k, 0)) + 1
