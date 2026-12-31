extends NetTest
## US-07.5: two phones reach for one gun; the match server gives it to the first it hears, and
## the other phone says somebody took it.


func test_us07_5_the_first_heard_gets_it_and_the_other_is_told() -> void:
	play(2, 0.06)
	room.run(2.5)
	var a := room.phones[0]
	var b := room.phones[1]
	var combat := room.server().sim.combat
	var told := {}
	var sources := {}
	for p in [a, b]:
		sources[p] = SimHudSource.new(p.copy().sim, p.copy().my_id)
	var gun := WeaponItem.fresh(rules.weapons.get_def(&"sniper_rifle"))
	var at := server_fighter(a).toy.position
	server_fighter(b).toy.position = at + Vector2(12, 0)
	combat.items.clear()
	combat._drop(gun, at + Vector2(6, 0), Vector2.ZERO)
	room.run(0.5)
	var uid: int = combat.items[0].uid
	assert_eq(a.me().offer, uid, "both see it")
	assert_eq(b.me().offer, uid)
	var press := InputIntent.idle()
	press.set_button(InputIntent.Act.PICK_UP, true)
	for p in [a, b]:
		p.intent = press
		sources[p].reach_for(p.me().offer)
	var state := HudState.new()
	for k in 45:
		room.step()
		for p in [a, b]:
			sources[p].read(state, NetRoom.STEP)
			if state.missed_pickup > 0.0:
				told[p] = true
	var with := [a, b].filter(func(p: NetRoom.Phone) -> bool: return server_fighter(p).weapons.any(func(w: WeaponItem) -> bool: return w.id() == &"sniper_rifle"))
	assert_eq(with.size(), 1, "one of them has it")
	assert_eq(told.size(), 1, "one of them is told")
	assert_false(told.has(with[0]), "the one without it")
