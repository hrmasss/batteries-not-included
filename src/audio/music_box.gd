class_name MusicBox
extends Node
## Plays one looping tune at a time and fades between them. `duck` turns it down under the
## results and the pause menu.

const FADE := 0.7
const SILENT_DB := -50.0
const DUCK_DB := -9.0

var tune: StringName = &""

var _now: AudioStreamPlayer = null
var _ducked: bool = false


func _init() -> void:
	name = "Music"
	AudioBuses.ensure()


func play(id: StringName) -> void:
	_ducked = false
	if id == tune and _now != null:
		_fade(_now, 0.0)
		return
	tune = id
	var old := _now
	_now = null
	if old != null:
		var t := _fade(old, SILENT_DB)
		t.tween_callback(old.queue_free)
	var s := SoundBank.tune(id)
	if s == null:
		return
	_now = AudioStreamPlayer.new()
	_now.stream = s
	_now.bus = AudioBuses.MUSIC
	_now.volume_db = SILENT_DB if old != null else 0.0
	add_child(_now)
	_now.play()
	if old != null:
		_fade(_now, 0.0)


func duck(on: bool) -> void:
	if on != _ducked and _now != null:
		_ducked = on
		_fade(_now, DUCK_DB if on else 0.0)


func playing() -> bool:
	return _now != null and _now.playing


func _fade(p: AudioStreamPlayer, to: float) -> Tween:
	var t := create_tween()
	t.tween_property(p, "volume_db", to, FADE).set_trans(Tween.TRANS_SINE)
	return t
