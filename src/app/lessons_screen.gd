class_name LessonsScreen
extends Control
## The lessons, in order (US-35.1): play any, replay any, skip any (US-35.3).

var app: App


func _init(owner_app: App) -> void:
	app = owner_app
	name = "LessonsScreen"


func _ready() -> void:
	var page := Ui.screen(self)
	page.add_child(Ui.title(Say.line("lessons.title")))
	page.add_child(Ui.label(Say.line("lessons.about"), Ui.FONT_SMALL))
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	page.add_child(panel)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 6)
	panel.add_child(grid)
	var first: Button = null
	for i in LessonRunner.LESSONS.size():
		var id := LessonRunner.LESSONS[i]
		var done := app.settings.lessons_done.has(String(id))
		var next := not done and first == null
		var b := _tile(id, i + 1, done, next)
		grid.add_child(b)
		if next:
			first = b
	page.add_child(Ui.row([Ui.action("Back", Say.line("common.back"), app.show_menu, "brown", 130, "back")]))
	if first != null:
		Ui.start_at(first)


func _tile(id: StringName, number: int, done: bool, next: bool) -> Button:
	var b := Ui.action(String(id), "", app.start_lesson.bind(id), "gold" if next else "cream", 260)
	b.custom_minimum_size.y = 46.0
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.offset_left = 8.0
	row.offset_right = -10.0
	row.offset_bottom = -5.0
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(row)
	var medal := TextureRect.new()
	medal.texture = UiSkin.texture("icon/medal1" if next or done else "icon/medal0")
	medal.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	medal.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	medal.custom_minimum_size = Vector2(38, 38)
	medal.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(medal)
	var n := Ui.label(str(number), Ui.FONT) if next or done else Ui.ink(str(number), Ui.FONT)
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	n.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	n.offset_top = 3.0
	medal.add_child(n)
	var words := Ui.ink(LessonRunner.title(id), Ui.FONT, HORIZONTAL_ALIGNMENT_LEFT)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_EXPAND_FILL
	words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(words)
	if done or next:
		var mark := TextureRect.new()
		mark.texture = UiSkin.texture("icon/tick_badge" if done else "icon/play")
		mark.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		mark.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		mark.custom_minimum_size = Vector2(30, 30)
		mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(mark)
	return b
