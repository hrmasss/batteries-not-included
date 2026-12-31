class_name Ui
extends RefCounted
## Shared look and small builders for the menus: enamel buttons, wooden panels and cream tiles
## from the screens' sheet (`UiSkin`), in the toys' own style (US-25.6). Cream letters with an ink
## edge on dark and coloured parts, dark letters on cream ones.
##
## No letter is smaller than `FONT_SMALL`: 13 of the canvas's 360 units is 2.2 mm on a 5-inch phone.

## Ink wash over the room behind a menu screen.
const BG := Color(HudStyle.INK, 0.38)
const PANEL := Color(HudStyle.INK, 0.9)
const PANEL_LIGHT := Color("6e4a3c")
const ACCENT := HudStyle.AMMO
const TEXT := HudStyle.TEXT
const TEXT_DIM := HudStyle.PLASTIC_SHADE
## Letters on cream and gold.
const TEXT_DARK := Color("4a2316")
const GOOD := HudStyle.BATTERY_CHARGE
## Ink edge on menu text, units.
const OUTLINE := 5
const SHAPE_GLYPHS := {TeamPalette.Shape.CIRCLE: "●", TeamPalette.Shape.TRIANGLE: "▲", TeamPalette.Shape.SQUARE: "■", TeamPalette.Shape.DIAMOND: "◆"}
const FONT_PATH := "res://assets/fonts/LilitaOne-Regular.ttf"

const BUTTON_HEIGHT := 36.0
const FONT_SMALL := 13
const FONT := 15
const FONT_BIG := 21
const FONT_TITLE := 30
## The colours a button comes in (ui.json's frames).
const BUTTONS: Array[String] = ["gold", "blue", "green", "brown", "red", "cream", "grey"]


## Match teams count from 1; the palette from 0.
static func team_color(team: int) -> Color:
	return TeamPalette.color(team - 1) if team > 0 else TEXT


static func team_glyph(team: int) -> String:
	return SHAPE_GLYPHS.get(TeamPalette.shape(team - 1), "") if team > 0 else ""


## "▲ Orange"
static func team_name(team: int) -> String:
	return "%s %s" % [team_glyph(team), TeamPalette.team_name(team - 1)] if team > 0 else ""


static func theme() -> Theme:
	var t := Theme.new()
	t.default_font_size = FONT
	if ResourceLoader.exists(FONT_PATH):
		t.default_font = load(FONT_PATH)
	t.set_color("font_color", "Label", TEXT)
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		t.set_color(state, "Button", TEXT)
		t.set_color(state, "CheckButton", TEXT)
	t.set_color("font_disabled_color", "Button", TEXT_DIM)
	for state: String in _states("blue"):
		t.set_stylebox(state, "Button", _states("blue")[state])
	for type in ["Label", "Button", "CheckButton"]:
		t.set_constant("outline_size", type, OUTLINE)
		t.set_color("font_outline_color", type, HudStyle.INK)
	t.set_constant("h_separation", "Button", 4)
	t.set_stylebox("panel", "PanelContainer", UiSkin.box("panel", Vector4(16, 14, 16, 16)))
	for state in ["normal", "read_only"]:
		t.set_stylebox(state, "LineEdit", UiSkin.box("slot", Vector4(10, 4, 10, 6)))
	t.set_stylebox("focus", "LineEdit", ring())
	t.set_color("font_color", "LineEdit", TEXT)
	t.set_color("font_placeholder_color", "LineEdit", Color(TEXT_DIM, 0.6))
	t.set_color("caret_color", "LineEdit", ACCENT)
	t.set_stylebox("scroll", "VScrollBar", _flat(Color("2a1510"), 4))
	for state in ["grabber", "grabber_highlight", "grabber_pressed"]:
		t.set_stylebox(state, "VScrollBar", _flat(Color("e0a458"), 4))
	return t


static func _states(colour: String) -> Dictionary:
	return {
		"normal": UiSkin.box(colour), "hover": UiSkin.box(colour), "pressed": UiSkin.box(colour + "_down", Vector4(12, 9, 12, 6)),
		"hover_pressed": UiSkin.box(colour + "_down", Vector4(12, 9, 12, 6)), "disabled": UiSkin.box("grey"), "focus": ring(),
	}


## What shows a pad or keyboard where it is.
static func ring() -> StyleBoxFlat:
	var b := _flat(Color(1, 1, 1, 0.0), 14)
	b.draw_center = false
	b.set_border_width_all(2)
	b.border_color = Color(1, 1, 1, 0.9)
	b.set_expand_margin_all(1)
	return b


static func _flat(c: Color, radius: int) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = c
	b.set_corner_radius_all(radius)
	b.set_content_margin_all(4)
	return b


## A plain slab with an ink rim, for small things the sheet has no frame for.
static func box(c: Color, border: Color = HudStyle.INK) -> StyleBoxFlat:
	var b := _flat(c, 10)
	b.set_content_margin_all(6)
	if border.a > 0.0:
		b.set_border_width_all(3)
		b.border_color = border
	return b


## Paints a button in one of `BUTTONS`; `big` has the screws and the groove, for the main ones.
static func paint(b: Button, colour: String, big: bool = false) -> void:
	var states := _states(colour)
	if big:
		states["normal"] = UiSkin.box(colour + "_big", Vector4(18, 6, 18, 14))
		states["hover"] = states["normal"]
		states["pressed"] = UiSkin.box(colour + "_big_down", Vector4(18, 11, 18, 9))
		states["hover_pressed"] = states["pressed"]
	for state: String in states:
		b.add_theme_stylebox_override(state, states[state])
	if colour == "cream":
		for state in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
			b.add_theme_color_override(state, TEXT_DARK)
		b.add_theme_constant_override("outline_size", 0)


## Puts an icon right before a button's words, the two centred together.
static func icon(b: Button, name: String, width: int = 24) -> Button:
	var old := b.get_node_or_null("Face")
	if old != null:
		b.remove_child(old)
		old.free()
	var face := HBoxContainer.new()
	face.name = "Face"
	face.alignment = BoxContainer.ALIGNMENT_CENTER
	face.add_theme_constant_override("separation", 5)
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	face.offset_bottom = -4.0
	var pic := TextureRect.new()
	pic.texture = UiSkin.texture("icon/" + name)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.custom_minimum_size = Vector2(width, width)
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.add_child(pic)
	if b.text != "":
		var words := label(b.text)
		words.name = "Words"
		words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		face.add_child(words)
		b.text = ""
	b.add_child(face)
	# The face goes down with the button.
	b.button_down.connect(func() -> void: face.position.y += 2.5)
	b.button_up.connect(func() -> void: face.position.y -= 2.5)
	return b


## Changes a button's words, whether or not it has an icon.
static func say(b: Button, words: String) -> void:
	var l := b.get_node_or_null("Face/Words") as Label
	if l != null:
		l.text = words
	else:
		b.text = words


## A button's letters: how big, and their ink edge.
static func letters(b: Button, size: int, outline: int = OUTLINE) -> void:
	var l: Control = b.get_node_or_null("Face/Words")
	for c: Control in [b, l]:
		if c != null:
			c.add_theme_font_size_override("font_size", size)
			c.add_theme_constant_override("outline_size", outline)


## A full-screen page with a centred column, for a menu screen.
static func screen(parent: Control) -> VBoxContainer:
	dress(parent)
	var bg := ColorRect.new()
	bg.color = BG
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(bg)
	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right"]:
		margin.add_theme_constant_override("margin_" + side, 16)
	for side in ["top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 8)
	parent.add_child(margin)
	var col := VBoxContainer.new()
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 6)
	margin.add_child(col)
	return col


## The menus' theme on a control that fills the screen.
static func dress(c: Control) -> void:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.theme = theme()
	c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


static func label(text: String, size: int = FONT, color: Color = TEXT, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", maxi(size, FONT_SMALL))
	l.add_theme_color_override("font_color", color)
	return l


## Dark words for a cream tile, with no ink edge.
static func ink(text: String, size: int = FONT, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var l := label(text, size, TEXT_DARK, align)
	l.add_theme_constant_override("outline_size", 0)
	return l


## A screen's name on a gold plate.
static func title(text: String) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", UiSkin.box("title", Vector4(24, 3, 24, 7)))
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.add_child(ink(text, FONT_BIG))
	return p


## `main` is the gold one, a screen's own next step.
static func button(text: String, on_press: Callable, main: bool = false, width: float = 200.0) -> Button:
	var b := _button(text.validate_node_name().to_pascal_case(), text, on_press, main, width)
	if main:
		paint(b, "gold")
		b.custom_minimum_size.y = BUTTON_HEIGHT + 6.0
		b.add_theme_font_size_override("font_size", FONT_BIG)
	return b


static func _button(id: String, text: String, on_press: Callable, go: bool, width: float) -> Button:
	var b := Button.new()
	b.text = text
	if id != "":
		b.name = id
	b.custom_minimum_size = Vector2(width, BUTTON_HEIGHT)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b.focus_mode = Control.FOCUS_ALL
	b.pressed.connect(SoundPool.menu.bind(&"ui_go" if go else &"ui_tap"))
	b.pressed.connect(on_press)
	return b


## A button in a given colour, named for the code and the tests rather than by its words. Green
## ones start a match, so they sound like it.
static func action(id: String, text: String, on_press: Callable, colour: String, width: float, icon_name: String = "") -> Button:
	var b := _button(id, text, on_press, colour == "green", width)
	paint(b, colour)
	if icon_name != "":
		icon(b, icon_name)
	return b


## A square button with only a picture on it.
static func square(id: String, icon_name: String, on_press: Callable, colour: String = "gold", side: float = 38.0) -> Button:
	var b := action(id, "", on_press, colour, side)
	b.custom_minimum_size = Vector2(side, side)
	for state in ["normal", "hover", "disabled"]:
		b.add_theme_stylebox_override(state, UiSkin.box(("grey" if state == "disabled" else colour) + "_square", Vector4.ZERO))
	for state in ["pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(state, UiSkin.box(colour + "_square_down", Vector4.ZERO))
	return icon(b, icon_name, int(side - 7.0))


static func row(children: Array) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 8)
	for c: Control in children:
		h.add_child(c)
	return h


## Gives a pad or keyboard its place on the screen without drawing the ring until it is used.
static func start_at(b: Control) -> void:
	b.grab_focus.call_deferred(true)


## mm:ss
static func clock(seconds: float) -> String:
	var s := ceili(maxf(seconds, 0.0))
	return "%d:%02d" % [s / 60, s % 60]
