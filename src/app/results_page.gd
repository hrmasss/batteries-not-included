class_name ResultsPage
extends Control
## The results (US-20.3): the player's toy at the garden camp, the winner on a ribbon under the
## cup, the player's own numbers, the best player, and the full scoreboard. The buttons under it
## come from whoever ran the match, so the next one is a tap away (US-20.5).

## How it went for the player, `MatchScreen.outcome`.
const MOODS := {&"win": "win", &"lose": "lose", &"tie": "tie"}
## The page's own size; wider phones get more camp at the sides.
const PAGE := Vector2(640, 360)
## The toy stands most of the screen tall, so its sheet is as fine as the shipped pictures.
const TOY_TEXELS := 16.0

var result: MatchRules.Result
var scores: Scoreboard
var me_id: int
var mood: StringName
var line: String
var team_scores: Dictionary = {}

var _sim: MatchSim
var _page: Control
var _next: Control
var _brief: Control
var _full: Control
var _t: float = 0.0
var _paper: Array[Dictionary] = []
var _pictures: Dictionary = {}


func _init(match_result: MatchRules.Result, board: Scoreboard, sim: MatchSim, me: int, outcome: StringName, winner: String, teams: bool, what_next: Control) -> void:
	result = match_result
	scores = board
	_sim = sim
	me_id = me
	mood = outcome
	line = winner
	team_scores = match_result.team_scores if teams else {}
	_next = what_next
	name = "Results"


func _ready() -> void:
	Ui.dress(self)
	for p in ["winged", "cup", "ribbon", "badge"]:
		_pictures[p] = UiSkin.picture(p)
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(MenuBackdrop.new("camp"))
	_page = Control.new()
	_page.name = "Page"
	_page.size = PAGE
	_page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_page.draw.connect(_draw_page)
	add_child(_page)
	var me := _sim.toy(me_id)
	if me != null:
		var toy := ToyPreview.new(_sim.rules, false, TOY_TEXELS)
		toy.size = Vector2(330, 402)
		toy.position = Vector2(-72, -58)
		_page.add_child(toy)
		toy.show_toy(me.toy_type, me.toy_look)
	_page.add_child(_card())
	_brief = _rankings()
	_page.add_child(_brief)
	_full = _all_numbers()
	_full.visible = false
	_page.add_child(_full)
	var foot := CenterContainer.new()
	foot.position = Vector2(178, 290)
	foot.size = Vector2(450, 64)
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	foot.add_child(_next)
	_page.add_child(foot)
	resized.connect(_layout)
	_layout()
	if mood == &"win":
		var rng := RandomNumberGenerator.new()
		rng.seed = 3
		for i in 26:
			_paper.append({"x": rng.randf_range(170, 640), "y": rng.randf_range(-360, 0), "v": rng.randf_range(34, 60), "s": rng.randf_range(2.5, 4.5), "c": [Color("ff6a3a"), Color("ffc93a"), Color("3a8ff0"), Color("8bd03c")][i % 4], "p": rng.randf() * TAU})


func _layout() -> void:
	_page.position = ((size - PAGE) * 0.5).max(Vector2.ZERO)


func _process(delta: float) -> void:
	_t += delta
	_page.queue_redraw()


func _draw_page() -> void:
	var top := 326.0
	_picture("winged", Vector2(top, 30), 1.0)
	_text(Say.line("results.title"), Vector2(top, 41), 24, HudStyle.TEXT)
	var dim := Color.WHITE if mood != &"lose" else Color(0.74, 0.78, 0.9)
	_picture("cup", Vector2(286, 106), 0.80, dim)
	_picture("ribbon", Vector2(286, 156), 0.98, Color.WHITE if mood != &"lose" else Color(0.62, 0.72, 1.0))
	_bow(Say.line("results." + MOODS[mood]), Vector2(286, 159), 30, 7.0)
	for p in _paper:
		var y := fposmod(float(p.y) + _t * float(p.v), 420.0) - 30.0
		_page.draw_set_transform(Vector2(float(p.x) + sin(_t * 2.0 + float(p.p)) * 9.0, y), _t * 2.0 + float(p.p), Vector2(1.0, 0.4 + 0.6 * absf(sin(_t * 3.0 + float(p.p)))))
		_page.draw_rect(Rect2(-Vector2.ONE * float(p.s), Vector2(2.0, 1.3) * float(p.s)), p.c)
	_page.draw_set_transform(Vector2.ZERO)
	# A flat spot of shade for the toy to stand on.
	for k: float in [1.0, 0.8, 0.6]:
		_page.draw_set_transform(Vector2(98, 334), 0.0, Vector2(1.0, 0.16))
		_page.draw_circle(Vector2.ZERO, 92.0 * k, Color(HudStyle.INK, 0.17))
	_page.draw_set_transform(Vector2.ZERO)
	if _brief != null and _brief.visible:
		UiSkin.put(_page, "icon/sprig", Vector2(432, 66), 34.0)
		_page.draw_set_transform(Vector2(592, 66), 0.0, Vector2(-1, 1))
		UiSkin.put(_page, "icon/sprig", Vector2.ZERO, 34.0)
		_page.draw_set_transform(Vector2.ZERO)


func _picture(which: String, c: Vector2, k: float, tint: Color = Color.WHITE) -> void:
	var s := UiSkin.picture_size(which) * k
	_page.draw_texture_rect(_pictures[which], Rect2(c - s * 0.5, s), false, tint)


func _text(words: String, c: Vector2, font_size: int, color: Color) -> void:
	HudStyle.text(_page, Vector2(c.x - 200.0, c.y), words, font_size, color, HORIZONTAL_ALIGNMENT_CENTER, 400.0)


## Words set on the ribbon's bow, letter by letter.
func _bow(words: String, c: Vector2, font_size: int, rise: float) -> void:
	var f := HudStyle.font()
	var width := HudStyle.text_width(words, font_size)
	var room := 168.0
	if width > room:
		font_size = int(font_size * room / width)
		width = HudStyle.text_width(words, font_size)
	for pass_no in 2:
		var x := -width * 0.5
		for ch in words:
			var w := HudStyle.text_width(ch, font_size)
			var u := (x + w * 0.5) / maxf(width * 0.5, 1.0)
			_page.draw_set_transform(c + Vector2(x + w * 0.5, rise * u * u - rise), atan(2.0 * rise * u / maxf(width * 0.5, 1.0)))
			var at := Vector2(-w * 0.5, font_size * 0.36)
			if pass_no == 0:
				_page.draw_string_outline(f, at, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 10, HudStyle.INK)
			else:
				_page.draw_string(f, at, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color("ffe96a"))
			x += w
	_page.draw_set_transform(Vector2.ZERO)


## Who won, the player's own kills, and each team's total or the player's deaths and streak.
func _card() -> Control:
	var row := scores.row(me_id)
	var card := PanelContainer.new()
	card.name = "Card"
	card.add_theme_stylebox_override("panel", UiSkin.box("card", Vector4(12, 19, 12, 10)))
	card.position = Vector2(190, 166)
	card.custom_minimum_size = Vector2(192, 122)
	card.show_behind_parent = true
	var col := VBoxContainer.new()
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 0)
	card.add_child(col)
	var won := Ui.ink(line, Ui.FONT)
	won.name = "Winner"
	if result.winner_team > 0:
		won.add_theme_color_override("font_color", Ui.team_color(result.winner_team).darkened(0.35))
	won.clip_text = true
	col.add_child(won)
	var mine := Ui.row([Ui.ink(Say.line("results.my_kills"), Ui.FONT_SMALL)])
	mine.add_theme_constant_override("separation", 8)
	var big := Ui.label(str(row.kills if row != null else 0), 30, Ui.ACCENT)
	big.name = "MyKills"
	big.add_theme_constant_override("outline_size", 9)
	mine.add_child(big)
	col.add_child(mine)
	if not team_scores.is_empty():
		col.add_child(_slots(team_scores.keys().map(func(t: int) -> Array: return ["%s %d" % [Ui.team_glyph(t), team_scores[t]], Ui.team_color(t).lightened(0.3)])))
	elif row != null:
		col.add_child(_slots([[Say.line("results.deaths", {"n": row.deaths}), Ui.TEXT], [Say.line("results.streak", {"n": row.best_streak}), Ui.TEXT]]))
	var best := result.best
	if best != null:
		var l := Ui.ink(Say.line("results.best", {"who": best.name}), Ui.FONT_SMALL)
		l.name = "Best"
		l.clip_text = true
		col.add_child(l)
		if best.id == me_id:
			card.add_child(_seal())
	return card


## Dark plates side by side: words and their colour.
func _slots(what: Array) -> Control:
	var row := Ui.row([])
	row.add_theme_constant_override("separation", 5)
	for w: Array in what:
		var slot := PanelContainer.new()
		slot.add_theme_stylebox_override("panel", UiSkin.box("slot", Vector4(8, 0, 8, 2)))
		slot.add_child(Ui.label(w[0], Ui.FONT, w[1]))
		row.add_child(slot)
	return row


## The seal a match's best player gets.
func _seal() -> Control:
	var hold := Control.new()
	hold.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hold.draw.connect(func() -> void:
		var s := Vector2(54, 54)
		var at := Vector2(hold.size.x - 13.0, 28.0)
		hold.draw_set_transform(at, 0.14)
		hold.draw_texture_rect(_pictures.badge, Rect2(-s * 0.5, s), false)
		var lines := Say.line("results.best_me").split("\n")
		for i in lines.size():
			HudStyle.text(hold, Vector2(-28.0, 1.0 + (i - (lines.size() - 2) * 0.5) * 12.0 - 1.0), lines[i], Ui.FONT_SMALL, HudStyle.TEXT, HORIZONTAL_ALIGNMENT_CENTER, 56.0))
	return hold


func _rankings() -> Control:
	var panel := PanelContainer.new()
	panel.name = "Rankings"
	panel.add_theme_stylebox_override("panel", UiSkin.box("panel", Vector4(11, 22, 11, 12)))
	panel.position = Vector2(392, 66)
	panel.custom_minimum_size = Vector2(240, 220)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	panel.add_child(scroll)
	scroll.add_child(ScoreTable.new(scores, me_id, _sim, true))
	_head(panel, Say.line("results.rankings"), 120.0)
	return panel


func _all_numbers() -> Control:
	var panel := PanelContainer.new()
	panel.name = "AllNumbers"
	panel.add_theme_stylebox_override("panel", UiSkin.box("panel", Vector4(16, 20, 16, 14)))
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size = Vector2(ScoreTable.WIDTH + 10.0, minf(ScoreTable.HEAD + scores.rows.size() * ScoreTable.ROW, 226.0))
	panel.add_child(scroll)
	scroll.add_child(ScoreTable.new(scores, me_id, _sim))
	panel.position = Vector2((PAGE.x - ScoreTable.WIDTH - 42.0) * 0.5, 24)
	_head(panel, Say.line("results.rankings"), (ScoreTable.WIDTH + 42.0) * 0.5)
	return panel


## The panel's gold plate with a sprig on each side; a tap opens or closes the full numbers.
func _head(panel: Control, words: String, middle: float) -> void:
	var hold := Control.new()
	hold.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(hold)
	var b := Ui.action("AllNumbers" if panel.name == "Rankings" else "FewerNumbers", words, _toggle_full, "gold", 132)
	b.name = "Open" + str(panel.name)
	for state in ["normal", "hover", "pressed"]:
		b.add_theme_stylebox_override(state, UiSkin.box("title", Vector4(10, 2, 10, 6)))
	var icon_name := "zoom" if panel.name == "Rankings" else "close"
	b.custom_minimum_size = Vector2.ZERO
	b.size = Vector2(140, 32)
	b.position = Vector2(middle - 70.0 - 11.0 if panel.name == "Rankings" else middle - 86.0, -36)
	Ui.icon(b, icon_name, 22)
	var words_label := b.get_node("Face/Words") as Label
	words_label.add_theme_color_override("font_color", Ui.TEXT_DARK)
	Ui.letters(b, 17, 0)
	hold.add_child(b)


func _toggle_full() -> void:
	_full.visible = not _full.visible
	_brief.visible = not _full.visible
