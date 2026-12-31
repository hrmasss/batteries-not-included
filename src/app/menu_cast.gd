class_name MenuCast
extends Control
## The toys standing in the menu's room: the player's own in front, some of the others behind,
## alive as in a match (`ToyPreview`). They come in one a frame, so the menu opens at once.

## Where each stands: feet, share of the room's 360 units, and how tall its picture box is.
const MINE := Vector3(196, 344, 338)
const OTHERS: Array[Vector3] = [Vector3(62, 310, 244), Vector3(306, 306, 222), Vector3(120, 284, 220), Vector3(262, 284, 212)]
## Toys behind are drawn from smaller sheets.
const TEXELS_BEHIND := 7.0

var rules: Ruleset
var _spots: Array[Vector3] = []
var _toys: Array[ToyPreview] = []
var _waiting: Array[Array] = []


func _init(ruleset: Ruleset, toy: StringName, look: StringName) -> void:
	rules = ruleset
	name = "Cast"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var others := ToyCast.toys().duplicate()
	others.erase(toy)
	# Back to front, so the nearer ones cover the ones behind.
	for i in [3, 2, 1, 0]:
		if i < others.size():
			_place(OTHERS[i], others[i], ToyCast.BASE, TEXELS_BEHIND)
	_place(MINE, toy, look, ToyPreview.TEXELS)
	_waiting.reverse()


func _place(at: Vector3, toy: StringName, look: StringName, texels: float) -> void:
	var p := ToyPreview.new(rules, false, texels)
	p.size = Vector2(at.z * ToyPreview.TOY_SIZE.x / ToyPreview.TOY_SIZE.y, at.z)
	p.position = Vector2(at.x - p.size.x * 0.5, at.y - at.z)
	if at.x > MINE.x:
		# The ones on the right look back at the player's toy.
		p.pivot_offset = p.size * 0.5
		p.scale.x = -1.0
	_spots.append(at)
	_toys.append(p)
	_waiting.append([p, toy, look])
	add_child(p)


func _process(_delta: float) -> void:
	if not _waiting.is_empty():
		var w: Array = _waiting.pop_back() if _waiting.size() > 1 else _waiting.pop_front()
		(w[0] as ToyPreview).show_toy(w[1], w[2])


func _draw() -> void:
	for at in _spots:
		draw_set_transform(Vector2(at.x, at.y - at.z * 0.03), 0.0, Vector2(1.0, 0.16))
		for k: float in [1.0, 0.8, 0.6]:
			draw_circle(Vector2.ZERO, at.z * 0.27 * k, Color(HudStyle.INK, 0.17))
	draw_set_transform(Vector2.ZERO)
