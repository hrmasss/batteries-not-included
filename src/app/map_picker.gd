class_name MapPicker
extends HBoxContainer
## Choosing the map by its picture: one card a map, the chosen one lifted by a gold rim. A map
## without a picture gets a plain card with its name.

signal changed(path: String)

const CARD := Vector2(112.0, 63.0)
const GAP := 8
const RIM := 3.0
const NAME_HEIGHT := 18.0

var path: String = ""

var _cards: Array[Card] = []


## `maps` as `MapList.all()` gives them. Maps without a picture are left out, unless one is the
## map already chosen.
func _init(maps: Array[Dictionary], current: String) -> void:
	name = "map"
	path = current
	alignment = BoxContainer.ALIGNMENT_CENTER
	add_theme_constant_override("separation", GAP)
	for m in maps:
		if m.get("picture", "") == "" and m.path != current:
			continue
		var c := Card.new(m)
		c.pressed.connect(pick.bind(String(m.path)))
		_cards.append(c)
		add_child(c)
	_show()


func pick(to: String) -> void:
	path = to
	_show()
	SoundPool.menu(&"ui_step")
	changed.emit(to)


## The maps on offer, by path.
func choices() -> PackedStringArray:
	return PackedStringArray(_cards.map(func(c: Card) -> String: return c.map_path))


func _show() -> void:
	for c in _cards:
		c.chosen = c.map_path == path
		c.queue_redraw()


class Card extends Button:
	var map_path: String
	var title: String
	var chosen: bool = false
	var _picture: Texture2D

	func _init(m: Dictionary) -> void:
		map_path = m.path
		title = BootcampSetup.map_name(m)
		name = "Map" + map_path.get_file().get_basename().to_pascal_case()
		custom_minimum_size = CARD
		tooltip_text = title
		if m.get("picture", "") != "":
			_picture = load(m.picture)
		for state in ["normal", "hover", "pressed", "hover_pressed"]:
			add_theme_stylebox_override(state, StyleBoxEmpty.new())
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_style_box(Ui.box(Ui.ACCENT if chosen else Ui.PANEL_LIGHT), r)
		var inside := r.grow(-RIM * (2.0 if chosen else 1.5))
		if _picture != null:
			draw_texture_rect(_picture, inside, false, Color.WHITE if chosen else Color(0.78, 0.74, 0.76))
		var strip := Rect2(inside.position.x, inside.end.y - NAME_HEIGHT, inside.size.x, NAME_HEIGHT)
		draw_rect(strip, Color(HudStyle.INK, 0.78))
		var font := get_theme_font("font")
		var w := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, Ui.FONT_SMALL).x
		draw_string(font, Vector2(strip.get_center().x - w * 0.5, strip.end.y - 4.5), title, HORIZONTAL_ALIGNMENT_LEFT, -1, Ui.FONT_SMALL, Ui.ACCENT if chosen else Ui.TEXT)
