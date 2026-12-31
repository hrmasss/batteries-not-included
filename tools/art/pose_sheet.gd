extends SceneTree
## Renders the toys in the game's own ToyView on one sheet, a row per toy: stand, run, jump,
## fly, crouch, aim, recoil, hurt, dual guns, bare hands, a floating gun, team marks, and the
## hitbox over the drawing. For eyeballing the rigs and for proof. Needs a display:
##
##   xvfb-run -a godot --path . --resolution 1920x1080 -s tools/art/pose_sheet.gd -- <out.png> [cells] [toys] [looks]
##
## cells: `all` or names from CELLS, comma separated. toys: `all` or ids. looks: `base`, `all`.

const CELL := Vector2(62, 60)
var CELLS := {
	"stand": {},
	"run": {"vel": Vector2(137, 0), "stick": Vector2(1, 0)},
	"back": {"vel": Vector2(-90, 0), "stick": Vector2(-1, 0)},
	"jump": {"air": true, "vel": Vector2(60, -200)},
	"fall": {"air": true, "vel": Vector2(40, 220)},
	"fly": {"fly": true, "stick": Vector2(0.6, 0.8), "vel": Vector2(150, -120)},
	"crouch": {"crouch": true},
	"up": {"aim": Vector2(0.3, -0.95)},
	"upfwd": {"aim": Vector2(0.75, -0.65)},
	"up30": {"aim": Vector2(0.87, -0.5)},
	"up pistol": {"aim": Vector2(0.3, -0.95), "weapons": [&"pistol"]},
	"up rifle": {"aim": Vector2(0.5, -0.87), "weapons": [&"assault_rifle"]},
	"down": {"aim": Vector2(0.6, 0.8)},
	"left": {"aim": Vector2(-1, -0.15)},
	"recoil": {"kick": true},
	"hurt": {"flinch": true},
	"pistol": {"weapons": [&"pistol"]},
	"dual": {"weapons": [&"pistol", &"uzi"]},
	"bare": {"weapons": [], "vel": Vector2(137, 0), "stick": Vector2(1, 0)},
	"float": {"handless": true},
	"shotgun": {"weapons": [&"pump_shotgun"]},
	"rocket": {"weapons": [&"rocket_launcher"]},
	"sniper": {"weapons": [&"sniper_rifle"]},
	"team1": {"team": 1}, "team2": {"team": 2}, "team3": {"team": 3}, "team4": {"team": 4},
	"hit stand": {"hit": true, "team": 0}, "hit run": {"hit": true, "team": 0, "vel": Vector2(137, 0), "stick": Vector2(1, 0)},
	"hit fly": {"hit": true, "team": 0, "fly": true, "stick": Vector2(0.6, 0.8), "vel": Vector2(150, -120)},
	"hit crouch": {"hit": true, "team": 0, "crouch": true},
}

var _out := ""
var _frames := 0
var _views: Array = []
var _rules: Ruleset
var _table: WeaponTable


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0] if args.size() > 0 else "user://pose_sheet.png"
	var cells: Array = CELLS.keys().slice(0, 17) if args.size() < 2 else (CELLS.keys() if args[1] == "all" else Array(args[1].split(",")))
	var toys: Array = ToyCast.toys() if args.size() < 3 or args[2] == "all" else Array(args[2].split(","))
	var rows := []
	for t: String in toys:
		for l in (ToyCast.looks(t) if args.size() > 3 and args[3] == "all" else [&"base"]):
			rows.append([StringName(t), l])
	var size := Vector2(DisplayServer.window_get_size())
	var want := Vector2(cells.size(), rows.size()) * CELL
	var zoom := minf(size.x / want.x, size.y / want.y)
	ArtAtlas.set_density_for_screen(360.0 * zoom)
	RenderingServer.set_default_clear_color(Color("cfc6b4"))
	_rules = RulesetLoader.load_dir(RulesetLoader.STANDARD_DIR).ruleset
	_table = _rules.weapons
	var cam := Camera2D.new()
	cam.zoom = Vector2(zoom, zoom)
	cam.position = want * 0.5
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	root.add_child(cam)
	cam.make_current.call_deferred()
	for r in rows.size():
		for i in cells.size():
			_add(cells[i], CELLS[cells[i]], Vector2(i + 0.46, r + 0.68) * CELL, rows[r][0], rows[r][1])


func _add(label: String, o: Dictionary, at: Vector2, toy: StringName, look: StringName) -> void:
	var t := SimToy.new()
	t.build(_rules)
	t.toy_type = toy
	t.toy_look = look
	t.position = at
	t.prev_position = at
	t.battery_max = 100.0
	t.battery = 100.0
	t.foot_contact = not o.get("air", false) and not o.get("fly", false)
	t.velocity = o.get("vel", Vector2.ZERO)
	t.stick = o.get("stick", Vector2.ZERO)
	t.stick_held = t.stick != Vector2.ZERO
	if o.get("fly", false):
		t.jetpack_on = true
		t.thrust = 0.9
	if o.get("crouch", false):
		t.set_crouched(true)
	root.add_child(t)
	var f := Fighter.new()
	f.toy = t
	f.team = int(o.get("team", 1 + _views.size() % 4))
	f.aim = (o.get("aim", Vector2(1, -0.05)) as Vector2).normalized()
	for id: StringName in o.get("weapons", [&"smg"]):
		f.weapons.append(WeaponItem.fresh(_table.get_def(id)))
	var v := ToyView.new(t, _rules)
	v.fixed_fighter = f
	v.show_hitboxes = o.get("hit", false)
	v.animator.handless = o.get("handless", false)
	root.add_child(v)
	var l := Label.new()
	l.text = label
	l.position = at + Vector2(-26, 14)
	l.scale = Vector2(0.2, 0.2)
	l.add_theme_color_override("font_color", Color("3a3442"))
	l.add_theme_font_size_override("font_size", 26)
	root.add_child(l)
	_views.append([v, o])


func _process(_delta: float) -> bool:
	_frames += 1
	for e: Array in _views:
		var v: ToyView = e[0]
		var o: Dictionary = e[1]
		if _frames == 40 and o.get("kick", false):
			v.animator.kick()
		if _frames == 39 and o.get("flinch", false):
			v.animator.flinch(v.toy.position.x + 50.0, v.toy.position.x)
		v.sync(1.0, 1.0 / 60.0)
	if _frames == 41:
		root.get_viewport().get_texture().get_image().save_png(_out)
		print("saved ", _out)
		return true
	return false
