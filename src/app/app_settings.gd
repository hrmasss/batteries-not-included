class_name AppSettings
extends RefCounted
## The app's own choices, kept on the phone: whether the tuning overlay shows, whether the
## lessons were offered and which are done (US-35.4), and the last bootcamp setup.
## Control and camera settings are the controls task's (`ControlSettings`).

const PATH := "user://app.cfg"
## Longest name that fits a name tag and the scoreboard.
const NAME_MAX := 14

## The tuning overlay (US-37) and the debug keys, hidden unless turned on here.
var tuning_overlay: bool = false
## The lessons were offered once on first launch; never forced (US-35.4).
var lessons_offered: bool = false
var lessons_done: PackedStringArray = []
var last_bootcamp: Dictionary = {}
## The rules last hosted with (US-28.1) and the address last typed in (US-29.3).
var last_hosted: Dictionary = {}
var last_address: String = ""
## My toy, its look and my name (US-41.1). An empty name shows as "Player".
var toy: StringName = ToyCast.default_toy()
var toy_look: StringName = ToyCast.BASE
var player_name: String = ""
## The language the game speaks, one of `Say.languages()`.
var language: String = Say.FALLBACK
## Demo recordings only, set by hand in the file ([debug] autoplay=true): a bot plays the
## player's toy. No screen offers it.
var autoplay: bool = false
## Same: [debug] perf=true prints the match's cost to the log every few seconds.
var perf: bool = false

var _path: String = PATH


static func load_or_default(path: String = PATH) -> AppSettings:
	var s := AppSettings.new()
	s._path = path
	var cfg := ConfigFile.new()
	if FileAccess.file_exists(path) and cfg.load(path) == OK:
		s.tuning_overlay = bool(cfg.get_value("app", "tuning_overlay", false))
		s.lessons_offered = bool(cfg.get_value("app", "lessons_offered", false))
		var done: Variant = cfg.get_value("app", "lessons_done", PackedStringArray())
		s.lessons_done = PackedStringArray(done) if done is PackedStringArray or done is Array else PackedStringArray()
		var last: Variant = cfg.get_value("app", "last_bootcamp", {})
		s.last_bootcamp = last if last is Dictionary else {}
		var hosted: Variant = cfg.get_value("app", "last_hosted", {})
		s.last_hosted = hosted if hosted is Dictionary else {}
		s.last_address = str(cfg.get_value("app", "last_address", ""))
		# A toy or look this version does not have falls back to one it has.
		s.toy = ToyCast.toy_or_default(StringName(str(cfg.get_value("me", "toy", s.toy))))
		s.toy_look = ToyCast.look_or_base(s.toy, StringName(str(cfg.get_value("me", "look", s.toy_look))))
		s.player_name = clean_name(str(cfg.get_value("me", "name", "")))
		s.language = str(cfg.get_value("me", "language", Say.FALLBACK))
		s.autoplay = bool(cfg.get_value("debug", "autoplay", false))
		s.perf = bool(cfg.get_value("debug", "perf", false))
	return s


func save() -> Error:
	var cfg := ConfigFile.new()
	cfg.set_value("app", "tuning_overlay", tuning_overlay)
	cfg.set_value("app", "lessons_offered", lessons_offered)
	cfg.set_value("app", "lessons_done", lessons_done)
	cfg.set_value("app", "last_bootcamp", last_bootcamp)
	cfg.set_value("app", "last_hosted", last_hosted)
	cfg.set_value("app", "last_address", last_address)
	cfg.set_value("me", "toy", String(toy))
	cfg.set_value("me", "look", String(toy_look))
	cfg.set_value("me", "name", player_name)
	cfg.set_value("me", "language", language)
	if autoplay:
		cfg.set_value("debug", "autoplay", true)
	if perf:
		cfg.set_value("debug", "perf", true)
	return cfg.save(_path)


## The name others see.
func shown_name() -> String:
	return player_name if player_name != "" else Say.line("common.me")


## One line, no control characters, no spaces at the ends, at most `NAME_MAX` long.
static func clean_name(text: String) -> String:
	var out := ""
	for c in text:
		if c.unicode_at(0) >= 32 and c.unicode_at(0) != 127:
			out += c
	return out.strip_edges().left(NAME_MAX).strip_edges()


func mark_lesson_done(id: StringName) -> void:
	if not lessons_done.has(String(id)):
		lessons_done.append(String(id))
		save()
