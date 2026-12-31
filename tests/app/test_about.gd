extends GutTest
## What a release must carry: its version, one place for it (NF-14), and the licences it ships under.


func test_nf14_the_app_states_its_version_and_it_is_the_one_phones_compare() -> void:
	assert_true(AboutScreen.version().split(".").size() == 3)
	assert_eq(NetProtocol.game_version(), AboutScreen.version())


func test_every_licence_is_there_in_full() -> void:
	assert_string_contains(AboutScreen.text_of("gpl"), "GNU GENERAL PUBLIC LICENSE")
	assert_string_contains(AboutScreen.text_of("gpl"), "END OF TERMS AND CONDITIONS")
	assert_string_contains(AboutScreen.text_of("art"), "CC BY-SA 4.0")
	assert_string_contains(AboutScreen.text_of("font"), "SIL OPEN FONT LICENSE")
	assert_string_contains(AboutScreen.text_of("engine"), "Godot Engine contributors")
	assert_string_contains(AboutScreen.text_of("engine"), "FreeType")


func test_about_opens_from_settings_and_goes_back() -> void:
	var app := (load("res://src/app/main.tscn") as PackedScene).instantiate() as App
	app.settings_path = "user://test_about.cfg"
	add_child_autofree(app)
	app.show_settings()
	(app._screen.find_child("About", true, false) as Button).pressed.emit()
	assert_true(app._screen is AboutScreen)
	for t in AboutScreen.TABS:
		(app._screen as AboutScreen).show_tab(t)
		assert_gt(app._screen.find_child("Body", true, false).get_child_count(), 2, t)
	(app._screen.find_child("Back", true, false) as Button).pressed.emit()
	assert_true(app._screen is SettingsScreen)
	DirAccess.remove_absolute("user://test_about.cfg")
