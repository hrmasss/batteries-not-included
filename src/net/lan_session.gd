class_name LanSession
extends Node
## One app in a LAN game, host or not: its client, the match server while this phone hosts,
## the port it keeps open so it can host, and the move when the host is gone (US-31).
##
## Moving: every phone holds the same list of who hosts next, from the host. The first on it
## starts a match server from its own copy; the others connect to it, or to the one after when
## it does not answer. When nobody is left to try, the match ends with the scores so far.

## Hosting is moving; the match holds still.
signal moving(text: String)
## `host_name` hosts now.
signal moved(host_name: String)
## The game is over for this phone, and why.
signal closed(text: String)

enum Mode { OFF, HOSTING, JOINING, JOINED, MOVING }

## Share of the host's allowed silence after which the next host is called up.
const EARLY := 0.4
## Once a phone answers at all, it gets this long to let us in, s.
const REACHED_WAIT := 2.5
## How long a leaving host's last words get to go out, s.
const LINGER := 0.6
## How long to keep trying the old host when others still hear it, s.
const RETURN_FOR := 10.0
## A next host that did not pick up while the old one was quiet gets only this much more, s.
const UNANSWERED_TRY := 0.4
## A phone that took over and finds nobody with it may be the one that dropped out: it calls the
## old host this often, for this long, s.
const LOOK_BACK_EVERY := 1.0
const LOOK_BACK_FOR := 30.0

var rules: Ruleset
var mode: Mode = Mode.OFF
var client: LanClient
var server: LanServer
var standby: EnetPort
## Ports to try from; tests and several copies on one machine use their own.
var first_port: int = NetProtocol.PORT
## Make a link to an address, and open this phone's port; tests put a bad network in between.
var dial: Callable = EnetPort.dial
var open_port: Callable = EnetPort.open
## Whether this phone answers seekers while it hosts, and from which port.
var findable: bool = true
var find_port: int = NetProtocol.FIND_PORT
## Seconds from losing the host to playing on again, the last time it happened.
var last_move_took: float = -1.0

var _beacon: LanFinder.Beacon
var _tries: Array = []
## Knocking phones already told to hold on.
var _told: Dictionary = {}
## Time without a match server since the last word of the old one, until play goes on.
var _away: float = 0.0
var _resuming: bool = false
var _try_left: float = 0.0
var _move_time: float = 0.0
var _final: Dictionary = {}
var _knocking: Array = []
var _lingering: Array = []
var _join_left: float = 0.0
var _old_host: Array = []
var _last_ms: int = 0
var _moving_to: int = 0
var _reached: bool = false
## The new host knows this phone; only its silence can send us on now.
var _let_in: bool = false
var _wifi := WifiLock.new()
var _early: NetLink
var _early_pid: int = 0
var _early_time: float = 0.0
var _back: NetLink
var _back_time: float = 0.0
var _look_left: float = 0.0


func _init(ruleset: Ruleset, who: Dictionary = {}) -> void:
	name = "LanSession"
	rules = ruleset
	client = LanClient.new(ruleset, who)
	add_child(client)
	client.turned_away.connect(_on_turned_away)
	client.joined.connect(_on_joined)
	client.told_to_wait.connect(func() -> void: _try_left = maxf(_try_left, NetProtocol.HOST_SILENCE + 0.5))
	client.carried_on.connect(_on_carried_on)


func _process(_delta: float) -> void:
	# True time, not the engine's: after a pause the phone must know how long it was away.
	var now := Time.get_ticks_msec()
	var dt := (now - _last_ms) / 1000.0 if _last_ms > 0 else 0.0
	_last_ms = now
	if mode == Mode.HOSTING and dt > _patience() and server.seats.size() > 1:
		# This phone slept through its own match; the others have moved on without it.
		_lose_host({"lobby": server.lobby()})
		return
	advance(minf(dt, 0.5))


## Opens a game with these rules; this phone's player joins it at once (US-28.1).
func host(config: MatchConfig) -> bool:
	if not _open_port():
		closed.emit(Say.line("net.no_port"))
		return false
	server = LanServer.new(rules, config)
	server.port = standby
	add_child(server)
	server.probe = dial
	mode = Mode.HOSTING
	_wifi.take()
	_join_own()
	return true


## Joins a game at an address (US-29.3).
func join(address: String, port: int = NetProtocol.PORT) -> bool:
	_open_port()
	var link: NetLink = dial.call(address, port)
	if link == null:
		closed.emit(NetProtocol.reason_text(NetProtocol.Reason.NO_ANSWER))
		return false
	mode = Mode.JOINING
	_wifi.take()
	_join_left = NetProtocol.JOIN_PATIENCE
	client.connect_over(link)
	return true


## Leaves. A host hands the game over with its last words (US-31.2).
func leave() -> void:
	if mode == Mode.HOSTING:
		server.farewell()
		var port := server.port
		server.port = null
		_drop_server(false)
		if port != null:
			port.flush()
			_lingering.append([port, LINGER])
			standby = null
	elif mode != Mode.OFF:
		client.say_goodbye()
		if client.link is EnetLink:
			client.link.poll(0.0)
	client.close()
	_close_standby()
	mode = Mode.OFF
	_wifi.release()


func _exit_tree() -> void:
	client.leaving_tree = true
	if mode != Mode.OFF:
		leave()
	for x: Array in _lingering:
		x[0].poll()
		x[0].close()
	_lingering.clear()


func advance(dt: float) -> void:
	for x: Array in _lingering.duplicate():
		x[0].poll()
		x[1] -= dt
		if x[1] <= 0.0:
			x[0].close()
			_lingering.erase(x)
	if mode == Mode.OFF:
		return
	if server != null:
		server.advance(dt)
		if findable:
			_be_found()
	elif standby != null:
		_answer_door(dt)
	client.advance(dt)
	match mode:
		Mode.HOSTING:
			if _look_left > 0.0:
				_look_back(dt)
		Mode.JOINING:
			_join_left -= dt
			if client.link == null or client.link.state == NetLink.State.CLOSED or _join_left <= 0.0:
				_stop(NetProtocol.reason_text(NetProtocol.Reason.NO_ANSWER))
		Mode.JOINED:
			if client.link == null or client.link.state == NetLink.State.CLOSED or client.quiet > _patience():
				_lose_host({})
			else:
				_knock_early(dt)
		Mode.MOVING:
			_move_time += dt
			_try_left -= dt
			if not _reached and client.link != null and client.link.state == NetLink.State.OPEN:
				# It is there and answering; a lost packet or two must not send us elsewhere.
				_reached = true
				_try_left = maxf(_try_left, REACHED_WAIT)
			if _let_in and client.quiet < NetProtocol.HOST_SILENCE:
				_try_left = maxf(_try_left, dt)
			if _try_left <= 0.0 or client.link == null or client.link.state == NetLink.State.CLOSED:
				_try_next()
	if _resuming:
		_away += dt
		if client.is_live() or client.copy == null or client.result != null:
			_resuming = false
			last_move_took = _away


## The host has gone quiet: open a line to the phone that would take over, so the move is short
## if it comes to that. Nothing is said on it unless the host is really gone.
func _knock_early(dt: float) -> void:
	if _early != null:
		_early.poll(dt)
		_early_time += dt
		if client.quiet < NetProtocol.BEAT:
			_drop_early()
	elif client.is_live() and client.quiet > NetProtocol.HOST_SILENCE * EARLY:
		for id: int in client.lobby.get("next", []):
			var p := client.player(id)
			if not p.is_empty():
				if id != client.pid:
					_early = dial.call(p.address, p.port)
					_early_pid = id
					_early_time = 0.0
				return


## This phone took over but nobody came along. When the old host answers after all, it was this
## phone's line that broke: go back, or the two would play two matches.
func _look_back(dt: float) -> void:
	_look_left -= dt
	if server.seats.any(func(s: LanSeat) -> bool: return not s.host and s.link != null):
		_look_left = 0.0
	_back_time += dt
	if _back != null:
		_back.poll(dt)
		if _back.state == NetLink.State.OPEN and _look_left > 0.0:
			_go_back()
			return
		if _back.state == NetLink.State.CLOSED or _back_time > NetProtocol.TAKEOVER_TRY or _look_left <= 0.0:
			_back.close()
			_back = null
			_back_time = 0.0
	elif _look_left > 0.0 and _back_time > LOOK_BACK_EVERY:
		_back = dial.call(_old_host[0], _old_host[1])
		_back_time = 0.0


func _go_back() -> void:
	var me := client.player(client.pid)
	standby = null
	server.port.close()
	_drop_server(true)
	_open_port()
	mode = Mode.MOVING
	_move_time = 0.0
	_away = 0.0
	_resuming = true
	client.freeze()
	_tries = [me]
	_moving_to = client.pid
	_reached = true
	_let_in = false
	_try_left = REACHED_WAIT
	_look_left = 0.0
	client.connect_over(_back)
	_back = null


func _drop_early() -> void:
	if _early != null:
		_early.close()
	_early = null


## How long the host may be silent. Loading a map can stop a slow phone for seconds.
func _patience() -> float:
	var near_start := client.phase() == LanServer.Phase.COUNTDOWN and float(client.lobby.get("countdown", 0.0)) < 1.5
	if near_start or client.phase() == LanServer.Phase.LOADING or (client.copy != null and client.result == null and not client.is_live()):
		return NetProtocol.LOAD_PATIENCE
	return NetProtocol.HOST_SILENCE


## Answers whoever looks for games nearby (US-28.4).
func _be_found() -> void:
	if _beacon == null:
		_beacon = LanFinder.Beacon.new()
		if not _beacon.open(find_port):
			findable = false
			return
	_beacon.poll(server.listing, server.port.port if server.port != null else 0)


# --- ports ----------------------------------------------------------------------------------

func _open_port() -> bool:
	if standby == null:
		standby = open_port.call(first_port)
	client.standby_port = standby.port if standby != null else 0
	return standby != null


func _close_standby() -> void:
	_drop_early()
	if _back != null:
		_back.close()
	_back = null
	for x: NetLink in _knocking:
		x.close()
	_knocking.clear()
	if standby != null:
		standby.close()
	standby = null


## Someone connects to this phone though it does not host. Either their host just died and this
## phone is next, or they are lost: say which.
func _answer_door(_dt: float) -> void:
	standby.poll()
	for l in standby.take_arrived():
		_knocking.append(l)
	if _knocking.is_empty():
		_told.clear()
	for l: NetLink in _knocking.duplicate():
		if l.state == NetLink.State.CLOSED:
			_knocking.erase(l)
		elif not l._in.is_empty() and mode == Mode.JOINED and client.quiet < NetProtocol.HOST_SILENCE * 0.4:
			l.send(NetProtocol.pack(NetProtocol.Msg.REFUSED, {"reason": NetProtocol.Reason.HOST_ALIVE,
				"address": client.link.address, "port": client.link.port}))
			l.close()
			_knocking.erase(l)
		elif not l._in.is_empty() and not _told.has(l):
			_told[l] = true
			l.send(PackedByteArray([NetProtocol.Msg.WAIT]))


# --- joining --------------------------------------------------------------------------------

func _join_own() -> void:
	var ends := LocalLink.pair()
	server.accept(ends[1], true)
	client.connect_over(ends[0])


func _on_joined() -> void:
	if mode == Mode.JOINING:
		mode = Mode.JOINED
	elif mode == Mode.MOVING:
		_let_in = true
		if client.copy == null or client.result != null:
			_on_carried_on()


func _on_turned_away(reason: int, text: String, d: Dictionary) -> void:
	match reason:
		NetProtocol.Reason.HOST_LEFT:
			_lose_host(d)
		NetProtocol.Reason.HOST_ALIVE:
			if mode == Mode.MOVING and _move_time < RETURN_FOR:
				_told_alive(d)
			else:
				_stop(NetProtocol.reason_text(NetProtocol.Reason.LOST))
		_:
			if mode == Mode.MOVING and reason != NetProtocol.Reason.KICKED:
				_try_next()
			else:
				_stop(text)


## The phone that should take over still hears a host. When that is another host than the one
## lost, go there. When it is the same and it said goodbye, the news has not reached that phone
## yet: ask again. Otherwise only this phone's line broke: go back.
func _told_alive(d: Dictionary) -> void:
	var there := client.player(_moving_to)
	if not there.is_empty():
		_tries.push_front(there)
	var host: Array = [str(d.get("address", "")), int(d.get("port", 0))]
	if host[0] != "" and host != _old_host:
		pass
	elif not _final.is_empty() or _old_host.is_empty():
		_try_next()
		return
	else:
		host = _old_host
	_try_left = NetProtocol.TAKEOVER_TRY
	_reached = false
	_let_in = false
	client.connect_over(dial.call(host[0], host[1]))


func _stop(text: String) -> void:
	if client.copy != null and client.result == null and client.lobby.size() > 0:
		client.end_here()
	if client.link != null:
		client.link.close()
		client.link = null
	_drop_server(true)
	_close_standby()
	mode = Mode.OFF
	_wifi.release()
	closed.emit(text)


func _drop_server(close_port: bool) -> void:
	if server == null:
		return
	if _beacon != null:
		_beacon.close()
		_beacon = null
	if not close_port:
		server.port = null
	server.close()
	server.queue_free()
	if not client.leaving_tree:
		remove_child(server)
	server = null


# --- the move -------------------------------------------------------------------------------

## The host is gone, or this phone was away from its own match. `last` may hold the host's own
## last state, which beats this phone's copy.
func _lose_host(last: Dictionary) -> void:
	if mode == Mode.MOVING or mode == Mode.OFF:
		return
	var known: Dictionary = last.get("lobby", client.lobby)
	if server != null:
		standby = null
		server.port.close()
		_drop_server(true)
		_open_port()
	elif client.link != null and client.link.address != "":
		_old_host = [client.link.address, client.link.port]
	client.lobby = known
	_final = last
	mode = Mode.MOVING
	_move_time = 0.0
	_away = client.quiet if last.is_empty() else 0.0
	_resuming = true
	client.freeze()
	_tries = []
	for id: int in known.get("next", []):
		var p := client.player(id)
		if not p.is_empty() and id != int(known.get("host", 0)):
			_tries.append(p)
	var first: Dictionary = _tries[0] if not _tries.is_empty() else {}
	moving.emit(Say.line("net.moving", {"who": first.name}) if not first.is_empty() else Say.line("net.host_left"))
	_try_next()


func _try_next() -> void:
	if _tries.is_empty():
		_stop(Say.line("net.nobody"))
		return
	var p: Dictionary = _tries.pop_front()
	_moving_to = p.pid
	_try_left = NetProtocol.TAKEOVER_TRY
	_reached = false
	_let_in = false
	if p.pid == client.pid:
		_become_host()
		return
	if _early != null and _early_pid == p.pid and _early.state != NetLink.State.CLOSED:
		if _early.state == NetLink.State.CONNECTING and _early_time > NetProtocol.TAKEOVER_TRY:
			_try_left = UNANSWERED_TRY
		client.connect_over(_early)
		_early = null
	else:
		client.connect_over(dial.call(p.address, p.port))


func _become_host() -> void:
	if not _open_port():
		_try_next()
		return
	var known := client.lobby
	var copy := {}
	if client.copy != null and client.result == null:
		copy = client.copy.handover()
		if _final.has("state"):
			copy = {"state": _final.state, "events": [], "places": {}, "me": client.copy.my_id, "self": PackedByteArray(), "tick": NetCodec.state_tick(_final.state)}
	server = LanServer.new(client._host_rules, MatchConfig.defaults(client._host_rules))
	server.port = standby
	add_child(server)
	server.probe = dial
	server.take_over(known, copy)
	for l: NetLink in _knocking:
		server.accept(l)
	_knocking.clear()
	_try_left = NetProtocol.JOIN_PATIENCE
	_join_own()


func _on_carried_on() -> void:
	if mode != Mode.MOVING:
		return
	_drop_early()
	mode = Mode.HOSTING if server != null else Mode.JOINED
	client.quiet = 0.0
	_look_left = LOOK_BACK_FOR if server != null and _final.is_empty() and not _old_host.is_empty() else 0.0
	_back_time = 0.0
	moved.emit(str(client.player(int(client.lobby.get("host", 0))).get("name", "")))
