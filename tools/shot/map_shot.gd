extends SceneTree
## Pictures of a map without a match: the whole of it, and what a player sees at the normal zoom.
##
##   tools/map_shot.sh <map> <out dir> [views|marks|heat=<json from tools/sim/map_check.gd>|picture=<x>,<y>,<width>] ...
##
## Always writes <map>.png, the whole map. `views` adds <map>-views.png, a sheet of play-zoom
## screens over the map. `marks` adds <map>-marks.png with the solid shapes, spawns (green) and
## pickups (yellow). `heat=` adds <map>-heat.png: where toys went (blue to white), hit each
## other (orange) and popped (red). `picture=` writes maps/<map>/picture.webp for the
## menus: the part of the map that many u wide around x, y.

const WHOLE := 2400
const VIEW := Vector2i(1280, 720)
const ZOOM := 2.0

var _view: SubViewport
var _camera: Camera2D
var _map: GameMap


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var id := args[0]
	var out := args[1]
	DirAccess.make_dir_recursive_absolute(out)
	_view = SubViewport.new()
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_view)
	_map = (load("res://maps/%s/%s.tscn" % [id, id]) as PackedScene).instantiate()
	_view.add_child(_map)
	_camera = Camera2D.new()
	_view.add_child(_camera)
	_camera.make_current()
	var b := _map.bounds
	var whole := await _shot(b.get_center(), Vector2i(WHOLE, roundi(WHOLE * b.size.y / b.size.x)), WHOLE / b.size.x)
	whole.save_png(out.path_join(id + ".png"))
	for a in args.slice(2):
		if a == "views":
			(await _views()).save_png(out.path_join(id + "-views.png"))
		elif a.begins_with("picture="):
			var v := a.trim_prefix("picture=").split_floats(",")
			await _picture(id, Vector2(v[0], v[1]), v[2])
		else:
			var marks := MapMarks.new()
			marks.map = _map
			marks.z_index = 100
			if a.begins_with("heat="):
				marks.heat = JSON.parse_string(FileAccess.get_file_as_string(a.trim_prefix("heat=")))
			_view.add_child(marks)
			(await _shot(b.get_center(), whole.get_size(), WHOLE / b.size.x)).save_png(out.path_join("%s-%s.png" % [id, a.get_slice("=", 0)]))
			marks.free()
	quit(0)


func _shot(at: Vector2, px: Vector2i, zoom: float) -> Image:
	_view.size = px
	_camera.position = at
	_camera.zoom = Vector2.ONE * zoom
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	return _view.get_texture().get_image()


## Play-zoom screens side by side, as many as cover the map, at half size.
func _views() -> Image:
	var b := _map.bounds
	var world := Vector2(VIEW) / ZOOM
	var n := Vector2i(ceili(b.size.x / world.x), ceili(b.size.y / world.y))
	var small := VIEW / 2
	var sheet := Image.create_empty(n.x * (small.x + 6), n.y * (small.y + 6), false, Image.FORMAT_RGB8)
	for j in n.y:
		for i in n.x:
			var f := Vector2(float(i) / maxi(n.x - 1, 1), float(j) / maxi(n.y - 1, 1))
			var img := await _shot(b.position + world * 0.5 + (b.size - world) * f, VIEW, ZOOM)
			img.resize(small.x, small.y, Image.INTERPOLATE_LANCZOS)
			img.convert(Image.FORMAT_RGB8)
			sheet.blit_rect(img, Rect2i(Vector2i.ZERO, small), Vector2i(i, j) * (small + Vector2i(6, 6)))
	return sheet


## The menus' picture of the map: the part of it `wide` u across around `at`.
func _picture(id: String, at: Vector2, wide: float) -> void:
	var px := Vector2i(480, 270)
	var img := await _shot(at, px * 2, px.x * 2.0 / wide)
	img.resize(px.x, px.y, Image.INTERPOLATE_LANCZOS)
	img.convert(Image.FORMAT_RGB8)
	img.save_webp("res://maps/%s/picture.webp" % id, true, 0.86)


class MapMarks extends Node2D:
	var map: GameMap
	var heat: Dictionary = {}

	func _draw() -> void:
		if not heat.is_empty():
			_heat()
			return
		for c in map.get_node("Terrain").get_children():
			if c is CollisionPolygon2D:
				draw_colored_polygon((c as CollisionPolygon2D).polygon, Color(1, 0, 1, 0.35))
		for p in map.spawn_points():
			draw_circle(p.position + Vector2(0, -20), 14, Color(0.1, 1, 0.3))
			_label(p.position, p.name)
		for p in map.pickup_points():
			draw_rect(Rect2(p.position + Vector2(-10, -24), Vector2(20, 20)), Color(1, 0.9, 0.1))
			_label(p.position, p.name)

	func _label(at: Vector2, text: String) -> void:
		draw_string_outline(ThemeDB.fallback_font, at + Vector2(-30, -36), text, 0, -1, 18, 6, Color.BLACK)
		draw_string(ThemeDB.fallback_font, at + Vector2(-30, -36), text, 0, -1, 18)

	func _heat() -> void:
		draw_rect(map.bounds, Color(0, 0, 0, 0.55))
		var cell := float(heat.cell)
		var most := 1.0
		for k: String in heat.went:
			most = maxf(most, heat.went[k])
		for k: String in heat.went:
			var v := sqrt(float(heat.went[k]) / most)
			draw_rect(Rect2(_at(k) * cell, Vector2(cell, cell)), Color.from_hsv(0.6 - 0.45 * v, 1.0 - 0.6 * v * v, 0.4 + 0.6 * v, 0.25 + 0.5 * v))
		for k: String in heat.hits:
			draw_circle((_at(k) + Vector2(0.5, 0.5)) * cell, sqrt(float(heat.hits[k])) * 1.6, Color(1, 0.5, 0, 0.55))
		for k: String in heat.pops:
			draw_circle((_at(k) + Vector2(0.5, 0.5)) * cell, sqrt(float(heat.pops[k])) * 5.0, Color(1, 0.05, 0.1, 0.8))
		for p in map.spawn_points():
			draw_arc(p.position + Vector2(0, -20), 12, 0, TAU, 20, Color(0.1, 1, 0.3), 3)
			_label(p.position, "%d" % int(heat.spawns.get(String(p.name), 0)))

	func _at(k: String) -> Vector2:
		return Vector2(float(k.get_slice(",", 0)), float(k.get_slice(",", 1)))
