class_name AboutScreen
extends Control
## About the game: its name and version, where the source is, and every licence it is under or
## ships with, in full. The GPL and the engine's own licence ask for the texts to come along.

const SOURCE := "github.com/hrmasss/batteries-not-included"
const TABS: Array[String] = ["game", "gpl", "art", "font", "engine"]
const FILES := {"gpl": "res://LICENSE", "art": "res://assets/LICENSE.md", "font": "res://assets/fonts/LilitaOne-OFL.txt"}

var app: App

var _tabs: Dictionary = {}
var _body: VBoxContainer
var _scroll: ScrollContainer


func _init(owner_app: App) -> void:
	app = owner_app
	name = "AboutScreen"


func _ready() -> void:
	var page := Ui.screen(self)
	page.add_child(Ui.title(Say.line("about.title")))
	var tabs := Ui.row([])
	page.add_child(tabs)
	for t in TABS:
		var b := Ui.action("Tab" + t.capitalize(), Say.line("about.tab." + t), show_tab.bind(t), "brown", 112)
		tabs.add_child(b)
		_tabs[t] = b
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	panel.custom_minimum_size = Vector2(604, 240)
	page.add_child(panel)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	panel.add_child(_scroll)
	_body = VBoxContainer.new()
	_body.name = "Body"
	_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_body.add_theme_constant_override("separation", 4)
	_scroll.add_child(_body)
	var back := Ui.square("Back", "back", app.show_settings, "brown")
	back.position = Vector2(8, 6)
	add_child(back)
	show_tab("game")


func show_tab(tab: String) -> void:
	for t: String in _tabs:
		Ui.paint(_tabs[t], "blue" if t == tab else "brown")
	for c in _body.get_children():
		_body.remove_child(c)
		c.queue_free()
	_scroll.scroll_vertical = 0
	if tab == "game":
		_body.add_child(Ui.label(ProjectSettings.get_setting("application/config/name"), 22))
		_body.add_child(Ui.label(Say.line("about.version", {"v": version()}), 14, Ui.TEXT_DIM))
		for key in ["what", "code", "art", "font", "engine", "free", "made"]:
			_paragraph(Say.line("about." + key, {"source": SOURCE, "engine": Engine.get_version_info().string}), 14)
		return
	for part in text_of(tab).split("\n\n"):
		_paragraph(part, 11)


## The version this copy of the game states (NF-14).
static func version() -> String:
	return str(ProjectSettings.get_setting("application/config/version"))


static func text_of(tab: String) -> String:
	if tab != "engine":
		return FileAccess.get_file_as_string(FILES[tab])
	var out: PackedStringArray = ["Godot Engine", Engine.get_license_text()]
	for c: Dictionary in Engine.get_copyright_info():
		var who: PackedStringArray = [c.name]
		for p: Dictionary in c.parts:
			for holder: String in p.copyright:
				who.append("(c) " + holder)
			who.append(p.license)
		out.append("\n".join(who))
	var texts := Engine.get_license_info()
	for id: String in texts:
		out.append(id + "\n" + texts[id])
	return "\n\n".join(out)


func _paragraph(text: String, size_px: int) -> void:
	if text.strip_edges() == "":
		return
	var l := Ui.label(text, size_px, Ui.TEXT, HORIZONTAL_ALIGNMENT_LEFT if size_px < 14 else HORIZONTAL_ALIGNMENT_CENTER)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 560
	_body.add_child(l)
