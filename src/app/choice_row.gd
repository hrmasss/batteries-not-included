class_name ChoiceRow
extends HBoxContainer
## One setting as a cream tile: its name, then ‹ value › to step through the choices. Big targets
## for thumbs; arrow keys and a pad work through focus.

signal changed(value: Variant)

const HEIGHT := 34.0

var values: Array = []
var texts: PackedStringArray = []
var index: int = 0

var _value: Label


## `id` names the row for the code and the tests; the title is what the player reads.
func _init(title: String, choice_values: Array, choice_texts: PackedStringArray, current: Variant, label_width: float = 92.0, value_width: float = 104.0, id: String = "") -> void:
	name = id if id != "" else title.replace(" ", "")
	values = choice_values
	texts = choice_texts
	index = maxi(0, values.find(current))
	alignment = BoxContainer.ALIGNMENT_CENTER
	custom_minimum_size.y = HEIGHT
	add_theme_constant_override("separation", 0)
	add_child(_gap(10.0))
	var l := Ui.ink(title, Ui.FONT_SMALL + 1, HORIZONTAL_ALIGNMENT_LEFT)
	l.custom_minimum_size = Vector2(label_width, 0)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_child(l)
	add_child(_arrow("prev", -1))
	_value = Ui.label("", Ui.FONT_SMALL + 1, Ui.TEXT)
	_value.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_value.custom_minimum_size = Vector2(value_width, 26)
	_value.clip_text = true
	_value.add_theme_stylebox_override("normal", UiSkin.box("slot", Vector4(4, 1, 4, 2)))
	_value.add_theme_constant_override("outline_size", 0)
	add_child(_value)
	add_child(_arrow("next", 1))
	add_child(_gap(4.0))
	_show()


func _draw() -> void:
	UiSkin.frame(get_canvas_item(), "frame/row", Rect2(Vector2.ZERO, size))


func value() -> Variant:
	return values[index]


func step(by: int) -> void:
	index = posmod(index + by, values.size())
	_show()
	SoundPool.menu(&"ui_step")
	changed.emit(values[index])


func _arrow(icon: String, by: int) -> Button:
	var b := Button.new()
	b.name = "Next" if by > 0 else "Before"
	b.custom_minimum_size = Vector2(36.0, HEIGHT)
	for state in ["normal", "hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	b.icon = UiSkin.texture("icon/" + icon)
	b.expand_icon = true
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.add_theme_constant_override("icon_max_width", 30)
	b.pressed.connect(step.bind(by))
	return b


static func _gap(w: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(w, 0)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


func _show() -> void:
	_value.text = texts[index]
