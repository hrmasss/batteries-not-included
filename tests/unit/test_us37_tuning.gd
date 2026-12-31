extends SimTest
## The tuning sandbox (US-37): values change under a running match, survive a file, and two
## tunings can be compared on the same recorded run.

const DIR := "user://test_tuned"


func after_each() -> void:
	super()
	for f in DirAccess.get_files_at(DIR):
		DirAccess.remove_absolute(DIR.path_join(f))
	DirAccess.remove_absolute(DIR)


func _tuner() -> RulesetTuner:
	return RulesetTuner.new(RulesetTuner.own_copy(TestWorld.rules()))


func test_us37_1_every_value_can_be_changed_and_only_within_its_range() -> void:
	var t := _tuner()
	var many := 0
	for g in t.groups():
		for f in t.fields(g):
			many += 1
			assert_ne(t.value(g, f.key), null, "%s.%s" % [g, f.key])
	assert_gt(many, RulesetSchema.FIELDS.size() + 7 * 10, "the groups and every weapon")
	assert_eq(t.put("movement", "walk_speed", 260.0), "")
	assert_eq(t.rules.walk_speed, 260.0)
	assert_ne(t.put("hitbox", "crouch_top", -400.0), "", "a crouch box turned inside out is refused")
	assert_eq(t.rules.crouch_top, TestWorld.rules().crouch_top, "and nothing changed")
	t.put("movement", "engage_deflection", 50.0)
	assert_eq(t.rules.engage_deflection, 1.0, "kept in range")
	assert_eq(t.put("uzi", "mag", 55), "")
	assert_eq(t.rules.weapons.get_def(&"uzi").mag, 55)
	assert_ne(TestWorld.rules().weapons.get_def(&"uzi").mag, 55, "the standard stays as it was")
	var before := t.rules.jump_speed
	t.nudge("movement", "jump_speed", 1)
	assert_gt(t.rules.jump_speed, before)
	t.nudge("movement", "jump_speed", -1)
	assert_almost_eq(t.rules.jump_speed, before, 0.01)


func test_us37_1_a_change_is_felt_at_once() -> void:
	var t := _tuner()
	make(t.rules)
	hold(Vector2(1, 0), 2.0)
	var was := toy.speed()
	t.put("movement", "walk_speed", t.rules.walk_speed * 1.5)
	t.put("hitbox", "head_radius", 20.0)
	t.put("battery", "battery_full", 40.0)
	sim.refresh_rules()
	hold(Vector2(1, 0), 2.0)
	assert_almost_eq(toy.speed() / was, 1.5, 0.1, "the same toy walks faster")
	assert_eq((toy.hit_shapes()[1].shape as CircleShape2D).radius, 20.0)
	assert_eq(toy.battery_max, 40.0)


func test_us37_3_saves_and_loads_the_ruleset() -> void:
	var t := _tuner()
	t.put("movement", "fly_speed", 333.0)
	t.put("sniper_rifle", "damage", 77.0)
	assert_eq(t.save(DIR), OK)
	assert_true(RulesetLoader.load_dir(DIR).ok(), "a ruleset like any other")
	var other := _tuner()
	var gun := other.rules.weapons.get_def(&"sniper_rifle")
	assert_eq(other.load_saved(DIR), PackedStringArray())
	assert_eq(other.rules.fly_speed, 333.0)
	assert_eq(gun.damage, 77.0, "a gun already in the match changes with it")
	assert_eq(other.differences(TestWorld.rules()).size(), 2)
	other.take(TestWorld.rules())
	assert_eq(other.differences(TestWorld.rules()).size(), 0, "and back")


## Walks, jumps, flies and shoots, and is recorded doing it.
func _recorded_run(r: Ruleset) -> Array:
	make(r)
	sim.start_combat(5)
	sim.combat.join(toy)
	var take := InputTake.begin(toy, "", 5)
	var path: PackedVector2Array = []
	for k in ticks(6.0):
		var i := InputIntent.make(Vector2(sin(k * 0.02), 0.9 if k % 130 > 40 else 0.0), true, Vector2(1, 0.2))
		i.fire = k % 90 > 60
		take.add(i)
		sim.step({toy.toy_id: i})
		path.append(toy.position)
	return [take, path]


func test_us37_4_a_recorded_run_replays_the_same_on_the_same_rules_and_not_on_others() -> void:
	var r := TestWorld.rules()
	var got := _recorded_run(r)
	var take: InputTake = InputTake.from_json((got[0] as InputTake).to_json())
	assert_not_null(take, "a take survives its file")
	var again := take.replay(r, self, TestWorld.map())
	assert_eq(again.path.size(), got[1].size())
	var off := 0.0
	for k in again.path.size():
		off = maxf(off, again.path[k].distance_to(got[1][k]))
	assert_lt(off, 1.0, "the same way, tick by tick")
	assert_gt(again.shots, 0)
	var t := _tuner()
	t.put("movement", "fly_speed", r.fly_speed * 1.4)
	var other := take.replay(t.rules, self, TestWorld.map())
	assert_gt(other.top_speed, again.top_speed, "faster on the faster tuning")
	assert_gt(other.path[-1].distance_to(again.path[-1]), 20.0)


func test_us37_6_the_drills_measure_flight_speed_jump_and_every_weapon() -> void:
	var r := TestWorld.rules()
	var d := Drills.all(r, self)
	assert_almost_eq(d.full_up_flight, r.battery_full / r.drain_rate, 0.6)
	assert_between(d.top_walk_speed, r.walk_speed * 0.5, r.walk_speed)
	assert_gt(d.top_fly_speed, d.top_walk_speed)
	assert_gt(d.jump_height, 5.0)
	for id in r.weapons.ids():
		assert_gt(d["pop." + id], -0.001, "%s has a time" % id)
		assert_lt(d["pop." + id], Drills.POP_PATIENCE, "%s pops a toy" % id)
	gut.p(d)
