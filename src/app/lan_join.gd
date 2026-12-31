class_name LanJoin
extends Control
## Join a game nearby: the games found on this network, each with its host, map, mode, rules and
## players (US-19.3, US-29.1), and a field to type the host's address when the network hides
## them (US-29.3). A game that cannot be joined says why before anyone waits (US-29.4, US-29.5).

const LIST_HEIGHT := 150.0

var app: App
var finder := LanFinder.new()

var _list: VBoxContainer
var _status: Label
var _address: LineEdit
var _shown: String = ""
var _waited: float = 0.0


func _init(owner_app: App, message: String = "") -> void:
	app = owner_app
	name = "LanJoin"
	_shown = message


func _ready() -> void:
	var page := Ui.screen(self)
	page.add_child(Ui.title(Say.line("join.title")))
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	page.add_child(panel)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(470, LIST_HEIGHT)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	panel.add_child(scroll)
	_list = VBoxContainer.new()
	_list.name = "Games"
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 4)
	scroll.add_child(_list)
	_status = Ui.label(_shown, Ui.FONT_SMALL, Ui.ACCENT)
	_status.name = "Status"
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	page.add_child(_status)
	_address = LineEdit.new()
	_address.name = "Address"
	_address.placeholder_text = Say.line("join.hint")
	_address.text = app.settings.last_address
	_address.max_length = 60
	_address.custom_minimum_size = Vector2(230, Ui.BUTTON_HEIGHT)
	_address.text_submitted.connect(func(_t: String) -> void: _join_typed())
	var go := Ui.action("JoinAddress", Say.line("join.go"), _join_typed, "green", 130)
	page.add_child(Ui.row([Ui.action("Back", Say.line("common.back"), app.leave_lan, "brown", 110, "back"), _address, go]))
	if not finder.open():
		say(Say.line("join.no_search"))
	_fill()


func _exit_tree() -> void:
	finder.close()


func _process(delta: float) -> void:
	_waited += delta
	if finder.advance(delta) or finder.games.is_empty():
		_fill()


func say(text: String) -> void:
	_status.text = text


func _fill() -> void:
	if finder.games.is_empty():
		var text := Say.line("join.looking")
		if _waited > LanFinder.KNOCK_AFTER * 2.0:
			text = Say.line("join.none")
		if _list.get_child_count() != 1 or not _list.get_child(0) is Label or (_list.get_child(0) as Label).text != text:
			_clear()
			_list.add_child(Ui.label(text, Ui.FONT_SMALL, Ui.TEXT_DIM))
		return
	_clear()
	var keys := finder.games.keys()
	keys.sort_custom(func(a: String, b: String) -> bool: return str(finder.games[a].get("host", "")) + a < str(finder.games[b].get("host", "")) + b)
	for k: String in keys:
		_list.add_child(_row(finder.games[k]))


func _clear() -> void:
	for c in _list.get_children():
		_list.remove_child(c)
		c.queue_free()


func _row(g: Dictionary) -> Control:
	var why := why_not(g)
	var b := Button.new()
	b.name = "Game"
	b.custom_minimum_size = Vector2(0, 40)
	b.disabled = why != ""
	b.pressed.connect(func() -> void: _join(str(g.address), int(g.port)))
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(row)
	var left := VBoxContainer.new()
	left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	left.alignment = BoxContainer.ALIGNMENT_CENTER
	left.add_theme_constant_override("separation", -2)
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(left)
	left.add_child(Ui.label(Say.line("lobby.title", {"who": str(g.get("host", "?"))}), Ui.FONT, Ui.TEXT if why == "" else Ui.TEXT_DIM, HORIZONTAL_ALIGNMENT_LEFT))
	left.add_child(Ui.label(why if why != "" else rules_line(g, app.maps), Ui.FONT_SMALL, Ui.TEXT_DIM, HORIZONTAL_ALIGNMENT_LEFT))
	var here := Ui.label(Say.line("join.here", {"n": int(g.get("here", 0)), "most": int(g.get("most", 0))}), Ui.FONT, Ui.ACCENT if why == "" else Ui.TEXT_DIM)
	here.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(here)
	return b


## Why this phone cannot join a listed game, or "".
static func why_not(g: Dictionary) -> String:
	var theirs := int(g.get("protocol", 0))
	if theirs != NetProtocol.VERSION:
		return NetProtocol.version_text(theirs, str(g.get("game", "?")), NetProtocol.VERSION, NetProtocol.game_version())
	var closed := int(g.get("closed", 0))
	return NetProtocol.reason_text(closed) if closed != NetProtocol.Reason.NONE else ""


## "Bedroom · Team deathmatch, 2 teams · 6:30 · Batteries Included"
static func rules_line(g: Dictionary, maps: Array[Dictionary]) -> String:
	var parts: PackedStringArray = []
	var map_name := str(g.get("map", "")).capitalize()
	for m in maps:
		if str(m.path).get_file().get_basename() == str(g.get("map", "")):
			map_name = BootcampSetup.map_name(m)
	parts.append(map_name)
	parts.append(Say.line("mode.ffa") if int(g.get("mode", 0)) == MatchConfig.Mode.FFA else Say.count("setup.team_count", int(g.get("teams", 2))))
	parts.append(Ui.clock(float(g.get("length", 0.0))))
	if int(g.get("limit", 0)) > 0:
		parts.append(Say.line("rules.limit", {"n": int(g.limit)}))
	parts.append(Say.line("rules.no_pickups") if float(g.get("pickups", 0.0)) <= 0.0 else Say.line("rules.pickups", {"n": int(g.pickups)}))
	if bool(g.get("batteries", false)):
		parts.append(Say.line("rules.batteries"))
	if bool(g.get("standard", true)):
		parts.append(Say.line("rules.standard"))
	else:
		parts.append(Say.line("rules.custom", {"name": str(g.get("rules", "?"))}))
	if bool(g.get("playing", false)):
		parts.append(Say.line("rules.playing"))
	return " · ".join(parts)


func _join(address: String, port: int) -> void:
	say(Say.line("join.joining"))
	app.join_game(address, port)


## "192.168.1.20" or "192.168.1.20:27621".
func _join_typed() -> void:
	var text := _address.text.strip_edges()
	var parts := text.split(":")
	var ip := parts[0].strip_edges()
	var port := int(parts[1]) if parts.size() == 2 and parts[1].is_valid_int() else NetProtocol.PORT
	if parts.size() > 2 or not ip.is_valid_ip_address() or port <= 0 or port > 65535:
		say(Say.line("join.bad_address"))
		return
	app.settings.last_address = text
	app.settings.save()
	_join(ip, port)
