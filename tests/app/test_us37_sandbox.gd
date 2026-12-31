extends GutTest
## The sandbox on screen (US-37.2, US-37.5, US-37.7): hidden from players, one tap away with the
## setting on, and working while the match runs.

const PATH := "user://test_sandbox.cfg"

var app: App


func _open(tuning: bool) -> MatchScreen:
	app = (load("res://src/app/main.tscn") as PackedScene).instantiate() as App
	app.settings_path = PATH
	add_child_autofree(app)
	app.settings.tuning_overlay = tuning
	var cfg := app.config.copy()
	cfg.bots = 1
	app.start_match(cfg)
	return app._screen as MatchScreen


func after_each() -> void:
	DirAccess.remove_absolute(PATH)


func test_us37_7_players_never_see_it() -> void:
	var m := _open(false)
	assert_null(m.find_child("Tune", true, false))
	assert_false(m.view.overlay.visible)
	assert_false(m.view.debug_keys)


func test_us37_1_to_6_tune_record_compare_and_restart_with_it() -> void:
	var m := _open(true)
	assert_true(m.view.overlay.visible)
	(m.find_child("Tune", true, false) as Button).pressed.emit()
	var p := m._tuning
	assert_not_null(p)
	var was := m.view.ruleset.walk_gravity
	(p.find_child("WalkGravity", true, false).find_child("More", true, false) as Button).pressed.emit()
	assert_gt(m.view.sim.rules.walk_gravity, was, "the running match has the new value")
	assert_eq(app.rules.walk_gravity, was, "the app's own rules do not")
	p.show_group("uzi")
	assert_not_null(p.find_child("Damage", true, false))
	p.toggle_record()
	await wait_process_frames(20)
	p.toggle_record()
	assert_gt(p.take.intents.size(), 5)
	p.compare()
	assert_eq(m.view.marks.paths.size(), 2, "both runs are drawn")
	p.toggle_marks()
	await wait_process_frames(2)
	assert_true(m.view.marks.on)
	app.rematch()
	assert_gt((app._screen as MatchScreen).view.ruleset.walk_gravity, was, "a restart keeps the tuning")
