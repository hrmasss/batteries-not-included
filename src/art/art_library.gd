class_name ArtLibrary
extends RefCounted
## The art's metadata (weapons.json, fx.json, pickups.json, kit.json) and the sheets built from
## it. Pieces are named by their path under `assets/` without `.svg`, for example `fx/tracer`.
## Toys come from `ToyCast` and join the `actors` sheet when one is worn (`ToyRig`).

const ASSETS := "res://assets/"
## Our weapon art by the weapon table's id (T-50), where the two differ.
const WEAPON_ART := {&"pump_shotgun": &"shotgun"}
## Soft round shadow under a toy, made here rather than drawn as a shape so toys keep one batch.
const SHADOW := &"shadow"

static var _json: Dictionary = {}


static func data(path: String) -> Dictionary:
	if not _json.has(path):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(ASSETS + path))
		_json[path] = parsed if parsed is Dictionary else {}
	return _json[path]


static func weapons() -> Dictionary:
	return data("weapons/weapons.json").get("weapons", {})


static func fx() -> Dictionary:
	return data("fx/fx.json").get("fx", {})


static func pickups() -> Dictionary:
	return data("pickups/pickups.json").get("pickups", {})


static func kit() -> Dictionary:
	return data("maps/bedroom/kit.json").get("pieces", {})


## Weapon art entry for a weapon id, or empty.
static func weapon(id: StringName) -> Dictionary:
	return weapons().get(String(WEAPON_ART.get(id, id)), {})


static func weapon_piece(id: StringName) -> StringName:
	var w := weapon(id)
	return StringName("weapons/" + String(w.file).get_basename()) if not w.is_empty() else &""


static func fx_piece(name: String) -> StringName:
	return StringName("fx/" + name)


## Toys, weapons and effects: one sheet, so a fight draws from one texture. Toys are added to it
## as they are worn.
static func actors() -> ArtAtlas:
	var files := {}
	for id: String in weapons():
		files[weapon_piece(StringName(id))] = weapon_source(weapons()[id])
	for id: String in fx():
		files[fx_piece(id)] = _picture("fx", fx()[id])
	for id: String in pickups():
		files[StringName("pickups/" + id)] = _picture("pickups", pickups()[id])
	var a := ArtAtlas.sheet("actors", files, 1.0, true)
	if not a.has(SHADOW):
		a.add([[SHADOW, _shadow(), Vector2(64, 64)]])
	return a


## Where a weapon's picture comes from, as `ArtAtlas.raster` takes it.
static func weapon_source(w: Dictionary) -> Variant:
	return _picture("weapons", w)


## A shipped picture and its size in author px, from its entry in the folder's json.
static func _picture(folder: String, d: Dictionary) -> Array:
	return [ASSETS + folder + "/" + String(d.file), _point(d, "size")]


static func _shadow() -> Image:
	var img := Image.create_empty(32, 32, false, Image.FORMAT_RGBA8)
	for y in 32:
		for x in 32:
			var d := Vector2(x - 15.5, y - 15.5).length() / 16.0
			img.set_pixel(x, y, Color(1, 1, 1, smoothstep(1.0, 0.45, d)))
	return img


## The bedroom's playable pieces (props, tiles) at full density, and its backdrop and light
## pieces at a lower one: muted art that is meant to read soft.
static func bedroom(backdrop: bool) -> ArtAtlas:
	var files := {}
	var k := kit()
	for id: String in k:
		var is_back: bool = k[id].kind == "backdrop" or k[id].kind == "light"
		if is_back == backdrop:
			files[StringName(id)] = ASSETS + "maps/bedroom/" + k[id].file
	return ArtAtlas.sheet("bedroom_back" if backdrop else "bedroom", files, 0.75 if backdrop else 1.0)


## A weapon's points, author px from the file's top-left.
static func weapon_grip(w: Dictionary) -> Vector2:
	return _point(w, "grip")


static func weapon_muzzle(w: Dictionary) -> Vector2:
	return _point(w, "muzzle")


static func weapon_support(w: Dictionary) -> Vector2:
	return _point(w, "support") if w.has("support") else _point(w, "grip")


static func _point(d: Dictionary, k: String) -> Vector2:
	var a: Array = d.get(k, [0, 0])
	return Vector2(float(a[0]), float(a[1]))
