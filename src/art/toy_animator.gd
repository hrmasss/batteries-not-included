class_name ToyAnimator
extends RefCounted
## Turns a toy's sim state into a posed toy each frame: stand, run, jump, fly and crouch from
## the look's clips, both hands on a gun aimed anywhere, recoil, a flinch on a hit, a face that
## follows the fight, hair, ears and skirts on springs, and the body lean of T-17 (US-03.4).
##
## View only: reads `SimToy` and `Fighter`, never writes them. Output (`frame`) is in the toy
## node's local space in world units: origin at the body origin, y down.
##
## The drawn head is kept on the shared head circle (T-18) sideways, and in the air upright
## too, so a shot at the head on screen is a head shot. The hitbox never moves for the art.

## One frame of a posed toy, ready to draw.
class Frame:
	## Back to front: the piece, the matrix that places its pivot, and its part's name.
	var pieces: Array[ToyRig.Piece] = []
	var xfs: Array[Transform2D] = []
	var names: Array[StringName] = []
	## Sideways sway of a bending piece at its tip, per px of its length; 0 for stiff ones.
	var sways: PackedFloat32Array = []
	## Index in `pieces` of the battery pack, for the team layers over it.
	var pack: int = -1
	## Muzzle of the main weapon (and the off-hand one): origin at the muzzle, x along the barrel.
	var muzzles: Array[Transform2D] = []
	## Grips the hands were put on, main gun first, and where each fist ended up.
	var grips: PackedVector2Array = []
	var fists: PackedVector2Array = []
	## Battery nozzle exits, and the direction the thrust leaves them (unit, y down).
	var nozzles: PackedVector2Array = []
	var thrust_dir: Vector2 = Vector2.DOWN
	## Joints, for the pop's snaps.
	var joints: PackedVector2Array = []
	var face: StringName = &"happy"
	## Matrix of every part, in the rig's order.
	var parts: Array[Transform2D] = []
	## Centre of the drawn head, where the head circle should be.
	var head: Vector2 = Vector2.ZERO
	var lean: float = 0.0
	var facing: float = 1.0


## Drawn lean limit, radians (T-17 gives the weights, this keeps a toy readable).
const MAX_LEAN := 0.35
const LEAN_RATE := 10.0
## Pose easing per second.
const POSE_RATE := 20.0
## World units per run loop (two steps): what keeps the feet from sliding.
const STRIDE := 46.0
const RUN_FROM := 12.0
const FLY_LOOPS := 1.1
const RECOIL_DECAY := 16.0
const FLINCH_DECAY := 7.0
const HURT_TIME := 0.6
const PROUD_TIME := 1.6
const ANGRY_TIME := 2.0
## Grip from the middle of the shoulders at rest, author px, along and under the aim.
const HOLD := Vector2(46, 12)
const HOLD_OFF := Vector2(84, -10)
const HOLD_MIN := 12.0
## How far ahead of the face the gun moves when aimed straight up.
const BESIDE := 30.0
## Where the second hand goes on a gun with no fore grip: under the first.
const CUP := Vector2(9, 5)
const PUNCH := Vector2(70, -4)
## A handless toy's gun floats here from the shoulders (US-11.5).
const FLOAT := Vector2(118, 26)
## Aim above this (degrees) lifts the gun arm in front of the head.
const ARM_OVER_HEAD := -16.0
const JOINTS: Array[StringName] = [&"near_forearm", &"far_forearm", &"near_shin", &"far_shin", &"head", &"near_upper_arm", &"far_upper_arm", &"near_thigh", &"far_thigh"]

## Places in `_near` and `_far`.
enum { UPPER, FORE, HAND, THIGH, SHIN, FOOT }
## Places in a clip frame (`fields` in clips.json).
enum { N_THIGH, N_SHIN, N_FOOT, F_THIGH, F_SHIN, F_FOOT, N_UPPER, N_FORE, F_UPPER, F_FORE, LEAN, HEAD, N_HIP, F_HIP, DY, COUNT }

var rig: ToyRig
var rules: Ruleset
## No hands: the weapon floats beside the toy (US-11.5). The six toys have hands.
var handless: bool = false

var _clips: Dictionary = {}
var _pose: PackedFloat32Array = []
var _lean: float = 0.0
var _facing: float = 1.0
var _phase: float = 0.0
var _time: float = 0.0
var _recoil: float = 0.0
var _recoil_off: float = 0.0
var _flinch: float = 0.0
var _flinch_side: float = 1.0
var _hurt_left: float = 0.0
var _proud_left: float = 0.0
var _angry_left: float = 0.0
var _air: float = 0.0
var _aim_deg: float = 0.0
## Places of the parts it names, in the rig's list, and this frame's world angles by place
## (NAN: hangs on its parent as drawn).
var _torso: int
var _head: int
var _near: PackedInt32Array = []
var _far: PackedInt32Array = []
var _turn: PackedFloat32Array = []
var _joints: PackedInt32Array = []
var _swing: PackedFloat32Array = []
var _swing_speed: PackedFloat32Array = []

static var _clip_cache: Dictionary = {}


func _init(toy_rig: ToyRig = null, ruleset: Ruleset = null) -> void:
	rules = ruleset
	wear(toy_rig if toy_rig != null else ToyRig.of(ToyCast.default_toy()))


## Changes the toy or its look, keeping the motion under way.
func wear(toy_rig: ToyRig) -> void:
	rig = toy_rig
	_clips = _clips_of(rig.toy)
	_swing.resize(rig.springs.size())
	_swing_speed.resize(rig.springs.size())
	_torso = rig.index[&"torso"]
	_head = rig.index[&"head"]
	_near.clear()
	_far.clear()
	for n: String in ["upper_arm", "forearm", "hand", "thigh", "shin", "foot"]:
		_near.append(rig.index[StringName("near_" + n)])
		_far.append(rig.index[StringName("far_" + n)])
	_joints.clear()
	for n in JOINTS:
		_joints.append(rig.index[n])


static func _clips_of(toy: StringName) -> Dictionary:
	if not _clip_cache.has(toy):
		var out := {}
		var d := ToyCast.clips(toy)
		for k: String in d:
			if k != "fields":
				out[StringName(k)] = d[k].map(func(f: Array) -> PackedFloat32Array: return PackedFloat32Array(f))
		_clip_cache[toy] = out
	return _clip_cache[toy]


## A shot left this toy's gun: kick it back. `off_hand` kicks the other gun.
func kick(off_hand: bool = false) -> void:
	_angry_left = ANGRY_TIME
	if off_hand:
		_recoil_off = 1.0
	else:
		_recoil = 1.0


## A hit landed on this toy from `from_x` (world x of the attacker).
func flinch(from_x: float, toy_x: float) -> void:
	_flinch = 1.0
	_flinch_side = signf(from_x - toy_x) * _facing if from_x != toy_x else 1.0
	_hurt_left = HURT_TIME


func scored() -> void:
	_proud_left = PROUD_TIME


## Body lean the toy would show for this state (T-17), radians, clockwise positive.
static func lean_target(toy: SimToy, r: Ruleset) -> float:
	if toy.crouched or not toy.stick_held or toy.stick == Vector2.ZERO:
		return 0.0
	var w := r.lean_facing_flying if toy.mode() == SimToy.Mode.FLYING else r.lean_facing_ground
	var stick_world := Vector2(toy.stick.x, -toy.stick.y)
	var up := (Vector2.UP * w + stick_world * (1.0 - w)).normalized()
	return clampf(Vector2.UP.angle_to(up), -MAX_LEAN, MAX_LEAN)


## Moves the timers on without posing, for a toy nobody can see.
func rest(delta: float) -> void:
	_time += delta
	_recoil = 0.0
	_recoil_off = 0.0
	_flinch = 0.0
	_hurt_left = maxf(0.0, _hurt_left - delta)
	_proud_left = maxf(0.0, _proud_left - delta)
	_angry_left = maxf(0.0, _angry_left - delta)


func update(toy: SimToy, fighter: Fighter, velocity: Vector2, delta: float) -> Frame:
	_time += delta
	_recoil *= exp(-RECOIL_DECAY * delta)
	_recoil_off *= exp(-RECOIL_DECAY * delta)
	_flinch *= exp(-FLINCH_DECAY * delta)
	_hurt_left = maxf(0.0, _hurt_left - delta)
	_proud_left = maxf(0.0, _proud_left - delta)
	_angry_left = maxf(0.0, _angry_left - delta)

	# Facing and aim: the fighter's aim when it has one, else the sim's facing.
	var aim := fighter.aim if fighter != null else Vector2(toy.facing.x, -toy.facing.y)
	if absf(aim.x) > 0.05:
		_facing = signf(aim.x)
	_aim_deg = rad_to_deg(atan2(aim.y, absf(aim.x)))
	_lean = lerpf(_lean, lean_target(toy, rules), clampf(delta * LEAN_RATE, 0.0, 1.0))

	var mode := toy.mode()
	var want := _wanted_pose(toy, mode, velocity, delta)
	var in_air := mode == SimToy.Mode.FLYING or mode == SimToy.Mode.AIRBORNE
	var k := clampf(delta * POSE_RATE, 0.0, 1.0)
	_air = lerpf(_air, 1.0 if in_air else 0.0, k)
	if _pose.is_empty():
		_pose = want
		_air = 1.0 if in_air else 0.0
	else:
		for i in COUNT:
			_pose[i] += (want[i] - _pose[i]) * k
	return _compose(toy, fighter, mode, velocity, delta)


func _wanted_pose(toy: SimToy, mode: SimToy.Mode, velocity: Vector2, delta: float) -> PackedFloat32Array:
	var ahead := velocity.x * _facing
	var out: PackedFloat32Array
	match mode:
		SimToy.Mode.FLYING:
			out = _sample(&"fly", _time * FLY_LOOPS)
			# Legs trail behind the way the toy goes.
			var trail := clampf(ahead * 0.07, -20.0, 20.0) + clampf(velocity.y * 0.04, -8.0, 14.0)
			out[N_THIGH] += trail
			out[N_SHIN] += trail * 1.3
			out[F_THIGH] += trail
			out[F_SHIN] += trail * 1.3
			out[LEAN] = clampf(ahead * 0.05, -7.0, 9.0)
		SimToy.Mode.CROUCHED:
			out = _sample(&"crouch", 0.0)
		SimToy.Mode.AIRBORNE:
			out = _mix(_sample(&"rise", 0.0), _sample(&"drop", 0.0), smoothstep(-160.0, 160.0, velocity.y))
		_:
			var speed := absf(velocity.x)
			out = _sample(&"stand", 0.0)
			if speed > RUN_FROM:
				# Running while aiming behind plays the steps backwards.
				_phase = fposmod(_phase + ahead * delta / STRIDE, 1.0)
				out = _mix(out, _sample(&"run", _phase), clampf((speed - RUN_FROM) / 50.0, 0.0, 1.0))
				out[LEAN] = 0.0
			else:
				out[HEAD] += sin(_time * 2.1) * 1.4
	return out


func _sample(clip: StringName, loops: float) -> PackedFloat32Array:
	var frames: Array = _clips[clip]
	if frames.size() == 1:
		return (frames[0] as PackedFloat32Array).duplicate()
	var x := fposmod(loops, 1.0) * frames.size()
	var i := int(x)
	return _mix(frames[i], frames[(i + 1) % frames.size()], x - i)


static func _mix(a: PackedFloat32Array, b: PackedFloat32Array, t: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(COUNT)
	for i in COUNT:
		out[i] = a[i] + (b[i] - a[i]) * t
	return out


func _compose(toy: SimToy, fighter: Fighter, mode: SimToy.Mode, velocity: Vector2, delta: float) -> Frame:
	var f := Frame.new()
	f.facing = _facing
	f.lean = _lean
	var p := _pose
	var parts := rig.parts
	var gun_deg := _aim_deg
	var lean := rad_to_deg(_lean) * _facing + p[LEAN] - 9.0 * _flinch * _flinch_side - 3.0 * _recoil
	var look := clampf(_aim_deg * 0.3, -20.0, 16.0)
	var head := lean * 0.55 + p[HEAD] + look - 8.0 * _flinch * _flinch_side - 3.0 * _recoil

	_turn.resize(parts.size())
	_turn.fill(NAN)
	_turn[_torso] = lean
	_turn[_head] = head
	_turn[_near[THIGH]] = p[N_THIGH]
	_turn[_near[SHIN]] = p[N_SHIN]
	_turn[_near[FOOT]] = p[N_FOOT]
	_turn[_far[THIGH]] = p[F_THIGH]
	_turn[_far[SHIN]] = p[F_SHIN]
	_turn[_far[FOOT]] = p[F_FOOT]
	_turn[_near[UPPER]] = p[N_UPPER]
	_turn[_near[FORE]] = p[N_FORE]
	_turn[_far[UPPER]] = p[F_UPPER]
	_turn[_far[FORE]] = p[F_FORE]
	_turn[rig.index[&"pelvis"]] = 0.0

	# Guns and arms, about the middle of the shoulders.
	var torso_part := parts[_torso]
	var torso := Transform2D(deg_to_rad(lean), torso_part.pos + Vector2(-10.0 * _flinch * _flinch_side, p[DY]))
	var near_shoulder := torso * parts[_near[UPPER]].pos
	var far_shoulder := torso * parts[_far[UPPER]].pos
	var chest := (near_shoulder + far_shoulder) * 0.5
	var main: WeaponItem = fighter.main_weapon() if fighter != null else null
	var off: WeaponItem = fighter.off_weapon() if fighter != null else null
	var main_piece := ToyRig.gun(main.id()) if main != null else null
	var off_piece := ToyRig.gun(off.id()) if off != null else null
	var punch := 0.0
	if fighter != null and fighter.swing_left > 0.0 and rules != null:
		punch = sin(PI * clampf(fighter.swing_left / rules.melee_swing, 0.0, 1.0))
	var main_xf := Transform2D.IDENTITY
	var off_xf := Transform2D.IDENTITY
	var near_hand := &"fist"
	var far_hand := &"fist" if absf(p[F_FORE]) > 45.0 else &"fist_far"
	if main_piece != null:
		var w := ArtLibrary.weapon(main.id())
		var to_support := ArtLibrary.weapon_support(w) - ArtLibrary.weapon_grip(w) if w.has("support") else CUP
		if to_support.length() < CUP.length():
			to_support = CUP
		var hold := FLOAT if handless else HOLD
		# A long gun comes back towards the chest, so the far hand gets to its fore grip.
		if not handless and off == null:
			hold.x = clampf(_far_limit() - to_support.x, HOLD_MIN, HOLD.x)
		# Aiming up, the gun goes up beside the face, not over it.
		var lift := clampf(-_aim_deg / 80.0, 0.0, 1.0) if not handless else 0.0
		hold.x *= 1.0 - 0.3 * lift
		var shake := deg_to_rad(gun_deg)
		var grip := chest + Vector2(BESIDE * lift, 0.0) + (hold + Vector2(sin(_time * 2.4) * 0.8 - 15.0 * _recoil + 20.0 * punch, sin(_time * 2.1) * 0.8)).rotated(shake)
		main_xf = Transform2D(deg_to_rad(gun_deg - 8.0 * _recoil), grip)
		if not handless:
			near_hand = &"trigger"
			main_xf.origin += _pull(near_shoulder, main_xf, rig.near_grip, rig.near_reach)
			_arm(_near, near_shoulder, main_xf, rig.near_grip, rig.near_reach)
			if off == null:
				far_hand = &"support"
				# The hand slides back along the gun when the fore grip is out of reach.
				var hand_xf := main_xf * Transform2D(0.0, to_support)
				for i in 6:
					if _wrist(hand_xf, rig.far_grip).distance_to(far_shoulder) <= rig.far_reach.x + rig.far_reach.y:
						break
					to_support = to_support * 0.85
					hand_xf = main_xf * Transform2D(0.0, to_support)
				_arm(_far, far_shoulder, hand_xf, rig.far_grip, rig.far_reach)
	elif punch > 0.0:
		_arm(_near, near_shoulder, Transform2D(deg_to_rad(gun_deg), chest + (PUNCH * punch).rotated(deg_to_rad(gun_deg))), rig.near_grip, rig.near_reach)
	if off_piece != null:
		var grip2 := chest + (HOLD_OFF - Vector2(15.0 * _recoil_off, 0)).rotated(deg_to_rad(gun_deg))
		if handless:
			grip2 = chest + (FLOAT + Vector2(-30, -50)).rotated(deg_to_rad(gun_deg))
		off_xf = Transform2D(deg_to_rad(gun_deg - 8.0 * _recoil_off), grip2)
		if not handless:
			far_hand = &"trigger"
			off_xf.origin += _pull(far_shoulder, off_xf, rig.far_grip, rig.far_reach)
			_arm(_far, far_shoulder, off_xf, rig.far_grip, rig.far_reach)

	# Every part's matrix in rig space, parents first.
	var solved: Array[Transform2D] = []
	solved.resize(parts.size())
	var angles := PackedFloat32Array()
	angles.resize(parts.size())
	var air := Vector2(velocity.x * _facing, velocity.y)
	for i in rig.solve_order:
		var part := parts[i]
		var pos := part.pos
		var above := 0.0
		var origin := Vector2(0, p[DY])
		if part.parent >= 0:
			above = angles[part.parent]
			if i == _near[THIGH]:
				pos.x += p[N_HIP]
			elif i == _far[THIGH]:
				pos.x += p[F_HIP]
			origin = solved[part.parent] * pos
		else:
			origin = torso.origin
		var a := _turn[i]
		if is_nan(a):
			a = above
		if part.spring != null:
			a = above + _spring(part.spring, above, air, delta) * (1.0 - part.spring.bend)
		angles[i] = a
		solved[i] = Transform2D(deg_to_rad(a), origin)

	# Node space from rig space: mirrored to face, author px to u, feet on the ground. The drawn
	# head goes over the head circle: sideways always, up and down in the air.
	var s := rig.scale / ArtAtlas.AUTHOR_PX_PER_U
	var feet := -rules.body_bottom
	var spot := solved[_head] * rig.head_spot
	var shift := Vector2(-spot.x, lerpf(0.0, (-rules.head_height - feet) / s - spot.y, _air))
	var root := Transform2D(0.0, Vector2(_facing * s, s), 0.0, Vector2(0.0, feet)) * Transform2D(0.0, shift)
	for i in solved.size():
		solved[i] = root * solved[i]
	f.parts = solved
	f.head = root * spot

	f.face = _face(toy, fighter)
	var up := _aim_deg < ARM_OVER_HEAD and main_piece != null
	var order := rig.draw_order_up if up else rig.draw_order
	var gun_at := rig.gun_at_up if up else rig.gun_at
	for n in order.size() + 1:
		if n == gun_at and main_piece != null:
			_add_gun(f, main_piece, main, root * main_xf)
			# Its fingers come round the near side of the gun.
			if far_hand == &"support":
				_add_part(f, parts[_far[HAND]], solved[_far[HAND]], far_hand)
		if n == order.size():
			break
		var part := parts[order[n]]
		var kind := &""
		match part.name:
			&"face": kind = f.face
			&"near_hand": kind = near_hand
			&"far_hand":
				# A second gun lies under its hand; a supporting hand waits for the main gun.
				if off_piece != null:
					_add_gun(f, off_piece, off, root * off_xf)
				if far_hand == &"support":
					continue
				kind = far_hand
			&"near_foot", &"near_shin":
				if mode == SimToy.Mode.STANDING:
					kind = &"front"
		_add_part(f, part, solved[order[n]], kind)
	# The main gun's frame comes first whatever was drawn first.
	if f.muzzles.size() == 2:
		f.muzzles.reverse()
		f.grips.reverse()
	if main_piece != null and not handless:
		f.fists.append(solved[_near[HAND]] * rig.near_grip)
	if far_hand == &"trigger" or far_hand == &"support":
		f.fists.append(solved[_far[HAND]] * rig.far_grip)

	# Nozzles and the way the thrust pushes: away from the stick (US-03.1).
	for n in rig.nozzles:
		f.nozzles.append(solved[rig.index[&"pack"]] * n)
	var push := Vector2(toy.stick.x, -toy.stick.y)
	f.thrust_dir = -push.normalized() if toy.stick_held and push.length() > 0.1 else Vector2.DOWN
	for n in _joints:
		f.joints.append(solved[n].origin)
	return f


func _add_part(f: Frame, part: ToyRig.Part, xf: Transform2D, kind: StringName) -> void:
	if part.name == &"pack":
		f.pack = f.pieces.size()
	f.pieces.append(part.swap.get(kind, part.piece))
	f.xfs.append(xf)
	f.names.append(part.name)
	f.sways.append(tan(deg_to_rad(_swing[part.spring.slot] * part.spring.bend)) if part.spring != null else 0.0)


func _add_gun(f: Frame, piece: ToyRig.Piece, item: WeaponItem, xf: Transform2D) -> void:
	f.pieces.append(piece)
	f.xfs.append(xf)
	f.names.append(&"weapon")
	f.sways.append(0.0)
	f.grips.append(xf.origin)
	var w := ArtLibrary.weapon(item.id())
	var m := xf * (ArtLibrary.weapon_muzzle(w) - ArtLibrary.weapon_grip(w))
	# The muzzle frame is unscaled and points along the barrel, facing included.
	var x := xf.x.normalized()
	f.muzzles.append(Transform2D(x, Vector2(-x.y, x.x), m))


## How far ahead of the shoulders' middle the far hand can hold something.
func _far_limit() -> float:
	var apart: float = (rig.parts[rig.index[&"far_upper_arm"]].pos.x - rig.parts[rig.index[&"near_upper_arm"]].pos.x) * 0.5
	return apart + rig.far_reach.x + rig.far_reach.y + rig.far_grip.y - 5.0


## Where the wrist is when the fist's centre is on `hand`, its fingers along the gun.
static func _wrist(hand: Transform2D, fist: Vector2) -> Vector2:
	return hand * -fist.rotated(-PI * 0.5)


## How far a gun has to come back for a short arm to hold it.
static func _pull(shoulder: Vector2, hand: Transform2D, fist: Vector2, bones: Vector2) -> Vector2:
	var wrist := _wrist(hand, fist)
	return shoulder + (wrist - shoulder).limit_length(bones.x + bones.y - 1.0) - wrist


func _arm(limb: PackedInt32Array, shoulder: Vector2, hand: Transform2D, fist: Vector2, bones: Vector2) -> void:
	var a := ToyRig.reach(shoulder, _wrist(hand, fist), bones)
	_turn[limb[UPPER]] = a.x
	_turn[limb[FORE]] = a.y
	_turn[limb[HAND]] = rad_to_deg(hand.get_rotation()) - 90.0


## One hanging part's swing, degrees: pushed by the wind and by gravity against the tilt of
## what it hangs on, and by the thighs for a skirt.
func _spring(s: ToyRig.Spring, above: float, air: Vector2, delta: float) -> float:
	var want: float
	if s.leg != 0:
		var thigh := maxf(_pose[N_THIGH], _pose[F_THIGH]) if s.leg < 0 else minf(_pose[N_THIGH], _pose[F_THIGH])
		want = (thigh - s.rest) * 0.7 - above + s.drag * air.x * 0.004
	else:
		# What stands up is blown the other way round its pivot, and its own weight tips it on.
		var way := -1.0 if s.up else 1.0
		want = way * (s.drag * air.x * 0.01 - above * (0.25 if s.up else 0.6)) + s.drag * 0.004 * way * maxf(air.y, 0.0) + sin(_time * 1.7 + s.slot) * 1.2
	want = clampf(want, s.low, s.high)
	var w := TAU * s.freq
	# Two small steps keep a stiff spring steady at 30 fps.
	var x := _swing[s.slot]
	var v := _swing_speed[s.slot]
	var h := minf(delta, 0.05) * 0.5
	for i in 2:
		v += (w * w * (want - x) - 2.0 * s.damp * w * v) * h
		x += v * h
	_swing[s.slot] = clampf(x, s.low - 6.0, s.high + 6.0)
	_swing_speed[s.slot] = v
	return _swing[s.slot]


func _face(toy: SimToy, fighter: Fighter) -> StringName:
	if _hurt_left > 0.0:
		return &"hurt"
	if rules != null and toy.health < rules.max_health * 0.25:
		return &"hurt"
	if toy.jetpack_on and toy.battery <= 0.0 and not toy.foot_contact:
		return &"ko"
	if _proud_left > 0.0:
		return &"happy"
	if _angry_left > 0.0 or (fighter != null and fighter.swing_left > 0.0):
		return &"angry"
	return &"happy"
