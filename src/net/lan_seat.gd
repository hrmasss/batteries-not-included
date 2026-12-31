class_name LanSeat
extends RefCounted
## One player at the match server: who they are, their connection, and the inputs they sent.

## Inputs kept waiting at most, ticks, before the oldest are skipped: more than this is lag the
## player would feel, or a phone sending faster than the game's clock (US-34.4).
const DEPTH_MAX := 14
const DEPTH_AFTER := 4
## After this many ticks with nothing from the player, their toy lets go of everything.
const LET_GO := 30

var pid: int = 0
## The player's own id for this session, to know them again after a drop or a move of host.
var uid: String = ""
var name: String = ""
var toy_type: StringName = &"soldier"
var look: StringName = &"base"
var zoom_mode: Fighter.ZoomMode = Fighter.ZoomMode.values()[0]
var team: int = 1
## Runs the match server in this player's app.
var host: bool = false
var link: NetLink = null
## Where this phone would host if it had to: its address as the host sees it, and its port.
var address: String = ""
var standby_port: int = 0
## Order of joining, the tie-break for who hosts next.
var order: int = 0
var toy_id: int = 0
var ready: bool = false
var quiet: float = 0.0
var ping: float = 0.0
var loss: float = 0.0
var acked_event: int = 0
## Tick each toy was last sent to this player at (T-93).
var sent_at: Dictionary = {}
var view_lag: float = 0.0
## Ticks since this player last moved, aimed or pressed anything (T-94).
var still: int = 0
## Whether others can connect to this phone, so it can host next: known once a call got through.
var reachable: bool = false
var probe: NetLink
var probe_wait: float = 0.0
## Inputs thrown away because they came faster than the clock, for the match log.
var skipped: int = 0

var _inputs: Dictionary = {}
var _views: Dictionary = {}
var _missed: Dictionary = {}
var _late_presses: int = 0
var _last: InputIntent = InputIntent.idle()
var _next: int = 0
var _newest: int = 0
var _alone: int = 0
var _low: int = 0
var _low_now: int = 99
var _low_ticks: int = 0


## Back to no inputs, for a new match or a new connection.
func reset_inputs() -> void:
	_inputs.clear()
	_views.clear()
	_missed.clear()
	_late_presses = 0
	_last = InputIntent.idle()
	_next = 0
	_newest = 0
	_alone = 0
	_low = 2
	_low_now = 99
	_low_ticks = 0
	acked_event = 0
	still = 0
	sent_at.clear()
	ready = false


## An input packet after its kind byte. False when it is not one.
func take_inputs(b: StreamPeerBuffer, match_tick: int, last_event: int) -> bool:
	if b.get_available_bytes() < 13:
		return false
	var acked := b.get_u32()
	var newest := b.get_u32()
	var view := b.get_u32() / 16.0
	var n := b.get_u8()
	if n > NetProtocol.INPUT_REPEAT or b.get_available_bytes() < n * NetCodec.INPUT_SIZE or acked > last_event:
		return false
	acked_event = maxi(acked_event, acked)
	if n == 0:
		return true
	if _next == 0:
		_next = maxi(newest - 1, 1)
	for k in n:
		var s := newest - n + 1 + k
		var i := NetCodec.get_input(b)
		if s >= _next:
			if not _inputs.has(s):
				_inputs[s] = i
				_views[s] = minf(view - (newest - s), match_tick)
		elif _missed.erase(s):
			# Too late to move by, but a button press still counts.
			_late_presses |= i.buttons & ~_last.buttons
	_newest = maxi(_newest, newest)
	if _newest - _next > DEPTH_MAX:
		var to := _newest - DEPTH_AFTER
		if to - _next > 600:
			_inputs.clear()
			_views.clear()
			_next = to
		while _next < to:
			var i: InputIntent = _inputs.get(_next, null)
			if i != null:
				_late_presses |= i.buttons & ~_last.buttons
				skipped += 1
			_inputs.erase(_next)
			_views.erase(_next)
			_next += 1
	return true


## The input for this tick. One per tick whatever arrives, so nobody moves faster than the
## clock. With nothing new, the last one holds.
func next_input(match_tick: int, lag_limit: int) -> InputIntent:
	if _next == 0:
		return InputIntent.idle()
	var i: InputIntent = _inputs.get(_next, null)
	if i != null:
		_inputs.erase(_next)
		view_lag = clampf(match_tick + 1 - float(_views[_next]), 0.0, lag_limit)
		_views.erase(_next)
		still = 0 if i.move != _last.move or i.aim != _last.aim or i.fire != _last.fire or i.buttons != _last.buttons else still + 1
		_last = i
		_alone = 0
	else:
		_missed[_next] = true
		_missed.erase(_next - 120)
		_alone += 1
		if _alone > LET_GO:
			_last = InputIntent.idle()
	_next += 1
	_low_now = mini(_low_now, _newest - _next + 1)
	_low_ticks += 1
	if _low_ticks >= 30:
		_low = _low_now
		_low_now = 99
		_low_ticks = 0
	var out := _last
	if _late_presses != 0:
		out = _last.copy()
		out.buttons |= _late_presses
		_late_presses = 0
	return out


## The last input used.
func used() -> int:
	return maxi(_next - 1, 0)


## The fewest inputs that were waiting lately, for the player's clock to follow.
func depth() -> int:
	return clampi(mini(_low, _low_now), -100, 100)


static func to_zoom_mode(v: Variant) -> Fighter.ZoomMode:
	return clampi(int(v), 0, Fighter.ZoomMode.size() - 1) as Fighter.ZoomMode


## Puts this player's looks and settings on their toy.
func dress(f: Fighter) -> void:
	f.toy.toy_look = look
	f.zoom_mode = zoom_mode


func to_dict() -> Dictionary:
	return {"pid": pid, "uid": uid, "name": name, "toy": String(toy_type), "look": String(look), "zoom": int(zoom_mode), "team": team, "host": host,
		"address": address, "port": standby_port, "order": order, "toy_id": toy_id, "here": link != null, "ping": roundi(ping)}


static func from_dict(d: Dictionary) -> LanSeat:
	var s := LanSeat.new()
	s.pid = int(d.get("pid", 0))
	s.uid = str(d.get("uid", ""))
	s.name = str(d.get("name", ""))
	s.toy_type = StringName(str(d.get("toy", "soldier")))
	s.look = StringName(str(d.get("look", "base")))
	s.zoom_mode = to_zoom_mode(d.get("zoom", 0))
	s.team = int(d.get("team", 1))
	s.address = str(d.get("address", ""))
	s.standby_port = int(d.get("port", 0))
	s.order = int(d.get("order", 0))
	s.toy_id = int(d.get("toy_id", 0))
	return s
