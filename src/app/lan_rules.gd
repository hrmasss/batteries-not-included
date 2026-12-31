class_name LanRules
extends BootcampSetup
## The host's rules for a game nearby (US-19.1, US-19.2): the same choices as bootcamp, with a
## player cap in place of the bots. Everyone in the lobby sees them change.


func _init(owner_app: App) -> void:
	super(owner_app)
	name = "LanRules"
	cfg = owner_app.lan.client.match_config()


func _ready() -> void:
	super()
	app.lan.client.lobby_changed.connect(func() -> void:
		# Hosting moved, or the match started: nothing to choose here any more.
		if app.lan != null and app.lan.client.phase() == LanServer.Phase.COUNTDOWN:
			app.show_lobby())


func _head(page: VBoxContainer) -> void:
	page.add_child(Ui.title(Say.line("rules.title")))


func _who_plays(col: VBoxContainer) -> void:
	var here: int = app.lan.client.lobby.get("players", []).size()
	var counts: Array = range(maxi(int(app.rules.players_min), here), int(app.rules.players_max) + 1)
	_add(col, "Players", "players", counts, PackedStringArray(counts.map(func(n: int) -> String: return Say.line("setup.up_to", {"n": n}))), cfg.players, func(v: Variant) -> void: cfg.players = v)


func _foot(page: VBoxContainer) -> void:
	var done := Ui.action("Done", Say.line("common.done"), _start, "gold", 180)
	page.add_child(Ui.row([Ui.action("Back", Say.line("common.back"), app.show_lobby, "brown", 110, "back"), done]))
	Ui.start_at(done)


func _start() -> void:
	cfg.clamp_to(app.rules)
	app.settings.last_hosted = cfg.to_dict()
	app.settings.save()
	app.lan.client.command("config", {"config": cfg.to_dict()})
	app.show_lobby()
