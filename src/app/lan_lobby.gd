class_name LanLobby
extends Control
## The lobby (US-30): every player by team, the rules, quick chat, and the host's buttons:
## start, balance, rules, remove a player. Draws what the host last said; every button only asks.

const CHAT_KEPT := 2

var app: App
var client: LanClient

var _title: Label
var _address: Label
var _rules: Label
var _teams: HBoxContainer
var _buttons: HBoxContainer
var _count: Label
var _chat: Label
var _menu: Control
var _said: PackedStringArray = []
var _left: float = 0.0
var _built: Array = []
var _panels: int = 2


func _init(owner_app: App) -> void:
	app = owner_app
	client = owner_app.lan.client
	name = "LanLobby"


func _ready() -> void:
	var page := Ui.screen(self)
	var plate := Ui.title("")
	_title = plate.get_child(0) as Label
	page.add_child(plate)
	_address = Ui.label("", Ui.FONT_SMALL, Ui.TEXT)
	page.add_child(_address)
	_rules = Ui.label("", Ui.FONT_SMALL, Ui.TEXT_DIM)
	page.add_child(_rules)
	_teams = HBoxContainer.new()
	_teams.name = "Teams"
	_teams.alignment = BoxContainer.ALIGNMENT_CENTER
	_teams.add_theme_constant_override("separation", 8)
	_teams.custom_minimum_size = Vector2(0, 150)
	page.add_child(_teams)
	_chat = Ui.label("", Ui.FONT_SMALL, Ui.TEXT)
	_chat.name = "Chat"
	_chat.custom_minimum_size = Vector2(0, 16)
	page.add_child(_chat)
	_count = Ui.label("", Ui.FONT, Ui.GOOD)
	_count.name = "Count"
	page.add_child(_count)
	_buttons = Ui.row([])
	page.add_child(_buttons)
	client.lobby_changed.connect(refresh)
	client.chat.connect(_on_chat)
	client.noted.connect(func(line: String) -> void: _say(line))
	app.lan.moving.connect(_say)
	app.lan.moved.connect(func(host: String) -> void: _say(Say.line("lobby.hosts", {"who": host})))
	refresh()


func _process(delta: float) -> void:
	_left = maxf(0.0, _left - delta)
	_show_count()


func refresh() -> void:
	if app.lan == null or client.lobby.is_empty():
		return
	var lobby := client.lobby
	var mine := client.i_am_host()
	var host: Dictionary = client.player(int(lobby.get("host", 0)))
	_title.text = Say.line("lobby.title", {"who": str(host.get("name", ""))})
	var port := NetProtocol.PORT
	if mine and app.lan.server != null and app.lan.server.port != null:
		port = app.lan.server.port.port
	_address.text = Say.line("lobby.address", {"at": LanFinder.own_address() + ("" if port == NetProtocol.PORT else ":%d" % port)}) if mine else Say.line("lobby.wait_for", {"who": str(host.get("name", ""))})
	var cfg := client.match_config()
	_rules.text = LanJoin.rules_line({"map": cfg.map_path.get_file().get_basename(), "mode": int(cfg.mode), "teams": cfg.teams, "length": cfg.length,
		"limit": cfg.kill_limit if cfg.kill_limit_on else 0, "pickups": cfg.pickup_interval, "batteries": cfg.batteries_included,
		"rules": lobby.get("rules", ""), "standard": lobby.get("standard", true)}, app.maps)
	_left = float(lobby.get("countdown", 0.0)) if client.phase() == LanServer.Phase.COUNTDOWN else 0.0
	# Built again only when something on it changed, so a finger on a button keeps it.
	var now := [mine, client.phase(), lobby.get("cancel", false), int(cfg.mode), cfg.teams,
		lobby.get("players", []).map(func(p: Dictionary) -> Array: return [p.pid, p.name, p.team, p.toy, p.get("look", ""), p.host, p.get("here", true), bars(p)])]
	if now == _built:
		return
	_built = now
	_fill_teams(cfg, mine)
	_fill_buttons(cfg, mine)


## Why the match cannot start yet, or "": too few players, or all on one team.
static func why_wait(lobby: Dictionary, cfg: MatchConfig, least: int) -> String:
	var players: Array = lobby.get("players", [])
	if players.size() < least:
		return Say.line("lobby.alone")
	if cfg.is_teams() and players.all(func(p: Dictionary) -> bool: return p.team == players[0].team):
		return Say.line("lobby.one_team")
	return ""


func _show_count() -> void:
	match client.phase():
		LanServer.Phase.COUNTDOWN:
			_count.text = Say.line("lobby.starting", {"n": ceili(_left)})
		LanServer.Phase.LOADING:
			_count.text = Say.line("lobby.loading")
		_:
			var here: int = client.lobby.get("players", []).size()
			_count.text = why_wait(client.lobby, client.match_config(), int(app.rules.players_min)) if here > 0 else ""


func _fill_teams(cfg: MatchConfig, mine: bool) -> void:
	for c in _teams.get_children():
		_teams.remove_child(c)
		c.queue_free()
	var players: Array = client.lobby.get("players", [])
	_panels = cfg.teams if cfg.is_teams() else 2
	if not cfg.is_teams():
		# Everyone for themselves: one panel, two columns when it gets long.
		_teams.add_child(_team_panel(Say.line("mode.ffa"), Ui.TEXT, players.slice(0, 6), mine))
		if players.size() > 6:
			_teams.add_child(_team_panel(" ", Ui.TEXT, players.slice(6), mine))
		return
	for t in range(LanServer.FIRST_TEAM, LanServer.FIRST_TEAM + cfg.teams):
		_teams.add_child(_team_panel(Ui.team_name(t), Ui.team_color(t), players.filter(func(p: Dictionary) -> bool: return int(p.team) == t), mine))


func _team_panel(title: String, color: Color, players: Array, mine: bool) -> Control:
	var panel := PanelContainer.new()
	# As wide as the screen allows: up to four side by side.
	panel.custom_minimum_size = Vector2(146 if _panels > 3 else 190, 0)
	panel.add_theme_stylebox_override("panel", UiSkin.box("panel", Vector4(9, 8, 9, 8)))
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 0)
	panel.add_child(col)
	col.add_child(Ui.label(title, Ui.FONT, color))
	for p: Dictionary in players:
		var row := HBoxContainer.new()
		row.custom_minimum_size = Vector2(0, 20)
		row.add_theme_constant_override("separation", 3)
		var face := ToyPreview.new(app.rules, true, 0.0)
		face.name = "Face"
		face.custom_minimum_size = Vector2(22, 20)
		row.add_child(face)
		face.show_toy(StringName(p.get("toy", "soldier")), StringName(p.get("look", "base")))
		var who := Ui.label(str(p.name), Ui.FONT_SMALL, Ui.ACCENT if p.pid == client.pid else Ui.TEXT, HORIZONTAL_ALIGNMENT_LEFT)
		who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		who.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		who.clip_text = true
		row.add_child(who)
		if p.host:
			row.add_child(Ui.label(Say.line("lobby.host"), Ui.FONT_SMALL, Ui.TEXT_DIM))
		elif not bool(p.get("here", true)):
			row.add_child(Ui.label(Say.line("lobby.away"), Ui.FONT_SMALL, Ui.TEXT_DIM))
		else:
			row.add_child(_signal(bars(p)))
		if mine and not p.host:
			var x := Button.new()
			x.name = "Remove"
			x.text = "×"
			x.tooltip_text = Say.line("lobby.remove_who", {"who": str(p.name)})
			x.custom_minimum_size = Vector2(22, 18)
			for state in ["normal", "hover", "pressed"]:
				var slab := Ui.box(Ui.PANEL_LIGHT)
				slab.set_content_margin_all(1)
				slab.set_border_width_all(2)
				x.add_theme_stylebox_override(state, slab)
			x.add_theme_font_size_override("font_size", Ui.FONT_SMALL)
			x.pressed.connect(func() -> void: _ask_remove(p))
			row.add_child(x)
		col.add_child(row)
	return panel


## How good a player's connection is, out of three.
static func bars(p: Dictionary) -> int:
	var ms := int(p.get("ping", 0))
	return 3 if ms < 80 else 2 if ms < 200 else 1


## Three bars, as a phone shows its own signal; the missing ones stay as shadows.
func _signal(good: int) -> Control:
	var c := Control.new()
	c.name = "Signal"
	c.custom_minimum_size = Vector2(17, 20)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func() -> void:
		var color: Color = [Ui.TEXT_DIM, Ui.ACCENT, Ui.ACCENT, Ui.GOOD][good]
		for k in 3:
			var h := 5.0 + 4.0 * k
			c.draw_rect(Rect2(2.0 + k * 5.0, 16.5 - h, 3.6, h), color if k < good else Color(1, 1, 1, 0.16)))
	return c


func _fill_buttons(cfg: MatchConfig, mine: bool) -> void:
	for c in _buttons.get_children():
		_buttons.remove_child(c)
		c.queue_free()
	var waiting := client.phase() in [LanServer.Phase.LOBBY, LanServer.Phase.RESULTS]
	_buttons.add_child(Ui.action("Leave", Say.line("lobby.leave"), app.leave_lan, "brown", 78))
	if cfg.is_teams() and client.phase() != LanServer.Phase.LOADING:
		_buttons.add_child(Ui.action("SwitchTeam", Say.line("lobby.switch"), _switch_team.bind(cfg.teams), "blue", 112))
	_buttons.add_child(Ui.action("Say", Say.line("lan.say"), _open_chat, "blue", 62))
	if not mine:
		return
	if waiting:
		if cfg.is_teams():
			_buttons.add_child(Ui.action("Balance", Say.line("lobby.balance"), client.command.bind("balance"), "blue", 86))
		_buttons.add_child(Ui.action("Rules", Say.line("lobby.rules"), app.show_host_rules, "blue", 74))
		var go := Ui.action("Start", Say.line("common.start"), client.command.bind("start"), "green", 130, "play")
		Ui.letters(go, Ui.FONT_BIG, 6)
		go.disabled = why_wait(client.lobby, cfg, int(app.rules.players_min)) != ""
		_buttons.add_child(go)
	elif bool(client.lobby.get("cancel", false)):
		_buttons.add_child(Ui.action("Cancel", Say.line("lobby.cancel"), client.command.bind("cancel"), "red", 110))


func _switch_team(teams: int) -> void:
	var now := int(client.me().get("team", LanServer.FIRST_TEAM))
	client.command("team", {"team": now % teams + 1})


func _ask_remove(p: Dictionary) -> void:
	_open([
		Ui.label(Say.line("lobby.ask_remove", {"who": str(p.name)}), Ui.FONT),
		Ui.row([Ui.action("Keep", Say.line("lobby.keep"), _close_menu, "brown", 90), Ui.action("Remove", Say.line("lobby.remove"), func() -> void:
			client.command("kick", {"pid": p.pid})
			_close_menu(), "red", 110)]),
	])


func _open_chat() -> void:
	_open([QuickChatPanel.new(client, _close_menu)])


func _open(children: Array) -> void:
	_close_menu()
	var dim := ColorRect.new()
	dim.name = "Popup"
	dim.color = Color(HudStyle.INK, 0.6)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.add_child(center)
	var panel := PanelContainer.new()
	center.add_child(panel)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 8)
	panel.add_child(col)
	for c: Control in children:
		col.add_child(c)
	_menu = dim
	add_child(dim)


func _close_menu() -> void:
	if _menu != null:
		_menu.queue_free()
		_menu = null


func _on_chat(line: String, from: Dictionary, to_team: bool) -> void:
	_say("%s%s: %s" % [str(from.get("name", "")), " " + Say.line("chat.to_team") if to_team else "", line])


func _say(line: String) -> void:
	_said.append(line)
	if _said.size() > CHAT_KEPT:
		_said.remove_at(0)
	_chat.text = "\n".join(_said)
