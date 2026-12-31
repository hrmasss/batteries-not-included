extends CombatTest
## What the view adds to the feel: the sputter of a dead battery (US-03.3) and the picture that
## stands still for a blink on the player's own pop (US-15.4).


func test_us03_3_a_battery_that_dies_in_the_air_sputters() -> void:
	make()
	var f := add(400.0)
	var v := ToyView.new(f.toy, rules, combat)
	add_child_autofree(v)
	var cam := Camera2D.new()
	f.toy.add_child(cam)
	cam.make_current()
	set_intent(f, AIM_RIGHT, false, 0, Vector2(0, 1))
	for k in ticks(1.0):
		step()
		v.sync(1.0, TICK)
	assert_gt(f.toy.thrust, 0.0, "flying")
	assert_eq(v._coughs, 0)
	f.toy.battery = 0.0
	var seen := 0
	for k in 10:
		step()
		v.sync(1.0, TICK)
		seen = maxi(seen, v._coughs)
	assert_gt(seen, 0, "it coughs")
	for k in ticks(1.0):
		step()
		v.sync(1.0, TICK)
	assert_eq(v._coughs, 0, "a few times, then silence")


func test_us15_4_the_picture_stops_for_a_blink_on_my_own_pop_only() -> void:
	var view := (load("res://src/view/game_view.tscn") as PackedScene).instantiate() as GameView if ResourceLoader.exists("res://src/view/game_view.tscn") else GameView.new()
	view.map_scene = load("res://maps/bedroom_blockout/bedroom_blockout.tscn")
	add_child_autofree(view)
	var foe := view.add_dummy(1)
	view.me.protect_left = 0.0
	view.combat.hurt(view.me, 9999.0, foe.id(), &"uzi", CombatSim.Hurt.BULLET)
	assert_eq(view._hold, 0.0, "not when I am popped")
	var other := view.add_dummy(1)
	other.protect_left = 0.0
	view.combat.hurt(other, 9999.0, view.me.id(), &"uzi", CombatSim.Hurt.BULLET)
	assert_almost_eq(view._hold, GameView.HIT_STOP, 0.001)
	var tick := view.sim.tick
	view._process(1.0 / 30.0)
	view._process(1.0 / 30.0)
	assert_gt(view.sim.tick, tick, "the match runs on")
	view._process(1.0 / 30.0)
	assert_eq(view._hold, 0.0)


func test_us05_6_a_shot_kicks_the_aim_mark_and_it_settles() -> void:
	make()
	var f := add(400.0)
	arm(f, &"uzi")
	var m := AimMark.new(combat, f)
	add_child_autofree(m)
	set_intent(f, AIM_RIGHT, false)
	run(0.2)
	m.sync(f.toy.position, TICK)
	assert_almost_eq(m.position.y, f.toy.position.y, 1.0, "out along the aim")
	assert_gt(m.position.x, f.toy.position.x + 50.0)
	set_intent(f, AIM_RIGHT, true)
	run(0.2)
	m.sync(f.toy.position, TICK)
	assert_gt(m.kick, 0.2)
	assert_lt(m.position.y, f.toy.position.y - 1.0, "it jumps up")
	m.sync(f.toy.position, 1.0)
	assert_lt(m.kick, 0.01, "and comes back")


func test_us26_3_names_show_over_the_others_when_near() -> void:
	var view := GameView.new()
	view.map_scene = load("res://maps/bedroom_blockout/bedroom_blockout.tscn")
	add_child_autofree(view)
	var near := view.add_dummy(1)
	view.player_hud.source.names = {near.id(): "Pip"}
	view._process(1.0 / 60.0)
	var tag: NameTag = view.name_tags[near.id()]
	assert_eq(tag.player_name, "Pip")
	assert_eq(tag.team, SimHudSource.hud_team(near))
	assert_false(view.name_tags.has(view.me.id()), "not over my own")
	var at := view.player_view_position()
	for pair: Array in [[100.0, true], [400.0, false]]:
		near.toy.position = at + Vector2(pair[0], 0)
		near.toy.prev_position = near.toy.position
		view.toy_views[-1].position = near.toy.position
		tag._process(0.0)
		assert_eq(tag.visible, pair[1], "%d u away" % pair[0])
