class_name SoundPool
extends Node2D
## Plays sounds by name with a fixed number of voices. A sound in the world is placed left and
## right by where it is against the middle of the screen and fades with distance (US-27.4). When
## all voices are busy, the lowest rank, then the oldest, gives up its voice.

const WORLD_VOICES := 28
const FLAT_VOICES := 6
## How far to one side a sound at the screen's edge sits.
const PAN := 1.5
const FADE_POWER := 1.6

## The pool the menus play through; the app owns it.
static var menu_pool: SoundPool = null

## How often each sound played, for tests and proof runs.
var played: Dictionary = {}

var _world: Array[AudioStreamPlayer2D] = []
var _flat: Array[AudioStreamPlayer] = []
## Voice to what it plays: {id, rank, at, follow}.
var _jobs: Dictionary = {}
var _rng := RandomNumberGenerator.new()
var _count: int = 0


func _init(world_voices: int = WORLD_VOICES) -> void:
	name = "Sounds"
	AudioBuses.ensure()
	for i in world_voices:
		var v := AudioStreamPlayer2D.new()
		v.panning_strength = PAN
		v.attenuation = FADE_POWER
		_world.append(v)
		add_child(v)
	for i in FLAT_VOICES:
		var v := AudioStreamPlayer.new()
		_flat.append(v)
		add_child(v)


## A menu sound, through the app's pool; silent when there is none (tests, tools).
static func menu(id: StringName) -> void:
	if is_instance_valid(menu_pool) and menu_pool.is_inside_tree():
		menu_pool.play(id)


## The same everywhere on screen: menus and the player's own marks.
func play(id: StringName, gain: float = 0.0, pitch: float = 1.0) -> AudioStreamPlayer:
	var v := _voice(id, _flat, Vector2.ZERO) as AudioStreamPlayer
	if v != null:
		_start(v, id, gain, pitch, null)
	return v


## At `at` in the world. With `follow`, the sound moves along with that node.
func play_at(id: StringName, at: Vector2, gain: float = 0.0, pitch: float = 1.0, follow: Node2D = null) -> AudioStreamPlayer2D:
	var f := SoundBank.family(id)
	if not _in_reach(at, f.reach):
		return null
	var v := _voice(id, _world, at) as AudioStreamPlayer2D
	if v != null:
		v.global_position = at
		v.max_distance = f.reach
		_start(v, id, gain, pitch, follow)
	return v


## Stops a voice if it still plays `id`; a voice may have gone to another sound since.
func stop(voice: Node, id: StringName) -> void:
	if playing(voice, id):
		voice.call(&"stop")
		_jobs.erase(voice)


func playing(voice: Node, id: StringName) -> bool:
	return voice != null and _jobs.has(voice) and _jobs[voice].id == id and bool(voice.get(&"playing"))


## Holds or lets go every voice: a paused match is silent.
func hold(on: bool) -> void:
	for v: Node in _world:
		v.set(&"stream_paused", on)


func _process(_delta: float) -> void:
	for v in _world:
		if v.playing:
			var follow: Variant = _jobs[v].follow if _jobs.has(v) else null
			if follow != null and is_instance_valid(follow):
				v.global_position = (follow as Node2D).global_position


func _start(v: Node, id: StringName, gain: float, pitch: float, follow: Node2D) -> void:
	var f := SoundBank.family(id)
	var takes := SoundBank.takes(id)
	v.set(&"stream", takes[_rng.randi() % takes.size()])
	v.set(&"bus", f.bus)
	v.set(&"volume_db", f.gain + gain)
	v.set(&"pitch_scale", maxf(0.05, pitch * (1.0 + _rng.randf_range(-f.jitter, f.jitter))))
	_count += 1
	_jobs[v] = {"id": id, "rank": f.rank, "at": _count, "follow": follow}
	played[id] = int(played.get(id, 0)) + 1
	v.call(&"play")


## A free voice for `id`, or one taken from a lesser sound; null when `id` has to wait its turn.
func _voice(id: StringName, from: Array, _at: Vector2) -> Node:
	if SoundBank.takes(id).is_empty() or not is_inside_tree():
		return null
	var f := SoundBank.family(id)
	var same: Array[Node] = []
	var free: Node = null
	var least: Node = null
	for v: Node in from:
		if not v.get(&"playing"):
			if free == null:
				free = v
			continue
		var job: Dictionary = _jobs.get(v, {"id": &"", "rank": -1, "at": 0})
		if job.id == id:
			same.append(v)
		if least == null or job.rank < _jobs[least].rank or (job.rank == _jobs[least].rank and job.at < _jobs[least].at):
			least = v
	if same.size() >= f.voices:
		# Its own oldest take makes room: quick guns keep their beat.
		same.sort_custom(func(a: Node, b: Node) -> bool: return _jobs[a].at < _jobs[b].at)
		return same[0]
	if free != null:
		return free
	return least if least != null and int(_jobs[least].rank) <= f.rank else null


func _in_reach(at: Vector2, reach: float) -> bool:
	return is_inside_tree() and at.distance_to(ear()) < reach


## The middle of the screen, in the world: where the player listens from.
func ear() -> Vector2:
	return get_canvas_transform().affine_inverse() * (get_viewport_rect().size * 0.5)
