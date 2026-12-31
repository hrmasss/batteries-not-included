class_name LocalLink
extends NetLink
## A connection inside one app: the host's own game to its match server. Tests give it lag and
## loss, in the time they hand it: an unreliable message is late or gone, a reliable one is
## late, later still when its packet was lost, and never out of order.

var other: LocalLink
## One way, s.
var delay: float = 0.0
## Extra delay up to this, s.
var jitter: float = 0.0
## Share of packets lost.
var lost: float = 0.0
var rng := RandomNumberGenerator.new()
## Cut the wire: nothing arrives any more and nobody is told.
var cut: bool = false
var bytes_sent: int = 0
var packets_sent: int = 0

var _time: float = 0.0
## [arrives at, data, reliable]
var _wire: Array = []
var _last_reliable: Dictionary = {}


## Two joined ends.
static func pair() -> Array[LocalLink]:
	var a := LocalLink.new()
	var b := LocalLink.new()
	a.other = b
	b.other = a
	a.state = State.OPEN
	b.state = State.OPEN
	return [a, b]


func impair(one_way: float, loss_share: float, jitter_s: float = 0.0, seed_value: int = 1) -> void:
	for l: LocalLink in [self, other]:
		l.delay = one_way
		l.lost = loss_share
		l.jitter = jitter_s
		l.rng.seed = seed_value + (1 if l == self else 2)


func send(data: PackedByteArray, channel: int = NetProtocol.Channel.CONTROL, reliable: bool = true) -> void:
	if state != State.OPEN or other == null or cut or other.cut:
		return
	bytes_sent += data.size()
	packets_sent += 1
	if delay <= 0.0 and lost <= 0.0:
		other._in.append(data)
		return
	var at := _time + delay + rng.randf() * jitter
	if reliable:
		while rng.randf() < lost:
			at += delay * 2.0 + 0.05
		at = maxf(at, _last_reliable.get(channel, 0.0))
		_last_reliable[channel] = at
	elif rng.randf() < lost:
		return
	_wire.append([at, data])


func poll(dt: float) -> void:
	_time += dt
	if _wire.is_empty() or other == null:
		return
	var keep: Array = []
	var due: Array = []
	for w: Array in _wire:
		(due if w[0] <= _time else keep).append(w)
	_wire = keep
	due.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	if not cut and not other.cut:
		for w: Array in due:
			other._in.append(w[1])


func rtt() -> float:
	return (delay * 2.0 + jitter) * 1000.0


func loss() -> float:
	return lost


func close() -> void:
	state = State.CLOSED
	if other != null and other.state != State.CLOSED and not cut:
		other.state = State.CLOSED
	other = null
