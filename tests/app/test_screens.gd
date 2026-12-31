extends GutTest
## The screens as a set: every word comes from the text file (US-42.3), nothing is too small to
## read or cut off (NF-13), the match display stays clear of the thumbs (US-25.5), and the
## colour-vision setting changes every colour that carries meaning (US-42.4).

const SETTINGS := "user://test_screens.cfg"
## A 16:9 phone, a 20:9 phone and a tablet, UI units.
const SHAPES: Array[Vector2] = [Vector2(640, 360), Vector2(800, 360), Vector2(640, 480)]


func after_each() -> void:
	TeamPalette.colour_vision = false
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SETTINGS))


func _scripts(dir: String) -> PackedStringArray:
	var out: PackedStringArray = []
	for sub in DirAccess.get_directories_at(dir):
		out.append_array(_scripts(dir.path_join(sub)))
	for f in DirAccess.get_files_at(dir):
		if f.get_extension() == "gd":
			out.append(dir.path_join(f))
	return out


func test_us42_3_every_line_the_code_asks_for_is_in_the_text_file() -> void:
	var asked := RegEx.create_from_string("Say\\.(line|count)\\(\"([a-z0-9_.]+)\"")
	var found := 0
	for path in _scripts("res://src"):
		for m in asked.search_all(FileAccess.get_file_as_string(path)):
			var key := m.get_string(2)
			found += 1
			if key.ends_with("."):
				assert_true(Say.keys().any(func(k: String) -> bool: return k.begins_with(key)), "%s: something under %s" % [path, key])
			elif m.get_string(1) == "count":
				assert_true(Say.has(key + ".one") and Say.has(key + ".many"), "%s: %s for one and many" % [path, key])
			else:
				assert_true(Say.has(key), "%s: %s" % [path, key])
	assert_gt(found, 60, "the search finds the calls")


func test_us42_3_the_screens_hold_no_words_of_their_own() -> void:
	var literal := RegEx.create_from_string("Ui\\.(label|button|ink|title)\\(\"[^\"]*[A-Za-z]{2}|Ui\\.action\\(\"[^\"]*\", \"[^\"]*[A-Za-z]{2}")
	for path in _scripts("res://src/app") + _scripts("res://src/hud") + _scripts("res://src/lessons") + _scripts("res://src/net"):
		var hit := literal.search(FileAccess.get_file_as_string(path))
		assert_null(hit, "%s: %s" % [path, hit.get_string() if hit != null else ""])


func test_us42_3_every_language_has_the_same_lines() -> void:
	for id in Say.languages():
		for k in Say.keys():
			assert_true(Say.has(k, id), "%s in %s" % [k, id])


func test_nf13_letters_are_big_enough_on_a_five_inch_phone() -> void:
	# 360 units is 62 mm on a 5-inch 16:9 phone: 13 units is 2.2 mm.
	assert_gte(Ui.FONT_SMALL, 13)
	var sized := RegEx.create_from_string("HudStyle\\.text\\([^\\n]*, (\\d+), ")
	for path in _scripts("res://src/hud") + _scripts("res://src/app") + _scripts("res://src/controls") + _scripts("res://src/team"):
		for m in sized.search_all(FileAccess.get_file_as_string(path)):
			assert_gte(int(m.get_string(1)), 13, "%s: %s" % [path, m.get_string()])


func test_us25_5_the_match_display_stays_clear_of_the_thumbs_and_itself() -> void:
	var s := ControlSettings.new()
	for left in [false, true]:
		s.left_handed = left
		for screen in SHAPES:
			for kinds in [1, 2, 3]:
				var plates := Hud.plates(screen, 4, kinds)
				var layout := TouchLayout.build(screen, s)
				for name: String in plates:
					var r: Rect2 = plates[name]
					assert_true(Rect2(Vector2.ZERO, screen).encloses(r), "%s on a %s screen" % [name, screen])
					for id: int in layout.centers:
						var c: Vector2 = layout.centers[id]
						var reach: float = layout.radii.get(id, 0.0)
						if id == TouchLayout.Id.MOVE or id == TouchLayout.Id.AIM:
							reach = 40.0
						if id == TouchLayout.Id.FIRE:
							continue
						var near := c.clamp(r.position, r.end)
						assert_gte(near.distance_to(c), reach, "%s clear of %s, %s, %d grenades" % [name, TouchLayout.Id.keys()[id], screen, kinds])
				var names := plates.keys()
				for i in names.size():
					for j in range(i + 1, names.size()):
						if names[i] == "portrait" or (names[i] == "health" and names[j] == "battery"):
							continue
						assert_false((plates[names[i]] as Rect2).intersects(plates[names[j]]), "%s and %s, %s" % [names[i], names[j], screen])


func test_us42_4_colour_vision_changes_every_colour_that_means_something() -> void:
	var plain := [HudStyle.danger(), HudStyle.health_bar(), HudStyle.battery_bar(), TeamPalette.color(0), TeamPalette.color(2)]
	var s := ControlSettings.new()
	s.colour_vision = true
	s.apply()
	var clear := [HudStyle.danger(), HudStyle.health_bar(), HudStyle.battery_bar(), TeamPalette.color(0), TeamPalette.color(2)]
	for i in plain.size():
		assert_ne(plain[i], clear[i])
	assert_ne(HudStyle.health_bar(), HudStyle.battery_bar())
	# Apart in lightness too, so they hold without any hue at all.
	var light := range(4).map(func(t: int) -> float: return TeamPalette.color(t).get_luminance())
	light.sort()
	for i in 3:
		assert_gt(light[i + 1] - light[i], 0.05, "teams %d and %d" % [i, i + 1])
	ControlSettings.new().apply()


func test_no_choice_is_cut_off() -> void:
	var app: App = (load("res://src/app/main.tscn") as PackedScene).instantiate()
	app.settings_path = SETTINGS
	add_child_autofree(app)
	await wait_process_frames(2)
	app.show_bootcamp()
	await wait_process_frames(2)
	_rows_fit(app._screen)
	var page := SettingsScreen.new(app)
	add_child_autofree(page)
	for tab in SettingsScreen.TABS:
		page.show_tab(tab)
		await wait_process_frames(1)
		_rows_fit(page)
	page.show_tab("controls")


func _rows_fit(under: Node) -> void:
	var rows := under.find_children("*", "ChoiceRow", true, false)
	assert_gt(rows.size(), 2)
	for row: ChoiceRow in rows:
		var room := row._value.custom_minimum_size.x - 8.0
		for t in row.texts:
			assert_lte(HudStyle.text_width(t, Ui.FONT_SMALL + 1), room, "%s: '%s'" % [row.name, t])


func test_us20_1_every_bot_name_fits_the_results() -> void:
	var room := 173.0 - ScoreTable.NAME_AT - 13.0
	for who in BotNames.NAMES:
		assert_lte(HudStyle.text_width(who, ScoreTable.name_size(who, room)), room, who)


func test_us15_5_the_popped_panel_holds_its_longest_line() -> void:
	var by := Say.line("hud.by_with", {"who": "Corporal Crayon", "what": "Assault rifle"})
	assert_gt(Hud.respawn_width(by), HudStyle.text_width(by, 15) + 20.0)
	assert_eq(Hud.respawn_width("by Pip"), 260.0, "a short one keeps its size")
	assert_lt(Hud.respawn_width(Say.line("hud.by_with", {"who": "W".repeat(AppSettings.NAME_MAX), "what": "Rocket launcher"})), 640.0, "the longest name still fits a narrow screen")
