@tool
class_name KitTiles
extends Node2D
## A kit tile repeated over an area: the wallpaper and the soil (both ways), the floor, the turf
## and the skirting (along x), a side wall (along y). The last tile is cut at the area's edge.
## Tiles start at the area's top-left, or, for `along_x`, sit with their origin on the area's
## bottom edge like props on a floor line. World units.

const BELOW_HEIGHT := 60.0
const PX := 1.0 / ArtAtlas.AUTHOR_PX_PER_U

## The kit the tile comes from: a folder of assets/maps/.
@export var kit: String = "bedroom":
	set(v):
		kit = v
		queue_redraw()
@export var piece: String = "wall_tile":
	set(v):
		piece = v
		queue_redraw()
@export var area: Rect2 = Rect2(0, 0, 512, 512):
	set(v):
		area = v
		queue_redraw()
## Repeat along x only, with the tile's origin on the area's bottom edge.
@export var along_x: bool = false
## Uniform size factor of each tile, for a soft backdrop that should read bigger.
@export var size_scale: float = 1.0:
	set(v):
		size_scale = v
		queue_redraw()
@export var tint: Color = Color.WHITE
## Light over the tiles, top to bottom: a soft wash that gives the flat wall some depth.
@export var wash_top: Color = Color(0, 0, 0, 0)
@export var wash_bottom: Color = Color(0, 0, 0, 0)
## Fills the ground under a floor that runs along x, as far as the camera may look; none when clear.
@export var below: Color = Color(0, 0, 0, 0)
## An ink line down both sides of the area, u wide: the cut sides of a hill. 0 for none.
@export var side_line: float = 0.0
@export var side_color: Color = Color(0.16, 0.07, 0.05)


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _draw() -> void:
	var d: Dictionary = ArtLibrary.kit(kit).get(piece, {})
	if d.is_empty():
		return
	var back: bool = d.kind == "backdrop" or d.kind == "light"
	var atlas := ArtLibrary.kit_sheet(kit, back)
	# Half a texel in from the edge, where a cut picture may already be fading out.
	var src: Rect2 = (atlas.regions.get(StringName(piece), Rect2()) as Rect2).grow(-0.5)
	var px := PX * size_scale
	var size := Vector2(float(d.size[0]), float(d.size[1])) * px
	var o := Vector2(float(d.origin[0]), float(d.origin[1])) * px
	# A little overlap so seams never show between tiles.
	var step := size - Vector2.ONE * px * 2.0
	var y := area.end.y - o.y if along_x else area.position.y
	while y < area.end.y:
		var h := size.y if along_x else minf(size.y, area.end.y - y)
		var x := area.position.x - (o.x if along_x else 0.0)
		while x < area.end.x:
			var w := minf(size.x, area.end.x - x)
			draw_texture_rect_region(atlas.texture, Rect2(x, y, w, h),
				Rect2(src.position, src.size * Vector2(w / size.x, h / size.y)), tint)
			x += step.x
		if along_x:
			break
		y += step.y
	if below.a > 0.0:
		draw_rect(Rect2(area.position.x, y + size.y - 1.0, area.size.x, BELOW_HEIGHT), below)
	if wash_top.a > 0.0 or wash_bottom.a > 0.0:
		var r := area
		draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]),
			PackedColorArray([wash_top, wash_top, wash_bottom, wash_bottom]))
	if side_line > 0.0:
		draw_rect(Rect2(area.position.x, area.position.y, side_line, area.size.y), side_color)
		draw_rect(Rect2(area.end.x - side_line, area.position.y, side_line, area.size.y), side_color)
