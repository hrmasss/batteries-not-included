class_name SoundBank
extends RefCounted
## Every sound by name, and how its family plays (`assets/audio/sounds.json`). A sound is
## `<id>.wav`, or `<id>_1.wav`, `_2`... to vary it, so a new gun or toy brings its sounds as files
## and changes no code. The files are made by `art/sound/ship.py`.

const DIR := "res://assets/audio/"
const TABLE := DIR + "sounds.json"
const MAX_TAKES := 9
const DEFAULT_SURFACE := &"wood"


class Family:
	extends RefCounted
	var gain: float = 0.0
	var reach: float = 1000.0
	var jitter: float = 0.0
	var voices: int = 3
	var rank: int = 0
	var bus: StringName = AudioBuses.EFFECTS


static var _table: Dictionary = {}
static var _streams: Dictionary = {}
static var _families: Dictionary = {}
static var _surface_keys: Dictionary = {}


static func table() -> Dictionary:
	if _table.is_empty():
		var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(TABLE))
		if read is Dictionary:
			_table = read
		else:
			push_error("cannot read %s" % TABLE)
			_table = {"families": {}, "surfaces": {}, "floors": {}}
	return _table


static func has(id: StringName) -> bool:
	return not takes(id).is_empty()


## The takes of a sound; empty when there is none.
static func takes(id: StringName) -> Array[AudioStream]:
	if _streams.has(id):
		return _streams[id]
	var out: Array[AudioStream] = []
	if ResourceLoader.exists(DIR + id + ".wav"):
		out.append(load(DIR + id + ".wav"))
	else:
		for k in range(1, MAX_TAKES + 1):
			var path := "%s%s_%d.wav" % [DIR, id, k]
			if not ResourceLoader.exists(path):
				break
			out.append(load(path))
	_streams[id] = out
	return out


static func tune(id: StringName) -> AudioStream:
	var path := "%s%s_tune.ogg" % [DIR, id]
	return load(path) if ResourceLoader.exists(path) else null


## How a sound plays: every matching key's values, the longest key last.
static func family(id: StringName) -> Family:
	if _families.has(id):
		return _families[id]
	var f := Family.new()
	var rows: Dictionary = table().families
	var keys: Array = rows.keys().filter(func(k: String) -> bool: return String(id).begins_with(k))
	keys.sort_custom(func(a: String, b: String) -> bool: return a.length() < b.length())
	for k: String in keys:
		var row: Dictionary = rows[k]
		f.gain = float(row.get("gain", f.gain))
		f.reach = float(row.get("reach", f.reach))
		f.jitter = float(row.get("jitter", f.jitter))
		f.voices = int(row.get("voices", f.voices))
		f.rank = int(row.get("rank", f.rank))
		f.bus = StringName(row.get("bus", f.bus))
	_families[id] = f
	return f


## What a terrain shape is made of, from its name: `BookStack11` is paper. The map's own floor
## comes from `floors`, by the map's folder name.
static func surface(shape_name: String, map_id: String = "") -> StringName:
	if _surface_keys.is_empty():
		var s: Dictionary = table().surfaces
		for stuff: String in s:
			for key: String in s[stuff]:
				_surface_keys[key] = StringName(stuff)
	var name := shape_name.rstrip("0123456789").to_snake_case()
	if name == "floor" and table().floors.has(map_id):
		return StringName(table().floors[map_id])
	var best := ""
	for key: String in _surface_keys:
		if name.begins_with(key) and key.length() > best.length():
			best = key
	return _surface_keys.get(best, DEFAULT_SURFACE)
