class_name AimMark
extends Node2D
## The player's aim reticle: a small open ring out along the aim. A shot kicks it: it jumps up
## and its ticks spread, more for a heavier gun, then it settles (US-05.6). Where a bullet goes is
## the sim's business; this only shows the aim.

const REACH := 92.0
const RADIUS := 6.5
const TICK_LENGTH := 4.5
const SETTLE := 11.0
## u the ticks spread, and degrees the mark climbs, at a full kick.
const SPREAD := 6.0
const CLIMB := 7.0
## Damage of one shot that kicks fully.
const FULL_KICK := 40.0

var combat: CombatSim
var me: Fighter
var kick: float = 0.0


func _init(combat_sim: CombatSim, local: Fighter) -> void:
	combat = combat_sim
	me = local
	z_index = 30
	combat.event.connect(_on_event)


func _on_event(e: Dictionary) -> void:
	if e.type != &"shot" or me == null or e.toy != me.id():
		return
	var gun := me.main_weapon()
	if gun != null:
		kick = minf(1.0, kick + clampf(gun.def.damage * gun.def.pellets / FULL_KICK, 0.3, 1.0))


## `at` is where the player's toy is drawn.
func sync(at: Vector2, delta: float) -> void:
	kick *= exp(-SETTLE * delta)
	visible = me != null and me.alive and me.main_weapon() != null
	if not visible:
		return
	var side := signf(me.aim.x) if me.aim.x != 0.0 else 1.0
	position = at + me.aim.rotated(-deg_to_rad(CLIMB) * kick * side) * REACH
	queue_redraw()


func _draw() -> void:
	var out := RADIUS + SPREAD * kick
	for pass_ in [[4.2, Color(HudStyle.INK, 0.55)], [2.0, Color(1.0, 0.97, 0.86, 0.95)]]:
		for k in 4:
			var d := Vector2.RIGHT.rotated(k * PI * 0.5)
			draw_line(d * out, d * (out + TICK_LENGTH), pass_[1], pass_[0], true)
		draw_circle(Vector2.ZERO, (pass_[0] as float) * 0.62, pass_[1])
