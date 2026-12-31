extends GutTest
## Two copies of the whole app in one process, over real sockets: host in at most three taps
## (US-28.1), join by address (US-29.3), the lobby by team with the rules (US-30.1), a match,
## results, and a rematch with one tap by the host and none by the other (US-20.5).

const PATHS := ["user://test_lan_a.cfg", "user://test_lan_b.cfg"]

var apps: Array[App] = []


func before_each() -> void:
	for i in 2:
		DirAccess.remove_absolute(PATHS[i])
		var box := SubViewport.new()
		box.size = Vector2i(640, 360)
		box.world_2d = World2D.new()
		add_child_autofree(box)
		var app := (load("res://src/app/main.tscn") as PackedScene).instantiate() as App
		app.settings_path = PATHS[i]
		box.add_child(app)
		app.settings.player_name = ["Ann", "Bob"][i]
		app.rules.lobby_countdown = 0.3
		app.rules.match_length_min = 2.0
		apps.append(app)
	await wait_process_frames(2)


func after_each() -> void:
	for a in apps:
		if a.lan != null:
			a.leave_lan()
	apps.clear()
	await wait_process_frames(2)
	for p: String in PATHS:
		DirAccess.remove_absolute(p)


func _press(app: App, button: String) -> void:
	var b := app._screen.find_child(button, true, false) as BaseButton
	assert_not_null(b, "button %s" % button)
	if b != null:
		assert_false(b.disabled, "%s can be pressed" % button)
		b.pressed.emit()


func _until(pred: Callable, what: String, seconds: float = 6.0) -> void:
	assert_true(await wait_until(pred, seconds), what)


func test_host_join_play_rematch() -> void:
	var a := apps[0]
	var b := apps[1]
	# One tap hosts with the last rules (US-28.1).
	_press(a, "HostGame")
	await _until(func() -> bool: return a._screen is LanLobby and a.lan.client.pid > 0, "one tap to the lobby")
	_press(b, "JoinGame")
	await wait_process_frames(2)
	assert_true(b._screen is LanJoin)
	(b._screen.find_child("Address", true, false) as LineEdit).text = "127.0.0.1:%d" % a.lan.server.port.port
	_press(b, "JoinAddress")
	await _until(func() -> bool: return b._screen is LanLobby and b.lan.client.lobby.players.size() == 2, "the friend is in")
	await _until(func() -> bool: return a.lan.client.lobby.players.size() == 2, "and the host sees them")
	await wait_process_frames(2)
	var text := _all_text(b._screen)
	for word in ["Ann", "Bob", "host", "2 teams", Ui.team_name(1), Ui.team_name(2)]:
		assert_string_contains(text, word)
	assert_null(b._screen.find_child("Start", true, false), "only the host starts")
	assert_eq(b._screen.find_children("Face", "ToyPreview", true, false).size(), 2, "each player's toy beside the name")
	# The host's rules, seen by the other.
	_press(a, "Rules")
	await wait_process_frames(2)
	(a._screen.find_child("Matchtime", true, false) as ChoiceRow).changed.emit(2.0)
	(a._screen.find_child("BatteriesIncl", true, false) as ChoiceRow)
	(a._screen as LanRules).cfg.batteries_included = true
	_press(a, "Done")
	await _until(func() -> bool: return _all_text(b._screen).contains("Batteries Included"), "the rules reach the other lobby")
	_press(a, "Start")
	await _until(func() -> bool: return b._screen is LanMatchScreen and (b._screen as LanMatchScreen).view != null and a._screen is LanMatchScreen, "both play")
	var screen := b._screen as LanMatchScreen
	var first := screen.get_instance_id()
	assert_eq(screen.view.toy_views.size(), 2, "both toys are drawn")
	assert_eq(screen.view.player_hud.source.names.values().size(), 2)
	screen._toggle_pause()
	assert_false(screen.get_tree().paused, "no pause with others in the match")
	screen._toggle_pause()
	await _until(func() -> bool: return screen._results != null and a._screen.find_child("Results", true, false) != null, "results on both")
	await wait_process_frames(2)
	assert_null(b._screen.find_child("Rematch", true, false), "nothing to tap for the friend")
	_press(a, "Rematch")
	await _until(func() -> bool: return b._screen is LanMatchScreen and b._screen.get_instance_id() != first and (b._screen as LanMatchScreen).view != null, "the next match, one tap by the host")
	# The host leaves: Bob hosts and is told so.
	a.leave_lan()
	await _until(func() -> bool: return b.lan == null or b.lan.server != null or (b._screen as LanMatchScreen)._results != null, "the friend carries on or sees the results")
	assert_true(a._screen is MainMenu)


func test_a_wrong_address_says_so() -> void:
	var b := apps[1]
	_press(b, "JoinGame")
	await wait_process_frames(2)
	var field := b._screen.find_child("Address", true, false) as LineEdit
	var status := b._screen.find_child("Status", true, false) as Label
	field.text = "living room"
	_press(b, "JoinAddress")
	assert_string_contains(status.text, "192.168")
	assert_null(b.lan)
	field.text = "127.0.0.1:9"
	_press(b, "JoinAddress")
	await _until(func() -> bool: return status.text.begins_with("No answer"), "tells the player", NetProtocol.JOIN_PATIENCE + 2.0)


func test_us29_5_listed_games_say_why_not() -> void:
	assert_eq(LanJoin.why_not({"protocol": NetProtocol.VERSION, "closed": 0}), "")
	assert_eq(LanJoin.why_not({"protocol": NetProtocol.VERSION, "closed": NetProtocol.Reason.FULL}), "That game is full.")
	assert_string_contains(LanJoin.why_not({"protocol": NetProtocol.VERSION + 1, "game": "9"}), "Update yours")
	var line := LanJoin.rules_line({"map": "bedroom", "mode": MatchConfig.Mode.TDM, "teams": 3, "length": 390.0, "limit": 20, "pickups": 60.0, "batteries": true}, [])
	for word in ["Bedroom", "3 teams", "6:30", "first to 20", "pickups 60 s", "Batteries Included"]:
		assert_string_contains(line, word)


func _all_text(n: Node) -> String:
	var out := ""
	if n is Label:
		out += (n as Label).text + "\n"
	for c in n.get_children():
		out += _all_text(c)
	return out


func test_the_match_camera_takes_over_from_any_other() -> void:
	var cam := GameCamera.new(RulesetLoader.load_dir(RulesetLoader.STANDARD_DIR).ruleset)
	add_child_autofree(cam)
	var other := Camera2D.new()
	add_child_autofree(other)
	other.make_current()
	assert_false(cam.is_current())
	cam.follow(Vector2(500, 0), 0.016)
	assert_true(cam.is_current())
