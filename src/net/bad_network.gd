class_name BadNetwork
extends RefCounted
## A bad Wi-Fi for testing on one machine: a little relay between this copy of the game and the
## address it dials. Each UDP packet is late by `delay` and lost with chance `loss`, both ways.
## ENet above it never knows, so its own repeats and timeouts are tested for real.
## Used only by the test tools (tools/net/).

var delay: float
var jitter: float
var loss: float
## A phone's radio goes deaf for this long every now and then, s: what comes meanwhile is late, not lost.
var stall: float = 0.0
const STALL_EVERY := Vector2(6.0, 16.0)
var rng := RandomNumberGenerator.new()

var _relays: Array = []
var _deaf_from: float = -1.0


class Relay:
	extends RefCounted
	var near := PacketPeerUDP.new()
	var far := PacketPeerUDP.new()
	var near_port: int = 0
	var wire: Array = []


func _init(one_way: float, loss_share: float, wobble: float = 0.0) -> void:
	delay = one_way
	loss = loss_share
	jitter = wobble
	rng.randomize()


## Dials through the bad network.
func dial(address: String, port: int) -> NetLink:
	var r := Relay.new()
	if r.near.bind(0, "127.0.0.1") != OK or r.far.bind(0) != OK:
		return null
	r.far.set_dest_address(address, port)
	_relays.append(r)
	var link := EnetPort.dial("127.0.0.1", r.near.get_local_port())
	if link != null:
		link.address = address
		link.port = port
	return link


## Call often; packets move on when their time has come.
func poll() -> void:
	var now := Time.get_ticks_usec() / 1e6
	if stall > 0.0 and now > _deaf_from + stall:
		_deaf_from = now + rng.randf_range(STALL_EVERY.x, STALL_EVERY.y)
	for r: Relay in _relays:
		while r.near.get_available_packet_count() > 0:
			var data := r.near.get_packet()
			if r.near_port == 0:
				r.near_port = r.near.get_packet_port()
				r.near.set_dest_address("127.0.0.1", r.near_port)
			_put(r, now, data, true)
		while r.far.get_available_packet_count() > 0:
			_put(r, now, r.far.get_packet(), false)
		var keep: Array = []
		for w: Array in r.wire:
			if w[0] > now:
				keep.append(w)
			elif w[2]:
				r.far.put_packet(w[1])
			else:
				r.near.put_packet(w[1])
		r.wire = keep


func _put(r: Relay, now: float, data: PackedByteArray, out: bool) -> void:
	if rng.randf() >= loss:
		var from := _deaf_from + stall if stall > 0.0 and now >= _deaf_from else now
		r.wire.append([from + delay + rng.randf() * jitter, data, out])
