extends GutTest
## US-33: my moves feel instant, and everyone else moves smoothly, on a bad network.

var room: NetRoom
var rules: Ruleset


func before_each() -> void:
	rules = TestWorld.rules()
	rules.lobby_countdown = 0.2


func after_each() -> void:
	if room != null:
		room.done()
	room = null


func _two(delay: float, loss: float, jitter: float = 0.0, start: int = 7) -> void:
	room = NetRoom.new(self, rules, delay, loss, jitter)
	room.match_seed = start
	room.gather(2)
	room.start()


func test_us33_1_own_toy_moves_on_the_very_next_tick() -> void:
	_two(0.075, 0.05)
	var p := room.phones[1]
	room.run(1.0)
	var x := p.me().toy.position.x
	p.intent = InputIntent.make(Vector2(1, 0))
	room.run(4.0 / 60.0)
	assert_gt(p.me().toy.position.x, x + 0.3, "moved within four ticks, long before the 150 ms round trip")


func test_us33_2_prediction_agrees_with_the_server() -> void:
	_two(0.04, 0.0)
	var p := room.phones[1]
	room.run(1.0)
	var fixes := p.copy().fixes
	var moves := [Vector2(1, 0), Vector2(0, 1), Vector2(-0.7, 0.7), Vector2(-1, 0), Vector2(0.3, 0.9)]
	for m: Vector2 in moves:
		p.intent = InputIntent.make(m)
		room.run(0.8)
	p.intent = InputIntent.idle()
	room.run(5.0)
	var there := room.server().sim.combat.fighter(p.me().id()).toy.position
	assert_lt(p.me().toy.position.distance_to(there), 0.5, "same place on both ends once at rest")
	assert_lte(p.copy().fixes - fixes, 2, "and next to no correction was needed on a clean line")
	assert_lt(p.copy().last_fix, 3.0, "a hair, when a contact lands a tick apart")


func test_us33_2_corrections_are_blended_never_snapped() -> void:
	_two(0.075, 0.05, 0.02)
	var p := room.phones[1]
	room.run(1.0)
	p.intent = InputIntent.make(Vector2(0.4, 0.9))
	room.run(1.0)
	# The server throws the toy about, as a blast would: the phone could not have known.
	var truth := room.server().sim.combat.fighter(p.me().id()).toy
	truth.velocity += Vector2(180, -60)
	var worst := 0.0
	var last := p.me().toy.position
	for k in 60:
		room.step()
		var now := p.me().toy.position
		worst = maxf(worst, (now - last).length() - truth.velocity.length() / 60.0)
		last = now
	assert_gt(p.copy().fixes, 0, "there was something to correct")
	assert_lte(p.copy().biggest_ease, MatchCopy.EASE_MAX + 0.001, "a few u at a time")
	assert_lt(worst, 8.0, "no visible jump")


func test_us33_3_others_move_smoothly_and_never_through_walls() -> void:
	# This start puts the toys far apart, where updates are rare (T-93).
	_two(0.075, 0.05, 0.02, 1)
	var a := room.phones[0]
	var b := room.phones[1]
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	room.run(1.0)
	var seen := b.copy().combat.fighter(a.me().id())
	var last := seen.toy.position
	var jumps := 0
	var inside := 0
	var speed_cap := rules.top_speed / 60.0 * 1.6 + 1.0
	for k in 60 * 20:
		if k % 25 == 0:
			a.intent = InputIntent.make(Vector2(rng.randf_range(-1, 1), rng.randf_range(-0.6, 1)))
		room.step()
		var at := seen.toy.position
		if not seen.alive:
			last = at
			continue
		if at.distance_to(last) > speed_cap:
			jumps += 1
		last = at
		var q := PhysicsPointQueryParameters2D.new()
		q.position = at
		q.collision_mask = 1
		if not b.copy().sim.get_world_2d().direct_space_state.intersect_point(q, 1).is_empty():
			inside += 1
	assert_eq(jumps, 0, "no jumps in 20 s")
	assert_eq(inside, 0, "never inside a wall")


func test_host_plays_by_the_same_timing() -> void:
	_two(0.0, 0.0)
	room.run(1.0)
	var h := room.phones[0]
	assert_true(h.session.client.link is LocalLink, "the host's own app is a client like any other")
	assert_almost_eq(h.copy().newest_tick - h.copy().view_tick, MatchCopy.DELAY_MIN, 2.5, "and sees the others as late as they see it (US-33.4)")
