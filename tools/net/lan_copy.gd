extends Node
## One copy of the game in a LAN match, played by a bot, for tools/net/lan_match.py. Prints what
## happens to it as JSON lines, so the runner can hold every copy against the others.
##
## Options after `--`:
##   --role host|join     --name X        --to 127.0.0.1:27620   where to join
##   --find               join the first game found nearby instead of --to
##   --players N          the host starts once N are in
##   --length S           match length, s (default 60)
##   --mode tdm|ffa       --teams N
##   --delay MS --loss P --jitter MS      one way, both ways, between this copy and any host
##   --stall S            the line goes deaf for S seconds every 6 to 16 s
##   --leave S | --die S  S seconds into the first match: leave politely, or drop dead
##   --matches N          quit once N matches have started and the last ran --tail s
##   --app                run the whole app, screens and all, instead of only the network part
##   --shots DIR          with a display: save a picture of each screen

var _args: Dictionary = {}
var _app: App
var _session: LanSession
var _net: BadNetwork
var _rules: Ruleset
var _started: int = 0
var _live_at: float = -1.0
var _t: float = 0.0
var _second: float = 0.0
var _was_live: bool = false
var _bot: Bot
var _finder: LanFinder
var _asked: bool = false
var _shot: Dictionary = {}
var _worst_frame: float = 0.0
var _over: bool = false
var _over_at: float = 0.0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--")
		if i + 1 < a.size() and not a[i + 1].begins_with("--"):
			_args[k] = a[i + 1]
			i += 1
		else:
			_args[k] = "1"
		i += 1
	Engine.max_fps = 60
	if _num("loss") > 0.0 or _num("delay") > 0.0:
		_net = BadNetwork.new(_num("delay") / 1000.0, _num("loss"), _num("jitter") / 1000.0)
		_net.stall = _num("stall")
	var setup := {"mode": int(MatchConfig.Mode.FFA if _args.get("mode", "tdm") == "ffa" else MatchConfig.Mode.TDM), "teams": int(_num("teams", 2)),
		"length": _num("length", 60.0), "players": 12, "map": "res://maps/bedroom/bedroom.tscn"}
	var who: String = _args.get("name", "x")
	var toy: StringName = ToyCast.toys()[hash(who) % ToyCast.toys().size()]
	if _args.has("app"):
		var path := "user://lan_copy_%s.cfg" % who
		DirAccess.remove_absolute(path)
		_app = (load("res://src/app/main.tscn") as PackedScene).instantiate()
		_app.settings_path = path
		_app.autoplay = true
		add_child(_app)
		_app.settings.player_name = who
		_app.settings.toy = toy
		_app.settings.last_hosted = setup
		_app.settings.lessons_offered = true
		_app.lan_opened.connect(_watch)
		_rules = _app.rules
		_app.show_menu()
	else:
		_rules = RulesetLoader.load_standard().ruleset
		var s := LanSession.new(_rules, {"name": who, "toy": String(toy)})
		s.client.world = self
		add_child(s)
		_watch(s)
	if _args.get("role", "join") == "host":
		if _app != null:
			_app.host_game()
		else:
			var cfg := MatchConfig.defaults(_rules)
			cfg.read(setup)
			_session.host(cfg)
		_say("hosting", {"port": _session.server.port.port if _session.server != null else 0})
	elif _args.has("find"):
		if _app != null:
			_app.show_join()
			_finder = (_app._screen as LanJoin).finder
		else:
			_finder = LanFinder.new()
			_finder.open()
	else:
		var to: PackedStringArray = str(_args.get("to", "127.0.0.1")).split(":")
		_join(to[0], int(to[1]) if to.size() > 1 else NetProtocol.PORT)


func _join(address: String, port: int) -> void:
	_asked = true
	if _app != null:
		_app.join_game(address, port)
	else:
		_session.join(address, port)


func _watch(s: LanSession) -> void:
	_session = s
	if _net != null:
		s.dial = _net.dial
	s.client.joined.connect(func() -> void: _say("joined", {"pid": s.client.pid}))
	s.client.carried_on.connect(_on_start)
	s.client.match_ended.connect(func(r: MatchRules.Result) -> void:
		_over_at = _t
		_say("result", {"match": _started, "why": int(r.reason), "table": _table(), "winner": r.winner_team, "quality": _quality()})
		_was_live = false)
	s.client.noted.connect(func(line: String) -> void: _say("note", {"line": line}))
	s.moving.connect(func(_text: String) -> void:
		_was_live = false
		var d := _picture()
		d["quiet"] = snappedf(s.client.quiet, 0.01)
		d["line"] = s.client.link.state if s.client.link != null else -1
		_say("moving", d))
	s.moved.connect(func(host: String) -> void: _say("moved", {"host": host}))
	s.closed.connect(func(text: String) -> void: _say("closed", {"text": text}))


func _on_start() -> void:
	var c := _session.client.copy
	if _app == null and (_bot == null or _bot.fighter != c.me):
		var skill := _rules.bots.get_level(c.config.skill)
		_bot = Bot.new(c.me, skill, c.sim, NavGrid.build(c.sim, skill.nav_cell, skill.air_cost), c.my_id)
		_session.client.intents = _bot.intent.bind(SimClock.TICK)


## What must survive a change of host.
func _picture() -> Dictionary:
	var c := _session.client.copy
	if c == null or c.me == null:
		return {}
	var teams := {}
	for f in c.combat.fighters:
		teams[str(f.id())] = f.team
	return {"clock": snappedf(c.time_left(), 0.01), "table": _table(), "teams": teams, "length": c.config.length, "mode": int(c.config.mode)}


func _table() -> Array:
	var out: Array = []
	for r in _session.client.copy.scores.ranked():
		out.append([r.id, r.name, r.team, r.kills, r.deaths, r.suicides, r.team_kills, roundi(r.damage)])
	return out


func _quality() -> Dictionary:
	var c := _session.client.copy
	return {"fixes": c.fixes, "worst_ease": snappedf(c.biggest_ease, 0.01), "starved": c.starved_ticks, "delay": snappedf(c.delay, 0.1),
		"in": _session.client.bytes_in, "out": _session.client.bytes_out, "worst_frame_ms": roundi(_worst_frame * 1000.0)}


func _say(what: String, d: Dictionary = {}) -> void:
	d["at"] = snappedf(Time.get_unix_time_from_system(), 0.001)
	d["who"] = _args.get("name", "x")
	d["ev"] = what
	print("LAN ", JSON.stringify(d))


func _process(delta: float) -> void:
	_t += delta
	if _net != null:
		_net.poll()
	if _over:
		return
	if _finder != null and not _asked:
		_look(delta)
	if _session == null or not is_instance_valid(_session):
		return
	var client := _session.client
	var live := client.is_live()
	if live and not _was_live:
		_was_live = true
		if client.copy.match_id != _started:
			_started = client.copy.match_id
			_live_at = _t
			_worst_frame = 0.0
			_say("live", {"match": _started, "players": client.copy.combat.fighters.size()})
		else:
			var p := _picture()
			p["took"] = snappedf(_session.last_move_took, 0.001)
			_say("back", p)
	elif live:
		_worst_frame = maxf(_worst_frame, delta)
	_second += delta
	if _second >= 1.0:
		_second = 0.0
		_host_buttons()
	if live and _t - _live_at > 4.0:
		_take("match%d" % _started)
	if client.pid > 0 and client.copy == null and client.phase() == LanServer.Phase.COUNTDOWN and float(client.lobby.countdown) < 8.0:
		_take("lobby")
	if client.result != null:
		_take("results")
	var into := _t - _live_at if _live_at >= 0.0 else -1.0
	if _started == 1 and _args.has("die") and into > _num("die"):
		_say("dying", _picture())
		OS.kill(OS.get_process_id())
	elif _started == 1 and _args.has("leave") and into > _num("leave"):
		_say("leaving", _picture())
		_over = true
		if _app != null:
			_app.leave_lan()
		else:
			_session.leave()
		get_tree().create_timer(2.0).timeout.connect(get_tree().quit)
	elif _started >= int(_num("matches", 1)) and (into > _num("tail", 8.0) if _num("matches", 1) > 1.0 else client.result != null and _t - _over_at > 6.0):
		_say("done", _quality())
		_over = true
		get_tree().quit()


func _look(delta: float) -> void:
	if _app == null:
		_finder.advance(delta)
	for g: Dictionary in _finder.games.values():
		if LanJoin.why_not(g) != "":
			continue
		if not _shot.has("list"):
			_say("found", {"address": g.address, "port": g.port, "after": snappedf(_t, 0.01), "host": g.host})
			_take("list")
		if not _args.has("shots") or _t > 4.0:
			_shot["list"] = true
			_join(str(g.address), int(g.port))
		return


func _host_buttons() -> void:
	var c := _session.client
	if not c.i_am_host():
		return
	var here: int = c.lobby.get("players", []).size()
	if c.phase() == LanServer.Phase.LOBBY and here >= int(_num("players", 2)):
		c.command("start")
	elif c.phase() == LanServer.Phase.RESULTS and int(_num("matches", 1)) > _started and c.result != null:
		get_tree().create_timer(2.0).timeout.connect(func() -> void: c.command("rematch"))


func _take(what: String) -> void:
	if not _args.has("shots") or _shot.has(what):
		return
	_shot[what] = true
	await RenderingServer.frame_post_draw
	var dir := str(_args.shots)
	DirAccess.make_dir_recursive_absolute(dir)
	get_viewport().get_texture().get_image().save_png(dir.path_join("%s-%s.png" % [_args.get("name", "x"), what]))


func _num(key: String, other: float = 0.0) -> float:
	return float(_args[key]) if _args.has(key) else other
