class_name ArtAtlas
extends RefCounted
## One texture holding many pieces of art, rasterized from SVGs when first asked
## for (Godot's own SVG renderer, the one `art/tools/check.py` checks against librsvg).
##
## Why at load and not as imported textures: one texture per family means a whole toy, its gun
## and its flash draw as one batch, and the raster density follows the screen (a 720 px phone
## does not pay for 1440 px art). The SVGs are imported as "keep", so they ship as they are.
##
## Units: the art is drawn in author px, 8 per world unit `u` (assets/README.md). A sheet keeps
## `texels_per_u` texels per u; `draw()` takes author-px rectangles, so callers never see texels.

const AUTHOR_PX_PER_U := 8.0
## Gap between pieces, texels: room for mipmaps without bleeding.
const PAD := 8
const MAX_WIDTH := 4096
## Narrowest sheet that pieces are added to later: many looks must not make it too tall.
const GROWING_WIDTH := 2048

## Sheets by key, built once per run.
static var _sheets: Dictionary = {}
## Texels per u for sheets built from now on. `set_density_for_screen` picks it.
static var texels_per_u: float = 3.0

var key: String = ""
var texture: ImageTexture:
	get:
		if _stale:
			_commit()
		return _texture
## Piece name -> Rect2 in texels.
var regions: Dictionary = {}
## Piece name -> size in author px (the SVG's own size).
var sizes: Dictionary = {}
var density: float = 3.0
## Milliseconds the build took, for the perf note.
var build_ms: int = 0
## More pieces come later (toys and their looks).
var growing: bool = false

var _texture: ImageTexture
var _sheet: Image
var _stale: bool = false
var _width: int = 0
## The lowest shelf, still open: where its next piece goes, its top and its height.
var _next_x: int = PAD
var _shelf_y: int = PAD
var _shelf_h: int = 0


## Texels per u that match the screen: the standard view is 360 u tall (T-88), so a 1080 px tall
## screen shows 3 px per u. Kept between 2 and 4.
static func set_density_for_screen(screen_height: float) -> void:
	texels_per_u = clampf(roundf(screen_height / 360.0 * 2.0) / 2.0, 2.0, 4.0)


## Draws art finer or coarser from now on: the graphics quality setting. Call it between matches,
## since every sheet is built again.
static func use_texels(texels: float) -> void:
	if texels_per_u != texels:
		texels_per_u = texels
		clear()


## The sheet for `key`, built from `files` on first use: piece name -> res:// path of an SVG, or
## [path of a .webp, its size in author px, and if it can do with less than full density, how much].
## `scale` multiplies the density, for art that may be softer (a muted backdrop).
static func sheet(sheet_key: String, files: Dictionary, scale: float = 1.0, grows: bool = false) -> ArtAtlas:
	if _sheets.has(sheet_key):
		return _sheets[sheet_key]
	var a := ArtAtlas.new()
	a.key = sheet_key
	a.density = texels_per_u * scale
	a.growing = grows
	a._build(files)
	_sheets[sheet_key] = a
	return a


## Drops every built sheet (tests, or a density change).
static func clear() -> void:
	_sheets.clear()


func has(piece: StringName) -> bool:
	return regions.has(piece)


## Size of a piece in author px.
func size_of(piece: StringName) -> Vector2:
	return sizes.get(piece, Vector2.ZERO)


## Draws a piece onto `ci` with its top-left at `at` (author px in ci's current transform),
## optionally scaled. Callers set the transform with `draw_set_transform_matrix`.
func draw(ci: CanvasItem, piece: StringName, at: Vector2 = Vector2.ZERO, modulate: Color = Color.WHITE, scale: Vector2 = Vector2.ONE) -> void:
	var src: Rect2 = regions.get(piece, Rect2())
	if src.size == Vector2.ZERO:
		return
	ci.draw_texture_rect_region(texture, Rect2(at, size_of(piece) * scale), src, modulate)


func _build(files: Dictionary) -> void:
	var t0 := Time.get_ticks_msec()
	var images: Array = []
	for piece: StringName in files:
		var img := raster(files[piece], density)
		if img != null:
			images.append([piece, img, files[piece][1] if files[piece] is Array else Vector2(img.get_size()) * AUTHOR_PX_PER_U / density])
	add(images)
	_commit()
	build_ms = Time.get_ticks_msec() - t0


## A piece's image at `texels` per u, from an SVG's path or a [.webp path, author size, detail], or null.
static func raster(source: Variant, texels: float) -> Image:
	return raster_picture(source[0], source[1], texels * (source[2] if source.size() > 2 else 1.0)) if source is Array else raster_svg(source, texels)


## A .webp prop at `texels` per u. `size` is its size in author px, from its json.
static func raster_picture(path: String, size: Vector2, texels: float) -> Image:
	var img := Image.new()
	var err := img.load_webp_from_buffer(FileAccess.get_file_as_bytes(path))
	if err != OK:
		push_error("ArtAtlas: cannot read %s (%s)" % [path, error_string(err)])
		return null
	img.convert(Image.FORMAT_RGBA8)
	img.fix_alpha_edges()
	var to := Vector2i((size * texels / AUTHOR_PX_PER_U).ceil())
	if to != img.get_size():
		# Halve first: a plain resize skips texels when it shrinks this much.
		while img.get_width() >= to.x * 2 and img.get_height() >= to.y * 2:
			img.shrink_x2()
		img.resize(to.x, to.y, Image.INTERPOLATE_CUBIC)
	return img


## An SVG drawn at `texels` per u, or null.
static func raster_svg(path: String, texels: float) -> Image:
	var src := FileAccess.get_file_as_string(path)
	if src.is_empty():
		push_error("ArtAtlas: cannot read %s" % path)
		return null
	var img := Image.new()
	var err := img.load_svg_from_string(src, texels / AUTHOR_PX_PER_U)
	if err != OK:
		push_error("ArtAtlas: cannot raster %s (%s)" % [path, error_string(err)])
		return null
	img.convert(Image.FORMAT_RGBA8)
	return img


## Puts more pieces on the sheet, below what is there: [piece, Image at the sheet's density,
## size in author px]. Pieces keep their places; the texture is made again on its next use.
func add(images: Array) -> void:
	if images.is_empty():
		return
	# Shelf packing, tallest first.
	images.sort_custom(func(a: Array, b: Array) -> bool: return (a[1] as Image).get_height() > (b[1] as Image).get_height())
	if _sheet == null:
		var widest := 0
		var area := 0.0
		for e: Array in images:
			var im: Image = e[1]
			widest = maxi(widest, im.get_width() + PAD * 2)
			area += (im.get_width() + PAD) * (im.get_height() + PAD)
		# Near square: GPUs cap each side, not the area.
		var w := maxi(maxi(widest, int(sqrt(area) * 1.15)), GROWING_WIDTH if growing else 0)
		_width = clampi((maxi(w, 256) + 3) / 4 * 4, 256, MAX_WIDTH)
	var x := _next_x
	var y := _shelf_y
	var row := _shelf_h
	var places: Array[Vector2i] = []
	for e: Array in images:
		var img: Image = e[1]
		if x + img.get_width() + PAD > _width:
			x = PAD
			y += row + PAD
			row = 0
		places.append(Vector2i(x, y))
		x += img.get_width() + PAD
		row = maxi(row, img.get_height())
	_next_x = x
	_shelf_y = y
	_shelf_h = row
	var grown := Image.create_empty(_width, (y + row + PAD + 3) / 4 * 4, false, Image.FORMAT_RGBA8)
	if _sheet != null:
		grown.blit_rect(_sheet, Rect2i(Vector2i.ZERO, _sheet.get_size()), Vector2i.ZERO)
	_sheet = grown
	for i in images.size():
		var img: Image = images[i][1]
		img.fix_alpha_edges()
		_sheet.blit_rect(img, Rect2i(Vector2i.ZERO, img.get_size()), places[i])
		_extrude(_sheet, img, places[i])
		regions[images[i][0]] = Rect2(Vector2(places[i]), Vector2(img.get_size()))
		sizes[images[i][0]] = images[i][2]
	_stale = true


func _commit() -> void:
	_stale = false
	var full: Image = _sheet.duplicate()
	full.generate_mipmaps()
	if _texture == null:
		_texture = ImageTexture.create_from_image(full)
	else:
		_texture.set_image(full)


## Copies a piece's edge texels into the gap around it, so filtering and mipmaps at the edge
## see the piece, not the gap: no seams between tiles, no dark fringe on props.
static func _extrude(sheet_img: Image, img: Image, at: Vector2i) -> void:
	var w := img.get_width()
	var h := img.get_height()
	var e := PAD / 2
	for k in range(1, e + 1):
		sheet_img.blit_rect(img, Rect2i(0, 0, 1, h), at + Vector2i(-k, 0))
		sheet_img.blit_rect(img, Rect2i(w - 1, 0, 1, h), at + Vector2i(w - 1 + k, 0))
	for k in range(1, e + 1):
		sheet_img.blit_rect(sheet_img, Rect2i(at.x - e, at.y, w + e * 2, 1), Vector2i(at.x - e, at.y - k))
		sheet_img.blit_rect(sheet_img, Rect2i(at.x - e, at.y + h - 1, w + e * 2, 1), Vector2i(at.x - e, at.y + h - 1 + k))
