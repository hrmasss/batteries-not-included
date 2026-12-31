class_name LanFinder
extends RefCounted
## Finding games on the local network (US-28.4, US-29.1, T-91). A phone that looks asks
## "who is there?" by broadcast; every host answers it directly with its game. Nothing goes
## further than the local network, and nothing needs the internet.
##
## A broadcast goes to every network the phone is on, since a phone that shares its hotspot is
## on two. Some networks drop broadcasts between phones; after a while with no answer the
## seeker also asks each address near its own, one by one. When that is blocked too, typing the
## host's address still works (US-29.3).

const EVERYONE := ["255.255.255.255", "127.0.0.1"]
const ASK := "BNI?"
const ANSWER := "BNI!"
const ASK_EVERY := 0.7
## T-91: a host that stops answering drops off the list after this long.
const GONE_AFTER := 4.0
## With no broadcast answers, neighbours are asked one by one this often, and this far apart.
## A question to an address nobody has waits in the socket for about 3 s, and a full socket
## stops the whole app, so they go out slowly.
const KNOCK_AFTER := 2.5
const KNOCK_EVERY := 10.0
const KNOCK_GAP := 0.025
## Further finding ports are only for several hosts on one machine; a direct broadcast tries
## this many.
const DIRECT_PORTS := 2
## Networks inside a desktop computer, with no friends on them.
const INNER := ["docker", "br-", "veth", "virbr", "lxc", "tun", "tailscale"]


## The host's side: hears the question, answers with the game.
class Beacon:
	extends RefCounted
	var port: int = 0
	var _udp := PacketPeerUDP.new()

	## Takes the first free finding port, so many hosts can share one machine.
	func open(from: int = NetProtocol.FIND_PORT) -> bool:
		for k in NetProtocol.FIND_PORTS:
			if _udp.bind(from + k, "0.0.0.0") == OK:
				# On Android this also takes the lock that lets broadcasts in.
				_udp.set_broadcast_enabled(true)
				port = from + k
				return true
		return false

	## `listing` is `LanServer.listing()`; `game_port` where to join.
	func poll(listing: Callable, game_port: int) -> void:
		while _udp.is_bound() and _udp.get_available_packet_count() > 0:
			var data := _udp.get_packet()
			if data.size() < 8 or data.slice(0, 4).get_string_from_ascii() != ASK:
				continue
			_udp.set_dest_address(_udp.get_packet_ip(), _udp.get_packet_port())
			var d: Dictionary = listing.call()
			d["port"] = game_port
			var out := ANSWER.to_ascii_buffer()
			# The seeker's own time comes back, for the ping.
			out.append_array(data.slice(4, 8))
			out.append_array(var_to_bytes(d))
			_udp.put_packet(out)

	func close() -> void:
		_udp.close()


## Games heard from, by "address:port": {address, port, ping, heard, and the listing}.
var games: Dictionary = {}
var first_port: int = NetProtocol.FIND_PORT

var _udp := PacketPeerUDP.new()
var _time: float = 0.0
var _ask_due: float = 0.0
var _knock_due: float = KNOCK_AFTER
var _gap: float = 0.0
var _knocking: PackedStringArray = []


func open() -> bool:
	if _udp.bind(0, "0.0.0.0") != OK:
		return false
	_udp.set_broadcast_enabled(true)
	return true


func close() -> void:
	_udp.close()
	games.clear()


## Moves the search along; true when the list changed.
func advance(dt: float) -> bool:
	_time += dt
	if not _udp.is_bound():
		return false
	_ask_due -= dt
	if _ask_due <= 0.0:
		_ask_due = ASK_EVERY
		for to in broadcasts():
			for k in NetProtocol.FIND_PORTS if to in EVERYONE else DIRECT_PORTS:
				_ask(to, first_port + k)
	_knock_due -= dt
	if _knock_due <= 0.0:
		_knock_due = KNOCK_EVERY
		if games.is_empty():
			_knocking = neighbours()
	_gap = minf(_gap + dt, KNOCK_GAP * 4.0)
	while _gap >= KNOCK_GAP and not _knocking.is_empty():
		_gap -= KNOCK_GAP
		_ask(_knocking[_knocking.size() - 1], first_port)
		_knocking.remove_at(_knocking.size() - 1)
	var changed := false
	while _udp.get_available_packet_count() > 0:
		var data := _udp.get_packet()
		if _hear(data, _udp.get_packet_ip()):
			changed = true
	for k: String in games.keys():
		if _time - float(games[k].heard) > GONE_AFTER:
			games.erase(k)
			changed = true
	return changed


func _ask(address: String, port: int) -> void:
	var out := ASK.to_ascii_buffer()
	out.resize(8)
	out.encode_float(4, _time)
	if _udp.set_dest_address(address, port) == OK:
		_udp.put_packet(out)


func _hear(data: PackedByteArray, from: String) -> bool:
	if data.size() < 16 or data.size() > 2000 or data.slice(0, 4).get_string_from_ascii() != ANSWER:
		return false
	var d: Variant = bytes_to_var(data.slice(8))
	if not d is Dictionary or not d.has("port"):
		return false
	var game: Dictionary = d
	var key := "%s:%d" % [from, int(game.port)]
	# One host on two of this phone's networks is one game, under the address that came first.
	for k: String in games:
		if k != key and games[k].get("id", 0) == game.get("id", -1) and _time - float(games[k].heard) < GONE_AFTER:
			return false
	game["address"] = from
	game["ping"] = maxf(0.0, (_time - data.decode_float(4)) * 1000.0)
	game["heard"] = _time
	var before: Dictionary = games.get(key, {})
	games[key] = game
	return before.is_empty() or before.here != game.here or before.playing != game.playing or before.closed != game.closed or before.hash() != game.hash()


## This phone's own IPv4 addresses on local networks.
static func own_addresses() -> PackedStringArray:
	var out: PackedStringArray = []
	for net in IP.get_local_interfaces():
		if INNER.any(func(n: String) -> bool: return str(net.name).begins_with(n)):
			continue
		for a: String in net.addresses:
			if a.count(".") == 3 and not a.begins_with("127.") and not a.begins_with("169.254."):
				out.append(a)
	return out


## Whether an address is one only a local network uses.
static func is_local(a: String) -> bool:
	var p := a.split(".")
	return p.size() == 4 and (p[0] == "10" or (p[0] == "192" and p[1] == "168") or (p[0] == "172" and int(p[1]) >= 16 and int(p[1]) <= 31))


## The address a friend should type to join this phone: a home or hotspot one when there is
## one, before a phone company's.
static func own_address() -> String:
	var all := own_addresses()
	for start in ["192.168.", "172.", "10."]:
		for a in all:
			if a.begins_with(start) and is_local(a):
				return a
	return all[0] if not all.is_empty() else "127.0.0.1"


## Where a broadcast reaches every network this phone is on. Home and hotspot networks are
## 256 addresses wide, so the last one is everybody.
static func broadcasts() -> PackedStringArray:
	var out := PackedStringArray(EVERYONE)
	for a in own_addresses():
		if is_local(a):
			var all := a.get_basename() + ".255"
			if not out.has(all):
				out.append(all)
	return out


static func neighbours() -> PackedStringArray:
	var out: PackedStringArray = []
	for a in own_addresses():
		if is_local(a):
			for n in range(1, 255):
				var b := "%s.%d" % [a.get_basename(), n]
				if b != a:
					out.append(b)
	return out
