class_name ScoreTable
extends Control
## The scoreboard (US-20.1 to US-20.3): one tile per toy, best first, with its face, name, kills,
## deaths, suicides, team kills, damage and best streak. `brief` keeps to rank, face, name and
## kills, for the results' side panel, which opens into the full one.

const ROW := 23.0
const ROW_BRIEF := 28.0
const HEAD := 18.0
const WIDTH := 556.0
const WIDTH_BRIEF := 214.0
const NAME_AT := 60.0
## The numbers: key in the text file, where its column is centred.
const COLUMNS: Array = [["kills", 216.0], ["deaths", 262.0], ["suicides", 318.0], ["team_kills", 384.0], ["damage", 446.0], ["streak", 513.0]]

var scores: Scoreboard
var me_id: int = 0
var brief: bool = false
## Toy id to its `SimToy`, for the faces; without it the rows have none.
var toys: Dictionary = {}

var _rules: Ruleset
var _faces: Dictionary = {}


func _init(scoreboard: Scoreboard, me: int, sim: MatchSim = null, short: bool = false) -> void:
	scores = scoreboard
	me_id = me
	brief = short
	name = "ScoreTable"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if sim != null:
		_rules = sim.rules
		for t in sim.toys:
			toys[t.toy_id] = t
	refresh()


## Reads the scores again; cheap enough for every frame.
func refresh() -> void:
	var rows := scores.rows.size()
	custom_minimum_size = Vector2(WIDTH_BRIEF, rows * ROW_BRIEF) if brief else Vector2(WIDTH, HEAD + rows * ROW)
	size = custom_minimum_size
	var i := 0
	for r: Scoreboard.Row in scores.ranked():
		var face := _face(r.id)
		if face != null:
			var h := _row_height()
			face.position = Vector2(31, _top(i) + (h - 27.0) * 0.5 - 1.0)
		i += 1
	queue_redraw()


func _row_height() -> float:
	return ROW_BRIEF if brief else ROW


func _top(i: int) -> float:
	return (0.0 if brief else HEAD) + i * _row_height()


## A face from the match's own sheet, made once.
func _face(id: int) -> ToyPreview:
	if _faces.has(id):
		return _faces[id]
	var toy: SimToy = toys.get(id)
	if toy == null or not is_instance_valid(toy):
		return null
	var p := ToyPreview.new(_rules, true, 0.0)
	p.size = Vector2(27, 27)
	p.show_toy(toy.toy_type, toy.toy_look)
	add_child(p)
	_faces[id] = p
	return p


func _draw() -> void:
	if not brief:
		HudStyle.text(self, Vector2(NAME_AT, 13), Say.line("scores.player"), 13, Ui.TEXT_DIM)
		for c: Array in COLUMNS:
			_centred(Say.line("scores." + c[0]), c[1], 13.0, 13, Ui.TEXT_DIM)
	var i := 0
	for r: Scoreboard.Row in scores.ranked():
		_draw_row(r, i)
		i += 1


func _draw_row(r: Scoreboard.Row, i: int) -> void:
	var h := _row_height()
	var y := _top(i)
	var mine := r.id == me_id
	var mid := y + h * 0.5
	var item := get_canvas_item()
	UiSkin.frame(item, "frame/row_gold" if mine else "frame/row", Rect2(0, y, size.x, h))
	UiSkin.put(self, "icon/medal%d" % (i + 1 if i < 3 else 0), Vector2(17, mid - 1.0), h * 1.12)
	if i < 3:
		_centred(str(i + 1), 17.0, mid + 5.0, 13, HudStyle.TEXT)
	else:
		_plain(str(i + 1), Vector2(17.0 - HudStyle.text_width(str(i + 1), 13) * 0.5, mid + 4.0), 13)
	var x := NAME_AT
	if r.team > 0:
		TeamPalette.draw_shape(self, r.team - 1, Vector2(x + 5.0, mid - 1.0), 4.5)
		x += 13.0
	var room := (192.0 if not brief else 173.0) - x
	_plain(r.name, Vector2(x, mid + 4.0), name_size(r.name, room), room)
	if brief:
		UiSkin.frame(item, "frame/slot", Rect2(size.x - 41.0, y + 5.0, 34.0, h - 10.0))
		_centred(str(r.kills), size.x - 24.0, mid + 5.0, 15, HudStyle.AMMO if mine else HudStyle.TEXT)
		return
	UiSkin.frame(item, "frame/slot", Rect2(COLUMNS[0][1] - 20.0, y + 3.0, 40.0, h - 7.0))
	_centred(str(r.kills), COLUMNS[0][1], mid + 4.0, 14, HudStyle.AMMO if mine else HudStyle.TEXT)
	var values := [r.deaths, r.suicides, r.team_kills, roundi(r.damage), r.best_streak]
	for k in values.size():
		var words := str(values[k])
		_plain(words, Vector2(COLUMNS[k + 1][1] - HudStyle.text_width(words, 14) * 0.5, mid + 4.0), 14)


## The biggest letters, 14 at most and 13 at least, that show the whole name in `room`.
static func name_size(who: String, room: float) -> int:
	var s := 14
	while s > 13 and HudStyle.text_width(who, s) > room:
		s -= 1
	return s


## Dark words on a tile, with no ink edge.
func _plain(words: String, at: Vector2, font_size: int, width: float = -1.0) -> void:
	draw_string(HudStyle.font(), at, words, HORIZONTAL_ALIGNMENT_LEFT, width, font_size, Ui.TEXT_DARK)


func _centred(words: String, x: float, y: float, font_size: int, color: Color) -> void:
	HudStyle.text(self, Vector2(x - 60.0, y), words, font_size, color, HORIZONTAL_ALIGNMENT_CENTER, 120.0)
