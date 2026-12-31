class_name UiSkin
extends RefCounted
## What the screens are made of: frames that stretch, icons, dishes, all on one sheet drawn by
## `art/ui/ship.py` (assets/ui/ui.webp, ui.json), plus the big pictures beside it. One sheet, so
## the whole match display draws from one texture.
##
## Pieces are named as in ui.json: `frame/gold`, `icon/play`, `round/disc`. Sizes are UI units
## (the canvas is 360 tall); the sheet holds `texels` px per unit.

const DIR := "res://assets/ui/"

class Piece:
	var src: Rect2
	## How far in the corners reach, sheet px; 0 for a piece that does not stretch.
	var edge: float = 0.0
	## Its own size, UI units.
	var size: Vector2

static var _pieces: Dictionary = {}
static var _texels: float = 3.0
static var _sheet: Texture2D
static var _boxes: Dictionary = {}


static func sheet() -> Texture2D:
	if _sheet == null:
		_sheet = load(DIR + "ui.webp")
	return _sheet


static func piece(name: String) -> Piece:
	if _pieces.is_empty():
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "ui.json"))
		_texels = float(d.texels)
		for k: String in d.pieces:
			var p := Piece.new()
			var at: Array = d.pieces[k].at
			p.src = Rect2(at[0], at[1], at[2], at[3])
			p.edge = float(d.pieces[k].get("edge", 0.0))
			p.size = p.src.size / _texels
			_pieces[k] = p
	assert(_pieces.has(name), "no screen piece %s" % name)
	return _pieces.get(name)


static func has(name: String) -> bool:
	piece("icon/play")
	return _pieces.has(name)


## Draws a stretching frame over `rect`. A frame smaller than its own corners shrinks them.
static func frame(item: RID, name: String, rect: Rect2, tint: Color = Color.WHITE) -> void:
	var p := piece(name)
	if p == null or rect.size.x <= 0.0 or rect.size.y <= 0.0:
		return
	var k := minf(1.0 / _texels, minf(rect.size.x, rect.size.y) / maxf(2.0 * p.edge + 1.0, 1.0))
	RenderingServer.canvas_item_add_set_transform(item, Transform2D(0.0, Vector2(k, k), 0.0, rect.position))
	RenderingServer.canvas_item_add_nine_patch(item, Rect2(Vector2.ZERO, rect.size / k), p.src, sheet().get_rid(), Vector2(p.edge, p.edge), Vector2(p.edge, p.edge), RenderingServer.NINE_PATCH_STRETCH, RenderingServer.NINE_PATCH_STRETCH, true, tint)
	RenderingServer.canvas_item_add_set_transform(item, Transform2D.IDENTITY)


## Draws an icon or a dish centred on `c`, `size` units across.
static func put(ci: CanvasItem, name: String, c: Vector2, size: float, tint: Color = Color.WHITE) -> void:
	var p := piece(name)
	if p == null:
		return
	var s := p.size * (size / maxf(p.size.x, p.size.y))
	ci.draw_texture_rect_region(sheet(), Rect2(c - s * 0.5, s), p.src, tint)


## A gun, grenade or pickup from the match's own art, fitted into `rect`. False when it has none.
static func prop(ci: CanvasItem, name: StringName, rect: Rect2, tint: Color = Color.WHITE) -> bool:
	var a := ArtLibrary.actors()
	if name == &"" or not a.has(name):
		return false
	var size := a.size_of(name)
	var k := minf(rect.size.x / size.x, rect.size.y / size.y)
	ci.draw_texture_rect_region(a.texture, Rect2(rect.get_center() - size * k * 0.5, size * k), a.regions[name], tint)
	return true


## A frame as a style box, for themed controls. `margins` are left, top, right, bottom.
static func box(name: String, margins: Vector4 = Vector4(12, 6, 12, 9)) -> SkinBox:
	var key := [name, margins]
	if not _boxes.has(key):
		var b := SkinBox.new()
		b.piece = "frame/" + name
		b.content_margin_left = margins.x
		b.content_margin_top = margins.y
		b.content_margin_right = margins.z
		b.content_margin_bottom = margins.w
		_boxes[key] = b
	return _boxes[key]


## One icon as a texture, for a button or a TextureRect.
static func texture(name: String) -> AtlasTexture:
	var t := AtlasTexture.new()
	t.atlas = sheet()
	t.region = piece(name).src
	return t


## One of the big pictures: logo, ribbon, winged, cup, badge, bedroom, camp. Whoever draws it keeps
## it, so it leaves memory with its screen.
static func picture(name: String) -> Texture2D:
	return load(DIR + name + ".webp")


## A big picture's size, UI units.
static func picture_size(name: String) -> Vector2:
	piece("icon/play")
	return Vector2(picture(name).get_size()) / _texels
