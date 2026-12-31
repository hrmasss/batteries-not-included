class_name TuningPanel
extends PanelContainer
## The tuning sandbox (US-37), over a running bootcamp match when the setting is on: every value
## of the ruleset by group, changed while playing; saving and loading the result; recording a run
## and playing it on the untouched and the tuned rules; the measuring drills; and the debug
## drawing. For people tuning the game, so it names values the way the ruleset files do.

const SIZE := Vector2(330, 214)
const ROW := 24.0
const LETTERS := 11

var view: GameView
var tuner: RulesetTuner
## The rules before any tuning, to compare and to go back to.
var standard: Ruleset
var take: InputTake
var group: String = "movement"

var _list: VBoxContainer
var _say: Label
var _rows: Dictionary = {}
var _record: Button


func _init(game_view: GameView, untouched: Ruleset) -> void:
	name = "Tuning"
	view = game_view
	standard = untouched
	tuner = RulesetTuner.new(view.ruleset)
	tuner.changed.connect(_on_changed)
	custom_minimum_size = SIZE
	mouse_filter = Control.MOUSE_FILTER_STOP


func _ready() -> void:
	add_theme_stylebox_override("panel", Ui.box(Color(HudStyle.INK, 0.86)))
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 3)
	add_child(col)
	var groups := tuner.groups()
	var pick := ChoiceRow.new(Say.line("tune.title"), Array(groups), PackedStringArray(Array(groups).map(func(g: String) -> String: return g.capitalize())), group, 70.0, 150.0, "Group")
	pick.changed.connect(show_group)
	col.add_child(pick)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	col.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 1)
	scroll.add_child(_list)
	_say = Ui.label("", LETTERS, Ui.TEXT_DIM, HORIZONTAL_ALIGNMENT_LEFT)
	_say.name = "Says"
	_say.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_say.custom_minimum_size = Vector2(SIZE.x - 20.0, 0)
	col.add_child(_say)
	_record = _button("Record", "tune.record", toggle_record)
	col.add_child(_buttons([
		_button("Save", "tune.save", save), _button("Load", "tune.load", load_saved), _button("Reset", "tune.reset", reset),
		_record, _button("Compare", "tune.compare", compare), _button("Drills", "tune.drills", drills), _button("Marks", "tune.marks", toggle_marks)]))
	show_group(group)


func show_group(g: String) -> void:
	group = g
	_rows.clear()
	for c in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	for f in tuner.fields(group):
		_list.add_child(_row(f))


func say(text: String) -> void:
	_say.text = text


func save() -> void:
	var err := tuner.save()
	say(Say.line("tune.saved", {"where": ProjectSettings.globalize_path(RulesetTuner.TUNED_DIR)}) if err == OK else error_string(err))


func load_saved() -> void:
	var wrong := tuner.load_saved()
	say(Say.line("tune.loaded", {"n": tuner.differences(standard).size()}) if wrong.is_empty() else wrong[0])


func reset() -> void:
	tuner.take(standard)
	view.marks.paths.clear()
	view.marks.queue_redraw()
	say(Say.line("tune.was_reset"))


## Records what the player does, until pressed again.
func toggle_record() -> void:
	if view.recording != null:
		take = view.recording
		view.recording = null
		_record.text = Say.line("tune.record")
		say(Say.line("tune.recorded", {"n": "%.1f" % take.seconds()}))
		return
	view.recording = InputTake.begin(view.player, view.map_scene.resource_path, view.combat_seed)
	_record.text = Say.line("tune.stop")
	say(Say.line("tune.recording"))


## The recorded run on the untouched rules and on these, both drawn over the map.
func compare() -> void:
	if take == null or take.intents.is_empty():
		say(Say.line("tune.no_take"))
		return
	var a := take.replay(standard, self)
	var b := take.replay(RulesetTuner.own_copy(tuner.rules), self)
	view.marks.paths = [a.path, b.path]
	view.marks.queue_redraw()
	var lines: PackedStringArray = []
	for r: Array in [["top_speed", a.top_speed, b.top_speed], ["top_rise", a.top_rise, b.top_rise], ["distance", a.distance, b.distance], ["flown", a.flown, b.flown], ["battery_low", a.battery_low, b.battery_low]]:
		lines.append("%s %.1f > %.1f" % r)
	say(Say.line("tune.compared", {"numbers": ", ".join(lines)}))


func drills() -> void:
	var before := Drills.all(standard, self)
	var now := Drills.all(tuner.rules, self)
	var parts: PackedStringArray = []
	for k: String in now:
		parts.append("%s %s" % [k, _number(now[k])] + (" (%s)" % _number(before[k]) if before.has(k) and not is_equal_approx(before[k], now[k]) else ""))
	say(", ".join(parts))


func toggle_marks() -> void:
	view.show_hitboxes = not view.show_hitboxes


func _on_changed(_g: String) -> void:
	view.rules_changed()
	for key: String in _rows:
		(_rows[key] as LineEdit).text = _number(tuner.value(group, key))


func _row(f: Dictionary) -> Control:
	var row := HBoxContainer.new()
	row.name = String(f.key).to_pascal_case()
	row.custom_minimum_size.y = ROW
	var tid := " · " + str(f.tid) if f.tid != "" else ""
	var l := Ui.label(String(f.key).capitalize() + tid, LETTERS, Ui.TEXT, HORIZONTAL_ALIGNMENT_LEFT)
	l.tooltip_text = "%s, %s" % [f.what, f.unit]
	l.mouse_filter = Control.MOUSE_FILTER_PASS
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.clip_text = true
	row.add_child(l)
	var edit := LineEdit.new()
	edit.name = "Value"
	edit.text = _number(tuner.value(group, f.key))
	edit.custom_minimum_size = Vector2(62, ROW)
	edit.alignment = HORIZONTAL_ALIGNMENT_CENTER
	edit.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_NUMBER_DECIMAL
	edit.add_theme_font_size_override("font_size", LETTERS)
	for state in ["normal", "focus"]:
		edit.add_theme_stylebox_override(state, Ui.box(Ui.PANEL_LIGHT))
	edit.text_submitted.connect(func(text: String) -> void:
		edit.release_focus()
		_told(tuner.put(group, f.key, text == "true" if f.type == TYPE_BOOL else text.to_float()))
		edit.text = _number(tuner.value(group, f.key)))
	row.add_child(_small("Less", "−", func() -> void: _told(tuner.nudge(group, f.key, -1))))
	row.add_child(edit)
	row.add_child(_small("More", "+", func() -> void: _told(tuner.nudge(group, f.key, 1))))
	_rows[f.key] = edit
	return row


func _told(refusal: String) -> void:
	if refusal != "":
		say(Say.line("tune.refused", {"why": refusal}))


static func _number(v: Variant) -> String:
	if typeof(v) == TYPE_FLOAT:
		return "∞" if is_inf(v) else String.num(v, 3).trim_suffix(".0")
	return str(v)


func _button(id: String, key: String, on_press: Callable) -> Button:
	return _small(id, Say.line(key), on_press, 0.0)


func _small(id: String, text: String, on_press: Callable, width: float = 30.0) -> Button:
	var b := Button.new()
	b.name = id
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(width, ROW)
	b.add_theme_font_size_override("font_size", LETTERS)
	b.add_theme_constant_override("outline_size", 0)
	for state in ["normal", "hover", "pressed"]:
		var slab := Ui.box(Ui.PANEL_LIGHT if state != "pressed" else Ui.ACCENT)
		slab.set_content_margin_all(3)
		b.add_theme_stylebox_override(state, slab)
	b.pressed.connect(on_press)
	return b


func _buttons(list: Array) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 3)
	for b: Button in list:
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(b)
	return row
