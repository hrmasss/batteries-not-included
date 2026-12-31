class_name BootcampSetup
extends Control
## Bootcamp: play against 1 to 11 bots (US-36.1). Mode, teams, map, bots, skill, match time,
## kill limit, pickups and Batteries Included (US-19.1, US-19.2), each from the ruleset's
## allowed choices. The last setup is kept for next time.

var app: App
var cfg: MatchConfig
var _teams_row: ChoiceRow
var _limit_row: ChoiceRow


func _init(owner_app: App) -> void:
	app = owner_app
	name = "BootcampSetup"
	cfg = owner_app.config.copy()


func _ready() -> void:
	var rules := app.rules
	var page := Ui.screen(self)
	_head(page)
	var cols := HBoxContainer.new()
	cols.alignment = BoxContainer.ALIGNMENT_CENTER
	cols.add_theme_constant_override("separation", 8)
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	panel.add_child(cols)
	page.add_child(panel)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 4)
	cols.add_child(col)
	var right := VBoxContainer.new()
	right.add_theme_constant_override("separation", 4)
	cols.add_child(right)

	_add(col, "Mode", "mode", [MatchConfig.Mode.FFA, MatchConfig.Mode.TDM], [Say.line("mode.ffa"), Say.line("mode.tdm")], cfg.mode, func(v: Variant) -> void:
		cfg.mode = v
		_teams_row.visible = cfg.is_teams())
	var team_counts: Array = range(int(rules.teams_min), int(rules.teams_max) + 1)
	_teams_row = _add(col, "Teams", "teams", team_counts, PackedStringArray(team_counts.map(func(n: int) -> String: return Say.count("setup.team_count", n))), cfg.teams, func(v: Variant) -> void: cfg.teams = v)
	_teams_row.visible = cfg.is_teams()
	var map_paths: Array = app.maps.map(func(m: Dictionary) -> String: return m.path)
	var map_names := PackedStringArray(app.maps.map(map_name))
	if not map_paths.is_empty():
		_add(col, "Map", "map", map_paths, map_names, cfg.map_path, func(v: Variant) -> void: cfg.map_path = v)
	_who_plays(col)
	var lengths: Array = []
	var t := rules.match_length_min
	while t <= rules.match_length_max + CombatSim.TIME_EPSILON:
		lengths.append(t)
		t += rules.match_length_step
	if not lengths.has(cfg.length):
		lengths.append(cfg.length)
		lengths.sort()
	_add(right, "Matchtime", "time", lengths, PackedStringArray(lengths.map(func(s: float) -> String: return Ui.clock(s))), cfg.length, func(v: Variant) -> void: cfg.length = v)
	var limits: Array = [0]
	for k in range(5, 55, 5):
		limits.append(k)
	if not limits.has(int(rules.kill_limit)):
		limits.append(int(rules.kill_limit))
		limits.sort()
	var current_limit: int = cfg.kill_limit if cfg.kill_limit_on else 0
	_limit_row = _add(right, "Killlimit", "limit", limits, PackedStringArray(limits.map(func(n: int) -> String: return Say.line("common.off") if n == 0 else Say.count("setup.kill_count", n))), current_limit, func(v: Variant) -> void:
		cfg.kill_limit_on = int(v) > 0
		if int(v) > 0:
			cfg.kill_limit = v)
	# T-76: off, 30, 60, 90, 120 s.
	var intervals: Array = [0.0, 30.0, 60.0, 90.0, 120.0]
	if not intervals.has(cfg.pickup_interval):
		intervals.append(cfg.pickup_interval)
		intervals.sort()
	_add(right, "Pickups", "pickups", intervals, PackedStringArray(intervals.map(func(s: float) -> String: return Say.line("common.off") if s <= 0.0 else Say.line("setup.every", {"n": int(s)}))), cfg.pickup_interval, func(v: Variant) -> void: cfg.pickup_interval = v)
	_add(right, "BatteriesIncl", "batteries", [false, true], [Say.line("common.off"), Say.line("common.on")], cfg.batteries_included, func(v: Variant) -> void: cfg.batteries_included = v)

	page.add_child(Ui.label(Say.line("setup.batteries_about"), Ui.FONT_SMALL))
	_foot(page)


func _head(page: VBoxContainer) -> void:
	page.add_child(Ui.title(Say.line("setup.title")))
	page.add_child(Ui.label(Say.line("setup.about"), Ui.FONT_SMALL))


func _who_plays(col: VBoxContainer) -> void:
	var bot_counts: Array = range(1, int(app.rules.players_max))
	_add(col, "Bots", "bots", bot_counts, PackedStringArray(bot_counts.map(func(n: int) -> String: return Say.count("setup.bot_count", n))), cfg.bots, func(v: Variant) -> void: cfg.bots = v)
	var levels: Array = app.rules.bots.order.duplicate()
	_add(col, "Botskill", "skill", levels, PackedStringArray(levels.map(func(s: StringName) -> String: return Say.line("skill." + s) if Say.has("skill." + s) else String(s).capitalize())), cfg.skill, func(v: Variant) -> void: cfg.skill = v)


func _foot(page: VBoxContainer) -> void:
	var start := Ui.action("Start", Say.line("common.start"), _start, "green", 180, "play")
	start.custom_minimum_size.y = 44.0
	Ui.letters(start, Ui.FONT_BIG, 6)
	page.add_child(Ui.row([Ui.action("Back", Say.line("common.back"), app.show_menu, "brown", 110, "back"), start]))
	Ui.start_at(start)


func _add(col: VBoxContainer, id: String, text: String, values: Array, texts: PackedStringArray, current: Variant, on_change: Callable) -> ChoiceRow:
	var r := ChoiceRow.new(Say.line("setup." + text), values, texts, current, 92.0, 104.0, id)
	r.changed.connect(on_change)
	col.add_child(r)
	return r


func _start() -> void:
	cfg.clamp_to(app.rules)
	app.start_match(cfg)


## A map's name in the player's language, or the one in its scene for a map without a line.
static func map_name(m: Dictionary) -> String:
	var key := "map." + str(m.path).get_file().get_basename()
	return Say.line(key) if Say.has(key) else str(m.name)
