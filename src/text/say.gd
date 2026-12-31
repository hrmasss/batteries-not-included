class_name Say
extends RefCounted
## Every word the game shows, from `data/text/<language>.json` (US-42.3). Code names a line by its
## key; a new language is a new file with the same keys, and nothing else changes. A key missing
## from a language falls back to English, and a key missing there shows as itself so it is seen.

const DIR := "res://data/text"
const FALLBACK := "en"

static var language: String = FALLBACK:
	set(v):
		language = v if languages().has(v) else FALLBACK

static var _lines: Dictionary = {}
static var _languages: PackedStringArray = []


## Languages that have a file, English first.
static func languages() -> PackedStringArray:
	if _languages.is_empty():
		for f in DirAccess.get_files_at(DIR):
			if f.get_extension() == "json":
				_languages.append(f.get_basename())
		_languages.sort()
		_languages.erase(FALLBACK)
		_languages.insert(0, FALLBACK)
	return _languages


## What a language calls itself.
static func language_name(id: String) -> String:
	return str(_table(id).get("language", id))


## The line for `key`, with `{name}` marks filled from `values`.
static func line(key: String, values: Dictionary = {}) -> String:
	var found: Variant = _table(language).get(key)
	if found == null and language != FALLBACK:
		found = _table(FALLBACK).get(key)
	if found == null:
		push_warning("no text for %s" % key)
		return key
	return str(found).format(values) if not values.is_empty() else str(found)


## A line that counts: `<key>.one` for 1, else `<key>.many`, with `{n}` filled.
static func count(key: String, n: int, values: Dictionary = {}) -> String:
	var v := values.duplicate()
	v["n"] = n
	return line(key + (".one" if n == 1 else ".many"), v)


static func has(key: String, id: String = FALLBACK) -> bool:
	return _table(id).has(key)


static func keys(id: String = FALLBACK) -> Array:
	return _table(id).keys()


## A language's lines with their groups joined by dots.
static func _table(id: String) -> Dictionary:
	if not _lines.has(id):
		var out := {}
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR.path_join(id + ".json")))
		if parsed is Dictionary:
			_flatten(parsed, "", out)
		else:
			push_error("cannot read the text file for %s" % id)
		_lines[id] = out
	return _lines[id]


static func _flatten(from: Dictionary, prefix: String, out: Dictionary) -> void:
	for k: String in from:
		if from[k] is Dictionary:
			_flatten(from[k], prefix + k + ".", out)
		else:
			out[prefix + k] = from[k]
