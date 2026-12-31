class_name LanMatchScreen
extends MatchScreen
## A match with friends nearby, on this phone's copy of it: the same view, HUD and results as
## bootcamp, with no pause (the others play on), the match log, quick chat, and a notice while
## hosting moves to another phone (US-31.3, US-31.4).

## The whistle blows for whoever is in this soon after the start, s.
const START_WINDOW := 5.0
const NOTICE_TIME := 4.0
const LOG_SHOWN := 8

var copy: MatchCopy
var client: LanClient

var _notice: Label
var _notice_left: float = 0.0
var _wait: Label
var _auto: BotSource = null
## Whether the results were drawn with the host's buttons.
var _hosted: bool = false


func _init(owner_app: App, match_copy: MatchCopy) -> void:
	super(owner_app, match_copy.config)
	name = "LanMatchScreen"
	copy = match_copy
	client = owner_app.lan.client


func _ready() -> void:
	# The map and toys come first in the tree, so the view draws over them.
	add_child(copy.sim)
	client.carried_on.connect(_on_state)
	client.match_ended.connect(_on_ended)
	client.lobby_changed.connect(_show_wait)
	client.chat.connect(func(line: String, from: Dictionary, team: bool) -> void:
		_tell("%s%s: %s" % [str(from.get("name", "")), " " + Say.line("chat.to_team") if team else "", line]))
	client.noted.connect(_tell)
	app.lan.moving.connect(func(text: String) -> void: _tell(text, INF))
	app.lan.moved.connect(func(host: String) -> void: _tell(Say.line("lan.you_host") if client.i_am_host() else Say.line("lan.hosts", {"who": host})))


## The first full copy of the match is in: draw it.
func _on_state() -> void:
	if view != null or copy.me == null:
		return
	view = GameView.new()
	view.name = "GameView"
	view.show_overlay = app.settings.tuning_overlay
	view.debug_keys = app.settings.tuning_overlay
	if app.autoplay:
		_auto = BotSource.new()
		view.source = _auto
	view.show_match(copy.sim, client.clock, copy.me)
	add_child(view)
	if _auto != null:
		var skill := app.rules.bots.get_level(cfg.skill)
		_auto.bot = Bot.new(copy.me, skill, copy.sim, NavGrid.build(copy.sim, skill.nav_cell, skill.air_cost), copy.my_id)
	client.intents = view.next_intent
	scores = copy.scores
	view.player_hud.source.clock_running = false
	_name_toys()
	_build_ui()
	_notice = Ui.label("", Ui.FONT, Ui.TEXT)
	_notice.name = "Notice"
	_notice.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_notice.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_notice.position.y = 58.0
	_ui.add_child(_notice)
	# Not for someone who comes in halfway.
	if _time_left() > cfg.length - START_WINDOW:
		view.player_hud.sounds.match_started()
	print("bni: lan match on, %d players" % copy.combat.fighters.size())


func _process(delta: float) -> void:
	if view == null:
		return
	_name_toys()
	super(delta)
	_notice_left -= delta
	_notice.visible = _notice_left > 0.0


func _exit_tree() -> void:
	if is_instance_valid(client) and client.intents.is_valid() and view != null and client.intents.get_object() == view:
		client.intents = Callable()


func _time_left() -> float:
	return 0.0 if client.result != null else copy.time_left()


func _name_toys() -> void:
	var names_shown := view.player_hud.source.names
	for id: int in copy.scores.rows:
		names_shown[id] = copy.scores.row(id).name


func _tell(text: String, seconds: float = NOTICE_TIME) -> void:
	if _notice == null:
		return
	_notice.text = text
	_notice_left = seconds


## The others play on, so this is a menu over the running match, not a pause.
func _toggle_pause() -> void:
	if _results != null or view == null:
		return
	if _pause != null:
		_pause.queue_free()
		_pause = null
		return
	_hold_scores = false
	var heir: Array = client.lobby.get("next", [])
	var children: Array = [Ui.title(Say.line("lan.menu"))]
	if client.i_am_host() and not heir.is_empty():
		children.append(Ui.label(Say.line("lan.heir", {"who": str(client.player(heir[0]).get("name", "?"))}), Ui.FONT_SMALL, Ui.TEXT_DIM))
	children.append(Ui.row([Ui.action("Say", Say.line("lan.say"), _open_chat, "blue", 101), Ui.action("Settings", Say.line("match.settings"), _open_settings, "blue", 101)]))
	children.append(Ui.action("BackToTheMatch", Say.line("lan.play_on"), _toggle_pause, "green", 210, "play"))
	children.append(Ui.action("LeaveMatch", Say.line("lan.leave"), app.leave_lan, "brown", 210, "home"))
	if not client.log_lines.is_empty():
		children.append(Ui.label(Say.line("lan.log"), Ui.FONT_SMALL, Ui.TEXT_DIM))
		children.append(Ui.label("\n".join(client.log_lines.slice(-LOG_SHOWN)), Ui.FONT_SMALL, Ui.TEXT))
	_pause = _panel(children)
	_pause.name = "MatchMenu"


func _open_chat() -> void:
	if _pause != null:
		_pause.queue_free()
	_pause = _panel([QuickChatPanel.new(client, func() -> void:
		if _pause != null:
			_pause.queue_free()
			_pause = null)])


func _on_ended(result: MatchRules.Result) -> void:
	if view == null or _results != null:
		return
	if _pause != null:
		_pause.queue_free()
		_pause = null
	super(result)


## US-20.5: one tap by the host, none by the others.
func _what_next() -> Control:
	var col := VBoxContainer.new()
	_wait = Ui.label("", Ui.FONT_SMALL, Ui.GOOD)
	_wait.name = "Wait"
	col.add_child(_wait)
	_hosted = client.i_am_host()
	var row: Array = [Ui.square("Leave", "home", app.leave_lan, "brown", 52.0)]
	if client.i_am_host():
		row.append(Ui.square("Lobby", "wrench", client.command.bind("lobby"), "blue", 52.0))
		var again := Ui.action("Rematch", Say.line("results.rematch"), client.command.bind("rematch"), "green", 186)
		Ui.paint(again, "green", true)
		Ui.icon(again, "replay", 38)
		again.custom_minimum_size.y = 52.0
		Ui.letters(again, 26, 7)
		Ui.start_at(again)
		row.append(again)
	col.add_child(Ui.row(row))
	_show_wait()
	return col


func _show_wait() -> void:
	if _wait == null or not is_instance_valid(_wait):
		return
	if _results != null and _hosted != client.i_am_host() and client.result != null:
		# Hosting moved while the results show: the buttons are this phone's now.
		_results.queue_free()
		_results = null
		_on_ended(client.result)
		return
	match client.phase():
		LanServer.Phase.COUNTDOWN:
			_wait.text = Say.line("lan.rematch_in", {"n": ceili(float(client.lobby.get("countdown", 0.0)))})
		LanServer.Phase.LOADING:
			_wait.text = Say.line("lan.loading")
		_:
			_wait.text = "" if client.i_am_host() else Say.line("lan.wait_host")


## US-31.5: no phone could take over.
func alone(text: String) -> void:
	if _wait != null and is_instance_valid(_wait):
		_wait.text = text
