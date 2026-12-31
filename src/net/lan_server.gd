class_name LanServer
extends Node
## The match server of a LAN game (rules A1, A2): the lobby, the match, and every player's
## connection. It runs inside the host's app, whose own game joins it like any other phone, and
## would run the same with no app around it. The match has a physics world of its own, so it
## never touches what the host's screen shows.
##
## `advance` moves it by real time; nothing here reads the engine's clock, so tests drive it.

signal ended(result: MatchRules.Result)

enum Phase { LOBBY, COUNTDOWN, LOADING, PLAYING, RESULTS, HOLD }

## The most the game itself makes a player see late, ticks: drawing others and queueing inputs.
const OWN_DELAY := 8
const PROBE_EVERY := 3.0
## Teams a player can be on, from 1.
const FIRST_TEAM := 1
const LOBBY_EVERY := 0.5
## Events older than every player's last word are forgotten; at most this many wait.
const EVENTS_KEPT := 2000
## Bytes of events in one snapshot; the rest wait for the next.
const EVENT_BYTES := 900
## Ping steps that count as the same connection, ms, so small wobbles never change who hosts next.
const PING_STEP := 60.0

var base_rules: Ruleset
var config: MatchConfig
var seats: Array[LanSeat] = []
var phase: Phase = Phase.LOBBY
var countdown: float = 0.0
var match_id: int = 0
var runner: MatchRunner
var sim: MatchSim
var port: EnetPort
## What was refused or looked wrong, newest last (US-34.4).
var log_lines: PackedStringArray = []

var _codec: NetCodec
var _rules: Ruleset
var _standard: bool = true
var _texts: PackedByteArray
var _world: SubViewport
var _clock := SimClock.new()
var _strangers: Array = []
var _beat: float = 0.0
## Fixes where toys and items land, for tests; 0 is a new match every time.
var match_seed: int = 0
## Makes a link to an address, to try the phones that may host next.
var probe: Callable = Callable()
## Tells this game from others in a seeker's list.
var _id: int = randi()
var _next_pid: int = 1
var _next_order: int = 1
var _events: Array = []
var _event_count: int = 0
var _away: Dictionary = {}
var _banned: Dictionary = {}
var _chat_at: Dictionary = {}
var _time: float = 0.0
var _phase_time: float = 0.0
var _lobby_due: float = 0.0
var _hold_then: Phase = Phase.LOBBY
var _hold_left: float = 0.0


func _init(ruleset: Ruleset, match_config: MatchConfig) -> void:
	name = "LanServer"
	base_rules = ruleset
	config = match_config.copy()
	config.clamp_to(ruleset)
	_texts = var_to_bytes(RulesetLoader.to_texts(ruleset)).compress(FileAccess.COMPRESSION_DEFLATE)
	var std := RulesetLoader.load_standard()
	_standard = std.ok() and RulesetLoader.fingerprint(std.ruleset) == RulesetLoader.fingerprint(ruleset)


## A new phone wants in, or the app this server runs in (`own`). The first message says who.
func accept(link: NetLink, own: bool = false) -> void:
	_strangers.append([link, 0.0, own])


func advance(dt: float) -> void:
	_time += dt
	_phase_time += dt
	if port != null:
		port.poll()
		for l in port.take_arrived():
			accept(l)
	_meet_strangers(dt)
	_try_heirs(dt)
	for s: LanSeat in seats.duplicate():
		_listen(s, dt)
	match phase:
		Phase.COUNTDOWN:
			countdown -= dt
			if countdown <= 0.0:
				_start_match()
		Phase.LOADING:
			if _phase_time >= NetProtocol.LOAD_PATIENCE or seats.all(func(s: LanSeat) -> bool: return s.ready or s.link == null):
				_go(Phase.PLAYING)
		Phase.PLAYING:
			for k in _clock.advance(dt):
				_tick()
				if phase != Phase.PLAYING:
					break
		Phase.HOLD:
			_hold_left -= dt
			if _hold_left <= 0.0 or seats.all(func(s: LanSeat) -> bool: return s.link != null and (s.ready or runner == null)):
				_end_hold()
	if phase != Phase.PLAYING:
		_beat -= dt
		if _beat <= 0.0:
			_beat = NetProtocol.BEAT
			for s in seats:
				if s.link != null:
					s.link.send(PackedByteArray([NetProtocol.Msg.HERE]), NetProtocol.Channel.FAST, false)
	_lobby_due -= dt
	if _lobby_due <= 0.0:
		_send_lobby()


func _go(p: Phase) -> void:
	phase = p
	_phase_time = 0.0
	_send_lobby()


# --- people coming and going ----------------------------------------------------------------

func _meet_strangers(dt: float) -> void:
	for x: Array in _strangers.duplicate():
		var link: NetLink = x[0]
		x[1] += dt
		link.poll(dt)
		if link.state == NetLink.State.CLOSED or x[1] > NetProtocol.JOIN_PATIENCE:
			link.close()
			_strangers.erase(x)
			continue
		var got := link.take()
		if got.is_empty():
			continue
		_strangers.erase(x)
		if got[0][0] != NetProtocol.Msg.HELLO:
			link.close()
			continue
		_hello(link, NetProtocol.unpack(got[0]), x[2])
		for k in range(1, got.size()):
			link._in.append(got[k])


func _refuse(link: NetLink, reason: NetProtocol.Reason, text: String = "") -> void:
	link.send(NetProtocol.pack(NetProtocol.Msg.REFUSED, {"reason": reason, "text": text if text != "" else NetProtocol.reason_text(reason)}))
	link.close()


func _hello(link: NetLink, d: Dictionary, own: bool) -> void:
	var uid := str(d.get("uid", ""))
	var theirs := int(d.get("protocol", 0))
	if theirs != NetProtocol.VERSION:
		_refuse(link, NetProtocol.Reason.VERSION, NetProtocol.version_text(NetProtocol.VERSION, NetProtocol.game_version(), theirs, str(d.get("game", "?"))))
		return
	if uid.length() < 8 or uid.length() > 64:
		_refuse(link, NetProtocol.Reason.BAD_HELLO)
		return
	if _banned.has(uid):
		_refuse(link, NetProtocol.Reason.KICKED)
		return
	var seat := seat_of(uid)
	if seat == null:
		var why := closed_to_joiners()
		if why != NetProtocol.Reason.NONE:
			_refuse(link, why)
			return
		seat = LanSeat.new()
		seat.pid = _next_pid
		_next_pid += 1
		seat.uid = uid
		seat.order = _next_order
		_next_order += 1
		seats.append(seat)
		seat.team = _smaller_team(seat)
	elif seat.link != null and seat.link != link:
		# The same phone again before its old connection was noticed dead.
		seat.link.close()
	seat.link = link
	seat.quiet = 0.0
	seat.host = own
	seat.name = clean_name(str(d.get("name", "")), seat.pid)
	seat.toy_type = StringName(str(d.get("toy", "soldier")).left(40))
	seat.look = StringName(str(d.get("look", "base")).left(40))
	seat.zoom_mode = LanSeat.to_zoom_mode(d.get("zoom", 0))
	seat.standby_port = clampi(int(d.get("port", 0)), 0, 65535)
	seat.address = link.address
	seat.reset_inputs()
	var welcome := {"pid": seat.pid, "ruleset_id": RulesetLoader.fingerprint(base_rules), "lobby": lobby()}
	if str(d.get("ruleset", "")) != welcome.ruleset_id:
		welcome["ruleset"] = _texts
	link.send(NetProtocol.pack(NetProtocol.Msg.WELCOME, welcome))
	var in_match := runner != null and phase in [Phase.LOADING, Phase.PLAYING, Phase.HOLD]
	if in_match and sim.combat.fighter(seat.toy_id) == null:
		_join_match(seat)
	# The lobby first: who hosts and who plays is known when the match appears.
	_send_lobby()
	if in_match:
		_send_start(seat)


static func clean_name(raw: String, pid: int) -> String:
	var out := ""
	for ch in raw.strip_edges().left(16):
		if ch.unicode_at(0) >= 32:
			out += ch
	return out if out != "" else "Player %d" % pid


func seat_of(uid: String) -> LanSeat:
	for s in seats:
		if s.uid == uid:
			return s
	return null


func seat_by_pid(pid: int) -> LanSeat:
	for s in seats:
		if s.pid == pid:
			return s
	return null


## Why nobody new can come in now, or NONE (US-29.5).
func closed_to_joiners() -> NetProtocol.Reason:
	if seats.size() >= config.players:
		return NetProtocol.Reason.FULL
	if phase == Phase.PLAYING and runner.time_left() <= _rules.respawn_wait + 1.0:
		return NetProtocol.Reason.IN_RESULTS
	return NetProtocol.Reason.NONE


## US-29.6: a joiner goes to the side with the fewest players, the first of them on a tie.
func _smaller_team(but: LanSeat = null) -> int:
	var best := FIRST_TEAM
	var fewest := 1 << 20
	for t in range(FIRST_TEAM, config.teams + FIRST_TEAM):
		var n := 0
		for s in seats:
			if s != but and s.team == t:
				n += 1
		if n < fewest:
			fewest = n
			best = t
	return best


## A player joins, or comes back to, a match under way (US-29.6, US-32.1).
func _join_match(seat: LanSeat) -> void:
	var back: Dictionary = _away.get(seat.uid, {})
	if not back.is_empty() and _time - float(back.at) <= NetProtocol.SEAT_KEPT:
		seat.team = back.team
	else:
		back = {}
		seat.team = _smaller_team(seat)
	_away.erase(seat.uid)
	var f := sim.combat.join_waiting(seat.team if config.is_teams() else Fighter.NO_TEAM, seat.toy_type)
	seat.toy_id = f.id()
	seat.dress(f)
	runner.add_human(f, seat.name)
	if not back.is_empty():
		var row := runner.scores.row(f.id())
		for k: String in ["kills", "deaths", "suicides", "team_kills", "damage", "best_streak"]:
			row.set(k, back.row[k])
		NetCodec.count_fighters(sim.combat, runner.scores)
	_send_state()


func _listen(s: LanSeat, dt: float) -> void:
	if s.link == null:
		# Known from the old host and not here yet.
		s.quiet += dt
		if phase != Phase.HOLD and s.quiet > NetProtocol.LATE_WAIT:
			drop(s)
		return
	s.link.poll(dt)
	s.quiet += dt
	for data in s.link.take():
		s.quiet = 0.0
		_heard(s, data)
		if s.link == null:
			return
	if s.quiet > NetProtocol.PLAYER_SILENCE + (NetProtocol.LOAD_PATIENCE if runner != null and not s.ready else 0.0):
		drop(s)
	elif s.link.state == NetLink.State.CLOSED:
		# Gone without a goodbye: the seat waits a moment, for the phone may be back at once.
		s.link = null
		s.quiet = 0.0
		s.ready = false
		_send_lobby()


func _heard(s: LanSeat, data: PackedByteArray) -> void:
	match data[0]:
		NetProtocol.Msg.INPUT:
			if runner == null or not phase in [Phase.LOADING, Phase.PLAYING]:
				return
			var b := NetCodec.buffer(data)
			b.seek(1)
			var before := s.skipped
			if not s.take_inputs(b, sim.tick, _event_count):
				note("%s sent an input that makes no sense; ignored" % s.name)
			elif s.skipped / 120 > before / 120:
				note("%s sent moves faster than the game's clock; the extra ones were ignored" % s.name)
		NetProtocol.Msg.READY:
			if int(NetProtocol.unpack(data).get("match", -1)) == match_id:
				s.ready = true
		NetProtocol.Msg.COMMAND:
			_command(s, NetProtocol.unpack(data))
		NetProtocol.Msg.GOODBYE:
			drop(s)
		NetProtocol.Msg.HERE, NetProtocol.Msg.HELLO:
			pass
		_:
			note("%s sent something unknown; ignored" % s.name)


## A player is gone: out of the lobby, or out of play with their score kept a while (US-32).
func drop(s: LanSeat) -> void:
	if s.link != null:
		s.link.close()
		s.link = null
	_leave_match(s)
	seats.erase(s)
	_send_lobby()


func _leave_match(s: LanSeat) -> void:
	if runner == null or sim.combat.fighter(s.toy_id) == null:
		return
	var row := runner.scores.row(s.toy_id)
	if row != null:
		_away[s.uid] = {"row": row.to_dict(), "team": s.team, "at": _time}
	if phase in [Phase.LOADING, Phase.PLAYING, Phase.HOLD]:
		runner.leave(s.toy_id)
		s.toy_id = 0


# --- the lobby ------------------------------------------------------------------------------

## What everyone sees and keeps: players, rules, phase, and who hosts next.
func lobby() -> Dictionary:
	var host_pid := 0
	for s in seats:
		if s.host:
			host_pid = s.pid
	return {
		"phase": int(phase), "config": config.to_dict(), "match": match_id, "host": host_pid,
		"countdown": countdown, "cancel": can_cancel(), "next": succession(),
		"rules": base_rules.name, "standard": _standard,
		"players": seats.map(func(s: LanSeat) -> Dictionary: return s.to_dict()),
	}


## Who hosts if this phone goes: the best connection first, then who joined first (US-31.2).
## The host works it out and tells everyone, so every phone has the same list.
func succession() -> Array:
	var able := seats.filter(func(s: LanSeat) -> bool: return not s.host and s.link != null and s.standby_port > 0)
	able.sort_custom(func(a: LanSeat, b: LanSeat) -> bool:
		if a.reachable != b.reachable:
			return a.reachable
		var qa := _quality(a)
		var qb := _quality(b)
		return a.order < b.order if qa == qb else qa < qb)
	return able.map(func(s: LanSeat) -> int: return s.pid)


## Calls each phone's own port once, to know it could take over: some networks let phones call
## out but not each other. Phones that cannot be reached go last in line.
func _try_heirs(dt: float) -> void:
	for s in seats:
		if s.host or s.reachable or s.link == null or s.standby_port <= 0 or not probe.is_valid():
			continue
		s.probe_wait -= dt
		if s.probe != null:
			s.probe.poll(dt)
			if s.probe.state == NetLink.State.OPEN:
				s.reachable = true
			if s.reachable or s.probe_wait <= 0.0 or s.probe.state == NetLink.State.CLOSED:
				s.probe.close()
				s.probe = null
				s.probe_wait = PROBE_EVERY
		elif s.probe_wait <= 0.0:
			s.probe_wait = PROBE_EVERY
			s.probe = probe.call(s.address, s.standby_port)


static func _quality(s: LanSeat) -> int:
	return int(s.ping / PING_STEP) + int(s.loss / 0.1)


func _send_lobby() -> void:
	_lobby_due = LOBBY_EVERY
	for s in seats:
		if s.link != null:
			s.ping = s.link.rtt() if s.ping <= 0.0 else lerpf(s.ping, s.link.rtt(), 0.2)
			s.loss = lerpf(s.loss, s.link.loss(), 0.2)
	_to_all(NetProtocol.pack(NetProtocol.Msg.LOBBY, lobby()))


func _to_all(data: PackedByteArray, channel: int = NetProtocol.Channel.CONTROL) -> void:
	for s in seats:
		if s.link != null:
			s.link.send(data, channel)


func note(line: String) -> void:
	log_lines.append(line)
	if log_lines.size() > 200:
		log_lines.remove_at(0)
	_to_all(NetProtocol.pack(NetProtocol.Msg.NOTE, {"line": line}))


func _command(s: LanSeat, d: Dictionary) -> void:
	var what := str(d.get("do", ""))
	match what:
		"team":
			var t := int(d.get("team", 0))
			if phase in [Phase.LOBBY, Phase.COUNTDOWN, Phase.RESULTS] and t >= FIRST_TEAM and t < FIRST_TEAM + config.teams:
				s.team = t
				_send_lobby()
			return
		"zoom":
			s.zoom_mode = LanSeat.to_zoom_mode(d.get("mode", 0))
			var f := sim.combat.fighter(s.toy_id) if sim != null else null
			if f != null:
				sim.combat.set_zoom_mode(f, s.zoom_mode)
			return
		"chat":
			_chat(s, int(d.get("line", -1)), bool(d.get("team", false)))
			return
	if not s.host:
		note("%s asked for something only the host can do; ignored" % s.name)
		return
	match what:
		"config":
			if phase in [Phase.LOBBY, Phase.RESULTS]:
				set_config(d.get("config", {}))
		"start", "rematch":
			start_countdown()
		"cancel":
			cancel_countdown()
		"balance":
			balance()
		"kick":
			kick(int(d.get("pid", 0)))
		"lobby":
			if phase == Phase.RESULTS:
				_clear_match()
				_go(Phase.LOBBY)


func set_config(d: Variant) -> void:
	if not d is Dictionary:
		return
	config.read(d)
	config.clamp_to(base_rules)
	config.players = maxi(config.players, seats.size())
	for s in seats:
		if s.team >= FIRST_TEAM + config.teams:
			s.team = _smaller_team(s)
	_send_lobby()


## Why the match cannot start, or "" when it can.
func cannot_start() -> String:
	if seats.size() < int(base_rules.players_min):
		return "Waiting for another player."
	if config.is_teams():
		var used := {}
		for s in seats:
			used[s.team] = true
		if used.size() < MatchConfig.SIDES:
			return "Everyone is on one team. Balance the teams or switch."
	return ""


## US-30.3, US-20.4: a start and a rematch are the same countdown with the players as they are.
func start_countdown() -> void:
	if not phase in [Phase.LOBBY, Phase.RESULTS] or cannot_start() != "":
		return
	_clear_match()
	countdown = base_rules.lobby_countdown
	_go(Phase.COUNTDOWN)


## T-74: only in the first seconds.
func can_cancel() -> bool:
	return phase == Phase.COUNTDOWN and base_rules.lobby_countdown - countdown <= base_rules.lobby_cancel


func cancel_countdown() -> void:
	if can_cancel():
		countdown = 0.0
		_go(Phase.LOBBY)


## US-30.2: evens the teams out in one tap, moving the last to join first.
func balance() -> void:
	if not phase in [Phase.LOBBY, Phase.COUNTDOWN, Phase.RESULTS]:
		return
	for guard in seats.size():
		var by := {}
		for t in range(FIRST_TEAM, FIRST_TEAM + config.teams):
			by[t] = seats.filter(func(s: LanSeat) -> bool: return s.team == t)
		var small: int = FIRST_TEAM
		var big: int = FIRST_TEAM
		for t: int in by:
			if by[t].size() < by[small].size():
				small = t
			if by[t].size() > by[big].size():
				big = t
		if by[big].size() - by[small].size() <= 1:
			break
		(by[big].back() as LanSeat).team = small
	_send_lobby()


## US-30.4: out, and not back in this game.
func kick(pid: int) -> void:
	var s := seat_by_pid(pid)
	if s == null or s.host:
		return
	_banned[s.uid] = true
	if s.link != null:
		s.link.send(NetProtocol.pack(NetProtocol.Msg.GOODBYE, {"reason": NetProtocol.Reason.KICKED}))
	drop(s)


func _chat(s: LanSeat, line: int, to_team: bool) -> void:
	if QuickChat.line(line) == "" or _time - float(_chat_at.get(s.pid, -INF)) < QuickChat.REST:
		return
	_chat_at[s.pid] = _time
	var data := NetProtocol.pack(NetProtocol.Msg.CHAT, {"pid": s.pid, "line": line, "team": to_team})
	for o in seats:
		if o.link != null and (not to_team or not config.is_teams() or o.team == s.team):
			o.link.send(data)


# --- the match ------------------------------------------------------------------------------

func _make_world() -> void:
	_clear_match()
	_rules = config.apply(base_rules)
	_codec = NetCodec.new(_rules)
	_world = SubViewport.new()
	_world.name = "World"
	_world.world_2d = World2D.new()
	_world.size = Vector2i(2, 2)
	_world.disable_3d = true
	_world.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_world)
	sim = MatchSim.new()
	sim.setup(_rules, (load(config.map_path) as PackedScene).instantiate())
	_world.add_child(sim)
	var c := sim.start_combat(match_seed if match_seed != 0 else randi())
	# The limit is for the network's delay (NF-6). What the game adds itself, by drawing the
	# others a little late and keeping an input in hand, comes on top.
	c.lag_limit = roundi(_rules.lag_limit * SimClock.TICK_RATE) + OWN_DELAY if _rules.lag_limit > 0.0 else 0
	runner = MatchRunner.new(sim, config)
	runner.ended.connect(_on_ended)
	c.event.connect(_on_event)
	_events.clear()
	_event_count = 0
	_clock.reset()


func _start_match() -> void:
	if cannot_start() != "":
		_go(Phase.LOBBY)
		return
	config.seed_value = randi()
	match_id += 1
	_make_world()
	_away.clear()
	for s in seats:
		var f := sim.combat.spawn(s.team if config.is_teams() else Fighter.NO_TEAM, s.toy_type)
		s.toy_id = f.id()
		s.dress(f)
		runner.add_human(f, s.name)
		s.reset_inputs()
	phase = Phase.LOADING
	_phase_time = 0.0
	for s in seats:
		_send_start(s)
	_send_lobby()
	if port != null:
		# Now, before this phone's own app stops to load the map.
		port.flush()


func _send_start(s: LanSeat) -> void:
	if s.link == null:
		return
	s.reset_inputs()
	s.acked_event = _event_count
	s.link.send(NetProtocol.pack(NetProtocol.Msg.START, {"match": match_id, "config": config.to_dict(), "toy": s.toy_id,
		"event": _event_count + 1, "state": _codec.state_bytes(sim, runner.scores)}))


func _clear_match() -> void:
	if _world != null:
		_world.queue_free()
		if is_inside_tree() and not get_parent().is_queued_for_deletion():
			remove_child(_world)
	_world = null
	sim = null
	runner = null


func _on_event(e: Dictionary) -> void:
	if not NetCodec.EVENTS.has(e.type):
		return
	var at := e.duplicate()
	# The event belongs to the tick being worked out, whose number the sim has not taken yet.
	at.tick = sim.tick + 1
	_event_count += 1
	_events.append(_codec.event_bytes(at))


func _tick() -> void:
	var intents := {}
	for s in seats:
		var f := sim.combat.fighter(s.toy_id)
		if f == null:
			continue
		intents[s.toy_id] = s.next_input(sim.tick, sim.combat.lag_limit)
		f.view_lag = s.view_lag
	_watch_idle()
	runner.step(intents)
	if runner.is_over():
		return
	if sim.tick % NetProtocol.SNAPSHOT_EVERY == 0:
		_send_snapshots()
	if sim.tick % NetProtocol.STATE_EVERY == 0:
		_send_state()


## T-94: warns a player who left the controls, then lets them go. The host stays.
func _watch_idle() -> void:
	for s: LanSeat in seats.duplicate():
		if s.host or s.link == null:
			continue
		if s.still == roundi(_rules.idle_warn * SimClock.TICK_RATE):
			s.link.send(NetProtocol.pack(NetProtocol.Msg.NOTE, {"line": "Still there? Move, or you leave the match soon."}))
		elif s.still >= roundi(_rules.idle_remove * SimClock.TICK_RATE):
			s.link.send(NetProtocol.pack(NetProtocol.Msg.GOODBYE, {"reason": NetProtocol.Reason.IDLE}))
			drop(s)


## Rule A5: the full copy every phone keeps.
func _send_state() -> void:
	var data := PackedByteArray([NetProtocol.Msg.STATE])
	data.append_array(_codec.state_bytes(sim, runner.scores))
	for s in seats:
		if s.link != null and s.ready:
			s.link.send(data, NetProtocol.Channel.STATE)


## Rule A6: to each app its own toy exactly, what happened, and the other toys, the far ones
## less often (T-93).
func _send_snapshots() -> void:
	var toys: Array = []
	for f in sim.combat.fighters:
		var b := StreamPeerBuffer.new()
		_codec.put_toy(b, f)
		toys.append([f, b.data_array])
	var oldest := _event_count
	for s in seats:
		if s.link == null or not s.ready:
			continue
		var me := sim.combat.fighter(s.toy_id)
		if me == null:
			continue
		oldest = mini(oldest, s.acked_event)
		var b := StreamPeerBuffer.new()
		b.put_u8(NetProtocol.Msg.SNAPSHOT)
		b.put_u32(sim.tick)
		b.put_u32(s.used())
		b.put_8(s.depth())
		_put_events(b, s)
		var own := StreamPeerBuffer.new()
		_codec.put_fighter(own, me)
		b.put_u8(own.get_size())
		b.put_data(own.data_array)
		var send: Array = []
		for t: Array in toys:
			var f: Fighter = t[0]
			if f != me and sim.tick - int(s.sent_at.get(f.id(), -1000)) >= _wait_for(me, f):
				send.append(t[1])
				s.sent_at[f.id()] = sim.tick
		b.put_u8(send.size())
		for x: PackedByteArray in send:
			b.put_data(x)
		s.link.send(b.data_array, NetProtocol.Channel.FAST, false)
	var first := _event_count - _events.size()
	if oldest - first > 200:
		_events = _events.slice(oldest - first)
	elif _events.size() > EVENTS_KEPT:
		_events = _events.slice(EVENTS_KEPT / 2)


## Ticks between updates of a toy for one player: the further away, the longer. Through a
## scope nothing is far.
func _wait_for(me: Fighter, f: Fighter) -> int:
	var distance := me.toy.position.distance_to(f.toy.position) / maxf(me.zoom_level, 1.0)
	var far := clampf((distance - _rules.near_range) / maxf(_rules.far_range - _rules.near_range, 1.0), 0.0, 1.0)
	return roundi(lerpf(NetProtocol.SNAPSHOT_EVERY, maxf(_rules.far_interval * SimClock.TICK_RATE, NetProtocol.SNAPSHOT_EVERY), far))


## Every event this player has not confirmed, oldest first, as many as fit.
func _put_events(b: StreamPeerBuffer, s: LanSeat) -> void:
	var first := _event_count - _events.size()
	var from := maxi(s.acked_event - first, 0)
	var send: Array[PackedByteArray] = []
	var size := 0
	for i in range(from, _events.size()):
		size += _events[i].size() + 1
		if size > EVENT_BYTES or send.size() >= 255:
			break
		send.append(_events[i])
	b.put_u32(first + from + 1)
	b.put_u8(send.size())
	for e in send:
		b.put_u8(e.size())
		b.put_data(e)


func _on_ended(result: MatchRules.Result) -> void:
	_to_all(NetProtocol.pack(NetProtocol.Msg.RESULT, {"match": match_id, "why": int(result.reason), "time": result.time,
		"state": _codec.state_bytes(sim, runner.scores)}))
	_go(Phase.RESULTS)
	ended.emit(result)


# --- hosting moves --------------------------------------------------------------------------

## The last word of a host that leaves on purpose: the exact match, so nothing is lost.
func farewell() -> void:
	var d := {"reason": NetProtocol.Reason.HOST_LEFT, "lobby": lobby()}
	if runner != null and phase in [Phase.PLAYING, Phase.LOADING]:
		d["state"] = _codec.state_bytes(sim, runner.scores)
	_to_all(NetProtocol.pack(NetProtocol.Msg.GOODBYE, d))


## Takes over from a host that is gone, from this phone's copy (US-31). `known` is the last
## lobby, `copy` the match's handover or {}. Every toy holds still and the clock stands until
## the others are back, or a moment has passed.
func take_over(known: Dictionary, copy: Dictionary) -> void:
	var was := int(known.get("phase", Phase.LOBBY))
	config.read(known.get("config", {}))
	config.clamp_to(base_rules)
	match_id = int(known.get("match", 0))
	var old_host := int(known.get("host", 0))
	var gone: LanSeat = null
	for d: Dictionary in known.get("players", []):
		var s := LanSeat.from_dict(d)
		_next_pid = maxi(_next_pid, s.pid + 1)
		_next_order = maxi(_next_order, s.order + 1)
		if s.pid == old_host:
			gone = s
		else:
			seats.append(s)
	_hold_then = Phase.RESULTS if was == Phase.RESULTS else Phase.LOBBY
	if not copy.is_empty() and was in [Phase.LOADING, Phase.PLAYING, Phase.HOLD]:
		_make_world()
		if MatchCopy.restore(copy, sim, runner.scores, _codec):
			_hold_then = Phase.PLAYING
			for s in seats:
				if sim.combat.fighter(s.toy_id) != null:
					runner.humans.append(s.toy_id)
			if gone != null:
				phase = Phase.HOLD
				_leave_match(gone)
		else:
			_clear_match()
	_hold_left = NetProtocol.TAKEOVER_WAIT
	_go(Phase.HOLD)


func _end_hold() -> void:
	var kept := _hold_then
	for s in seats:
		s.quiet = 0.0
	_clock.reset()
	_go(kept)


## What the list of games shows about this one (US-28.4).
func listing() -> Dictionary:
	var host_name := ""
	for s in seats:
		if s.host:
			host_name = s.name
	var why := closed_to_joiners()
	return {"id": _id, "protocol": NetProtocol.VERSION, "game": NetProtocol.game_version(), "host": host_name, "map": config.map_path.get_file().get_basename(),
		"mode": int(config.mode), "teams": config.teams, "here": seats.size(), "most": config.players, "batteries": config.batteries_included,
		"rules": base_rules.name, "standard": _standard, "playing": phase in [Phase.LOADING, Phase.PLAYING, Phase.HOLD], "closed": int(why),
		"length": config.length, "limit": config.kill_limit if config.kill_limit_on else 0, "pickups": config.pickup_interval}


func close() -> void:
	for s in seats:
		if s.link != null:
			s.link.close()
		if s.probe != null:
			s.probe.close()
			s.probe = null
	for x: Array in _strangers:
		x[0].close()
	seats.clear()
	_strangers.clear()
	_clear_match()
