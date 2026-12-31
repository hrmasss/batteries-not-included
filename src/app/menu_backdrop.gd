class_name MenuBackdrop
extends Control
## The place behind the screens: the toys' bedroom for the menus, their garden camp for the
## results. A painted picture (`art/ui/rooms.py`) that covers any screen shape, with dust turning
## in the light. A match frees it, so its picture is only in memory while it shows.

const DUST := 26
## The picture keeps its own height on screen; wider phones see more of its sides.
const HEIGHT := 360.0

var room: String = "bedroom"

var _picture: Texture2D
var _t: float = 0.0
var _dust: Array[Vector3] = []


func _init(which: String = "bedroom") -> void:
	room = which
	name = "MenuBackdrop"
	_picture = UiSkin.picture(which)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in DUST:
		_dust.append(Vector3(rng.randf(), rng.randf(), rng.randf_range(0.5, 1.6)))


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var s := Vector2(_picture.get_size())
	var k := maxf(size.y / s.y, size.x / s.x)
	draw_texture_rect(_picture, Rect2((size - s * k) * Vector2(0.5, 1.0), s * k), false)
	for d in _dust:
		var x := fposmod(d.x + _t * 0.006 * d.z + sin(_t * 0.3 + d.y * TAU) * 0.01, 1.0)
		var y := fposmod(d.y - _t * 0.008 * d.z, 1.0)
		draw_circle(Vector2(x * size.x * 0.75, y * size.y), d.z, Color(1.0, 0.93, 0.7, 0.34 * sin(y * PI)))
