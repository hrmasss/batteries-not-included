class_name NetRoom
extends RefCounted
## A room full of phones in one test: each a whole `LanSession` with its own physics world, on
## a make-believe network with lag and loss. Time is the test's: `run` steps every phone in
## turn, so a two-minute match takes seconds and always comes out the same way.

const STEP := 1.0 / 60.0
const MAP := "res://maps/bedroom_blockout/bedroom_blockout.tscn"


class Port:
	extends EnetPort
	var net: NetRoom
	var ends: Array = []

	func poll() -> void:
		pass

	func flush() -> void:
		pass

	func close() -> void:
		net.ports.erase(port)
		for l: LocalLink in ends:
			l.close()
		ends.clear()


class Phone:
	extends RefCounted
	var session: LanSession
	var box: SubViewport
	var intent := InputIntent.idle()
	## Called with the phone each tick for its intent, when set.
	var brain: Callable = Callable()
	var frozen: bool = false
	var links: Array = []
	var ended: Array = []
	var closed: Array = []
	var moves: Array = []
	var chats: Array = []

	func copy() -> MatchCopy:
		return session.client.copy

	func me() -> Fighter:
		return copy().me

	func want() -> InputIntent:
		return brain.call(self) if brain.is_valid() else intent


var rules: Ruleset
var parent: Node
var ports: Dictionary = {}
var phones: Array[Phone] = []
var delay: float = 0.0
var loss: float = 0.0
var jitter: float = 0.0
var time: float = 0.0
var match_seed: int = 7
var _seed: int = 11
var _dialler: Phone


func _init(under: Node, ruleset: Ruleset, one_way: float = 0.0, lost: float = 0.0, wobble: float = 0.0) -> void:
	parent = under
	rules = ruleset
	delay = one_way
	loss = lost
	jitter = wobble


func open(from: int) -> EnetPort:
	var p := Port.new()
	p.net = self
	p.port = from
	while ports.has(p.port):
		p.port += 1
	ports[p.port] = p
	return p


func dial(_address: String, port: int, from: Phone = null) -> NetLink:
	var ends := LocalLink.pair()
	_seed += 7
	ends[0].impair(delay, loss, jitter, _seed)
	ends[0].address = "test"
	ends[0].port = port
	ends[1].address = "test"
	if from != null:
		from.links.append(ends[0])
	if ports.has(port):
		(ports[port] as Port).arrived.append(ends[1])
		(ports[port] as Port).ends.append(ends[1])
	else:
		ends[0].state = NetLink.State.CONNECTING
	return ends[0]


func phone(who: String, with_rules: Ruleset = null) -> Phone:
	var p := Phone.new()
	p.box = SubViewport.new()
	p.box.world_2d = World2D.new()
	p.box.render_target_update_mode = SubViewport.UPDATE_DISABLED
	parent.add_child(p.box)
	p.session = LanSession.new(with_rules if with_rules != null else rules, {"name": who})
	p.session.set_process(false)
	p.session.open_port = open
	p.session.findable = false
	p.session.dial = func(a: String, n: int) -> NetLink: return dial(a, n, p)
	p.box.add_child(p.session)
	p.session.client.world = p.box
	p.session.client.intents = p.want
	p.session.client.match_ended.connect(func(r: MatchRules.Result) -> void: p.ended.append(r))
	p.session.closed.connect(func(t: String) -> void: p.closed.append(t))
	p.session.moved.connect(func(t: String) -> void: p.moves.append(t))
	p.session.client.chat.connect(func(l: String, from: Dictionary, team: bool) -> void: p.chats.append([l, from.name, team]))
	phones.append(p)
	return p


func config(mode: MatchConfig.Mode = MatchConfig.Mode.TDM) -> MatchConfig:
	var c := MatchConfig.defaults(rules)
	c.mode = mode
	c.map_path = MAP
	return c


## `n` phones in one lobby; the first hosts.
func gather(n: int, cfg: MatchConfig = null) -> void:
	var h := phone("P1")
	h.session.host(cfg if cfg != null else config())
	run(0.2)
	for k in range(1, n):
		var p := phone("P%d" % (k + 1))
		p.session.join("test", h.session.server.port.port)
	run_until(func() -> bool: return phones.all(func(p: Phone) -> bool: return p.session.client.pid > 0 and p.session.client.lobby.get("players", []).size() == n), 5.0)


## Starts the match and runs until every phone plays.
func start() -> void:
	server().match_seed = match_seed
	server().start_countdown()
	run_until(func() -> bool: return phones.all(func(p: Phone) -> bool: return p.session.client.is_live() or p.session.mode == LanSession.Mode.OFF), rules.lobby_countdown + 6.0)


func server() -> LanServer:
	for p in phones:
		if p.session.server != null and not p.frozen:
			return p.session.server
	return null


func host() -> Phone:
	for p in phones:
		if p.session.server != null:
			return p
	return null


func step() -> void:
	time += STEP
	for p in phones:
		if not p.frozen:
			p.session.advance(STEP)


func run(seconds: float) -> void:
	for k in roundi(seconds / STEP):
		step()


func run_until(pred: Callable, seconds: float) -> bool:
	for k in roundi(seconds / STEP):
		if pred.call():
			return true
		step()
	return pred.call()


## The phone's app dies: no goodbye, nothing more in or out.
func kill(p: Phone) -> void:
	p.frozen = true
	for l: LocalLink in p.links:
		l.cut = true
	for port: Port in ports.values():
		if p.session.standby == port:
			for l: LocalLink in port.ends:
				l.cut = true
			ports.erase(port.port)


func done() -> void:
	for p in phones:
		p.session.free()
		p.box.free()
	phones.clear()
	ports.clear()
