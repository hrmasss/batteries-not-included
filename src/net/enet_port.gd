class_name EnetPort
extends RefCounted
## One UDP port speaking ENet: a host's, with a link per phone that connects, or an app's own
## end of one connection. Every phone in a game keeps one open so it can take over (US-31).

var port: int = 0
## Links that connected and nobody has picked up yet.
var arrived: Array[NetLink] = []

var _enet: ENetConnection
var _links: Dictionary = {}


## Opens the first free port from `from` for up to `players` phones. Null when none is free.
static func open(from: int = NetProtocol.PORT, tries: int = NetProtocol.PORT_TRIES, players: int = 24) -> EnetPort:
	for k in maxi(tries, 1):
		if from > 0 and not _is_free(from + k):
			continue
		var e := ENetConnection.new()
		if e.create_host_bound("*", from + k if from > 0 else 0, players, NetProtocol.CHANNELS) == OK:
			var p := EnetPort.new()
			p._enet = e
			p.port = e.get_local_port()
			return p
	return null


static func _is_free(udp_port: int) -> bool:
	var probe := PacketPeerUDP.new()
	var free := probe.bind(udp_port) == OK
	probe.close()
	return free


## Starts connecting to a host. Null when the address makes no sense.
static func dial(address: String, to_port: int) -> EnetLink:
	var e := ENetConnection.new()
	if e.create_host(1, NetProtocol.CHANNELS) != OK:
		return null
	var peer := e.connect_to_host(address, to_port, NetProtocol.CHANNELS)
	if peer == null:
		return null
	var p := EnetPort.new()
	p._enet = e
	p.port = e.get_local_port()
	var link := EnetLink.new(peer)
	link.address = address
	link.port = to_port
	link.own_port = p
	p._links[peer] = link
	return link


func poll() -> void:
	if _enet == null:
		return
	for guard in 4096:
		var ev: Array = _enet.service(0)
		var peer: ENetPacketPeer = ev[1]
		match int(ev[0]):
			ENetConnection.EVENT_CONNECT:
				var link: EnetLink = _links.get(peer, null)
				if link == null:
					link = EnetLink.new(peer)
					link.address = peer.get_remote_address()
					link.port = peer.get_remote_port()
					_links[peer] = link
					arrived.append(link)
				link.opened()
			ENetConnection.EVENT_RECEIVE:
				var link: EnetLink = _links.get(peer, null)
				var data := peer.get_packet()
				if link != null and not data.is_empty():
					link._in.append(data)
			ENetConnection.EVENT_DISCONNECT:
				var link: EnetLink = _links.get(peer, null)
				if link != null:
					link.state = NetLink.State.CLOSED
					_links.erase(peer)
			_:
				return


func take_arrived() -> Array[NetLink]:
	var out := arrived
	arrived = []
	return out


## Sends what is queued now, without waiting for the next poll.
func flush() -> void:
	if _enet != null:
		_enet.flush()


func close() -> void:
	if _enet == null:
		return
	for peer: ENetPacketPeer in _links:
		peer.peer_disconnect_now()
		(_links[peer] as EnetLink).state = NetLink.State.CLOSED
	_links.clear()
	_enet.flush()
	_enet.destroy()
	_enet = null
