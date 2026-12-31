class_name DebugMarks
extends Node2D
## Lines for tuning (US-37.5): the way every bullet and rocket went, every blast's reach with the
## ring where it still does half, how far the held gun shoots, and the paths of two replays side
## by side (US-37.4). Reads the match; changes nothing.

const LIFE := 1.6
const BULLET := Color(0.2, 1.0, 1.0)
const ROCKET := Color(1.0, 0.6, 0.1)
const BLAST := Color(1.0, 0.25, 0.2)
const RANGE := Color(1.0, 1.0, 1.0, 0.25)
## A replay on the ruleset as it was, and on the tuned one.
const BEFORE := Color(1.0, 0.85, 0.2)
const AFTER := Color(0.3, 1.0, 0.45)

var combat: CombatSim
var me: Fighter
## Draws the live marks; the replay paths show whenever there are any.
var on: bool = false
var paths: Array[PackedVector2Array] = []

var _segments: Array = []
var _blasts: Array = []
var _last: Dictionary = {}


func _init(combat_sim: CombatSim, local: Fighter) -> void:
	combat = combat_sim
	me = local
	z_index = 40
	combat.event.connect(_on_event)


func _on_event(e: Dictionary) -> void:
	if on and e.type == &"blast":
		_blasts.append({"at": e.pos, "radius": float(e.radius), "age": 0.0})


func sync(delta: float) -> void:
	if not on and paths.is_empty() and _segments.is_empty():
		return
	for list: Array in [_segments, _blasts]:
		for x: Dictionary in list:
			x.age += delta
		while not list.is_empty() and list[0].age > LIFE:
			list.pop_front()
	var now := {}
	if on:
		for b in combat.bullets:
			now[b] = b.pos
			_segments.append({"from": _last.get(b, b.pos - b.vel.normalized() * b.travelled), "to": b.pos, "age": 0.0, "color": BULLET})
		for r in combat.rockets:
			now[r] = r.pos
			if _last.has(r):
				_segments.append({"from": _last[r], "to": r.pos, "age": 0.0, "color": ROCKET})
	_last = now
	queue_redraw()


func _draw() -> void:
	for s: Dictionary in _segments:
		draw_line(s.from, s.to, Color(s.color as Color, 1.0 - s.age / LIFE), 1.0)
	for b: Dictionary in _blasts:
		var a: float = 1.0 - b.age / LIFE
		draw_arc(b.at, b.radius, 0.0, TAU, 48, Color(BLAST, a), 1.5)
		draw_arc(b.at, b.radius * 0.5, 0.0, TAU, 36, Color(BLAST, a * 0.5), 1.0)
	if on and me != null and me.alive and me.main_weapon() != null and me.main_weapon().def.shoots():
		draw_arc(me.toy.position, me.main_weapon().def.range, 0.0, TAU, 96, RANGE, 1.0)
	for i in paths.size():
		if paths[i].size() > 1:
			draw_polyline(paths[i], BEFORE if i == 0 else AFTER, 1.6)
