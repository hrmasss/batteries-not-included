class_name AudioBuses
extends RefCounted
## The mixer: Master over Music, Effects and Voice, so each has its own volume (US-27.5). A
## limiter on Master keeps twelve guns and a rocket from crackling on a phone's speaker.

const MASTER := &"Master"
const MUSIC := &"Music"
const EFFECTS := &"Effects"
const VOICE := &"Voice"
const CEILING_DB := -0.8


static func ensure() -> void:
	for bus: StringName in [MUSIC, EFFECTS, VOICE]:
		if AudioServer.get_bus_index(bus) < 0:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, bus)
			AudioServer.set_bus_send(i, MASTER)
	var master := AudioServer.get_bus_index(MASTER)
	if AudioServer.get_bus_effect_count(master) == 0:
		var limiter := AudioEffectHardLimiter.new()
		limiter.ceiling_db = CEILING_DB
		AudioServer.add_bus_effect(master, limiter)


static func set_volume(bus: StringName, share: float) -> void:
	var i := AudioServer.get_bus_index(bus)
	if i >= 0:
		AudioServer.set_bus_volume_db(i, linear_to_db(maxf(share, 0.0001)))
		AudioServer.set_bus_mute(i, share <= 0.0)
