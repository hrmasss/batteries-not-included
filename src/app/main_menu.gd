class_name MainMenu
extends Control
## The main menu: the toys in their room, the game's name, and what to do: play against bots,
## host or join a game nearby (no internet), pick a toy, and in the corner lessons and settings.
## On first launch it offers the lessons, never forces them (US-35.4).

const COLUMN := 236.0
const LOGO_WIDTH := 246.0

var app: App

var _cast: MenuCast
var _right: Control


func _init(owner_app: App) -> void:
	app = owner_app
	name = "MainMenu"


func _ready() -> void:
	Ui.dress(self)
	_cast = MenuCast.new(app.rules, app.settings.toy, app.settings.toy_look)
	add_child(_cast)
	_right = Control.new()
	_right.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_right)
	var logo := TextureRect.new()
	logo.name = "Logo"
	logo.texture = UiSkin.picture("logo")
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	var full := UiSkin.picture_size("logo")
	logo.size = full * (LOGO_WIDTH / full.x)
	logo.position = Vector2((COLUMN - LOGO_WIDTH) * 0.5 - 22.0, 2.0)
	logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_right.add_child(logo)

	var play := Ui.action("Bootcamp", Say.line("menu.play"), app.show_bootcamp, "gold", COLUMN - 16.0)
	Ui.paint(play, "gold", true)
	Ui.icon(play, "play", 58)
	Ui.letters(play, 42, 10)
	_put(play, Rect2(8, 131, COLUMN - 16, 72))
	for side in 2:
		var rays := TextureRect.new()
		rays.texture = UiSkin.texture("icon/spark")
		rays.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		rays.flip_h = side == 1
		rays.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_put(rays, Rect2(-28.0 if side == 0 else COLUMN - 8.0, 146, 36, 36))
	var half := (COLUMN - 8.0) * 0.5
	_put(Ui.action("HostGame", Say.line("menu.host"), app.host_game, "green", half), Rect2(0, 209, half, 42))
	_put(Ui.action("JoinGame", Say.line("menu.join"), app.show_join, "green", half), Rect2(COLUMN - half, 209, half, 42))
	var toy := Ui.action("MyToy", Say.line("menu.toy"), app.show_toy_picker, "blue", COLUMN)
	Ui.icon(toy, "bot", 36)
	Ui.letters(toy, Ui.FONT_BIG, 6)
	_put(toy, Rect2(0, 257, COLUMN, 46))

	var corner := HBoxContainer.new()
	corner.name = "Corner"
	corner.add_theme_constant_override("separation", 4)
	corner.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	corner.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	corner.offset_right = -8.0
	corner.offset_top = 7.0
	add_child(corner)
	corner.add_child(Ui.square("Lessons", "lessons", app.show_lessons))
	corner.add_child(Ui.square("Settings", "gear", app.show_settings))
	if not OS.has_feature("mobile"):
		var quit := Ui.square("Quit", "door", app.quit, "brown")
		quit.position = Vector2(8, 7)
		add_child(quit)
	if not app.settings.lessons_offered:
		add_child(_offer())
	resized.connect(_layout)
	_layout()
	Ui.start_at(play)


func _put(c: Control, at: Rect2) -> void:
	c.position = at.position
	c.custom_minimum_size = Vector2.ZERO
	c.size = at.size
	_right.add_child(c)


## The toys keep to the left half and the buttons to the right, whatever the phone's shape.
func _layout() -> void:
	var spare := maxf(0.0, size.x - 640.0)
	_cast.position = Vector2(spare * 0.3, size.y - 360.0)
	_right.position = Vector2(size.x - COLUMN - 44.0 - spare * 0.35, (size.y - 360.0) * 0.5)


func _offer() -> Control:
	var panel := PanelContainer.new()
	panel.name = "LessonOffer"
	panel.add_theme_stylebox_override("panel", UiSkin.box("card", Vector4(16, 8, 12, 12)))
	panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	panel.offset_right = -8.0
	panel.offset_bottom = -2.0
	var words := Ui.ink(Say.line("menu.offer"), Ui.FONT_SMALL, HORIZONTAL_ALIGNMENT_LEFT)
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.custom_minimum_size = Vector2(184, 0)
	words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	panel.add_child(Ui.row([
		words,
		Ui.action("StartTheLessons", Say.line("menu.offer_yes"), func() -> void:
			_offered()
			app.start_lesson(LessonRunner.LESSONS[0]), "gold", 84),
		Ui.action("NotNow", Say.line("menu.offer_no"), func() -> void:
			_offered()
			panel.queue_free(), "brown", 76),
	]))
	return panel


func _offered() -> void:
	app.settings.lessons_offered = true
	app.settings.save()
