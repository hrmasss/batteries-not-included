extends CombatTest
## US-27: every gun, toy and pickup has its sounds; hits grow with the damage; sounds sit left and
## right by where they happen; the volumes are apart. What they sound like is for ears.

var ears: MatchSounds
var pool: SoundPool


func _listen(me: Fighter) -> void:
	var cam := Camera2D.new()
	cam.position = me.toy.position
	add_child_autofree(cam)
	cam.make_current()
	cam.force_update_scroll()
	ears = MatchSounds.new(combat, me)
	ears.set_process(false)
	add_child_autofree(ears)
	pool = ears.pool


## Steps the match and the listening together.
func _hear(seconds: float) -> void:
	for k in ticks(seconds):
		step()
		ears.on_intent(intents[ears.me.id()])
		ears._process(TICK)


func _heard(id: StringName) -> int:
	return int(pool.played.get(id, 0))


func test_us27_1_and_2_every_toy_gun_and_item_has_its_sounds() -> void:
	make()
	for id: StringName in rules.weapons.ids():
		for what in ["fire", "reload", "empty"]:
			assert_true(SoundBank.has(StringName("%s_%s" % [what, id])), "%s_%s" % [what, id])
	for t in ToyCast.toys():
		for sound in ["pop_%s", "hit_%s", "voice_%s_hurt", "voice_%s_cheer"]:
			assert_true(SoundBank.has(StringName(sound % t)), sound % t)
	for stuff: String in SoundBank.table().surfaces:
		for what in ["step", "land"]:
			assert_true(SoundBank.has(StringName("%s_%s" % [what, stuff])), "%s_%s" % [what, stuff])
	for item in [CombatSim.HEALTH_PACK, CombatSim.BATTERY_PACK, &"ammo", &"frag", &"smg"]:
		assert_true(SoundBank.has(MatchSounds.pickup_sound(item)), "picking up %s" % item)
	for id in ["ui_tap", "ui_go", "ui_step", "ui_win", "ui_lose", "ui_tie", "ui_whistle", "ui_count", "ui_low_clock", "ui_hit_mark", "ui_head_mark",
			"ui_pop_mark", "ui_streak", "ui_lesson_done", "blast_frag", "blast_rocket", "hit_big", "jump", "jet_start", "jet_loop", "jet_empty", "rocket_loop",
			"swing", "throw", "bounce", "impact", "blocked", "spawn", "switch", "item_drop", "item_new"]:
		assert_true(SoundBank.has(StringName(id)), id)
	assert_not_null(SoundBank.tune(&"menu"))
	assert_not_null(SoundBank.tune(&"match"))


func test_us27_a_reload_lasts_as_long_as_the_gun_says() -> void:
	make()
	for id: StringName in rules.weapons.ids():
		var sec := SoundBank.takes(StringName("reload_%s" % id))[0].get_length()
		assert_almost_eq(sec, weapon(id).reload, 0.15, "%s: run art/sound/ship.py after changing T-50" % id)


func test_us27_2_fire_reload_and_empty_are_heard() -> void:
	make()
	var a := add(0)
	_listen(a)
	a.weapons[0].mag = 2
	a.weapons[0].reserve = 1
	set_intent(a, AIM_RIGHT, true)
	_hear(1.0)
	assert_eq(_heard(&"fire_pistol"), 2)
	assert_eq(_heard(&"reload_pistol"), 1, "an empty magazine reloads, once")
	_hear(2.0)
	assert_eq(_heard(&"fire_pistol"), 3)
	assert_eq(_heard(&"empty_pistol"), 1, "held on an empty gun: one click")
	set_intent(a, AIM_RIGHT, false)
	_hear(0.1)
	set_intent(a, AIM_RIGHT, true)
	_hear(0.1)
	assert_eq(_heard(&"empty_pistol"), 2, "pulled again: another")


func test_us27_a_reload_cut_short_goes_quiet() -> void:
	make()
	var a := add(0)
	arm(a, &"pistol", &"smg")
	_listen(a)
	a.weapons[0].mag = 3
	press(a, InputIntent.Act.RELOAD)
	_hear(0.2)
	assert_eq(_heard(&"reload_pistol"), 1)
	var voice: Node = ears._ears(a).reloads.values()[0][0]
	press(a, InputIntent.Act.SWITCH)
	_hear(0.05)
	assert_false(pool.playing(voice, &"reload_pistol"), "the gun went away, so did its sound")


func test_us27_3_hits_grow_louder_with_the_damage() -> void:
	var last := -INF
	for damage in [8.0, 20.0, 40.0, 75.0]:
		assert_gt(MatchSounds.hit_gain(damage), last, "%d HP" % damage)
		last = MatchSounds.hit_gain(damage)
	make()
	var a := add(0)
	var b := add(120)
	_listen(a)
	combat.hurt(b, 8.0, a.id(), &"pistol", CombatSim.Hurt.BULLET)
	combat.hurt(b, 30.0, a.id(), &"pistol", CombatSim.Hurt.BULLET)
	ears._process(TICK)
	assert_eq(_heard(&"hit_soldier"), 1, "hits in one frame are one sound")
	assert_eq(_heard(&"hit_big"), 1, "38 HP together is a big one")
	assert_eq(_heard(&"ui_hit_mark"), 1, "and the shooter hears it landed (US-06.6)")


func test_us27_4_left_is_left_and_far_is_silent() -> void:
	make()
	var a := add(0)
	_listen(a)
	await wait_process_frames(2)
	assert_almost_eq(pool.ear().x, a.toy.position.x, 1.0, "the player listens from the middle of the screen")
	var v := pool.play_at(&"impact", a.toy.position + Vector2(-200, 0))
	assert_not_null(v)
	assert_almost_eq(v.global_position.x, a.toy.position.x - 200.0, 0.01, "placed where it happened")
	assert_gt(v.panning_strength, 0.0)
	assert_null(pool.play_at(&"impact", a.toy.position + Vector2(5000, 0)), "out of reach")


func test_us27_1_and_15_4_a_pop_has_the_toys_own_sound_and_a_mark() -> void:
	make()
	var a := add(0)
	var b := add(150)
	b.toy.toy_type = &"bunny"
	_listen(a)
	combat.hurt(b, 500.0, a.id(), &"pistol", CombatSim.Hurt.BULLET)
	_hear(0.1)
	assert_eq(_heard(&"pop_bunny"), 1)
	assert_eq(_heard(&"ui_pop_mark"), 1)
	assert_eq(_heard(&"voice_soldier_cheer"), 1)


func test_us03_5_steps_jumps_landings_and_the_jetpack() -> void:
	make()
	var a := add(0)
	_listen(a)
	set_intent(a, Vector2.ZERO, false, 0, Vector2(1, 0))
	_hear(1.0)
	assert_between(_heard(&"step_wood"), 4, 12)
	set_intent(a, Vector2.ZERO, false, 0, Vector2(0, 1))
	_hear(1.2)
	assert_eq(_heard(&"jump"), 1)
	assert_gte(_heard(&"jet_start"), 1)
	assert_gte(_heard(&"jet_loop"), 1)
	set_intent(a)
	_hear(4.0)
	assert_eq(_heard(&"land_wood"), 1, "one landing")
	assert_null(ears._ears(a).jet, "the jetpack went quiet")


func test_us27_surfaces_come_from_the_terrain_names() -> void:
	assert_eq(SoundBank.surface("BookStack11"), &"paper")
	assert_eq(SoundBank.surface("Bookshelf230"), &"wood")
	assert_eq(SoundBank.surface("Bed13"), &"soft")
	assert_eq(SoundBank.surface("ToyChest12"), &"plastic")
	assert_eq(SoundBank.surface("Floor"), &"wood")
	assert_eq(SoundBank.surface("Floor", "kitchen"), &"tile")
	assert_eq(SoundBank.surface("SomethingNew3"), SoundBank.DEFAULT_SURFACE)


func test_us27_5_volumes_are_apart() -> void:
	var s := ControlSettings.new()
	s.volume_music = 0.0
	s.volume_effects = 0.5
	s.volume_voice = 1.0
	s.apply_audio()
	assert_true(AudioServer.is_bus_mute(AudioServer.get_bus_index(&"Music")))
	assert_almost_eq(AudioServer.get_bus_volume_db(AudioServer.get_bus_index(&"Effects")), linear_to_db(0.5), 0.01)
	assert_almost_eq(AudioServer.get_bus_volume_db(AudioServer.get_bus_index(&"Voice")), 0.0, 0.01)
	assert_eq(SoundBank.family(&"voice_robot_hurt").bus, &"Voice")
	assert_eq(SoundBank.family(&"fire_uzi").bus, &"Effects")
	ControlSettings.new().apply_audio()


func test_a_busy_fight_keeps_the_sounds_that_matter() -> void:
	make()
	var a := add(0)
	_listen(a)
	for k in 200:
		pool.play_at(&"step_wood", a.toy.position)
		pool.play_at(StringName("fire_%s" % ["uzi", "smg", "pistol", "assault_rifle"][k % 4]), a.toy.position)
		pool.play_at(&"reload_uzi", a.toy.position)
		pool.play_at(&"hit_robot", a.toy.position)
	assert_not_null(pool.play_at(&"blast_frag", a.toy.position), "a blast always gets a voice")
	assert_eq(pool._world.size(), SoundPool.WORLD_VOICES, "and nothing grows")


func test_us03_2_the_motor_hum_drops_as_the_battery_drains() -> void:
	make()
	var me := add(400.0)
	_listen(me)
	set_intent(me, AIM_RIGHT, false, 0, Vector2(0, 1))
	_hear(0.8)
	var jet := ears._ears(me).jet as AudioStreamPlayer2D
	assert_not_null(jet, "the motor hums")
	var full := jet.pitch_scale
	me.toy.battery = me.toy.battery_max * 0.1
	_hear(0.05)
	assert_lt(jet.pitch_scale, full * 0.85, "lower on a nearly empty battery")
