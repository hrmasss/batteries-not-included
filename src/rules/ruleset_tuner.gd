class_name RulesetTuner
extends RefCounted
## Changes a ruleset's values one by one while a match runs on it (US-37.1), and saves and loads
## it as a ruleset directory (US-37.3). It takes only values the loader would take: in range,
## and in order with the values they belong to.
##
## A group is one of `RulesetSchema.GROUPS`, or a weapon's id for its row of the table.

## The group that changed, or "" for all of them.
signal changed(group: String)

## One step up or down, as a share of the value.
const STEP := 0.05
const TUNED_DIR := "user://rulesets/tuned"

var rules: Ruleset


func _init(ruleset: Ruleset) -> void:
	rules = ruleset


## A ruleset of its own, weapons and bots too, so that tuning it changes no other match.
static func own_copy(r: Ruleset) -> Ruleset:
	var texts := RulesetLoader.to_texts(r)
	return RulesetLoader.from_texts(texts).ruleset


func groups() -> PackedStringArray:
	var out := RulesetSchema.GROUPS.duplicate()
	for id in rules.weapons.ids():
		out.append(String(id))
	return out


## The values of a group: key, tid, type, min, max, unit, what.
func fields(group: String) -> Array[Dictionary]:
	if not rules.weapons.has(StringName(group)):
		return RulesetSchema.fields_in(group)
	var out: Array[Dictionary] = []
	for f: Dictionary in WeaponTable.FIELDS:
		out.append(f.merged({"tid": "T-50", "what": f.key}))
	return out


func value(group: String, key: String) -> Variant:
	return _holder(group).get(key)


## Sets one value. Returns why it was refused, or "".
func put(group: String, key: String, v: Variant) -> String:
	var f := _field(group, key)
	if f.is_empty():
		return key
	var now: Variant = value(group, key)
	var next: Variant = bool(v) if f.type == TYPE_BOOL else int(clampf(float(v), f.min, f.max)) if f.type == TYPE_INT else clampf(float(v), f.min, f.max)
	if typeof(next) == TYPE_FLOAT and not is_finite(next):
		return key
	_holder(group).set(key, next)
	var checked := RulesetLoader.from_texts(RulesetLoader.to_texts(rules))
	if not checked.ok():
		_holder(group).set(key, now)
		return checked.errors[0]
	changed.emit(group)
	return ""


## One step up (1) or down (-1).
func nudge(group: String, key: String, way: int) -> String:
	var f := _field(group, key)
	var now: Variant = value(group, key)
	if f.type == TYPE_BOOL:
		return put(group, key, not now)
	if f.type == TYPE_INT:
		return put(group, key, int(now) + way * maxi(1, roundi(int(now) * STEP)))
	return put(group, key, float(now) + way * _step(float(now), f))


## Takes every value of another ruleset. The weapons keep their objects, so guns already in the
## match change with them.
func take(from: Ruleset) -> void:
	for f: Dictionary in RulesetSchema.FIELDS:
		rules.set(f.key, from.get(f.key))
	for id in from.weapons.ids():
		var def := rules.weapons.get_def(id)
		if def == null:
			continue
		for f: Dictionary in WeaponTable.FIELDS:
			def.set(f.key, from.weapons.get_def(id).get(f.key))
	changed.emit("")


func save(dir: String = TUNED_DIR) -> Error:
	var out := own_copy(rules)
	out.id = "tuned"
	out.name = "Tuned"
	return RulesetLoader.save_dir(out, dir)


## Loads a saved ruleset into the running one. Returns what was wrong with it, or nothing.
func load_saved(dir: String = TUNED_DIR) -> PackedStringArray:
	var got := RulesetLoader.load_dir(dir)
	if got.ok():
		take(got.ruleset)
	return got.errors


## The values that differ from another ruleset, as "group.key: theirs -> ours".
func differences(from: Ruleset) -> PackedStringArray:
	var out: PackedStringArray = []
	var other := RulesetTuner.new(from)
	for g in groups():
		if not RulesetSchema.GROUPS.has(g) and not from.weapons.has(StringName(g)):
			continue
		for f in fields(g):
			var a: Variant = other.value(g, f.key)
			var b: Variant = value(g, f.key)
			if a != b:
				out.append("%s.%s: %s -> %s" % [g, f.key, a, b])
	return out


func _holder(group: String) -> Object:
	var def := rules.weapons.get_def(StringName(group))
	return def if def != null else rules


func _field(group: String, key: String) -> Dictionary:
	for f in fields(group):
		if f.key == key:
			return f
	return {}


## Twentieths of the value on a round number, so 180 goes to 190 and not to 189.
static func _step(now: float, f: Dictionary) -> float:
	var raw := absf(now) * STEP
	if raw < 0.0001:
		return 0.05 if float(f.max) <= 1.0 else 1.0
	var size := pow(10.0, floorf(log(raw) / log(10.0)))
	for k in [1.0, 2.0, 5.0]:
		if raw <= k * size:
			return k * size
	return 10.0 * size
