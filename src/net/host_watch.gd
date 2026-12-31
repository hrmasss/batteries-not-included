class_name HostWatch
extends RefCounted
## US-34.5: the host's phone runs the match, so nothing can stop a host that breaks its own
## rules. Every phone can see it, though: this holds what the host says about the host's own
## toy against the ruleset, and puts what cannot be in the match log. Each kind is said once.

## Room for blasts, falls and packets close together before anything is called impossible.
const SPEED_SPARE := 3.0
const FIRE_SPARE := 1.5
const SAMPLES_TO_TELL := 3

var toy_id: int = 0
var who: String = ""
var rules: Ruleset
var tell: Callable

var _last: NetCodec.ToySample
var _too_fast: int = 0
var _shots: Dictionary = {}
var _told: Dictionary = {}


func _init(ruleset: Ruleset, on_break: Callable) -> void:
	rules = ruleset
	tell = on_break


## Another phone hosts now: watch that one.
func watch(id: int, name: String) -> void:
	if id != toy_id:
		_last = null
		_too_fast = 0
		_shots.clear()
		_told.clear()
	toy_id = id
	who = name


func on_sample(s: NetCodec.ToySample) -> void:
	if s.id != toy_id:
		return
	if _last != null and _last.deaths == s.deaths and s.tick > _last.tick and _last.flags & s.flags & NetCodec.F.ACTIVE != 0:
		var speed := s.pos.distance_to(_last.pos) / ((s.tick - _last.tick) * SimClock.TICK)
		_too_fast = _too_fast + 1 if speed > rules.top_speed * SPEED_SPARE else 0
		if _too_fast >= SAMPLES_TO_TELL:
			_say(&"speed", "moved faster than the rules allow")
	_last = s


func on_event(e: Dictionary) -> void:
	if e.type != &"shot" or int(e.toy) != toy_id:
		return
	var def := rules.weapons.get_def(e.weapon)
	if def == null:
		return
	var gap: float = def.burst_gap if def.burst > 1 else def.interval
	var key := "%s%s" % [e.weapon, e.off_hand]
	var list: Array = _shots.get_or_add(key, [])
	list.append(int(e.tick))
	while list[0] <= int(e.tick) - SimClock.TICK_RATE:
		list.pop_front()
	if list.size() > ceili(FIRE_SPARE / maxf(gap, SimClock.TICK)) + 2:
		_say(&"fire", "fired faster than the weapon allows")


func _say(kind: StringName, what: String) -> void:
	if not _told.has(kind):
		_told[kind] = true
		tell.call("%s, who hosts, %s" % [who, what])
