class_name NetLink
extends RefCounted
## One connection between an app and a match server, whatever carries it: ENet between
## phones, or memory inside the host's own app. Both ends only send and take messages.

enum State { CONNECTING, OPEN, CLOSED }

var state: State = State.CONNECTING
## Where the other end is; empty inside one app.
var address: String = ""
var port: int = 0

var _in: Array[PackedByteArray] = []


func send(_data: PackedByteArray, _channel: int = NetProtocol.Channel.CONTROL, _reliable: bool = true) -> void:
	pass


## Moves the connection along. `dt` is real time, or a test's.
func poll(_dt: float) -> void:
	pass


## Every message that came in since the last call.
func take() -> Array[PackedByteArray]:
	var out := _in
	_in = []
	return out


## Round trip, ms.
func rtt() -> float:
	return 0.0


## Share of packets lost, 0 to 1.
func loss() -> float:
	return 0.0


func close() -> void:
	state = State.CLOSED
