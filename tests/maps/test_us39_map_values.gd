extends CombatTest
## US-39.2: a map's own battery size and gravity for loose items hold on that map.


func _drop_time(factor: float) -> float:
	var m := TestWorld.map(4000.0, [])
	m.item_gravity = factor
	make([], Callable(), m)
	combat._drop(WeaponItem.fresh(weapon(&"uzi")), Vector2(400, FLOOR - 200.0), Vector2.ZERO)
	var n := 0
	while not combat.items[0].resting and n < 600:
		step()
		n += 1
	return n * TICK


func test_us39_2_a_map_sets_the_gravity_of_loose_items() -> void:
	assert_almost_eq(_drop_time(0.25) / _drop_time(1.0), 2.0, 0.15, "a quarter of the pull, twice the time")


func test_us39_2_a_map_sets_the_battery_size() -> void:
	var m := TestWorld.map(4000.0, [])
	m.battery_full = 40.0
	make([], Callable(), m)
	var f := add(400.0)
	assert_eq(f.toy.battery_max, 40.0)
	assert_eq(f.toy.battery, 40.0)
