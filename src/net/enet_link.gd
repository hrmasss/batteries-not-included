class_name EnetLink
extends NetLink
## One phone's ENet connection.

## Set on the app's end: the port this link alone lives on.
var own_port: EnetPort

var _peer: ENetPacketPeer


func _init(peer: ENetPacketPeer = null) -> void:
	_peer = peer


func opened() -> void:
	state = State.OPEN
	# ENet thins unreliable packets by itself when the round trip wobbles, as Wi-Fi's does.
	# The match already sends no more than it needs, so that is turned off.
	_peer.throttle_configure(1000, ENetPacketPeer.PACKET_THROTTLE_SCALE, 0)
	# Notice a dead phone in seconds, not half a minute, but after `HOST_SILENCE` has had its say.
	_peer.set_timeout(16, 4500, 6000)


func send(data: PackedByteArray, channel: int = NetProtocol.Channel.CONTROL, reliable: bool = true) -> void:
	if state == State.OPEN:
		_peer.send(channel, data, ENetPacketPeer.FLAG_RELIABLE if reliable else ENetPacketPeer.FLAG_UNRELIABLE_FRAGMENT)


func poll(_dt: float) -> void:
	if own_port != null:
		own_port.poll()


func rtt() -> float:
	return _peer.get_statistic(ENetPacketPeer.PEER_ROUND_TRIP_TIME) if state == State.OPEN else 0.0


func loss() -> float:
	return _peer.get_statistic(ENetPacketPeer.PEER_PACKET_LOSS) / ENetPacketPeer.PACKET_LOSS_SCALE if state == State.OPEN else 0.0


## Says goodbye and lets what is queued go out first.
func close() -> void:
	if state == State.CLOSED:
		return
	if own_port != null:
		own_port.flush()
		own_port.close()
	else:
		_peer.peer_disconnect_later()
	state = State.CLOSED
