extends "res://tools/make_map_base.gd"
## The bedroom: medium and vertical (US-38.1). Three floors of play: the room's floor under the
## furniture, the shelves, and the loft bed under the ceiling. Climbing pays, and every climb
## has a second way down. Run:
##   godot --headless --path . -s tools/make_bedroom.gd

const LOFT := -640.0


func layout() -> void:
	begin("bedroom", "Bedroom", 1920, 1200)
	_wall()
	_floor()
	_shelves()
	_loft()
	_match()


func _wall() -> void:
	var far := layer("Wall", FAR)
	tiles(far, "wall_tile", Rect2(-400, -height - 300, width + 800, height + 700),
		{"wash_top": Color(0.16, 0.12, 0.2, 0.22), "wash_bottom": Color(0.98, 0.86, 0.66, 0.12)})
	for c: Array in [[60, -1090, 1.3], [300, -980, .8], [470, -700, 1.1], [130, -520, .9], [720, -1130, 1.0], [1010, -960, 1.4], [905, -640, .8],
			[1190, -720, 1.2], [1400, -1080, .9], [1780, -1130, 1.3], [1700, -560, 1.0], [1420, -420, .8], [1850, -300, 1.2], [70, -250, 1.1], [1090, -400, 1.0]]:
		back(far, "wall_cloud", c[0], c[1], {"k": c[2] * 1.9})
	back(far, "window", 560, -800, {"k": 2.0})
	back(far, "poster", 1040, -820, {"k": 2.3})
	back(far, "poster", 110, -760, {"k": 1.9})
	back(far, "poster", 1240, -520, {"k": 1.6})
	back(far, "window", 1560, -1080, {"k": 1.9})
	back(far, "shelf_back", 1230, -1010, {"k": 2.2})
	back(far, "shelf_back", 190, -1050, {"k": 2.0, "flip": true})
	back(far, "shelf_back", 1690, -440, {"k": 2.0})
	back(far, "shelf_back", 850, -1010, {"k": 1.6, "flip": true})
	back(far, "window_light", 560, -800, {"k": 2.0})
	back(far, "window_light", 1560, -1080, {"k": 1.9})
	var mid := layer("Furniture", MID)
	back(mid, "bed_back", 810, -4, {"k": 2.5})
	tiles(_holders["Backdrop"], "skirting", Rect2(-64, -40, width + 128, 40), {"along_x": true})


func _floor() -> void:
	stand("bookshelf", 4)
	stand("bed", 330)
	stand("toy_chest", 948)
	stand("desk", 1262)
	stand("nightstand", 1776)
	stand("block_heart", 262)
	stand("block_star", 286)
	stand("block_moon", 274, -40)
	stand("ball", 1196)
	stand("ball", 1690, -1, {"k": 1.2})
	stand("block_leaf", 1728)
	stand("duck", 1100, -300)
	stand("block_star", 970, -300)
	stand("block_heart", 992, -300)
	stand("lamp", 1300, -400)
	stand("book_stack", 1470, -400, {"k": .7})
	stand("books_small", 1590, -400, {"k": 1.2})
	stand("globe", 1800, -300, {"k": 1.3})
	stand("bear", 700, -250, {"k": 1.3})
	stand("books_row", 40, -500, {"k": 1.2})
	stand("ball", 180, -500)
	var f: Node = _holders["Front"]
	tiles(f, "floor", Rect2(-64, -12, width + 128, 12), {"along_x": true})
	in_front("rug", 860, 0, {"k": 1.3})
	behind("lamp_glow", 1300 + 27, -262 - 55)


func _shelves() -> void:
	# Low: over the bed and the chest.
	hang("wall_shelf", 300, -400)
	hang("shelf_long", 610, -330)
	hang("wall_shelf", 960, -330)
	# Middle.
	hang("wall_shelf", 60, -560)
	hang("shelf_long", 440, -600, {"k": 1.2})
	hang("wall_shelf", 730, -520)
	hang("shelf_long", 1090, -500, {"k": 1.1})
	# High.
	hang("wall_shelf", 200, -790)
	hang("wall_shelf", 590, -800)
	hang("shelf_long", 960, -700, {"k": 1.2})
	hang("shelf_long", 20, -960, {"k": 1.2})
	hang("wall_shelf", 370, -1000)
	hang("shelf_long", 1130, -880, {"k": 1.2})
	hang("ceiling_fan", 820, -height)
	ladder(480, -600, -400)
	ladder(222, -560, -380)
	ladder(735, -520, -330)
	ladder(1120, -500, -330)
	ladder(215, -790, -560)
	ladder(130, -960, -560)
	stand("globe", 320, -480)
	stand("books_row", 350, -480)
	stand("block_leaf", 700, -400)
	stand("castle", 1080, -420, {"k": 1.2})
	stand("books_small", 70, -620, {"k": 1.3})
	stand("bear", 205, -640, {"k": 1.3})
	stand("block_moon", 550, -680)
	stand("duck", 740, -600, {"k": 1.3})
	stand("books_row", 880, -600)
	stand("books_small", 1100, -560, {"k": 1.2})
	stand("block_star", 210, -860)
	stand("block_heart", 232, -860)
	stand("castle", 700, -880)
	stand("ball", 1060, -760)
	stand("books_row", 26, -1040)
	stand("globe", 540, -1080)
	stand("books_small", 1230, -960, {"k": 1.3})
	behind("plant_back", 800, -470, {"k": 1.1})
	behind("plant_back", 1120, -650, {"k": 1.1})


func _loft() -> void:
	hang("wall_shelf", 1330, LOFT)
	hang("wall_shelf", 1523, LOFT)
	hang("shelf_long", 1801, LOFT)
	stand("bed", 1388, LOFT - 5, {"flip": true})
	hang("shelf_long", 1560, LOFT - 340, {"k": 1.2})
	hang("shelf_small", 1770, LOFT - 270, {"k": 1.2})
	hang("shelf_long", 1500, -430, {"k": 1.2})
	hang("shelf_small", 1800, -330, {"k": 1.2})
	ladder(1500, LOFT, -430)
	ladder(1610, -430, -262)
	stand("books_row", 1660, LOFT - 400)
	stand("duck", 1780, LOFT - 330)
	stand("block_leaf", 1610, -500)
	stand("bear", 1840, -400, {"k": 1.1})


func _match() -> void:
	spawn("FloorLeft", 250)
	spawn("UnderBed", 560, -40)
	spawn("FloorMid", 1230)
	spawn("UnderDesk", 1500, -40)
	spawn("FloorRight", 1660)
	spawn("Bookshelf", 110, -500)
	spawn("Bed", 600, -300)
	spawn("Desk", 1400, -400)
	spawn("ShelfLeft", 130, -640)
	spawn("ShelfMid", 830, -600)
	spawn("ShelfChest", 1000, -420)
	spawn("ShelfTopLeft", 440, -1080)
	spawn("ShelfWindow", 640, -880)
	spawn("ShelfTopRight", 1170, -960)
	spawn("LoftStep", 1360, LOFT - 40)
	spawn("LoftBed", 1600, LOFT - 250)
	spawn("ShelfFarLeft", 100, -1040)
	spawn("LoftWindow", 1600, LOFT - 400)
	spawn("ShelfDesk", 1540, -500)
	pickup("UnderBed", 700, -40, ["uzi", "smg"])
	pickup("Pillow", 420, -400, ["frag", "health_pack"], 30.0)
	pickup("Chest", 1050, -300, ["health_pack", "battery_pack"])
	pickup("UnderDesk", 1560, -40, ["pump_shotgun", "uzi"])
	pickup("DeskTop", 1540, -400, ["frag"], 30.0)
	pickup("ShelfWindow", 500, -680, ["assault_rifle", "pump_shotgun"])
	pickup("ShelfHigh", 300, -860, ["battery_pack", "health_pack"])
	# The rocket launcher is a rare pickup (US-11.1): one draw in four, every two minutes.
	pickup("Fan", 700, -height + 5, ["rocket_launcher", "assault_rifle", "pump_shotgun", "smg"], 120.0)
	pickup("LoftBed", 1700, LOFT - 250, ["smg", "assault_rifle"])
	pickup("LoftShelf", 1640, LOFT - 400, ["sniper_rifle", "assault_rifle"], 90.0)
	pickup("Nightstand", 1860, -300, ["frag", "health_pack"], 30.0)
	pickup("ShelfMid", 1040, -760, ["health_pack", "battery_pack"])
	pickup("ShelfTopLeft", 130, -1040, ["assault_rifle", "frag"])
	pickup("LoftPillow", 1840, LOFT - 300, ["health_pack", "battery_pack"], 30.0)
	pickup("ShelfDeskRight", 1820, -400, ["battery_pack", "uzi"])
	base(0, 270)
	base(1, 1665)
