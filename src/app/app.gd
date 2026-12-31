class_name App
extends Node
## The game app: the main menu, bootcamp, lessons, settings, and a match from start to results
## to rematch. One screen at a time; a match keeps its world drawn under the results.

## A LAN session was made and is about to host or join; the test tools put a bad network in.
signal lan_opened(session: LanSession)

var settings: AppSettings
var rules: Ruleset
var config: MatchConfig
## The ruleset as last tuned in the sandbox, for the next bootcamp match (US-37); null for the standard.
var tuned: Ruleset = null
var maps: Array[Dictionary] = []
## A bot plays the player's toy (recordings and soak runs; never on by default).
var autoplay: bool = false
## Where the app's settings live; tests point it elsewhere.
var settings_path: String = AppSettings.PATH

## The LAN game this phone hosts or plays in, or null.
var lan: LanSession = null

var _screen: Node = null
## The painted bedroom behind the menus; freed while a match or lesson runs.
var _backdrop: MenuBackdrop = null
## Menu screens are Controls; they sit on this layer so they fill the screen.
var _layer: CanvasLayer
var music: MusicBox
var sounds: SoundPool


func _ready() -> void:
	InputActions.ensure()
	_layer = CanvasLayer.new()
	_layer.name = "Menus"
	add_child(_layer)
	settings = AppSettings.load_or_default(settings_path)
	Say.language = settings.language
	ControlSettings.load_or_default().apply()
	music = MusicBox.new()
	add_child(music)
	# Menu clicks only: a match has its own voices.
	sounds = SoundPool.new(0)
	add_child(sounds)
	SoundPool.menu_pool = sounds
	autoplay = autoplay or settings.autoplay
	var loaded := RulesetLoader.load_standard()
	if not loaded.ok():
		push_error("ruleset refused: %s" % "; ".join(loaded.errors))
		var c := Control.new()
		var col := Ui.screen(c)
		col.add_child(Ui.label(Say.line("common.bad_rules", {"why": "\n".join(loaded.errors)}), Ui.FONT_SMALL, Color(1, 0.5, 0.5)))
		_show(c)
		return
	rules = loaded.ruleset
	maps = MapList.all()
	config = MatchConfig.defaults(rules)
	if not settings.last_bootcamp.is_empty():
		config.read(settings.last_bootcamp)
	config.clamp_to(rules)
	if maps.filter(func(m: Dictionary) -> bool: return m.path == config.map_path).is_empty() and not maps.is_empty():
		config.map_path = maps[0].path
	show_menu()


func _show(node: Node) -> void:
	if _screen != null:
		# It stays until the frame ends; the match it shows may already be gone.
		_screen.process_mode = Node.PROCESS_MODE_DISABLED
		_screen.queue_free()
	_screen = node
	if node is Control:
		if _backdrop == null:
			_backdrop = MenuBackdrop.new()
			_layer.add_child(_backdrop)
		_layer.add_child(node)
	else:
		if _backdrop != null:
			_backdrop.free()
			_backdrop = null
			# The menus' big toys are not needed in a match, and its art is made as fine as asked.
			ToyRig.drop_big()
		ArtAtlas.use_texels(ControlSettings.ART_TEXELS[ControlSettings.load_or_default().graphics])
		add_child(node)


func show_menu() -> void:
	music.play(&"menu")
	_show(MainMenu.new(self))


func show_bootcamp() -> void:
	music.play(&"menu")
	_show(BootcampSetup.new(self))


func show_toy_picker() -> void:
	_show(ToyPicker.new(self))


func show_lessons() -> void:
	music.play(&"menu")
	_show(LessonsScreen.new(self))


func show_settings() -> void:
	_show(SettingsScreen.new(self))


func show_about() -> void:
	_show(AboutScreen.new(self))


## Starts a bootcamp match on `cfg` (US-36.1).
func start_match(cfg: MatchConfig) -> void:
	config = cfg
	settings.last_bootcamp = cfg.to_dict()
	settings.save()
	music.play(&"match")
	_show(MatchScreen.new(self, cfg))


## US-20.4: the same players, teams and rules, a fresh roll of the dice.
func rematch() -> void:
	var cfg := config.copy()
	cfg.seed_value += 1
	start_match(cfg)


# --- games nearby (US-28 to US-31) ----------------------------------------------------------

func show_join(message: String = "") -> void:
	_show(LanJoin.new(self, message))


## US-28.1: one tap opens the lobby with the last rules, the next starts the match.
func host_game() -> void:
	var cfg := MatchConfig.defaults(rules)
	cfg.mode = MatchConfig.Mode.TDM
	cfg.players = int(rules.players_max)
	cfg.map_path = config.map_path
	cfg.read(settings.last_hosted)
	cfg.clamp_to(rules)
	if maps.filter(func(m: Dictionary) -> bool: return m.path == cfg.map_path).is_empty() and not maps.is_empty():
		cfg.map_path = maps[0].path
	_open_lan()
	if lan.host(cfg):
		show_lobby()


func join_game(address: String, port: int = NetProtocol.PORT) -> void:
	_open_lan()
	lan.join(address, port)


func show_lobby() -> void:
	_show(LanLobby.new(self))


func show_host_rules() -> void:
	_show(LanRules.new(self))


func leave_lan() -> void:
	_close_lan()
	show_menu()


func _open_lan() -> void:
	_close_lan()
	var controls := ControlSettings.load_or_default()
	lan = LanSession.new(rules, {"name": settings.shown_name(), "toy": String(settings.toy), "look": String(settings.toy_look), "zoom": int(controls.zoom_mode)})
	lan.closed.connect(_on_lan_closed)
	lan.client.joined.connect(_on_lan_joined)
	lan.client.match_ready.connect(_on_lan_match)
	lan.client.lobby_changed.connect(_on_lan_lobby)
	# Before the screens, so each frame draws what the network just brought.
	add_child(lan)
	move_child(lan, 0)
	lan_opened.emit(lan)


func _close_lan() -> void:
	if lan == null:
		return
	var old := lan
	lan = null
	old.leave()
	old.queue_free()


func _on_lan_joined() -> void:
	if _screen is LanJoin:
		show_lobby()


func _on_lan_match(copy: MatchCopy) -> void:
	_show(LanMatchScreen.new(self, copy))


## The host went back to the lobby after the results.
func _on_lan_lobby() -> void:
	if lan != null and _screen is LanMatchScreen and lan.client.phase() == LanServer.Phase.LOBBY and lan.client.result != null:
		show_lobby()


func _on_lan_closed(text: String) -> void:
	var keep := _screen is LanMatchScreen and lan != null and lan.client.result != null
	if keep:
		# US-31.5: the results so far stay up; there is nobody left to play with.
		(_screen as LanMatchScreen).alone(text)
		return
	_close_lan.call_deferred()
	if _screen is LanJoin:
		(_screen as LanJoin).say(text)
	else:
		show_join(text)


func start_lesson(id: StringName) -> void:
	_show(LessonScreen.new(self, id))


func quit() -> void:
	get_tree().quit()
