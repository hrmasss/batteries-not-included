class_name LessonScreen
extends Node
## One lesson on the bedroom map: what to do, an arrow at the control to use, and Skip
## (US-35.2, US-35.3). Done moves on to the next lesson.

## The touch control each lesson step points at.
const CONTROLS := {
	&"move_stick": TouchLayout.Id.MOVE, &"aim_stick": TouchLayout.Id.AIM, &"pick_up": TouchLayout.Id.PICK_UP,
	&"switch": TouchLayout.Id.SWITCH, &"grenade": TouchLayout.Id.GRENADE, &"zoom": TouchLayout.Id.ZOOM, &"melee": TouchLayout.Id.MELEE,
}

var app: App
var lesson_id: StringName
var view: GameView
var lesson: LessonRunner

var _ui: Control
var _title: Label
var _text: Label
var _keys: Label
var _arrow: LessonArrow
var _intent: InputIntent = InputIntent.new()


func _init(owner_app: App, id: StringName) -> void:
	app = owner_app
	lesson_id = id
	name = "LessonScreen"


func _ready() -> void:
	view = GameView.new()
	view.name = "GameView"
	view.ruleset = app.rules
	view.show_overlay = app.settings.tuning_overlay
	view.player_toy = app.settings.toy
	view.player_look = app.settings.toy_look
	add_child(view)
	lesson = LessonRunner.new(view.sim, view.me, func(team: int, feet: Vector2) -> Fighter: return view.add_dummy(team, feet, false))
	view.stepper = _step
	# Start where there is open floor: the lessons walk and set things down beside the player.
	view.sim.place_toy(view.player, view.sim.map.spawn_points()[lesson.best_start()].global_position)
	var layer := CanvasLayer.new()
	layer.layer = 60
	add_child(layer)
	_ui = Control.new()
	Ui.dress(_ui)
	_ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_ui)
	# Under the match display's top row, over the middle, clear of both thumbs.
	var card := PanelContainer.new()
	card.name = "Card"
	card.add_theme_stylebox_override("panel", UiSkin.box("card", Vector4(16, 7, 10, 12)))
	card.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	card.grow_horizontal = Control.GROW_DIRECTION_BOTH
	card.offset_top = 60.0
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ui.add_child(card)
	var row := Ui.row([])
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(row)
	var words := VBoxContainer.new()
	words.custom_minimum_size = Vector2(250, 0)
	words.add_theme_constant_override("separation", 0)
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(words)
	_title = Ui.label("", Ui.FONT_SMALL, Color("b8480c"), HORIZONTAL_ALIGNMENT_LEFT)
	_title.add_theme_constant_override("outline_size", 0)
	words.add_child(_title)
	_text = Ui.ink("", Ui.FONT, HORIZONTAL_ALIGNMENT_LEFT)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.add_theme_constant_override("line_spacing", -3)
	words.add_child(_text)
	_keys = Ui.ink("", Ui.FONT_SMALL, HORIZONTAL_ALIGNMENT_LEFT)
	_keys.modulate.a = 0.75
	_keys.visible = not OS.has_feature("mobile")
	words.add_child(_keys)
	row.add_child(Ui.square("Back", "back", app.show_lessons, "brown", 40.0))
	var skip := Ui.square("Skip", "skip", _next, "blue", 40.0)
	row.add_child(skip)
	for b: Button in [row.get_child(1), skip]:
		b.focus_mode = Control.FOCUS_NONE
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_arrow = LessonArrow.new()
	_ui.add_child(_arrow)
	lesson.advanced.connect(func(_i: int) -> void: _show_step())
	lesson.finished.connect(_on_done)
	lesson.start(lesson_id)
	# Show the touch controls the lesson points at, even before a thumb is down.
	view.player_hud.touch.always_show = true
	_show_step.call_deferred()


func _step(intents: Dictionary) -> void:
	view.sim.step(intents)
	lesson.on_tick(intents.get(view.player.toy_id, InputIntent.idle()))


func _show_step() -> void:
	var s := lesson.step()
	if s == null:
		return
	_title.text = "%s  %d/%d" % [LessonRunner.title(lesson_id), lesson.index + 1, lesson.steps.size()]
	_text.text = s.text
	_keys.text = s.keys
	_arrow.target = _control_spot(s.control)
	var id: TouchLayout.Id = CONTROLS.get(s.control, TouchLayout.Id.MOVE)
	_arrow.reach = maxf(view.player_hud.touch.layout.radius(id), view.player_hud.touch.move_stick.radius if id in [TouchLayout.Id.MOVE, TouchLayout.Id.AIM] else 0.0)


## Where control `name` sits on screen, from the touch layout (US-35.2).
func _control_spot(control: StringName) -> Vector2:
	var touch := view.player_hud.touch
	if touch.layout == null:
		touch.apply_settings()
	return touch.layout.center(CONTROLS.get(control, TouchLayout.Id.MOVE))


func _on_done(id: StringName) -> void:
	app.settings.mark_lesson_done(id)
	_text.text = Say.line("lessons.well_done")
	SoundPool.menu(&"ui_lesson_done")
	_keys.text = ""
	_arrow.visible = false
	get_tree().create_timer(1.2).timeout.connect(_next)


func _next() -> void:
	var n := LessonRunner.next_of(lesson_id)
	if n == &"":
		app.show_lessons()
	else:
		app.start_lesson(n)
