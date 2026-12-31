extends CombatTest
## The art in the game: the six toys, weapons at the grip, thrust, lean, faces, team marks,
## the pop, and the bedroom map built from the kit. Criteria checked by review are proved by
## the screenshots; these tests hold the parts code can check.

const PX := 1.0 / ArtAtlas.AUTHOR_PX_PER_U


func _fighter(weapon_ids: Array = [&"assault_rifle"], aim: Vector2 = Vector2.RIGHT) -> Fighter:
	make()
	var f := add(400.0, 1)
	f.weapons.clear()
	for id: StringName in weapon_ids:
		f.weapons.append(WeaponItem.fresh(rules.weapons.get_def(id)))
	f.held = 0
	f.aim = aim.normalized()
	return f


func _settle(anim: ToyAnimator, f: Fighter, frames: int = 40) -> ToyAnimator.Frame:
	var fr: ToyAnimator.Frame
	for i in frames:
		fr = anim.update(f.toy, f, f.toy.velocity, 1.0 / 60.0)
	return fr


## The matrix that places a gun's grip, u.
func _gun_xf(fr: ToyAnimator.Frame, weapon_id: StringName) -> Transform2D:
	for i in fr.pieces.size():
		if fr.pieces[i].name == ArtLibrary.weapon_piece(weapon_id):
			return fr.xfs[i]
	fail_test("%s is not drawn" % weapon_id)
	return Transform2D.IDENTITY


func test_atlas_holds_every_piece_the_game_draws() -> void:
	var a := ArtLibrary.actors()
	for t in ToyCast.toys():
		var rig := ToyRig.of(t)
		assert_eq(rig.atlas, a, "%s is on the shared sheet" % t)
		for p in rig.parts:
			assert_true(a.has(p.piece.name), "%s %s" % [t, p.name])
		for bit: StringName in rig.bits.values():
			assert_true(a.has(bit), "pop piece %s" % bit)
	for id: String in ArtLibrary.weapons():
		ToyRig.gun(StringName(id))
	for id: String in ArtLibrary.weapons():
		assert_true(a.has(ArtLibrary.weapon_piece(StringName(id))), "weapon %s" % id)
	for id: String in ArtLibrary.fx():
		assert_true(a.has(ArtLibrary.fx_piece(id)), "effect %s" % id)
	for id: String in ArtLibrary.pickups():
		assert_true(a.has(StringName("pickups/" + id)), "pickup %s" % id)
	var size := a.texture.get_size()
	assert_lte(maxf(size.x, size.y), 4096.0, "fits a phone's texture limit")
	for back in [false, true]:
		var k := ArtLibrary.bedroom(back)
		assert_lte(maxf(k.texture.get_size().x, k.texture.get_size().y), 4096.0, "bedroom sheet fits")
	gut.p("actors %s in %d ms, bedroom %s in %d ms" % [size, a.build_ms, ArtLibrary.bedroom(false).texture.get_size(), ArtLibrary.bedroom(false).build_ms])


func test_us11_5_every_weapon_in_the_table_has_art() -> void:
	make()
	for id in rules.weapons.ids():
		assert_false(ArtLibrary.weapon(id).is_empty(), "art for %s" % id)


func test_us11_5_both_hands_hold_the_gun_at_every_aim() -> void:
	for toy in ToyCast.toys():
		for deg in [-85, -45, 0, 30, 70]:
			for side in [1.0, -1.0]:
				var aim := Vector2.from_angle(deg_to_rad(deg))
				aim.x *= side
				for id: StringName in [&"assault_rifle", &"pistol"]:
					var f := _fighter([id], aim)
					var anim := ToyAnimator.new(ToyRig.of(toy), rules)
					var fr := _settle(anim, f)
					var gun := _gun_xf(fr, id)
					var what := "%s, %s, aim %d side %d" % [toy, id, deg, side]
					assert_eq(fr.fists.size(), 2, "both hands on it: " + what)
					assert_lt(fr.fists[0].distance_to(gun.origin), 1.5, "near fist on the grip: " + what)
					# The far fist is somewhere along the gun, in the gun's own frame (author px).
					var at := gun.affine_inverse() * fr.fists[1]
					assert_true(ToyRig.gun(id).rect.grow(14.0).has_point(at), "far fist on the gun: %s at %s" % [what, at])
					sim.free()


func test_us11_5_the_support_hand_takes_the_fore_grip() -> void:
	var f := _fighter([&"assault_rifle"])
	var fr := _settle(ToyAnimator.new(ToyRig.of(&"soldier"), rules), f)
	var w := ArtLibrary.weapon(&"assault_rifle")
	var support := _gun_xf(fr, &"assault_rifle") * (ArtLibrary.weapon_support(w) - ArtLibrary.weapon_grip(w))
	assert_lt(fr.fists[1].distance_to(support), 3.0, "far fist on or just behind the fore grip")


func test_us11_5_muzzle_points_along_the_aim() -> void:
	for a in [Vector2(1, 0), Vector2(1, -1), Vector2(-1, 0.4), Vector2(-0.3, -1)]:
		var f := _fighter([&"pistol"], a)
		var anim := ToyAnimator.new(ToyRig.of(&"soldier"), rules)
		var fr := _settle(anim, f)
		assert_eq(fr.muzzles.size(), 1)
		assert_almost_eq(fr.muzzles[0].x.normalized().dot(a.normalized()), 1.0, 0.01, "barrel along %s" % a)


func test_us11_5_dual_guns_and_a_handless_float() -> void:
	var f := _fighter([&"pistol", &"uzi"])
	assert_true(f.is_dual())
	var anim := ToyAnimator.new(ToyRig.of(&"soldier"), rules)
	var fr := _settle(anim, f)
	assert_eq(fr.muzzles.size(), 2, "both guns drawn")
	assert_lt(fr.fists[1].distance_to(_gun_xf(fr, &"uzi").origin), 1.5, "off hand holds the second gun")
	var floater := ToyAnimator.new(ToyRig.of(&"soldier"), rules)
	floater.handless = true
	var fr2 := _settle(floater, _fighter([&"smg"]))
	assert_eq(fr2.muzzles.size(), 1, "the gun floats beside a handless toy")
	assert_eq(fr2.fists.size(), 0, "and no hand holds it")


func test_us03_4_lean_is_t17_between_facing_and_stick() -> void:
	make()
	var t := add(400.0).toy
	t.stick = Vector2(1, 0)
	t.stick_held = true
	var w := rules.lean_facing_ground
	var want := Vector2.UP.angle_to((Vector2.UP * w + Vector2.RIGHT * (1.0 - w)).normalized())
	assert_almost_eq(ToyAnimator.lean_target(t, rules), minf(want, ToyAnimator.MAX_LEAN), 0.001, "ground weights")
	t.jetpack_on = true
	t.battery = 10.0
	var wf := rules.lean_facing_flying
	var want_f := Vector2.UP.angle_to((Vector2.UP * wf + Vector2.RIGHT * (1.0 - wf)).normalized())
	assert_almost_eq(ToyAnimator.lean_target(t, rules), want_f, 0.001, "flying weights")
	t.stick = Vector2.ZERO
	t.stick_held = false
	assert_eq(ToyAnimator.lean_target(t, rules), 0.0, "upright with the thumb off")


func test_us03_1_thrust_leaves_both_nozzles_against_the_push() -> void:
	var f := _fighter()
	var t := f.toy
	t.stick = Vector2(0.6, 0.8)
	t.stick_held = true
	t.thrust = 1.0
	var anim := ToyAnimator.new(ToyRig.of(&"soldier"), rules)
	var fr := _settle(anim, f)
	assert_eq(fr.nozzles.size(), 2, "two battery nozzles")
	assert_almost_eq(fr.thrust_dir.dot(Vector2(-0.6, 0.8)), 1.0, 0.001, "thrust points away from the stick (world, y down)")
	for n in fr.nozzles:
		assert_lt(n.y, -rules.body_bottom, "nozzles sit above the feet")


func test_us41_2_the_face_acts() -> void:
	var f := _fighter()
	var anim := ToyAnimator.new(ToyRig.of(&"soldier"), rules)
	assert_eq(_settle(anim, f, 2).face, &"happy", "calm")
	anim.kick()
	assert_eq(_settle(anim, f, 2).face, &"angry", "angry while firing")
	anim.flinch(f.toy.position.x + 40.0, f.toy.position.x)
	assert_eq(_settle(anim, f, 2).face, &"hurt", "hurt when hit")
	_settle(anim, f, 150)
	assert_eq(_settle(anim, f, 2).face, &"happy", "and calm again")
	f.toy.health = rules.max_health * 0.1
	assert_eq(_settle(anim, f, 2).face, &"hurt", "hurt when nearly popped")
	for toy in ToyCast.toys():
		var rig := ToyRig.of(toy)
		for face: StringName in [&"happy", &"angry", &"hurt", &"ko"]:
			assert_true(rig.parts[rig.index[&"face"]].swap.has(face), "%s has a %s face" % [toy, face])


func test_us26_1_us26_2_team_marks_differ_by_colour_and_pattern() -> void:
	var colours := {}
	var patterns := {}
	for team in range(1, 5):
		colours[TeamLook.battery_color(team).to_html()] = true
		patterns[TeamLook.pattern(team)] = true
		assert_ne(TeamLook.outline_color(team), TeamLook.outline_color(Fighter.NO_TEAM))
	assert_eq(colours.size(), 4, "four team colours")
	assert_eq(patterns.size(), 4, "four patterns: plain, stripes, dots, chevrons")
	var lightness := []
	for team in range(1, 5):
		lightness.append(snappedf(TeamLook.battery_color(team).get_luminance(), 0.05))
	assert_gt(lightness.size(), 2)
	assert_false(TeamLook.has_marks(Fighter.NO_TEAM), "free-for-all keeps the copper top")
	for toy in ToyCast.toys():
		for team in range(1, 5):
			var layer := &"team" if TeamLook.pattern(team) == &"" else TeamLook.pattern(team)
			assert_true(ToyRig.of(toy).team.has(layer), "%s wears team %d" % [toy, team])


func test_t18_the_drawn_head_sits_on_the_head_circle() -> void:
	for toy in ToyCast.toys():
		for case: Array in [[Vector2.ZERO, false], [Vector2(137, 0), false], [Vector2(120, -90), true]]:
			var f := _fighter()
			f.toy.velocity = case[0]
			f.toy.foot_contact = not case[1]
			f.toy.jetpack_on = case[1]
			f.toy.battery = 10.0
			var fr := _settle(ToyAnimator.new(ToyRig.of(toy), rules), f, 90)
			# Up and down it bobs with the steps, by less than a third of the circle's radius.
			assert_almost_eq(fr.head.x, 0.0, 0.5, "%s head sideways at %s" % [toy, case])
			assert_almost_eq(fr.head.y, -rules.head_height, 3.4, "%s head height at %s" % [toy, case])
			sim.free()


func test_t18_the_art_never_changes_the_hitbox() -> void:
	make()
	var f := add(400.0, 1)
	var before := f.toy.hit_bounds()
	var v := ToyView.new(f.toy, rules, combat)
	add_child_autofree(v)
	for i in 10:
		v.sync(1.0, 1.0 / 60.0)
	assert_eq(f.toy.hit_bounds(), before)


func test_us15_1_us41_2_every_toy_has_its_own_pop() -> void:
	var stuff := {}
	for toy in ToyCast.toys():
		make()
		var f := add(400.0, 1)
		f.toy.toy_type = toy
		var v := ToyView.new(f.toy, rules, combat)
		add_child_autofree(v)
		v.sync(1.0, 1.0 / 60.0)
		var field := FxField.of(v)
		field.particles.clear()
		combat.event.emit({"type": &"pop", "toy": f.id(), "killer": 0, "weapon": &"pistol", "credit": 0, "pos": f.toy.position})
		var pieces := {}
		for p in field.particles:
			pieces[p.piece] = true
		var rig := ToyRig.of(toy)
		assert_true(pieces.has(ArtLibrary.fx_piece("pop_text")), "POP! for %s" % toy)
		assert_true(pieces.has(rig.parts[rig.index[&"head"]].piece.name), "%s comes apart" % toy)
		assert_true(pieces.has(rig.parts[rig.index[&"face"]].swap[&"ko"].name), "%s is knocked out" % toy)
		assert_gt(rig.bits.size(), 2, "%s has its own stuff inside" % toy)
		for bit: StringName in rig.bits.values():
			assert_true(pieces.has(bit), "%s flies out of %s" % [bit, toy])
			assert_false(stuff.has(bit), "and only out of it")
			stuff[bit] = true
		assert_lt(field.particles.size(), 90, "a pop stays cheap")
		sim.free()


func test_us38_4_bedroom_collision_is_the_kit_collision() -> void:
	var m: GameMap = load("res://maps/bedroom/bedroom.tscn").instantiate()
	autofree(m)
	var kit := ArtLibrary.kit()
	# The bed's foot post and the desk's right leg stop short of the floor, so toys can get in
	# and out from under them (tools/make_bedroom.gd FLOOR_GAPS).
	var gaps: Dictionary = (load("res://tools/make_bedroom.gd") as GDScript).get_script_constant_map().FLOOR_GAPS
	var want := 0
	var polys := []
	for p in m.get_node("Props").get_children():
		var prop := p as KitProp
		var xf := Transform2D(0.0, prop.position) * KitProp.image_xf_for(prop.piece, prop.flip)
		var n := 0
		for c: Dictionary in kit[prop.piece].get("collision", []):
			want += 1
			n += 1
			var poly := PackedVector2Array()
			for pt: Array in c.poly:
				poly.append(xf * Vector2(float(pt[0]), float(pt[1])))
			var cname := "%s%d" % [prop.name, n]
			if gaps.has(cname):
				for k in poly.size():
					poly[k].y = minf(poly[k].y, -float(gaps[cname]))
			polys.append(poly)
	var got := []
	for c in m.get_node("Terrain").get_children():
		if c is CollisionPolygon2D:
			got.append((c as CollisionPolygon2D).polygon)
	assert_eq(got.size(), want, "one terrain polygon per kit polygon of every placed prop")
	for i in mini(got.size(), polys.size()):
		var a: PackedVector2Array = got[i]
		var b: PackedVector2Array = polys[i]
		assert_eq(a.size(), b.size())
		for k in a.size():
			assert_almost_eq(a[k].distance_to(b[k]), 0.0, 0.01)
	assert_false(m.get_node("Terrain").draw_shapes, "the art draws the terrain")


func test_us38_4_every_map_kit_loads_and_fits() -> void:
	for map: String in ["bedroom", "kitchen", "backyard"]:
		var kit := ArtLibrary.kit(map)
		var layers := {}
		var bytes := 0.0
		for back: bool in [false, true]:
			var sheet := ArtLibrary.kit_sheet(map, back)
			var px := sheet.texture.get_size()
			assert_lte(maxf(px.x, px.y), 4096.0, "%s sheet fits" % map)
			bytes += px.x * px.y * 4.0 * 4.0 / 3.0
		assert_lte(bytes / 1e6, 27.0, "%s texture memory, MB" % map)
		gut.p("%s: %.1f MB of texture" % [map, bytes / 1e6])
		for id: String in kit:
			var piece: Dictionary = kit[id]
			var solid: bool = piece.kind == "prop" or piece.kind == "tile"
			assert_true(ArtLibrary.kit_sheet(map, not solid).has(StringName(id)), "%s/%s has a picture" % [map, id])
			assert_eq(not (piece.collision as Array).is_empty(), solid, "%s/%s: solid when it looks solid, only then" % [map, id])
			if piece.kind == "backdrop":
				layers[piece.layer] = true
		assert_between(layers.size(), 2, 3, "%s has two or three backdrop layers" % map)


func test_us38_3_bedroom_is_a_valid_map_for_twelve() -> void:
	var m: GameMap = load("res://maps/bedroom/bedroom.tscn").instantiate()
	autofree(m)
	assert_gte(m.spawn_points().size(), 12, "spawn points for 12 players")
	assert_eq(m.team_bases().size(), 2, "team bases")
	var heights := {}
	for p in m.pickup_points():
		assert_gt(p.items.size(), 0, "%s lists items" % p.name)
		assert_true(m.bounds.has_point(p.position + Vector2(0, -1)), "%s inside bounds" % p.name)
		heights[int(-p.position.y / 200.0)] = true
	assert_gte(heights.size(), 4, "pickups spread across the heights")
	for s in m.spawn_points():
		assert_true(m.bounds.has_point(s.position + Vector2(0, -1)), "%s inside bounds" % s.name)


func test_bedroom_toys_spawn_standing_on_something() -> void:
	make([], Callable(), load("res://maps/bedroom/bedroom.tscn").instantiate())
	for i in sim.map.spawn_points().size():
		var t := sim.spawn_toy(i)
		for k in 30:
			sim.step({})
		assert_true(t.foot_contact, "spawn %s stands" % sim.map.spawn_points()[i].name)
		assert_lt(t.position.distance_to(sim.map.spawn_points()[i].position + Vector2(0, rules.body_bottom)), 6.0, "%s stays put" % sim.map.spawn_points()[i].name)


func test_the_game_plays_the_bedroom_by_default() -> void:
	var view := GameView.new()
	view.source = ScriptedSource.new(ScriptedInput.from_steps([{"t": 0.0, "move": [0, 0], "held": false}]))
	add_child_autofree(view)
	view.set_process(false)
	await wait_physics_frames(1)
	assert_eq(view.sim.map.name, &"Bedroom")
	assert_eq(view.map_scene.resource_path, "res://maps/bedroom/bedroom.tscn")


func test_every_picture_ships_as_kept_source() -> void:
	# The game builds its own sheets; a picture imported as a texture would cost a second copy.
	# The screens' art is the exception: it is one sheet already and is drawn straight from it.
	var dirs := ["res://assets"]
	while not dirs.is_empty():
		var d: String = dirs.pop_back()
		for sub in DirAccess.get_directories_at(d):
			dirs.append(d.path_join(sub))
		for f in DirAccess.get_files_at(d):
			if f.get_extension() in ["svg", "webp"]:
				var imp := FileAccess.get_file_as_string(d.path_join(f) + ".import")
				var kind := "texture" if d == "res://assets/ui" else "keep"
				assert_true(imp.contains("importer=\"%s\"" % kind), "%s is imported as %s" % [d.path_join(f), kind])
