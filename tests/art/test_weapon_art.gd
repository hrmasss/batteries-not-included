extends CombatTest
## Guns, throwables, pickups and effects as drawn by art/weapons (US-11.1, US-11.5, US-16.6).

const GUNS: Array[StringName] = [&"pistol", &"uzi", &"smg", &"assault_rifle", &"pump_shotgun", &"sniper_rifle", &"rocket_launcher"]


func _inside(d: Dictionary, key: String) -> bool:
	return Rect2(Vector2.ZERO, ArtLibrary._point(d, "size")).has_point(ArtLibrary._point(d, key))


## Alpha of a piece on the sheet at a point given in author px.
func _alpha(piece: StringName, at: Vector2) -> float:
	var a := ArtLibrary.actors()
	var img := a.texture.get_image()
	if img.is_compressed():
		img.decompress()
	var r: Rect2 = a.regions[piece]
	var p := Vector2i(r.position + at * r.size / a.size_of(piece))
	return img.get_pixelv(p).a


func test_us11_1_every_launch_weapon_has_its_points() -> void:
	for id in GUNS:
		var w := ArtLibrary.weapon(id)
		assert_false(w.is_empty(), "art for %s" % id)
		for key: String in ["grip", "muzzle", "shell"]:
			assert_true(w.has(key) and _inside(w, key), "%s %s is on the picture" % [id, key])
		assert_gt(ArtLibrary.weapon_muzzle(w).x, ArtLibrary.weapon_grip(w).x, "%s points right" % id)
		if int(w.hands) == 2:
			assert_true(w.has("support") and _inside(w, "support"), "%s has a place for the other hand" % id)
	for id: String in ["frag_grenade", "gas_grenade", "proximity_grenade", "emp_grenade", "rocket"]:
		assert_true(ArtLibrary.weapons().has(id), id)


func test_us11_5_hands_close_on_the_gun_not_on_air() -> void:
	for id in GUNS:
		var w := ArtLibrary.weapon(id)
		var piece := ArtLibrary.weapon_piece(id)
		assert_gt(_alpha(piece, ArtLibrary.weapon_grip(w)), 0.9, "%s grip" % id)
		if int(w.hands) == 2:
			assert_gt(_alpha(piece, ArtLibrary.weapon_support(w)), 0.9, "%s fore grip" % id)


func test_us11_5_the_long_guns_are_long_and_the_uzi_is_tiny() -> void:
	var len := {}
	for id in GUNS:
		len[id] = ArtLibrary._point(ArtLibrary.weapon(id), "size").x
	for id in GUNS:
		if id != &"sniper_rifle":
			assert_gt(len[&"sniper_rifle"], len[id], "sniper longer than %s" % id)
		if id != &"uzi":
			assert_lt(len[&"uzi"], len[id], "uzi shorter than %s" % id)


func test_us16_6_every_pickup_has_a_picture_standing_on_its_origin() -> void:
	for id: String in ["health_pack", "battery_pack", "ammo"]:
		var d: Dictionary = ArtLibrary.pickups().get(id, {})
		assert_false(d.is_empty(), id)
		assert_true(_inside(d, "origin"), "%s origin" % id)
		assert_eq(ArtLibrary.actors().size_of(StringName("pickups/" + id)), ArtLibrary._point(d, "size"), "%s keeps its size" % id)


func test_each_gun_flashes_its_own_way_at_the_muzzle() -> void:
	var field := FxField.new()
	add_child_autofree(field)
	var at := Transform2D(0.0, Vector2(100, 50))
	for id in GUNS:
		field.particles.clear()
		field.muzzle_flash(at, 1.0, id)
		var kind: String = ArtLibrary.weapon(id).flash
		assert_true(ArtLibrary.fx().has(kind), "%s: %s is an effect" % [id, kind])
		var first := field.particles[0]
		assert_eq(first.piece, ArtLibrary.fx_piece(kind), "%s" % id)
		assert_almost_eq(first.xf * field._origin(first.piece), Vector2(100, 50), Vector2(0.01, 0.01), "%s flash starts at the muzzle" % id)
		assert_true(field.particles.any(func(p: FxField.P) -> bool: return p.additive), "%s adds light" % id)


func test_spent_cases_leave_from_the_gun_facing_either_way() -> void:
	var field := FxField.new()
	add_child_autofree(field)
	for side: float in [1.0, -1.0]:
		field.particles.clear()
		var x := Vector2(side, 0)
		field.muzzle_flash(Transform2D(x, Vector2(-x.y, x.x), Vector2.ZERO), 1.0, &"assault_rifle")
		var cases := field.particles.filter(func(p: FxField.P) -> bool: return p.piece == ArtLibrary.fx_piece("shell"))
		assert_eq(cases.size(), 1)
		var c: Vector2 = cases[0].xf * field._origin(cases[0].piece)
		assert_lt(c.x * side, 0.0, "behind the muzzle")
		assert_lt(c.y, 0.0, "above the barrel")
		assert_lt(cases[0].vel.y, 0.0, "thrown up")


func test_a_blast_and_a_hit_use_light_on_top() -> void:
	var field := FxField.new()
	add_child_autofree(field)
	field.blast(Vector2.ZERO, 125.0)
	field.hit_flash(Vector2.ZERO, true)
	field.sparks(Vector2.ZERO, Vector2.UP)
	for p in field.particles:
		assert_true(field.atlas.has(p.piece), "%s is on the sheet" % p.piece)
	assert_true(field.particles.any(func(p: FxField.P) -> bool: return p.additive))
	for i in 200:
		field.step(1.0 / 60.0)
	assert_eq(field.particles.size(), 0, "nothing stays")


func test_us16_6_a_grenade_on_the_floor_shows_its_own_kind() -> void:
	assert_eq(CombatView._grenade_art(&"frag"), &"frag_grenade")
	assert_eq(CombatView._grenade_art(&"emp"), &"emp_grenade")
	assert_eq(CombatView._grenade_art(&"smg"), &"smg", "a gun is itself")


func test_the_flash_rides_with_a_moving_shooter() -> void:
	var field := FxField.new()
	add_child_autofree(field)
	field.muzzle_flash(Transform2D.IDENTITY, 1.0, &"pistol", Vector2(0, 200))
	var flash := field.particles[0]
	var from := flash.xf.origin
	field._process(0.03)
	assert_almost_eq(flash.xf.origin - from, Vector2(0, 6), Vector2(0.05, 0.05), "200 u/s for 0.03 s")
