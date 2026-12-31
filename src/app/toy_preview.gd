class_name ToyPreview
extends Control
## A toy shown big in a menu: the whole toy moving, or only its head for a button. Uses the
## match's own animator and drawing, on a sharper sheet of its own (`ToyRig.big`).

## Texels per u for toys in menus; the shipped pictures hold 16.
const TEXELS := 12.0
## Room above the feet for the tallest toy with its ears, and across it, u.
const TOY_SIZE := Vector2(46, 56)
## Shown running at this speed, u/s.
const RUN_SPEED := 137.0
const HEAD_SIZE := Vector2(24, 24)

enum Move { STAND, RUN, FLY }

var head_only: bool = false
var move: Move = Move.STAND
## Texels per u of its own sheet; 0 draws from the match's.
var texels: float = TEXELS

var _rules: Ruleset
var _toy: SimToy
var _animator: ToyAnimator
var _frame: ToyAnimator.Frame
var _canvas := Node2D.new()


func _init(rules: Ruleset, just_the_head: bool = false, sheet_texels: float = TEXELS) -> void:
	_rules = rules
	texels = sheet_texels
	head_only = just_the_head
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toy = SimToy.new()
	_toy.foot_contact = true
	_toy.battery = 1.0
	_toy.health = rules.max_health
	_canvas.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_canvas.draw.connect(_draw_toy)
	add_child(_canvas)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and is_instance_valid(_toy):
		_toy.free()


func show_toy(toy: StringName, look: StringName) -> void:
	var rig := ToyRig.big(toy, look, texels) if texels > 0.0 else ToyRig.of(toy, look)
	if _animator == null:
		_animator = ToyAnimator.new(rig, _rules)
	else:
		_animator.wear(rig)
	_frame = null
	_step(1.0 / 60.0)


## The next thing it does when tapped: stand, run, fly.
func next_move() -> void:
	move = (move + 1) % Move.size() as Move
	_toy.foot_contact = move != Move.FLY
	_toy.jetpack_on = move == Move.FLY
	_toy.stick = [Vector2.ZERO, Vector2(1, 0), Vector2(0.4, 0.9)][move]
	_toy.stick_held = move != Move.STAND


func _process(delta: float) -> void:
	if _animator != null and not head_only and is_visible_in_tree():
		_step(delta)


func _step(delta: float) -> void:
	_frame = _animator.update(_toy, null, [Vector2.ZERO, Vector2(RUN_SPEED, 0), Vector2(60, -40)][move], delta)
	_canvas.queue_redraw()


func _draw_toy() -> void:
	if _frame == null:
		return
	var f := _frame
	if head_only:
		var s := minf(size.x / HEAD_SIZE.x, size.y / HEAD_SIZE.y)
		_canvas.scale = Vector2(s, s)
		_canvas.position = size * 0.5 - f.head * s
		f = _head_of(f)
	else:
		var s := minf(size.x / TOY_SIZE.x, size.y / TOY_SIZE.y)
		_canvas.scale = Vector2(s, s)
		_canvas.position = Vector2(size.x * 0.5, size.y - (2.0 - _rules.body_bottom) * s)
	ToyView.draw_frame(_canvas, _animator.rig.atlas, _animator.rig, f)


func _head_of(f: ToyAnimator.Frame) -> ToyAnimator.Frame:
	var rig := _animator.rig
	var out := ToyAnimator.Frame.new()
	for i in f.pieces.size():
		var p: int = rig.index.get(f.names[i], -1)
		while p >= 0 and rig.parts[p].name != &"head":
			p = rig.parts[p].parent
		if p >= 0:
			out.pieces.append(f.pieces[i])
			out.xfs.append(f.xfs[i])
			out.names.append(f.names[i])
			out.sways.append(f.sways[i])
	return out
