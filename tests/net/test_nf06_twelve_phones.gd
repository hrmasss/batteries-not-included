extends NetTest
## NF-6: twelve phones at 150 ms and 5% loss, and what it costs the hotspot.


func test_nf6_twelve_phones_do_not_drift_apart() -> void:
	play(12, 0.075, 0.05, 0.015)
	for p in room.phones:
		p.brain = _roam
	var sent := func() -> int:
		var n := 0
		for s in room.server().seats:
			if not s.host:
				n += (s.link as LocalLink).bytes_sent
		return n
	var packets := func() -> int:
		var n := 0
		for s in room.server().seats:
			if not s.host:
				n += (s.link as LocalLink).packets_sent
		return n
	var b0: int = sent.call()
	var p0: int = packets.call()
	room.run(20.0)
	var rate: float = (sent.call() - b0) / 20.0
	gut.p("host sends %.0f kB/s in %.0f packets/s to 11 phones" % [rate / 1000.0, (packets.call() - p0) / 20.0])
	assert_lt(rate, 500000.0, "well inside what one hotspot carries")
	for p in room.phones:
		p.brain = Callable()
	room.run(4.0)
	var truth := NetTest.table(room.server().runner.scores)
	for p in room.phones:
		assert_eq(NetTest.table(p.copy().scores), truth, "scores")
		for f in room.server().sim.combat.fighters:
			var here := p.copy().combat.fighter(f.id())
			assert_eq(here.alive, f.alive, "who is alive")
			if not f.alive:
				continue
			if f.id() == p.copy().my_id:
				if f.toy.velocity.length() < 5.0:
					assert_lt(here.toy.position.distance_to(f.toy.position), 3.0, "its own place")
			else:
				# The others are drawn where they were a moment ago, so compare with then.
				assert_lt(here.toy.position.distance_to(_then(f, p.copy().view_tick)), 12.0, "and where")


## Where the match server had a toy at a tick in the near past.
func _then(f: Fighter, tick: float) -> Vector2:
	var c := room.server().sim.combat
	return c._seen(f, c.sim.tick + 1 - tick)[0]


func _roam(p: NetRoom.Phone) -> InputIntent:
	var k: int = p.copy().seq + p.copy().my_id * 37
	var a := k / 70 * 2.4
	var i := InputIntent.make(Vector2(cos(a), 0.55 + 0.4 * sin(a * 1.7)).limit_length(1.0), true, Vector2.from_angle(a))
	i.fire = k % 90 < 45
	i.set_button(InputIntent.Act.GRENADE, k % 500 < 6)
	return i
