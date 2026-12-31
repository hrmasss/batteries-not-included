class_name ToyCast
extends RefCounted
## The toys a player can pick and their looks, read from `assets/toys/` (docs/art-in-game.md,
## "Toys and looks"). A look is data: a picture, a rig file and one row in the toy's `toy.json`.
## Nothing here or anywhere else names a look, so a new one needs no code (US-41.1).
##
## Looks change what a toy looks like, never how it plays (US-41.3): the sim carries the two
## names (`SimToy.toy_type`, `SimToy.toy_look`) and reads neither.

const DIR := "res://assets/toys/"
const BASE := &"base"

static var _json: Dictionary = {}


## Every toy id, in picker order.
static func toys() -> Array[StringName]:
	var out: Array[StringName] = []
	for t: String in _read("cast.json").get("toys", []):
		out.append(StringName(t))
	return out


static func default_toy() -> StringName:
	return StringName(_read("cast.json").get("default", "soldier"))


static func has(toy: StringName, look: StringName = BASE) -> bool:
	return toys().has(toy) and not _row(toy, look).is_empty()


## The toy to draw for a name that may come from another phone or an older save: itself when it
## is known, else the default one.
static func toy_or_default(toy: StringName) -> StringName:
	return toy if toys().has(toy) else default_toy()


## The look to draw: itself when the toy has it, else the toy's own base look.
static func look_or_base(toy: StringName, look: StringName) -> StringName:
	return look if has(toy, look) else BASE


## The toy's own settings: title, scale, pop.
static func info(toy: StringName) -> Dictionary:
	return _read("%s/toy.json" % toy)


static func title(toy: StringName) -> String:
	return info(toy).get("title", String(toy))


## Look ids of a toy, in picker order, `base` first.
static func looks(toy: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	for r: Dictionary in info(toy).get("looks", []):
		out.append(StringName(r.id))
	return out


static func look_title(toy: StringName, look: StringName) -> String:
	return _row(toy, look).get("title", String(look))


## Toys for `count` bots, [toy, look] each, in an order set by `seed_value`: every six are six
## different toys, and the player's own toy comes last. Cosmetic only.
static func deal(count: int, seed_value: int, mine: StringName = &"") -> Array[Array]:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var out: Array[Array] = []
	var pool: Array[StringName] = []
	while out.size() < count:
		if pool.is_empty():
			pool = toys()
			for i in range(pool.size() - 1, 0, -1):
				var j := rng.randi_range(0, i)
				var t := pool[i]
				pool[i] = pool[j]
				pool[j] = t
			if pool.has(mine):
				pool.erase(mine)
				pool.push_front(mine)
		var toy: StringName = pool.pop_back()
		var all := looks(toy)
		out.append([toy, all[rng.randi_range(0, all.size() - 1)]])
	return out


## The rig a look is drawn with. A colour variant ("of") shares the other look's.
static func rig_data(toy: StringName, look: StringName) -> Dictionary:
	return _read("%s/looks/%s.json" % [toy, _row(toy, look).get("of", look)])


static func clips(toy: StringName) -> Dictionary:
	return _read("%s/clips.json" % toy)


## The pieces that fly out of a toy when it pops; how they fly is `pop` in its `toy.json`.
static func bits(toy: StringName) -> Dictionary:
	return _read("%s/bits.json" % toy)


## The look's picture, straight from the shipped file.
static func picture(toy: StringName, look: StringName) -> Image:
	return load_picture(DIR + "%s/looks/%s.webp" % [toy, look])


static func load_picture(path: String) -> Image:
	var img := Image.new()
	var err := img.load_webp_from_buffer(FileAccess.get_file_as_bytes(path))
	if err != OK:
		push_error("ToyCast: cannot read %s (%s)" % [path, error_string(err)])
		return Image.create_empty(4, 4, false, Image.FORMAT_RGBA8)
	img.convert(Image.FORMAT_RGBA8)
	return img


static func _row(toy: StringName, look: StringName) -> Dictionary:
	for r: Dictionary in info(toy).get("looks", []):
		if r.id == String(look):
			return r
	return {}


static func _read(path: String) -> Dictionary:
	if not _json.has(path):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + path))
		if not parsed is Dictionary:
			push_error("ToyCast: cannot read %s" % path)
			parsed = {}
		_json[path] = parsed
	return _json[path]
