class_name NetTest
extends GutTest
## Base for tests with several phones on a make-believe network.

var room: NetRoom
var rules: Ruleset


func before_each() -> void:
	rules = TestWorld.rules()
	rules.lobby_countdown = 0.2


func after_each() -> void:
	if room != null:
		room.done()
	room = null


## `n` phones in a running match. `delay` is one way, s.
func play(n: int, delay: float = 0.0, loss: float = 0.0, jitter: float = 0.0, cfg: MatchConfig = null) -> void:
	room = NetRoom.new(self, rules, delay, loss, jitter)
	room.gather(n, cfg)
	room.start()


func server_fighter(p: NetRoom.Phone) -> Fighter:
	return room.server().sim.combat.fighter(p.session.client.copy.my_id)


## The scoreboard as plain values, to compare two phones.
static func table(s: Scoreboard) -> Array:
	var out: Array = []
	for r in s.ranked():
		out.append([r.id, r.name, r.team, r.kills, r.deaths, r.suicides, r.team_kills, roundi(r.damage)])
	out.sort()
	return out
