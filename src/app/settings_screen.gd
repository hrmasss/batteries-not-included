class_name SettingsScreen
extends Control
## Settings (US-42.1): controls, camera, sound and screen, one page each. Every change is kept at
## once (US-42.2) and works at once. Opened from the menu, or over a paused match.

signal closed

## The pages: setting, and what its row offers.
const TABS: Array[String] = ["controls", "camera", "sound", "screen"]
const TAB_ICONS := {"controls": "hand", "camera": "eye", "sound": "speaker", "screen": "screen"}

static var _last_tab: String = "controls"

var app: App
var controls: ControlSettings

var _grid: GridContainer
var _tabs: Dictionary = {}
var _over_match: bool = false


## `shared` is a running match's own settings, so a change shows in it when it goes on.
func _init(owner_app: App, shared: ControlSettings = null) -> void:
	app = owner_app
	name = "SettingsScreen"
	_over_match = shared != null
	controls = shared if shared != null else ControlSettings.load_or_default()


func _ready() -> void:
	var page := Ui.screen(self)
	page.add_child(Ui.title(Say.line("settings.title")))
	var tabs := Ui.row([])
	page.add_child(tabs)
	for t in TABS:
		var b := Ui.action("Tab" + t.capitalize(), Say.line("settings.tab." + t), show_tab.bind(t), "brown", 128, TAB_ICONS[t])
		tabs.add_child(b)
		_tabs[t] = b
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	panel.custom_minimum_size = Vector2(604, 252)
	page.add_child(panel)
	_grid = GridContainer.new()
	_grid.name = "Rows"
	_grid.columns = 2
	_grid.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_grid.add_theme_constant_override("h_separation", 6)
	_grid.add_theme_constant_override("v_separation", 3)
	panel.add_child(_grid)
	var back := Ui.square("Back", "back", close, "brown")
	back.position = Vector2(8, 6)
	add_child(back)
	if not _over_match:
		var about := Ui.action("About", Say.line("about.open"), app.show_about, "brown", 84)
		add_child(about)
		about.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		about.position = Vector2(-92, 6)
	show_tab(_last_tab)


func close() -> void:
	closed.emit()
	if not _over_match:
		app.show_menu()


func show_tab(tab: String) -> void:
	_last_tab = tab
	for t: String in _tabs:
		Ui.paint(_tabs[t], "blue" if t == tab else "brown")
	for c in _grid.get_children():
		_grid.remove_child(c)
		c.queue_free()
	match tab:
		"controls":
			_controls()
		"camera":
			_camera()
		"sound":
			for key in ["volume_master", "volume_effects", "volume_music", "volume_voice"]:
				_share(key, range(0, 11).map(func(n: int) -> float: return n / 10.0))
		"screen":
			_screen()


func _controls() -> void:
	var sizes := [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]
	var steps := range(0, 61, 10).map(func(n: int) -> float: return float(n))
	_share("stick_size", sizes)
	_share("button_size", sizes)
	_float("stick_in", steps.slice(0, 5), _points)
	_float("stick_up", steps, _points)
	_share("opacity", [0.2, 0.4, 0.6, 0.78, 0.9, 1.0])
	_on_off("floating_sticks")
	_on_off("left_handed")
	_pick("fire_button", [false, true], [Say.line("settings.fire_edge"), Say.line("settings.fire_on")])
	_named("invert_move", 4, "settings.flip.")
	_named("invert_aim", 4, "settings.flip.")
	_on_off("haptics")


func _camera() -> void:
	# The first choice of each is the ruleset's own value, until the player picks another.
	_own("look_ahead", app.rules.look_ahead, [0.0, 0.5, 0.75, 1.25, 1.5, 2.0])
	_named("look_ahead_mode", ControlSettings.LookAheadMode.size(), "settings.look.")
	_own("panning_speed", app.rules.panning_speed, [0.5, 1.5, 2.0, 3.0])
	_own("zoom_speed", app.rules.zoom_speed, [0.5, 1.5, 2.0, 3.0])
	_named("zoom_mode", ControlSettings.ZoomMode.size(), "settings.zoom.")
	_share("shake", [0.0, 0.25, 0.5, 0.75, 1.0])


func _screen() -> void:
	_named("graphics", ControlSettings.Graphics.size(), "settings.quality.")
	_on_off("colour_vision")
	var known := Say.languages()
	if known.size() > 1:
		var row := _row("language", Array(known), PackedStringArray(Array(known).map(Say.language_name)), app.settings.language)
		row.changed.connect(func(v: Variant) -> void:
			app.settings.language = v
			app.settings.save()
			Say.language = v)
	var overlay := _row("tuning_overlay", [false, true], [Say.line("common.off"), Say.line("common.on")], app.settings.tuning_overlay)
	overlay.changed.connect(func(v: Variant) -> void:
		app.settings.tuning_overlay = v
		app.settings.save())
	if _over_match:
		return
	var again := Ui.action("OfferLessons", Say.line("settings.again"), _offer_lessons, "blue", 282, "lessons")
	_grid.add_child(again)


func _offer_lessons() -> void:
	app.settings.lessons_offered = false
	app.settings.lessons_done = PackedStringArray()
	app.settings.save()
	Ui.say(_grid.get_node("OfferLessons"), Say.line("settings.again_done"))


static func _percent(v: float) -> String:
	return Say.line("common.percent", {"n": roundi(v * 100.0)})


static func _points(v: float) -> String:
	return Say.line("settings.units", {"n": roundi(v)}) if v > 0.0 else Say.line("common.off")


func _on_off(key: String) -> void:
	_pick(key, [false, true], [Say.line("common.off"), Say.line("common.on")])


func _share(key: String, values: Array) -> void:
	_float(key, values, _percent)


## Choices named one by one in the text file, counted from 0.
func _named(key: String, many: int, prefix: String) -> void:
	_pick(key, range(many), PackedStringArray(range(many).map(func(n: int) -> String: return Say.line(prefix + str(n)))))


## A camera value that is the ruleset's until picked: shares of `standard`, the standard first.
func _own(key: String, standard: float, shares: Array) -> void:
	var values: Array = [-1.0]
	var texts: PackedStringArray = [Say.line("settings.auto")]
	for s: float in shares:
		values.append(snappedf(s * standard, 0.001))
		texts.append(_percent(s))
	var now: float = controls.get(key)
	if not values.has(now):
		values.append(now)
		texts.append(_percent(now / standard))
	_pick(key, values, texts)


func _float(key: String, values: Array, words: Callable) -> void:
	var current: float = controls.get(key)
	if not values.has(current):
		values = values.duplicate()
		values.append(current)
		values.sort()
	_pick(key, values, PackedStringArray(values.map(func(v: float) -> String: return words.call(v))))


func _pick(key: String, values: Array, texts: PackedStringArray) -> void:
	_row(key, values, texts, controls.get(key)).changed.connect(func(v: Variant) -> void:
		controls.set(key, v)
		controls.clamp_all()
		controls.save()
		controls.apply())


func _row(key: String, values: Array, texts: PackedStringArray, current: Variant) -> ChoiceRow:
	var row := ChoiceRow.new(Say.line("settings." + key), values, texts, current, 92.0, 104.0, key.to_pascal_case())
	_grid.add_child(row)
	return row
