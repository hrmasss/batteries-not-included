extends SimTest
## US-38, US-39, US-22 on the three launch maps: what is drawn is what is solid, twelve players
## and four teams have room, pickups lie at every height, every place has a way in and out, and
## bots play each map without getting stuck, leaving it or coming back beside an enemy.

const MAPS := ["bedroom", "kitchen", "backyard"]
## The places a toy can come back to: at least one a player and four a team.
const LEAST_SPAWNS := 16
const BESIDE := 200.0


func _map(id: String) -> GameMap:
	return (load("res://maps/%s/%s.tscn" % [id, id]) as PackedScene).instantiate()


func _sim(id: String) -> MatchSim:
	if sim != null and is_instance_valid(sim) and sim.get_parent() != null:
		sim.get_parent().remove_child(sim)
	sim = MatchSim.new()
	sim.setup(RulesetLoader.load_standard().ruleset, _map(id))
	add_child(sim)
	autofree(sim)
	return sim


func test_us38_1_small_medium_and_large() -> void:
	var area := {}
	for id: String in MAPS:
		var m: GameMap = autofree(_map(id))
		area[id] = m.bounds.get_area()
	assert_lt(area.kitchen * 1.5, area.bedroom, "the kitchen is the small one")
	assert_lt(area.bedroom * 1.5, area.backyard, "the backyard is the large one")
	var bedroom: GameMap = autofree(_map("bedroom"))
	var yard: GameMap = autofree(_map("backyard"))
	assert_gt(bedroom.bounds.size.y / bedroom.bounds.size.x, yard.bounds.size.y / yard.bounds.size.x * 1.5, "the bedroom goes up, the backyard goes wide")


func test_us38_3_spawns_for_twelve_and_pickups_at_every_height() -> void:
	for id: String in MAPS:
		var m: GameMap = autofree(_map(id))
		var points := m.spawn_points()
		assert_gte(points.size(), LEAST_SPAWNS, "%s: spawns for 12 players and 4 teams" % id)
		assert_eq(m.team_bases().size(), 2, "%s: team bases" % id)
		var thirds := {}
		var halves := {}
		for p in m.pickup_points():
			assert_gt(p.items.size(), 0, "%s/%s lists items" % [id, p.name])
			assert_true(m.bounds.has_point(p.position + Vector2(0, -1)), "%s/%s inside bounds" % [id, p.name])
			thirds[int(-p.position.y / (m.bounds.size.y / 3.0))] = true
			halves[int(p.position.x / (m.bounds.size.x / 3.0))] = true
		assert_eq(thirds.size(), 3, "%s: pickups low, middle and high" % id)
		assert_eq(halves.size(), 3, "%s: pickups left, middle and right" % id)
		for i in points.size():
			assert_true(m.bounds.has_point(points[i].position + Vector2(0, -1)), "%s/%s inside bounds" % [id, points[i].name])
			for k in i:
				assert_gt(points[i].position.distance_to(points[k].position), 60.0, "%s: %s and %s apart" % [id, points[i].name, points[k].name])


func test_us39_1_every_pickup_item_is_a_real_one() -> void:
	var rules := RulesetLoader.load_standard().ruleset
	for id: String in MAPS:
		var m: GameMap = autofree(_map(id))
		for p in m.pickup_points():
			for item in p.items:
				var known := WeaponTable.GRENADES.has(StringName(item)) or [CombatSim.HEALTH_PACK, CombatSim.BATTERY_PACK].has(StringName(item)) or rules.weapons.get_def(StringName(item)) != null
				assert_true(known, "%s/%s: %s" % [id, p.name, item])


func test_us38_4_what_is_drawn_is_what_is_solid() -> void:
	for id: String in MAPS:
		var m: GameMap = autofree(_map(id))
		var kit := ArtLibrary.kit(id)
		var terrain := m.get_node("Terrain")
		assert_false(terrain.draw_shapes, "%s: the art draws the terrain" % id)
		var polys := 0
		for p in m.get_node("Props").get_children():
			if p is KitTiles:
				continue
			var prop := p as KitProp
			assert_eq(prop.kit, id)
			assert_eq(kit[prop.piece].kind, "prop", "%s/%s is a solid piece" % [id, prop.name])
			var xf := Transform2D(0.0, prop.position) * KitProp.image_xf_for(prop.piece, prop.flip, prop.size_scale, id)
			var n := 0
			for c: Dictionary in kit[prop.piece].collision:
				n += 1
				polys += 1
				var got := terrain.get_node_or_null("%s_%d" % [prop.name, n]) as CollisionPolygon2D
				assert_not_null(got, "%s/%s has its shape" % [id, prop.name])
				if got == null:
					continue
				for k in got.polygon.size():
					assert_almost_eq(got.polygon[k].distance_to(xf * Vector2(float(c.poly[k][0]), float(c.poly[k][1]))), 0.0, 0.01)
		assert_eq(terrain.find_children("*", "CollisionPolygon2D").size(), polys, "%s: nothing solid that is not drawn" % id)
		for holder in ["Behind", "Backdrop"]:
			for p in m.get_node(holder).find_children("*", "KitProp"):
				assert_ne(kit[(p as KitProp).piece].kind, "prop", "%s: %s looks solid but is not" % [id, p.name])


func test_us38_3_toys_spawn_standing() -> void:
	for id: String in MAPS:
		var s := _sim(id)
		await wait_physics_frames(1)
		var points := s.map.spawn_points()
		for i in points.size():
			var t := s.spawn_toy(i)
			for k in 30:
				s.step({})
			assert_true(t.foot_contact, "%s/%s stands" % [id, points[i].name])
			assert_lt(t.position.distance_to(points[i].position + Vector2(0, s.rules.body_bottom)), 6.0, "%s/%s stays put" % [id, points[i].name])


func test_every_spawn_and_pickup_reaches_every_other() -> void:
	for id: String in MAPS:
		var s := _sim(id)
		await wait_physics_frames(1)
		var level := s.rules.bots.get_level(s.rules.bots.order[0])
		var nav := NavGrid.build(s, level.nav_cell, level.air_cost)
		var stand := Vector2(0.0, s.rules.body_bottom)
		var from: Vector2 = s.map.spawn_points()[0].position + stand
		for p: Node2D in s.map.spawn_points().slice(1) + s.map.pickup_points():
			assert_gt(nav.path(from, p.position + stand).size(), 0, "%s/%s is reachable" % [id, p.name])
		for c in nav.floor_cells:
			if nav.path(from, nav.point(c)).is_empty():
				assert_true(false, "%s: a bot could pick the sealed floor at %s" % [id, nav.point(c)])


func test_bots_play_every_map() -> void:
	# A shorter run of tools/sim/map_check.gd: six against six on each map.
	for id: String in MAPS:
		var s := _sim(id)
		await wait_physics_frames(1)
		var cfg := MatchConfig.defaults(s.rules)
		cfg.mode = MatchConfig.Mode.TDM
		cfg.bots = 12
		cfg.length = 60.0
		cfg.seed_value = 5
		var combat := s.start_combat(cfg.seed_value)
		var runner := MatchRunner.new(s, cfg)
		runner.spawn_bots()
		var beside := [0]
		combat.event.connect(func(e: Dictionary) -> void:
			if e.type == &"spawn" and _crowded(s, combat.fighter(e.toy)):
				beside[0] += 1)
		var out := 0
		var limits := s.map.bounds.grow(1.0)
		while not runner.is_over():
			runner.step()
			for b in runner.bots:
				if b.fighter.alive and not limits.has_point(b.fighter.toy.position):
					out += 1
		assert_eq(out, 0, "%s: nobody leaves the map" % id)
		assert_eq(beside[0], 0, "%s: nobody comes back beside an enemy with a clear point free" % id)
		assert_gt(runner.scores.order.reduce(func(sum: int, k: int) -> int: return sum + runner.scores.row(k).kills, 0), 5, "%s: they find each other" % id)


## True when `f` has an enemy beside it while another free point has none.
func _crowded(s: MatchSim, f: Fighter) -> bool:
	var gap := func(at: Vector2) -> float:
		var best := INF
		for o in s.combat.fighters:
			if o != f and o.alive and not f.is_teammate(o):
				best = minf(best, at.distance_to(o.toy.position))
		return best
	var here := INF
	var used: SpawnPoint = null
	for p in s.map.spawn_points():
		if p.position.distance_to(f.toy.position) < here:
			here = p.position.distance_to(f.toy.position)
			used = p
	if gap.call(used.position) >= BESIDE:
		return false
	for p in s.map.spawn_points():
		if p != used and gap.call(p.position) >= BESIDE and s.combat.time - float(s.combat._spawn_used.get(p.get_instance_id(), -INF)) >= s.rules.spawn_reuse_block:
			return true
	return false


func test_the_setup_offers_each_map_with_its_picture() -> void:
	var maps := MapList.all()
	var shown := maps.filter(func(m: Dictionary) -> bool: return m.picture != "")
	assert_eq(shown.map(func(m: Dictionary) -> String: return str(m.path).get_file().get_basename()), ["backyard", "bedroom", "kitchen"])
	var picker := MapPicker.new(maps, MatchConfig.DEFAULT_MAP)
	add_child_autofree(picker)
	assert_eq(picker.choices().size(), 3, "the plain test map is not on offer")
	watch_signals(picker)
	(picker.get_node("MapKitchen") as Button).pressed.emit()
	assert_signal_emitted_with_parameters(picker, "changed", ["res://maps/kitchen/kitchen.tscn"])
	assert_eq(picker.path, "res://maps/kitchen/kitchen.tscn")
