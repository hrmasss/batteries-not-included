extends NetTest
## US-34: only the match server decides, and it judges a shot by what the shooter saw.
## US-06 and US-44 hold over the network.


## Fires a no-spread rifle at a toy flying up and down, aimed at where the shooter's own
## screen shows it. Returns the share of shots that hit.
func _shoot_at_mover(lag_limit: float) -> float:
	rules.lag_limit = lag_limit
	rules.respawn_wait = 0.1
	play(2, 0.075, 0.05, 0.01)
	var a := room.phones[0]
	var b := room.phones[1]
	room.run(2.5)
	var target := server_fighter(a)
	var shooter := server_fighter(b)
	shooter.weapons = [WeaponItem.fresh(rules.weapons.get_def(&"sniper_rifle"))]
	shooter.held = 0
	var hits := [0]
	var shots := [0]
	room.server().sim.combat.event.connect(func(e: Dictionary) -> void:
		if e.type == &"shot" and e.toy == shooter.id():
			shots[0] += 1
		if (e.type == &"hit" or e.type == &"blocked") and e.attacker == shooter.id():
			hits[0] += 1)
	var lags := []
	room.server().sim.combat.event.connect(func(e: Dictionary) -> void:
		if e.type == &"shot":
			lags.append(roundi(shooter.view_lag)))
	var y := 0.0
	var way := 1.0
	for k in 60 * 12:
		# Straight up and down at 320 u/s in the open, 250 u away.
		y += way * 320.0 / 60.0
		if absf(y) > 110.0:
			way = -way
		target.toy.position = Vector2(1500, 300 + y)
		target.toy.velocity = Vector2(0, way * 320.0)
		target.toy.health = rules.max_health
		shooter.toy.position = Vector2(1250, 300)
		shooter.toy.velocity = Vector2.ZERO
		shooter.weapons[0].mag = 3
		var seen := b.copy().combat.fighter(target.id())
		# The shooter is pinned in the air by the server alone, so aim from where it is held.
		var line := seen.toy.position + Vector2(0, -2) - shooter.toy.position
		b.intent = InputIntent.make(Vector2.ZERO, false, Vector2(line.x, -line.y).normalized())
		b.intent.fire = k % 60 > 30 and absf(y) < 70.0
		room.step()
	gut.p("judged %s ticks back, %d of %d hit" % [lags, hits[0], shots[0]])
	assert_gt(shots[0], 6, "shots were fired")
	return hits[0] / float(maxi(shots[0], 1))


func test_us34_2_shots_land_where_the_shooter_saw_the_target() -> void:
	var share := _shoot_at_mover(0.2)
	assert_gt(share, 0.85, "aimed at the screen, it hits")


func test_us34_2_without_rewind_the_same_shots_miss() -> void:
	var share := _shoot_at_mover(0.0)
	assert_lt(share, 0.35, "the test above proves the rewind, not luck")


func test_us34_1_phones_agree_with_the_server_after_a_fight() -> void:
	play(4, 0.04, 0.05, 0.01)
	for i in 4:
		room.phones[i].brain = _brawler
	room.run(25.0)
	for p in room.phones:
		p.brain = Callable()
	room.run(1.5)
	var truth := NetTest.table(room.server().runner.scores)
	var fights := 0
	for r: Array in truth:
		fights += int(r[7])
	assert_gt(fights, 50, "there was a fight")
	for p in room.phones:
		assert_eq(NetTest.table(p.copy().scores), truth, "%s has the server's scores" % p.session.client.me().name)
		var mine := server_fighter(p)
		assert_almost_eq(p.me().toy.health, mine.toy.health, 2.5, "health")
		assert_eq(p.me().alive, mine.alive, "alive")
		if mine.alive and mine.main_weapon() != null:
			assert_eq(p.me().main_weapon().mag, mine.main_weapon().mag, "rounds")
		var items := room.server().sim.combat.items.map(func(i: CombatSim.FloorItem) -> int: return i.uid)
		assert_eq(p.copy().combat.items.map(func(i: CombatSim.FloorItem) -> int: return i.uid), items, "items on the floor")


## Flies at the nearest other toy and shoots at it.
func _brawler(p: NetRoom.Phone) -> InputIntent:
	var me := p.me()
	var best: Fighter = null
	for f in p.copy().combat.fighters:
		if f != me and f.alive and not me.is_teammate(f) and (best == null or f.toy.position.distance_to(me.toy.position) < best.toy.position.distance_to(me.toy.position)):
			best = f
	if best == null:
		return InputIntent.idle()
	var d := best.toy.position - me.toy.position
	var aim := Vector2(d.x, -d.y).normalized()
	var i := InputIntent.make(Vector2(aim.x, maxf(aim.y, 0.55)).limit_length(1.0), true, aim)
	i.fire = d.length() < 420.0
	i.set_button(InputIntent.Act.GRENADE, p.copy().seq % 300 < 6)
	return i


func test_us34_1_a_phone_cannot_hurt_or_feed_itself() -> void:
	play(2, 0.02, 0.0)
	room.run(2.5)
	var b := room.phones[1]
	var a_there := server_fighter(room.phones[0])
	var health := a_there.toy.health
	# A cheat writes what it likes on its own copy.
	b.me().toy.health = 1000.0
	b.copy().combat.fighter(a_there.id()).toy.health = 0.0
	b.copy()._ghost.weapons[0].mag = 9999
	b.copy()._ghost.toy.position += Vector2(700, -100)
	b.copy().scores.row(b.me().id()).kills = 50
	room.run(2.5)
	assert_eq(a_there.toy.health, health, "nobody was hurt")
	assert_lte(b.me().toy.health, rules.max_health, "its health is the server's again")
	assert_lte(b.me().main_weapon().mag, b.me().main_weapon().def.mag, "its rounds too")
	assert_lt(b.me().toy.position.distance_to(server_fighter(b).toy.position), 30.0, "and its place")
	assert_eq(b.copy().scores.row(b.me().id()).kills, 0, "and its score")


func test_us34_4_faster_than_the_clock_gains_nothing_and_is_logged() -> void:
	play(2, 0.02, 0.0)
	room.run(2.0)
	var b := room.phones[1]
	var there := server_fighter(b)
	b.intent = InputIntent.make(Vector2(1, 0))
	var from := there.toy.position.x
	for k in 180:
		room.step()
		# Three ticks of moves for every tick of time.
		b.copy().tick(b.intent)
		b.copy().tick(b.intent)
	assert_lt(there.toy.position.x - from, rules.walk_speed * 3.0 * 1.1, "no further than the clock allows")
	assert_true(Array(room.server().log_lines).any(func(l: String) -> bool: return l.contains("faster than the game's clock")), "and the log says so")
	assert_true(Array(room.phones[0].session.client.log_lines).any(func(l: String) -> bool: return l.contains("faster")), "on every phone")


func test_us34_4_garbage_is_ignored_and_logged() -> void:
	play(2)
	var link := room.phones[1].session.client.link
	link.send(PackedByteArray([NetProtocol.Msg.INPUT, 1, 2, 3]))
	link.send(PackedByteArray([250, 1, 2, 3]))
	link.send(PackedByteArray([NetProtocol.Msg.COMMAND]) + var_to_bytes("kick"))
	link.send(NetProtocol.pack(NetProtocol.Msg.COMMAND, {"do": "kick", "pid": 1}))
	link.send(NetProtocol.pack(NetProtocol.Msg.COMMAND, {"do": "config", "config": {"batteries_included": true}}))
	room.run(0.5)
	assert_eq(room.server().seats.size(), 2, "nobody was kicked")
	assert_false(room.server().config.batteries_included, "the rules did not change")
	assert_gt(room.server().log_lines.size(), 2, "all logged")


func test_us44_1_joiners_get_the_hosts_ruleset() -> void:
	rules.walk_speed = 333.0
	rules.name = "Fast feet"
	room = NetRoom.new(self, rules)
	var h := room.phone("Host")
	h.session.host(room.config())
	var j := room.phone("Joiner", TestWorld.rules())
	room.run(0.1)
	j.session.join("test", h.session.server.port.port)
	room.run(0.5)
	assert_eq(j.session.client.lobby.rules, "Fast feet", "the lobby names it (US-44.2)")
	assert_false(j.session.client.lobby.standard, "and says it is not the standard one")
	room.start()
	assert_eq(j.copy().ruleset.walk_speed, 333.0, "and runs on it (US-19.4, NF-10)")
	assert_eq(j.copy().ruleset.to_dict(), room.server().sim.rules.to_dict(), "all of it (US-44.3)")


func test_us19_batteries_included_reaches_every_phone() -> void:
	rules.lobby_countdown = 0.2
	room = NetRoom.new(self, rules)
	var cfg := room.config()
	cfg.batteries_included = true
	room.gather(2, cfg)
	assert_true(room.phones[1].session.client.match_config().batteries_included, "shown in the lobby (US-19.3)")
	room.start()
	assert_true(room.phones[1].copy().ruleset.batteries_included)
	room.phones[1].intent = InputIntent.make(Vector2(0, 1))
	room.run(4.0)
	assert_eq(room.phones[1].me().toy.battery, room.phones[1].me().toy.battery_max, "the battery stays full in flight")


func test_us34_5_a_host_that_cheats_shows_in_everyones_log() -> void:
	play(3, 0.03, 0.05)
	room.run(3.0)
	var said := func(p: NetRoom.Phone, what: String) -> bool:
		return Array(p.session.client.log_lines).any(func(l: String) -> bool: return l.contains(what))
	for p in room.phones:
		p.brain = _brawler
	room.run(8.0)
	assert_eq(Array(room.phones[1].session.client.log_lines).filter(func(l: String) -> bool: return l.contains("who hosts")), [], "an honest host is left alone")
	# The host's app moves its own toy as no toy can move.
	var toy := server_fighter(room.phones[0]).toy
	for k in 240:
		toy.position.x = 100.0 + pingpong(k * 80.0, 2300.0)
		room.step()
	for p in room.phones.slice(1):
		assert_true(said.call(p, "who hosts, moved faster"), "speed")


func test_us34_5_a_host_firing_too_fast_is_seen() -> void:
	var said: Array = []
	var w := HostWatch.new(rules, func(line: String) -> void: said.append(line))
	w.watch(1, "Ann")
	var gap := ceili(rules.weapons.get_def(&"pistol").interval * SimClock.TICK_RATE)
	for k in 30:
		w.on_event({"type": &"shot", "toy": 1, "weapon": &"pistol", "off_hand": false, "tick": 100 + k * gap})
	assert_eq(said, [], "as fast as the pistol goes is fine")
	for k in 60:
		w.on_event({"type": &"shot", "toy": 1, "weapon": &"pistol", "off_hand": false, "tick": 9000 + k})
	assert_eq(said, ["Ann, who hosts, fired faster than the weapon allows"], "said once")


func test_t94_a_player_who_left_the_controls_is_warned_then_leaves() -> void:
	rules.idle_warn = 3.0
	rules.idle_remove = 5.0
	play(4)
	for p in room.phones.slice(0, 3):
		p.brain = _brawler
	room.run(3.6)
	var away := room.phones[3]
	assert_true(Array(away.session.client.log_lines).any(func(l: String) -> bool: return l.contains("Still there?")), "warned")
	assert_eq(away.closed, [])
	room.run(2.0)
	assert_eq(away.closed.size(), 1, "gone")
	assert_eq(room.server().seats.size(), 3, "the others play on")
