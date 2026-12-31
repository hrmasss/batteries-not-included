extends SceneTree
## What one tick of a full match costs the processor: twelve bots, six against six, no drawing.
## A phone has 16.7 ms for a frame, and its cores are two to four times slower than a desktop's.
##
##   godot --headless --path . -s tools/sim/step_cost.gd -- <map> [seconds of match, 60] [seed]


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var path := "res://maps/%s/%s.tscn" % [a[0], a[0]]
	var seconds := float(a[1]) if a.size() > 1 else 60.0
	var loaded := RulesetLoader.load_standard()
	var cfg := MatchConfig.defaults(loaded.ruleset)
	cfg.mode = MatchConfig.Mode.TDM
	cfg.bots = 12
	cfg.seed_value = int(a[2]) if a.size() > 2 else 1
	cfg.map_path = path
	cfg.length = seconds + 10.0
	var sim := MatchSim.new()
	sim.setup(cfg.apply(loaded.ruleset), (load(path) as PackedScene).instantiate())
	root.add_child(sim)
	await process_frame
	sim.start_combat(cfg.seed_value)
	var runner := MatchRunner.new(sim, cfg)
	runner.spawn_bots()
	var spent: PackedFloat64Array = []
	for k in int(seconds * 60.0):
		var t := Time.get_ticks_usec()
		runner.step()
		spent.append((Time.get_ticks_usec() - t) / 1000.0)
	var sum := 0.0
	for x in spent:
		sum += x
	spent.sort()
	print("%s: a tick takes %.2f ms on average, %.2f ms at the 99th in a hundred, %.2f ms at worst" % [a[0], sum / spent.size(), spent[int(spent.size() * 0.99)], spent[-1]])
	quit()
