class_name MatchScreen
extends Node
## A bootcamp match on this phone: the game view, the match server's runner with its bots,
## the clock, the scoreboard on demand (US-20.2), a pause menu, and the results with rematch
## in one tap (US-20.3 to US-20.5).

var app: App
var cfg: MatchConfig
var view: GameView
var runner: MatchRunner
## The match's scores, kept by the runner here and by this phone's copy in a LAN match.
var scores: Scoreboard
var names: PackedStringArray = []

var _layer: CanvasLayer
var _ui: Control
var _scores_panel: ScoreTable
var _scores_box: PanelContainer
var _pause: Control
var _results: Control
var _hold_scores: bool = false
var _tuning: TuningPanel


func _init(owner_app: App, match_config: MatchConfig) -> void:
	app = owner_app
	cfg = match_config
	name = "MatchScreen"


func _ready() -> void:
	view = GameView.new()
	view.name = "GameView"
	view.ruleset = cfg.apply(app.rules)
	if app.settings.tuning_overlay:
		# A ruleset of its own: the sandbox changes it while the match runs.
		view.ruleset = RulesetTuner.own_copy(cfg.apply(app.tuned if app.tuned != null else app.rules))
	view.map_scene = load(cfg.map_path)
	view.player_team = cfg.team_of_seat(0)
	view.player_toy = app.settings.toy
	view.player_look = app.settings.toy_look
	view.combat_seed = cfg.seed_value
	view.show_overlay = app.settings.tuning_overlay
	view.debug_keys = app.settings.tuning_overlay
	var autoplay: BotSource = null
	if app.autoplay:
		autoplay = BotSource.new()
		view.source = autoplay
	add_child(view)
	runner = MatchRunner.new(view.sim, cfg)
	scores = runner.scores
	runner.add_human(view.me, app.settings.shown_name())
	names = BotNames.pick(cfg.bots, cfg.seed_value)
	var toys := ToyCast.deal(cfg.bots, cfg.seed_value, app.settings.toy)
	for f in runner.spawn_bots(names):
		var pick: Array = toys.pop_front()
		f.toy.toy_type = pick[0]
		f.toy.toy_look = pick[1]
		view.add_toy_view(f.toy)
	if autoplay != null:
		var skill := app.rules.bots.get_level(cfg.skill)
		autoplay.bot = Bot.new(view.me, skill, view.sim, runner.nav, cfg.seed_value)
	view.stepper = runner.step
	runner.ended.connect(_on_ended)
	# The HUD reads names and the clock from whoever runs the match.
	var hud_source := view.player_hud.source
	for id: int in runner.scores.rows:
		hud_source.names[id] = runner.scores.row(id).name
	hud_source.clock_running = false
	hud_source.clock = runner.time_left()
	_build_ui()
	if app.settings.perf:
		add_child(PerfLog.new())
	view.player_hud.sounds.match_started()
	print("bni: match started, %d bots, %s" % [cfg.bots, "team deathmatch" if cfg.is_teams() else "free-for-all"])


func _build_ui() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 60
	add_child(_layer)
	_ui = Control.new()
	Ui.dress(_ui)
	_ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(_ui)
	# Tap the HUD's clock and scores for the full scoreboard (US-20.2).
	var clock_tap := Button.new()
	clock_tap.name = "ScoresButton"
	clock_tap.flat = true
	clock_tap.focus_mode = Control.FOCUS_NONE
	clock_tap.set_anchors_preset(Control.PRESET_CENTER_TOP)
	clock_tap.position = Vector2(-60, 0)
	clock_tap.size = Vector2(120, 54)
	clock_tap.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	clock_tap.add_theme_stylebox_override("hover", StyleBoxEmpty.new())
	clock_tap.add_theme_stylebox_override("pressed", StyleBoxEmpty.new())
	clock_tap.pressed.connect(_toggle_scores)
	_ui.add_child(clock_tap)
	var pause := Ui.square("Pause", "pause", _toggle_pause, "gold", 40.0)
	pause.focus_mode = Control.FOCUS_NONE
	pause.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	pause.position = Vector2(-48, 4)
	_ui.add_child(pause)
	if _can_tune():
		var tune := Ui.square("Tune", "wrench", toggle_tuning, "blue", 30.0)
		tune.focus_mode = Control.FOCUS_NONE
		tune.position = Vector2(180, 10)
		_ui.add_child(tune)
	_scores_panel = ScoreTable.new(scores, view.me.id(), view.sim)
	_scores_box = PanelContainer.new()
	_scores_box.name = "Scores"
	_scores_box.visible = false
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 4)
	_scores_box.add_child(col)
	col.add_child(_scores_panel)
	_ui.add_child(_scores_box)


func _process(_delta: float) -> void:
	if scores == null:
		return
	view.player_hud.source.clock = _time_left()
	var want := (_hold_scores or Input.is_key_pressed(KEY_TAB)) and _results == null and _pause == null
	if _scores_box.visible != want:
		_scores_box.visible = want
	if _scores_box.visible:
		_scores_panel.refresh()
		_center(_scores_box)


## Only this phone's own match can be tuned; in a LAN match the host's rules hold.
func _can_tune() -> bool:
	return runner != null and app.settings.tuning_overlay


## The tuning sandbox over the running match (US-37).
func toggle_tuning() -> void:
	if _tuning == null:
		_tuning = TuningPanel.new(view, cfg.apply(app.rules))
		_tuning.tuner.changed.connect(func(_g: String) -> void: app.tuned = view.ruleset)
		_tuning.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		_tuning.position = Vector2(-TuningPanel.SIZE.x - 62.0, 50.0)
		_ui.add_child(_tuning)
		return
	_tuning.visible = not _tuning.visible


func _time_left() -> float:
	return runner.time_left()


func _center(c: Control) -> void:
	c.reset_size()
	c.position = (_ui.size - c.size) * 0.5


func _toggle_scores() -> void:
	_hold_scores = not _hold_scores


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE and _results == null:
		_toggle_pause()
		get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	# Android's back gesture pauses, as Escape does.
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and _results == null and _pause == null:
		_toggle_pause()


func _toggle_pause() -> void:
	if _results != null:
		return
	if _pause != null:
		_pause.queue_free()
		_pause = null
		view.process_mode = Node.PROCESS_MODE_INHERIT
		app.music.duck(false)
		return
	_hold_scores = false
	view.process_mode = Node.PROCESS_MODE_DISABLED
	app.music.duck(true)
	_pause = _panel([
		Ui.title(Say.line("match.paused")),
		Ui.action("Resume", Say.line("match.resume"), _toggle_pause, "green", 210, "play"),
		Ui.action("Restart", Say.line("match.restart"), app.rematch, "blue", 210, "replay"),
		Ui.action("Settings", Say.line("match.settings"), _open_settings, "blue", 210, "gear"),
		Ui.action("QuitToMenu", Say.line("match.quit"), app.show_menu, "brown", 210, "home"),
	])


## The settings over the paused match; what changes shows when it goes on (US-42.1).
func _open_settings() -> void:
	var page := SettingsScreen.new(app, view.player_hud.settings)
	page.closed.connect(func() -> void:
		view.player_hud.apply_settings()
		page.queue_free())
	_ui.add_child(page)


func _panel(children: Array) -> Control:
	var dim := ColorRect.new()
	dim.color = Color(HudStyle.INK, 0.45)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_ui.add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.add_child(center)
	var panel := PanelContainer.new()
	center.add_child(panel)
	var col := VBoxContainer.new()
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 6)
	panel.add_child(col)
	for c: Control in children:
		col.add_child(c)
	return dim


## US-20.3: the winner, the full scoreboard and the best player; rematch in one tap (US-20.5).
func _on_ended(result: MatchRules.Result) -> void:
	print("bni: match over: %s" % winner_line(result, view.me.id(), cfg))
	_hold_scores = false
	view.player_hud.source.clock = 0.0
	view.player_hud.sounds.match_over(outcome(result, view.me.id(), view.me.team, cfg))
	app.music.duck(true)
	_results = ResultsPage.new(result, scores, view.sim, view.me.id(), outcome(result, view.me.id(), view.me.team, cfg), winner_line(result, view.me.id(), cfg), cfg.is_teams(), _what_next())
	_ui.add_child(_results)
	view.player_hud.layer.visible = false


## The buttons under the results.
func _what_next() -> Control:
	var rematch := Ui.action("Rematch", Say.line("results.rematch"), app.rematch, "green", 186)
	Ui.paint(rematch, "green", true)
	Ui.icon(rematch, "replay", 38)
	rematch.custom_minimum_size.y = 56.0
	Ui.letters(rematch, 26, 7)
	Ui.start_at(rematch)
	return Ui.row([Ui.square("MainMenu", "home", app.show_menu, "brown", 52.0), Ui.square("ChangeSetup", "wrench", app.show_bootcamp, "blue", 52.0), rematch])


## How it went for one player: win, lose or tie.
static func outcome(result: MatchRules.Result, me_id: int, team: int, match_config: MatchConfig) -> StringName:
	if result.tie:
		return &"tie"
	var won := result.winner_team == team if match_config.is_teams() else result.winner_id == me_id
	return &"win" if won else &"lose"


## "You win!", "Sprocket wins!", "▲ Orange team wins!" or "Tie game!".
static func winner_line(result: MatchRules.Result, me_id: int, match_config: MatchConfig) -> String:
	if result.tie:
		return Say.line("results.line_tie")
	if match_config.is_teams():
		return Say.line("results.line_team", {"team": Ui.team_name(result.winner_team)})
	if result.winner_id == me_id:
		return Say.line("results.line_me")
	for r in result.rows:
		if r.id == result.winner_id:
			return Say.line("results.line_player", {"who": r.name})
	return Say.line("results.line_over")
