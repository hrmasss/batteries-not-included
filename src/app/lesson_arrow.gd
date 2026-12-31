class_name LessonArrow
extends Control
## A bouncing gold arrow over the control a lesson step asks for, and a ring round it (US-35.2).

const SIZE := 46.0

var target: Vector2 = Vector2.ZERO
## The control's own radius, points: the arrow stays off it, so a thumb never hides it.
var reach: float = 26.0
var _t: float = 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var bob := absf(sin(_t * 4.0)) * 9.0
	for w: Vector2 in [Vector2(7.0, 0.8), Vector2(3.5, 1.0)]:
		draw_arc(target, reach + 4.0 + bob * 0.4, 0.0, TAU, 48, Color(HudStyle.INK if w.x > 5.0 else HudStyle.AMMO, w.y), w.x, true)
	# The arrow is drawn pointing up; turned over, it points down at the control from above.
	var p := UiSkin.piece("icon/arrow_up")
	draw_set_transform(target - Vector2(0, reach + SIZE * 0.5 + 6.0 + bob), PI)
	draw_texture_rect_region(UiSkin.sheet(), Rect2(-Vector2.ONE * SIZE * 0.5, Vector2.ONE * SIZE), p.src)
	draw_set_transform(Vector2.ZERO)
