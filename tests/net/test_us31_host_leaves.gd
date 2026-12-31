extends NetTest
## US-31, US-32: the match goes on when the host leaves, and a player who drops can come back.


func _fight(p: NetRoom.Phone) -> InputIntent:
	var k: int = p.copy().seq
	var side := 1.0 if (k / 90 + p.copy().my_id) % 2 == 0 else -1.0
	var i := InputIntent.make(Vector2(side * 0.5, 0.8), true, Vector2(side, 0.1))
	i.fire = k % 40 < 20
	return i


func _others(gone: NetRoom.Phone) -> Array:
	return room.phones.filter(func(p: NetRoom.Phone) -> bool: return p != gone)


## Runs a fight, takes the host away with `leave`, and checks what must survive.
func _host_goes(n: int, leave: Callable, limit: float) -> void:
	play(n, 0.04, 0.05, 0.01)
	for p in room.phones:
		p.brain = _fight
	room.run(6.0)
	# Scores worth keeping, made the way the game makes them.
	var c := room.server().sim.combat
	for k in 3:
		var killer := server_fighter(room.phones[1 + k % 2])
		var victim := server_fighter(room.phones[0 if killer.team == 2 else 1 if killer.id() != room.phones[1].copy().my_id else 3])
		victim.protect_left = 0.0
		if victim.alive and not killer.is_teammate(victim):
			c.hurt(victim, 1000.0, killer.id(), &"pistol", CombatSim.Hurt.BULLET)
	room.run(1.0)
	var host := room.phones[0]
	var old_id: int = host.copy().my_id
	var left := _others(host)
	var before := NetTest.table(room.server().runner.scores).filter(func(r: Array) -> bool: return r[0] != old_id)
	var teams := {}
	for p: NetRoom.Phone in left:
		teams[p.copy().my_id] = p.me().team
	var clock := room.server().runner.time_left()
	leave.call(host)
	var t0 := room.time
	# Everyone holds still while hosting moves (US-31.4).
	room.run_until(func() -> bool: return left.all(func(p: NetRoom.Phone) -> bool: return p.session.mode == LanSession.Mode.MOVING), 4.0)
	var held: Array = left.map(func(p: NetRoom.Phone) -> Vector2: return p.me().toy.position)
	room.run(0.1)
	assert_eq(left.map(func(p: NetRoom.Phone) -> Vector2: return p.me().toy.position), held, "toys hold still")
	var back := room.run_until(func() -> bool: return left.all(func(p: NetRoom.Phone) -> bool: return p.moves.size() == 1 and p.session.client.is_live()), 8.0)
	var took := room.time - t0
	assert_true(back, "everyone plays on")
	assert_lt(took, limit, "within %s s" % limit)
	gut.p("hosting moved in %.2f s" % took)
	var now := room.server()
	assert_eq(now, (left[0] as NetRoom.Phone).session.server, "the first to join hosts, on equal connections")
	assert_eq(left.map(func(p: NetRoom.Phone) -> Array: return p.moves), left.map(func(_p: NetRoom.Phone) -> Array: return ["P2"]), "and everyone is told who")
	var after := NetTest.table(now.runner.scores)
	assert_eq(after.map(func(r: Array) -> Array: return r.slice(0, 7)), before.map(func(r: Array) -> Array: return r.slice(0, 7)), "scores kept")
	assert_almost_eq(now.runner.time_left(), clock, 0.75, "the clock stood still")
	for p: NetRoom.Phone in left:
		assert_eq(server_fighter(p).team, teams[p.copy().my_id], "teams kept")
	# And it is a real match again.
	room.run(3.0)
	assert_lt(now.runner.time_left(), clock - 2.0, "the clock runs")
	var truth := NetTest.table(now.runner.scores)
	for p: NetRoom.Phone in left:
		p.brain = Callable()
	room.run(3.0)
	truth = NetTest.table(now.runner.scores)
	for p: NetRoom.Phone in left:
		assert_eq(NetTest.table(p.copy().scores), truth)
		if server_fighter(p).alive:
			assert_lt(p.me().toy.position.distance_to(server_fighter(p).toy.position), 25.0)


func test_us31_2_the_host_leaves_from_the_menu() -> void:
	_host_goes(6, func(p: NetRoom.Phone) -> void: p.session.leave(), 2.0)


func test_us31_2_the_hosts_phone_dies() -> void:
	_host_goes(6, func(p: NetRoom.Phone) -> void: room.kill(p), 5.0)


func test_us31_2_the_next_in_line_is_gone_too() -> void:
	play(5, 0.02, 0.02)
	room.run(3.0)
	room.kill(room.phones[0])
	room.kill(room.phones[1])
	var left := room.phones.slice(2)
	assert_true(room.run_until(func() -> bool: return left.all(func(p: NetRoom.Phone) -> bool: return p.moves.size() == 1 and p.session.client.is_live()), 5.0), "within 5 s all the same")
	assert_not_null(room.phones[2].session.server)


func test_us31_2_nobody_is_left_behind_on_a_terrible_network() -> void:
	for round_nr in 6:
		room = NetRoom.new(self, rules, 0.05, 0.2, 0.03)
		room._seed = 100 * round_nr
		room.gather(5)
		room.start()
		room.run(1.5)
		if round_nr % 2 == 0:
			room.phones[0].session.leave()
		else:
			room.kill(room.phones[0])
		var left := room.phones.slice(1)
		assert_true(room.run_until(func() -> bool: return left.all(func(p: NetRoom.Phone) -> bool: return p.moves.size() == 1 and p.session.client.is_live()), 6.0), "round %d: all play on" % round_nr)
		room.run(0.5)
		assert_eq(left.filter(func(p: NetRoom.Phone) -> bool: return p.session.server != null).size(), 1, "one host")
		assert_eq(room.server().seats.filter(func(s: LanSeat) -> bool: return s.link != null).size(), 4, "with everyone in it")
		room.done()
	room = null


func test_us31_3_a_slow_phone_keeps_its_toy() -> void:
	play(4, 0.02)
	room.run(2.0)
	var slow := room.phones[3]
	var id: int = slow.copy().my_id
	var link_on := slow.session.dial
	slow.session.dial = func(_a: String, _n: int) -> NetLink: return room.dial("nowhere", 1, slow)
	room.kill(room.phones[0])
	room.run(NetProtocol.HOST_SILENCE + NetProtocol.TAKEOVER_WAIT + 0.4)
	assert_eq(room.server().phase, LanServer.Phase.PLAYING, "the others play on")
	assert_not_null(room.server().sim.combat.fighter(id), "its toy waits in the match")
	slow.session.dial = link_on
	slow.session._told_alive({"address": "test", "port": room.server().port.port})
	assert_true(room.run_until(func() -> bool: return slow.session.client.is_live(), 2.0))
	assert_eq(slow.copy().my_id, id, "and it is the same toy")


func test_nobody_leaves_a_host_that_is_only_slow() -> void:
	for round_nr in 6:
		room = NetRoom.new(self, rules, 0.08, 0.2, 0.03)
		room._seed = 50 * round_nr
		room.gather(4)
		room.run(10.0)
		assert_true(room.phones.all(func(p: NetRoom.Phone) -> bool: return p.moves.is_empty()), "a bad line in the lobby is not a dead host")
		room.done()
	room = NetRoom.new(self, rules, 0.03)
	room.gather(3)
	room.server().start_countdown()
	room.run_until(func() -> bool: return room.server().phase == LanServer.Phase.LOADING, 3.0)
	room.phones[0].frozen = true
	room.run(5.0)
	room.phones[0].frozen = false
	assert_true(room.run_until(func() -> bool: return room.phones.all(func(p: NetRoom.Phone) -> bool: return p.session.client.is_live()), 3.0), "5 s to load a map is fine")
	assert_true(room.phones.all(func(p: NetRoom.Phone) -> bool: return p.moves.is_empty()))


func test_a_phone_whose_line_stalls_stays_in_the_match() -> void:
	# A phone's Wi-Fi goes deaf for a second or two while it looks for other networks.
	play(4, 0.03)
	room.run(2.0)
	for round_nr in 3:
		var p := room.phones[1 + round_nr]
		for l: LocalLink in p.links:
			l.cut = true
		room.run(2.2)
		for l: LocalLink in p.links:
			l.cut = false
		room.run(2.0)
	assert_true(room.phones.all(func(p: NetRoom.Phone) -> bool: return p.moves.is_empty() and p.session.client.is_live()), "nobody left")


func test_a_phone_that_took_over_an_empty_match_goes_back() -> void:
	play(4, 0.03)
	room.run(2.0)
	var lost := room.phones[3]
	var name_before: String = lost.session.client.me().name
	var line := lost.session.dial
	for l: LocalLink in lost.links:
		l.cut = true
	lost.session.dial = func(_a: String, _n: int) -> NetLink: return room.dial("nowhere", 1, lost)
	assert_true(room.run_until(func() -> bool: return lost.session.mode == LanSession.Mode.HOSTING, 12.0), "cut off, it carries on alone")
	room.run(3.0)
	assert_eq(lost.session.mode, LanSession.Mode.HOSTING, "and keeps playing while nobody answers")
	lost.session.dial = line
	assert_true(room.run_until(func() -> bool: return lost.session.mode == LanSession.Mode.JOINED and lost.session.client.is_live(), 5.0), "back with the others once the line is")
	assert_eq(lost.session.client.me().name, name_before)
	assert_eq(room.server().seats.filter(func(s: LanSeat) -> bool: return s.link != null).size(), 4, "in its own seat")
	assert_eq(room.phones.filter(func(p: NetRoom.Phone) -> bool: return p.session.server != null).size(), 1, "one host")


func test_us31_2_a_better_connection_goes_first() -> void:
	room = NetRoom.new(self, rules)
	room.gather(4)
	room.server().seats[1].ping = 190.0
	room.server().seats[2].ping = 70.0
	room.server().seats[3].ping = 20.0
	var pids := room.server().succession()
	assert_eq(pids, [room.server().seats[3].pid, room.server().seats[2].pid, room.server().seats[1].pid])


func test_us31_2_a_phone_nobody_can_reach_goes_last() -> void:
	room = NetRoom.new(self, rules)
	room.gather(4)
	var hidden := room.server().seats[1]
	hidden.reachable = false
	hidden.probe = null
	hidden.standby_port = 9
	room.run(4.0)
	assert_true(room.server().seats[2].reachable, "the host called the others")
	assert_eq(room.server().succession(), [room.server().seats[2].pid, room.server().seats[3].pid, hidden.pid])


func test_us31_5_nobody_can_take_over() -> void:
	play(3)
	room.run(3.0)
	for s in room.server().seats:
		s.standby_port = 0
	room.run(1.0)
	room.kill(room.phones[0])
	room.run(4.0)
	for p: NetRoom.Phone in room.phones.slice(1):
		assert_eq(p.ended.size(), 1, "the match ends with the results so far")
		assert_eq(p.ended[0].reason, MatchRules.End.NO_HOST)
		assert_eq(p.ended[0].rows.size(), 3)
		assert_eq(p.closed, ["The host left and nobody could take over."])


func test_us31_6_the_lobby_moves_the_same_way() -> void:
	room = NetRoom.new(self, rules, 0.03, 0.03)
	var cfg := room.config()
	cfg.length = 240.0
	room.gather(4, cfg)
	room.phones[3].session.client.command("team", {"team": 1})
	room.run(1.0)
	room.phones[0].session.leave()
	assert_true(room.run_until(func() -> bool: return room.phones.slice(1).all(func(p: NetRoom.Phone) -> bool: return p.moves.size() == 1), 5.0))
	room.run(1.0)
	var seen := room.phones[2].session.client
	assert_eq(seen.phase(), LanServer.Phase.LOBBY)
	assert_eq(seen.match_config().length, 240.0, "the rules")
	assert_eq(seen.player(room.phones[3].session.client.pid).team, 1, "the teams")
	assert_eq(seen.lobby.players.size(), 3)
	assert_true(room.phones[1].session.client.i_am_host())
	room.phones[1].session.client.command("start")
	assert_true(room.run_until(func() -> bool: return room.phones.slice(1).all(func(p: NetRoom.Phone) -> bool: return p.session.client.is_live()), 5.0), "and it can start a match")


func test_us31_results_survive_the_host_leaving() -> void:
	rules.match_length_min = 2.0
	room = NetRoom.new(self, rules, 0.02)
	var cfg := room.config()
	cfg.length = 2.0
	room.gather(3, cfg)
	room.start()
	room.run(3.0)
	room.phones[0].session.leave()
	assert_true(room.run_until(func() -> bool: return room.phones.slice(1).all(func(p: NetRoom.Phone) -> bool: return p.moves.size() == 1), 5.0))
	room.phones[1].session.client.command("rematch")
	assert_true(room.run_until(func() -> bool: return room.phones.slice(1).all(func(p: NetRoom.Phone) -> bool: return p.session.client.is_live()), 5.0), "the new host can start the rematch")


func test_us31_a_host_that_slept_comes_back_as_a_player() -> void:
	play(4, 0.02)
	room.run(3.0)
	var old := room.phones[0]
	old.frozen = true
	room.run(4.0)
	assert_not_null(room.phones[1].session.server, "the match moved on")
	old.frozen = false
	old.session._lose_host({"lobby": old.session.server.lobby()})
	assert_true(room.run_until(func() -> bool: return old.session.mode == LanSession.Mode.JOINED and old.session.client.is_live(), 4.0), "back in, no longer hosting")
	assert_eq(room.server().seats.size(), 4)


func test_us32_a_player_who_drops_gets_team_and_score_back() -> void:
	play(4, 0.02)
	room.run(3.0)
	var p := room.phones[3]
	var there := server_fighter(p)
	var team := there.team
	var foe := server_fighter(room.phones[0])
	foe.protect_left = 0.0
	room.server().sim.combat.hurt(foe, 1000.0, there.id(), &"pistol", CombatSim.Hurt.BULLET)
	room.run(0.5)
	for l: LocalLink in p.links:
		l.cut = true
	room.run(1.5)
	p.session._stop("dropped")
	room.run(NetProtocol.PLAYER_SILENCE + 0.5)
	assert_eq(room.server().seats.size(), 3, "out of play")
	p.session.join("test", room.server().port.port)
	assert_true(room.run_until(func() -> bool: return p.session.client.is_live(), 4.0))
	assert_eq(server_fighter(p).team, team)
	assert_eq(room.server().runner.scores.row(p.copy().my_id).kills, 1)
	assert_eq(p.copy().scores.row(p.copy().my_id).kills, 1, "on its own screen too")
