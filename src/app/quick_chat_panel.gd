class_name QuickChatPanel
extends VBoxContainer
## The quick-chat lines, to everyone or to the team (US-30.5). One tap says one and closes.

var _to_team: bool = false


func _init(client: LanClient, close: Callable) -> void:
	name = "QuickChat"
	add_theme_constant_override("separation", 6)
	var grid := GridContainer.new()
	grid.columns = 3
	add_child(grid)
	for i in QuickChat.LINES:
		var b := Ui.action("Line%d" % i, QuickChat.line(i), func() -> void:
			client.command("chat", {"line": i, "team": _to_team})
			close.call(), "blue", 138)
		b.add_theme_font_size_override("font_size", Ui.FONT_SMALL)
		grid.add_child(b)
	var foot: Array = [Ui.action("Close", Say.line("common.close"), close, "brown", 100)]
	if client.match_config().is_teams():
		var who := CheckButton.new()
		who.name = "TeamOnly"
		who.text = Say.line("chat.team_only")
		who.toggled.connect(func(on: bool) -> void: _to_team = on)
		foot.push_front(who)
	add_child(Ui.row(foot))
