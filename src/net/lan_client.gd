class_name LanClient
extends Node
## An app's end of a LAN game: says hello, keeps the lobby as the host sees it, and while a
## match runs keeps its `MatchCopy` in step, sending the player's inputs. The host's own app
## uses the very same class over a link in memory, so it plays by the same rules and the same
## timing as everyone (US-33.4).

signal joined
signal lobby_changed
## The match to show: `copy.sim` is not in the tree yet. Whoever shows it adds it, or
## `world` does when nobody listens.
signal match_ready(copy: MatchCopy)
signal match_ended(result: MatchRules.Result)
signal chat(line: String, from: Dictionary, to_team: bool)
signal noted(line: String)
## Turned away, or the host says goodbye. `d` may hold the match's last state.
signal turned_away(reason: int, text: String, d: Dictionary)
signal told_to_wait
## Hosting moved and this phone is back in the match.
signal carried_on

const LOCAL_ID := 16
## With no match to send inputs for, a word this often keeps the seat, s.
const HERE_EVERY := 1.0

var rules: Ruleset
var uid: String = ""
## {name, toy, look}: how this player shows up.
var profile: Dictionary = {}
var standby_port: int = 0
var link: NetLink
var lobby: Dictionary = {}
var pid: int = 0
var copy: MatchCopy
var result: MatchRules.Result
## Gives the player's intent for a tick.
var intents: Callable = Callable()
## Where the match goes when nobody takes it from `match_ready`.
var world: Node
## Seconds since the host was last heard.
var quiet: float = 0.0
var log_lines: PackedStringArray = []
var clock := SimClock.new()
var bytes_out: int = 0
var bytes_in: int = 0

## Set while the whole app goes away, when nodes cannot be moved about.
var leaving_tree: bool = false

var _hello_sent: bool = false
var _here_due: float = 0.0
## The map being read in the background.
var _ahead: String = ""
var _live: bool = false
var _host_rules: Ruleset


func _init(ruleset: Ruleset, who: Dictionary = {}) -> void:
	name = "LanClient"
	rules = ruleset
	_host_rules = ruleset
	profile = who
	uid = Crypto.new().generate_random_bytes(LOCAL_ID).hex_encode()


## Uses this connection from now on; the hello goes out when it opens.
func connect_over(new_link: NetLink) -> void:
	if link != null and link != new_link:
		link.close()
	link = new_link
	quiet = 0.0
	_hello_sent = false


func is_in() -> bool:
	return pid > 0 and link != null and _hello_sent


## A match is on this phone and the match server is feeding it.
func is_live() -> bool:
	return copy != null and _live


func me() -> Dictionary:
	return player(pid)


func player(id: int) -> Dictionary:
	for p: Dictionary in lobby.get("players", []):
		if p.pid == id:
			return p
	return {}


func i_am_host() -> bool:
	return pid > 0 and int(lobby.get("host", 0)) == pid


func phase() -> int:
	return int(lobby.get("phase", LanServer.Phase.LOBBY))


func match_config() -> MatchConfig:
	var c := MatchConfig.defaults(_host_rules)
	c.read(lobby.get("config", {}))
	return c


func command(what: String, d: Dictionary = {}) -> void:
	var out := d.duplicate()
	out["do"] = what
	_send(NetProtocol.pack(NetProtocol.Msg.COMMAND, out))


func say_goodbye() -> void:
	_send(NetProtocol.pack(NetProtocol.Msg.GOODBYE))


func _send(data: PackedByteArray, channel: int = NetProtocol.Channel.CONTROL, reliable: bool = true) -> void:
	if link != null:
		bytes_out += data.size()
		link.send(data, channel, reliable)


func advance(dt: float) -> void:
	if link != null:
		link.poll(dt)
		if link != null and link.state == NetLink.State.OPEN and not _hello_sent:
			_hello_sent = true
			_send(NetProtocol.pack(NetProtocol.Msg.HELLO, {"protocol": NetProtocol.VERSION, "game": NetProtocol.game_version(),
				"uid": uid, "name": str(profile.get("name", "")), "toy": str(profile.get("toy", "soldier")), "look": str(profile.get("look", "base")), "zoom": int(profile.get("zoom", 0)),
				"port": standby_port, "ruleset": RulesetLoader.fingerprint(_host_rules)}))
	quiet += dt
	if copy != null:
		copy.pass_time(dt)
	if link != null:
		for data in link.take():
			quiet = 0.0
			bytes_in += data.size()
			_heard(data)
			if link == null:
				break
	_here_due -= dt
	if _here_due <= 0.0 and is_in():
		_here_due = HERE_EVERY
		_send(PackedByteArray([NetProtocol.Msg.HERE]))
	if is_live():
		for k in clock.advance(dt * copy.pace()):
			var i: InputIntent = intents.call() if intents.is_valid() else InputIntent.idle()
			copy.tick(i)
			if copy.seq % NetProtocol.INPUT_EVERY == 0:
				_send(copy.input_bytes(), NetProtocol.Channel.FAST, false)


## Stops playing on this copy until a match server feeds it again (US-31.4).
func freeze() -> void:
	_live = false


func _heard(data: PackedByteArray) -> void:
	match data[0]:
		NetProtocol.Msg.SNAPSHOT:
			if copy != null and copy.sim.is_inside_tree():
				if not _live:
					_live = true
					clock.reset()
				var b := NetCodec.buffer(data)
				b.seek(1)
				copy.on_snapshot(b)
		NetProtocol.Msg.STATE:
			if copy != null:
				copy.on_state(data.slice(1))
		NetProtocol.Msg.LOBBY:
			lobby = NetProtocol.unpack(data)
			_load_ahead()
			if copy != null and copy.watch != null:
				var host := player(int(lobby.get("host", 0)))
				copy.watch.watch(int(host.get("toy_id", 0)), str(host.get("name", "The host")))
			lobby_changed.emit()
		NetProtocol.Msg.WELCOME:
			_welcome(NetProtocol.unpack(data))
		NetProtocol.Msg.START:
			_start(NetProtocol.unpack(data))
		NetProtocol.Msg.RESULT:
			_finish(NetProtocol.unpack(data))
		NetProtocol.Msg.CHAT:
			var d := NetProtocol.unpack(data)
			chat.emit(QuickChat.line(int(d.get("line", -1))), player(int(d.get("pid", 0))), bool(d.get("team", false)))
		NetProtocol.Msg.NOTE:
			_note(str(NetProtocol.unpack(data).get("line", "")))
		NetProtocol.Msg.WAIT:
			told_to_wait.emit()
		NetProtocol.Msg.REFUSED, NetProtocol.Msg.GOODBYE:
			var d := NetProtocol.unpack(data)
			var reason := int(d.get("reason", 0))
			turned_away.emit(reason, str(d.get("text", NetProtocol.reason_text(reason))), d)


## Reads the map in the background during the countdown, so the match starts sooner.
func _load_ahead() -> void:
	var path := str((lobby.get("config", {}) as Dictionary).get("map", ""))
	if phase() == LanServer.Phase.COUNTDOWN and path != _ahead and path.begins_with(MapList.DIR + "/") and ResourceLoader.exists(path):
		_ahead = path
		ResourceLoader.load_threaded_request(path)


func _note(line: String) -> void:
	log_lines.append(line)
	noted.emit(line)


func _give_up(reason: NetProtocol.Reason) -> void:
	say_goodbye()
	turned_away.emit(reason, NetProtocol.reason_text(reason), {})


## US-44.1: run the host's ruleset, or say why this phone cannot.
func _welcome(d: Dictionary) -> void:
	if d.has("ruleset"):
		var raw: PackedByteArray = d.ruleset
		var plain := raw.decompress_dynamic(1 << 20, FileAccess.COMPRESSION_DEFLATE)
		var texts: Variant = bytes_to_var(plain) if plain.size() > 4 else null
		var got := RulesetLoader.from_texts(texts if texts is Dictionary else {})
		if not got.ok() or RulesetLoader.fingerprint(got.ruleset) != str(d.get("ruleset_id", "")):
			_give_up(NetProtocol.Reason.RULES)
			return
		_host_rules = got.ruleset
	pid = int(d.get("pid", 0))
	lobby = d.get("lobby", {})
	joined.emit()
	lobby_changed.emit()


func _start(d: Dictionary) -> void:
	var cfg := MatchConfig.defaults(_host_rules)
	cfg.read(d.get("config", {}))
	var id := int(d.get("match", 0))
	var again := copy != null and copy.match_id == id and copy.my_id == int(d.toy)
	_live = false
	result = null
	if not again:
		drop_copy()
		if not ResourceLoader.exists(cfg.map_path) or not cfg.map_path.begins_with(MapList.DIR + "/"):
			_give_up(NetProtocol.Reason.MAP)
			return
		# NF-10, US-44.3: the host's ruleset with the host's choices, whatever this phone has.
		copy = MatchCopy.new(cfg.apply(_host_rules), cfg, (load(cfg.map_path) as PackedScene).instantiate(), int(d.toy))
		copy.match_id = id
		copy.watch = HostWatch.new(copy.ruleset, _note)
	if again:
		_finish_start(d)
		return
	match_ready.emit(copy)
	if not copy.sim.is_inside_tree() and world != null:
		world.add_child(copy.sim)
	_finish_start(d)


func _finish_start(d: Dictionary) -> void:
	if not copy.rebase(d.state):
		_give_up(NetProtocol.Reason.BAD_HELLO)
		return
	copy.events_from(int(d.get("event", 1)))
	clock.reset()
	_send(NetProtocol.pack(NetProtocol.Msg.READY, {"match": copy.match_id}))
	carried_on.emit()


func _finish(d: Dictionary) -> void:
	if copy == null or int(d.get("match", -1)) != copy.match_id:
		return
	_live = false
	copy.codec.read_state(d.state, copy.sim, copy.scores, copy.my_id)
	copy.rules.stop(int(d.get("why", 0)) as MatchRules.End, float(d.get("time", 0.0)))
	result = copy.rules.result
	match_ended.emit(result)


## US-31.5: nobody can carry the match on; it ends here with what this phone knows.
func end_here() -> void:
	_live = false
	if copy != null and result == null:
		copy.rules.stop(MatchRules.End.NO_HOST, copy.server_time())
		result = copy.rules.result
		match_ended.emit(result)


func drop_copy() -> void:
	if copy != null and is_instance_valid(copy.sim):
		if copy.sim.get_parent() != null and not leaving_tree:
			copy.sim.get_parent().remove_child(copy.sim)
		copy.sim.queue_free()
	copy = null
	_live = false


func close() -> void:
	if link != null:
		link.close()
	link = null
	drop_copy()
	pid = 0
	lobby = {}
