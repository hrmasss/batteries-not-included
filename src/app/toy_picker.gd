class_name ToyPicker
extends Control
## My toy: pick the toy, its look and the player's name (US-41.1). Every choice is kept on the
## phone as it is made. The lists come from `ToyCast`, so a new look shows up here by itself.

var app: App

var _preview: ToyPreview
var _heads: Dictionary = {}
var _look_slot: VBoxContainer
var _waiting: Array[StringName] = []


func _init(owner_app: App) -> void:
	app = owner_app
	name = "ToyPicker"


func _ready() -> void:
	var page := Ui.screen(self)
	page.add_child(Ui.title(Say.line("toy.title")))
	var cols := HBoxContainer.new()
	cols.alignment = BoxContainer.ALIGNMENT_CENTER
	cols.add_theme_constant_override("separation", 18)
	page.add_child(cols)

	# The toy itself; a tap makes it run, then fly.
	var stage := Button.new()
	stage.name = "Stage"
	stage.flat = true
	stage.focus_mode = Control.FOCUS_NONE
	stage.custom_minimum_size = Vector2(190, 230)
	for state in ["normal", "hover", "pressed"]:
		stage.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	_preview = ToyPreview.new(app.rules)
	_preview.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	stage.add_child(_preview)
	stage.pressed.connect(_preview.next_move)
	cols.add_child(stage)

	var col := VBoxContainer.new()
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 8)
	cols.add_child(col)
	var grid := GridContainer.new()
	grid.name = "Toys"
	grid.columns = 3
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6)
	col.add_child(grid)
	for t in ToyCast.toys():
		grid.add_child(_head_button(t))
	_look_slot = VBoxContainer.new()
	col.add_child(_look_slot)
	col.add_child(_name_row())
	var done := Ui.action("Done", Say.line("common.done"), app.show_menu, "gold", 160)
	col.add_child(done)
	Ui.start_at(done)
	_show_choice()


func _process(_delta: float) -> void:
	# One head a frame, so the screen opens at once on a slow phone.
	if not _waiting.is_empty():
		var t: StringName = _waiting.pop_front()
		(_heads[t].get_node("Head") as ToyPreview).show_toy(t, ToyCast.BASE)


func _exit_tree() -> void:
	ToyRig.drop_big()


func _head_button(toy: StringName) -> Button:
	var b := Button.new()
	b.name = String(toy).to_pascal_case()
	b.tooltip_text = ToyCast.title(toy)
	b.custom_minimum_size = Vector2(60, 52)
	var head := ToyPreview.new(app.rules, true)
	head.name = "Head"
	head.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 2)
	b.add_child(head)
	b.pressed.connect(pick_toy.bind(toy))
	_heads[toy] = b
	_waiting.append(toy)
	return b


func _name_row() -> Control:
	var l := Ui.label(Say.line("toy.name"), Ui.FONT_SMALL, Ui.TEXT_DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	l.custom_minimum_size = Vector2(44, 0)
	var edit := LineEdit.new()
	edit.name = "PlayerName"
	edit.text = app.settings.player_name
	edit.placeholder_text = Say.line("common.me")
	edit.max_length = AppSettings.NAME_MAX
	edit.custom_minimum_size = Vector2(150, Ui.BUTTON_HEIGHT)
	edit.text_changed.connect(func(text: String) -> void:
		app.settings.player_name = AppSettings.clean_name(text)
		app.settings.save())
	edit.text_submitted.connect(func(_text: String) -> void: edit.release_focus())
	return Ui.row([l, edit])


## Picking another toy starts it in its own base look.
func pick_toy(toy: StringName) -> void:
	if toy != app.settings.toy:
		app.settings.toy = toy
		app.settings.toy_look = ToyCast.BASE
		app.settings.save()
	_show_choice()


func pick_look(look: StringName) -> void:
	app.settings.toy_look = look
	app.settings.save()
	_preview.show_toy(app.settings.toy, look)


func _show_choice() -> void:
	var toy := app.settings.toy
	_preview.show_toy(toy, app.settings.toy_look)
	for t: StringName in _heads:
		var b: Button = _heads[t]
		if t == toy:
			b.add_theme_stylebox_override("normal", Ui.box(Ui.PANEL_LIGHT, Ui.ACCENT))
		else:
			b.remove_theme_stylebox_override("normal")
	for c in _look_slot.get_children():
		_look_slot.remove_child(c)
		c.queue_free()
	_look_slot.add_child(Ui.label(ToyCast.title(toy), Ui.FONT))
	var looks: Array = ToyCast.looks(toy)
	var titles := PackedStringArray(looks.map(func(l: StringName) -> String: return ToyCast.look_title(toy, l)))
	var row := ChoiceRow.new(Say.line("toy.look"), looks, titles, app.settings.toy_look, 44.0, 104.0, "Look")
	row.changed.connect(pick_look)
	_look_slot.add_child(row)
