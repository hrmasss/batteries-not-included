extends GutTest
## Every shipped look is whole: its files, parts, joints and faces, and nothing in it touches
## the battery pack the teams are told apart by. Looks come from other hands (docs/art-in-game.md,
## "Toys and looks"), so this test reads whatever rows are there.

const PARTS: PackedStringArray = ["torso", "head", "face", "pack", "pelvis", "near_upper_arm", "near_forearm", "near_hand",
	"far_upper_arm", "far_forearm", "far_hand", "near_thigh", "near_shin", "near_foot", "far_thigh", "far_shin", "far_foot"]
const FACES: PackedStringArray = ["happy", "angry", "hurt", "ko"]
const TEAM: PackedStringArray = ["team", "stripes", "dots", "chevrons"]


func _each(fn: Callable) -> void:
	for toy in ToyCast.toys():
		for look in ToyCast.looks(toy):
			fn.call(toy, look, "%s/%s" % [toy, look])


func test_us41_1_the_cast_is_the_six_toys_each_with_a_base_look() -> void:
	assert_eq(ToyCast.toys().size(), 6)
	assert_true(ToyCast.has(ToyCast.default_toy()))
	for toy in ToyCast.toys():
		assert_eq(ToyCast.looks(toy)[0], ToyCast.BASE, "%s starts with its base look" % toy)
		assert_ne(ToyCast.title(toy), "")


func test_us41_1_every_look_has_its_files_and_parts() -> void:
	_each(func(toy: StringName, look: StringName, at: String) -> void:
		var d := ToyCast.rig_data(toy, look)
		var img := ToyCast.picture(toy, look)
		assert_eq(img.get_size(), Vector2i(int(d.size[0]), int(d.size[1])), "%s picture size" % at)
		assert_ne(ToyCast.look_title(toy, look), "", "%s has a title" % at)
		var names := {}
		for p: Dictionary in d.parts:
			assert_true(p.parent == "root" or names.has(p.parent) or _later(d, p.parent), "%s %s hangs on a part" % [at, p.name])
			names[p.name] = p
			for piece: String in (p.swap.values() if p.has("swap") else [p.piece]):
				assert_true(d.pieces.has(piece), "%s has piece %s" % [at, piece])
		for n in PARTS:
			assert_true(names.has(n), "%s has %s" % [at, n])
		for f in FACES:
			assert_true(names.face.swap.has(f), "%s has the %s face" % [at, f])
		for t in TEAM:
			assert_true(d.pieces.has(d.team.get(t, "")), "%s has the %s battery layer" % [at, t])
		var whole := Rect2(Vector2.ZERO, img.get_size())
		for n: String in d.pieces:
			var r: Array = d.pieces[n].rect
			assert_true(whole.encloses(Rect2(r[0], r[1], r[2], r[3])), "%s %s lies in the picture" % [at, n])
		assert_eq(FileAccess.file_exists(ToyCast.DIR + "%s/looks/%s.webp.import" % [toy, look]), true, "%s is kept as it is" % at))


func test_us41_1_each_toy_has_two_outfits_and_three_colours() -> void:
	for toy in ToyCast.toys():
		var outfits := 0
		var colours := 0
		for r: Dictionary in ToyCast.info(toy).looks:
			if r.has("of"):
				assert_eq(r.of, "base", "%s %s is a colour of the base look" % [toy, r.id])
				colours += 1
			elif r.id != "base":
				outfits += 1
		assert_gte(outfits, 2, "%s outfits" % toy)
		assert_gte(colours, 3, "%s colours" % toy)


func test_us41_1_every_look_is_drawn_when_picked() -> void:
	_each(func(toy: StringName, look: StringName, at: String) -> void:
		var rig := ToyRig.of(toy, look)
		assert_eq(rig.toy, toy, at)
		assert_eq(rig.look, look, "%s does not fall back to the base look" % at)
		for p in rig.parts:
			assert_true(rig.atlas.has(p.piece.name), "%s %s is on the sheet" % [at, p.name]))


func test_us41_3_a_look_keeps_the_toys_joints() -> void:
	_each(func(toy: StringName, look: StringName, at: String) -> void:
		var base := {}
		for p: Dictionary in ToyCast.rig_data(toy, ToyCast.BASE).parts:
			base[p.name] = p
		for p: Dictionary in ToyCast.rig_data(toy, look).parts:
			if PARTS.has(p.name):
				assert_almost_eq(Vector2(p.pos[0], p.pos[1]), Vector2(base[p.name].pos[0], base[p.name].pos[1]), Vector2(0.2, 0.2), "%s %s joint" % [at, p.name]))


func test_us26_4_no_part_of_a_look_covers_the_batteries() -> void:
	# The builder measures the drawn overlap; here the order: only body parts lie over the pack.
	_each(func(toy: StringName, look: StringName, at: String) -> void:
		var d := ToyCast.rig_data(toy, look)
		var pack_z := 0.0
		for p: Dictionary in d.parts:
			if p.name == "pack":
				pack_z = p.z
		for p: Dictionary in d.parts:
			if p.name in ["hair_back", "ear_near", "ear_far", "cape"]:
				assert_lt(float(p.z), pack_z, "%s %s hangs behind the pack" % [at, p.name]))


func test_an_unknown_toy_or_look_falls_back() -> void:
	assert_eq(ToyCast.toy_or_default(&"no such toy"), ToyCast.default_toy())
	assert_eq(ToyCast.look_or_base(&"robot", &"no such look"), ToyCast.BASE)
	assert_eq(ToyCast.look_or_base(&"robot", &"base"), &"base")


func _later(d: Dictionary, part: String) -> bool:
	return d.parts.any(func(p: Dictionary) -> bool: return p.name == part)


func test_us41_1_bots_are_a_mix_of_all_six_toys() -> void:
	var seen := {}
	for seed_value in 200:
		var here := {}
		for x: Array in ToyCast.deal(11, seed_value, &"soldier"):
			here[x[0]] = here.get(x[0], 0) + 1
			seen[x[0]] = seen.get(x[0], 0) + 1
		assert_eq(here.size(), 6, "all six toys among eleven bots, match %d" % seed_value)
		assert_eq(here[&"soldier"], 1, "and the player's own toy only once")
	for toy in ToyCast.toys():
		if toy != &"soldier":
			assert_eq(seen[toy], 400, "%s twice a match" % toy)
