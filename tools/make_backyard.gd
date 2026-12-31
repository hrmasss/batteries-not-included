extends "res://tools/make_map_base.gd"
## The backyard: large and open (US-38.1). Long shots across the lawn, tunnels under the hills
## for whoever wants none of that, and a chain of grass ledges and rope bridges to fly along.
## Run:  godot --headless --path . -s tools/make_backyard.gd

const K := 1.6
const PIPE := 1.4
const PIPE_W := 125.0 * PIPE
const PIPE_TOP := 79.0


func layout() -> void:
	begin("backyard", "Backyard", 3520, 1060)
	_sky()
	_ground()
	_ledges()
	_match()


func _sky() -> void:
	var sky := layer("Sky", Vector2(0.7, 0.8))
	row(sky, "sky", 60, {"k": 5.0})
	for c: Array in [[240, -760, 2.4], [660, -950, 1.8], [1010, -860, 2.4], [1420, -930, 3.0], [1890, -820, 2.0], [2260, -960, 2.6], [2620, -800, 3.0],
			[3040, -920, 2.2], [3380, -800, 2.6], [1660, -700, 1.6], [2380, -660, 1.6]]:
		back(sky, "cloud", c[0], c[1], {"k": c[2]})
	var far := layer("Trees", FAR)
	back(far, "house", 1180, -150, {"k": 6.5})
	back(far, "house", 2420, -150, {"k": 5.5, "flip": true})
	row(far, "trees_far", -30, {"k": 5.6})
	back(far, "sun_light", 60, -960, {"k": 3.0, "tint": Color(0.62, 0.5, 0.36)})
	var mid := layer("Garden", MID)
	row(mid, "fence", -30, {"k": 3.4})
	row(mid, "shrubs", -6, {"k": 2.6})
	row(mid, "lawn", 14, {"k": 1.6})
	back(mid, "chair_back", 560, -4, {"k": 3.9})
	back(mid, "chair_back", 2960, -4, {"k": 3.9, "flip": true})
	back(mid, "chair_back", 1740, -4, {"k": 2.8})
	# The tree over the yard: its lowest branches hang into the top of the screen.
	for b: Array in [[-20, -1050, 2.6, false], [420, -1060, 2.8, false], [900, -1055, 2.4, true], [1330, -1062, 2.8, false], [1820, -1055, 2.5, true],
			[2270, -1060, 2.7, false], [2740, -1055, 2.5, true], [3130, -1060, 2.6, false]]:
		behind("branch", b[0], b[1], {"k": b[2], "flip": b[3]})


func _ground() -> void:
	hill("HillLeft", Rect2(0, -190, 360, 190))
	hill("StepLeft", Rect2(360, -95, 190, 95))
	_tunnel("HillMid", 1345, 3, -250)
	_tunnel("HillRight", 2690, 3, -230)
	hill("StepRight", Rect2(2575, -70, 80, 70))
	stand("pot_giant", 60, -400, {"k": 1.5})
	stand("rock", 300, -300, {"k": K})
	stand("crate", 420, -200, {"k": 1.4})
	stand("rock", 570, -1, {"k": K})
	stand("crate", 690, -1, {"k": K})
	stand("crate", 728, -1, {"k": K})
	stand("crate", 708, -60, {"k": 1.4})
	stand("bench", 830, -1, {"k": 1.7})
	stand("bucket", 1210, -1, {"k": K})
	stand("pot_blue", 1400, -400, {"k": 1.4})
	stand("planter", 1650, -400, {"k": 1.4})
	stand("crate", 1560, -400, {"k": 1.4})
	stand("duck", 1960, -1, {"k": 1.4})
	stand("picnic_table", 2080, -1, {"k": 1.9})
	stand("umbrella", 2140, -400, {"k": 1.8})
	stand("cup", 2120, -300, {"k": 1.5})
	stand("pot_clay", 2350, -300, {"k": 1.3})
	stand("watering_can", 2420, -1, {"k": 1.6})
	stand("rock", 2020, -1, {"k": K})
	stand("pot_blue", 2720, -400, {"k": 1.4})
	stand("crate", 3120, -400, {"k": 1.4})
	stand("crate", 3090, -400, {"k": 1.4})
	stand("pot_giant", 3380, -1, {"k": 1.5})
	stand("rock", 3270, -1, {"k": K})
	var f: Node = _holders["Front"]
	tiles(f, "ground", Rect2(-64, -12, width + 128, 12), {"along_x": true})
	for x: float in [20, 610, 780, 1180, 1290, 1920, 2010, 2430, 2540, 3250, 3340]:
		in_front("tuft", x, 0, {"k": 1.6})
	for x: float in [560, 1890, 3230]:
		behind("flowers", x, 0, {"k": 1.6})
	for x: float in [1150, 2400, 3480]:
		behind("fern", x, 0, {"k": 1.8})
	for v: Array in [[1375, -235], [1800, -235], [2715, -215], [3150, -215], [10, -180]]:
		behind("ivy", v[0], v[1], {"k": 1.5})
		in_front("ivy", v[0], v[1], {"k": 1.3})
	ladder(330, -190, 0)
	ladder(1310, -250, 0)
	ladder(3222, -230, 0)


func _ledges() -> void:
	# Roads of ledges at three heights. A bridge joins two where the gap is a jump; the isles are
	# thick enough to hide behind.
	_chain(420, -330, 2)
	_ledge(960, -390)
	_ledge(1190, -300, "slab")
	_chain(1290, -470, 2)
	_ledge(1790, -390)
	_isle(1960, -560, 130)
	_chain(2470, -400, 2)
	_ledge(3020, -400)
	_ledge(3290, -300, "slab")
	_ledge(3390, -500)
	_isle(110, -520, 150)
	_chain(620, -600, 2)
	_isle(1080, -660, 150)
	_ledge(1650, -640)
	_ledge(2260, -660)
	_chain(2570, -610, 2)
	_isle(3080, -680, 150)
	_ledge(400, -770)
	_isle(1370, -800, 140)
	_ledge(1880, -800)
	_ledge(2420, -830)
	_ledge(2830, -820)
	_ledge(820, -840)
	_ledge(3330, -800)
	stand("pot_clay", 130, -700, {"k": 1.4})
	stand("rock", 1980, -700, {"k": 1.5})
	stand("crate", 1170, -760, {"k": 1.4})
	stand("pot_blue", 3090, -800, {"k": 1.4})
	stand("crate", 1384, -900, {"k": 1.3})
	stand("cup", 1810, -500, {"k": 1.6})
	stand("rock", 1000, -500, {"k": 1.4})
	stand("bucket", 640, -760, {"k": 1.0})
	stand("rock", 2860, -720, {"k": 1.4})
	stand("duck", 2300, -760, {"k": 1.5})


func _tunnel(id: String, x: float, pipes: int, top: float) -> void:
	for i in pipes:
		hang("pipe", x + i * PIPE_W, 1.75 * PIPE, {"k": PIPE})
	hill(id, Rect2(x, top, PIPE_W * pipes, -top - PIPE_TOP))


## A floating lump of garden, thick enough to stop a rocket.
func _isle(x: float, y: float, w: float) -> void:
	hill("Isle%d" % int(x), Rect2(x, y, w, 58))
	in_front("ivy", x + 6, y + 8, {"k": 1.3})
	in_front("ivy", x + w - 44, y + 8, {"k": 1.2})


func _ledge(x: float, y: float, piece: String = "slab_long") -> void:
	hang(piece, x, y, {"k": K})


func _chain(x: float, y: float, ledges: int) -> void:
	for i in ledges:
		_ledge(x + i * 256.0, y)
		if i > 0:
			hang("bridge", x + i * 256.0 - 128.0, y + 1.0, {"k": K})


func _match() -> void:
	spawn("HillLeft", 230, -300)
	spawn("StepLeft", 500, -200)
	spawn("LawnLeft", 640)
	spawn("Bench", 980, -120)
	spawn("LawnMid", 1130)
	spawn("TunnelMid", 1600, -50)
	spawn("HillMid", 1500, -400)
	spawn("LawnTable", 2240, -100)
	spawn("Table", 2270, -300)
	spawn("LawnRight", 2545)
	spawn("HillRight", 2950, -350)
	spawn("LawnFarRight", 3330)
	spawn("LedgeLeft", 215, -620)
	spawn("LedgeBridge", 710, -700)
	spawn("LedgeMid", 1340, -570)
	spawn("LedgeHighMid", 1710, -740)
	spawn("LedgeHighRight", 2350, -760)
	spawn("LedgeRight", 2640, -710)
	spawn("LedgeFarRight", 3450, -600)
	spawn("LedgeTopFarRight", 3440, -900)
	spawn("LedgeTopMid", 2490, -930)
	spawn("LedgeTopLeft", 440, -870)
	pickup("PotLeft", 270, -300, ["health_pack", "battery_pack"])
	pickup("Bench", 1060, -300, ["frag", "health_pack"], 30.0)
	pickup("UnderBench", 900, -50, ["uzi", "smg"])
	pickup("TunnelMid", 1500, -50, ["pump_shotgun", "smg"])
	pickup("HillMid", 1620, -400, ["assault_rifle", "smg"])
	pickup("Umbrella", 2258, -700, ["sniper_rifle"], 90.0)
	pickup("Table", 2200, -300, ["frag"], 30.0)
	pickup("TunnelRight", 2950, -50, ["pump_shotgun", "uzi"])
	pickup("HillRight", 3040, -350, ["health_pack", "battery_pack"])
	pickup("LawnFarRight", 3300, -100, ["assault_rifle", "uzi"])
	pickup("BridgeLeft", 740, -430, ["assault_rifle", "pump_shotgun"])
	pickup("BridgeRight", 2800, -500, ["battery_pack", "health_pack"])
	pickup("LedgeMid", 1140, -760, ["health_pack", "battery_pack"])
	# The rocket launcher is a rare pickup (US-11.1): one draw in four, every two minutes.
	pickup("LedgeTop", 1470, -900, ["rocket_launcher", "assault_rifle", "sniper_rifle", "smg"], 120.0)
	pickup("LedgeTopRight", 2920, -920, ["sniper_rifle", "assault_rifle"], 90.0)
	pickup("LedgeTopLeft", 500, -870, ["battery_pack", "smg"])
	pickup("LedgeTopFarRight", 3400, -900, ["assault_rifle", "health_pack"])
	pickup("LedgeTopMid", 1950, -900, ["frag", "battery_pack"], 30.0)
	pickup("LedgeTopPot", 880, -940, ["frag", "health_pack"], 30.0)
	base(0, 640)
	base(1, 2545)
