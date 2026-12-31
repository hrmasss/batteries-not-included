class_name NetCodec
extends RefCounted
## How a match goes over the wire, in bytes: inputs, toys, events, and the full copy of the
## match every phone keeps (rules A1, A5, A6). Item names travel as one byte: their place in
## the ruleset's own order, which both ends share (US-44).

## Speeds go in sixteenths of a unit, bullet speeds in halves, places in quarters.
const SPEED := 16.0
const BULLET := 2.0
const PLACE := 4.0
const TURN := 65536.0
const STICK := 127.0

## Flags of a toy record.
enum F { ACTIVE = 1, FOOT = 2, CROUCHED = 4, JET = 8, HELD = 16, PROTECTED = 32, RELOADING = 64, SECOND = 128, PACK = 256 }

## What each event carries, in order: [name, how]. Events not listed never leave the match
## server; a copy works out bullet impacts and old items by itself.
const EVENTS := {
	&"spawn": [["toy", "id"], ["pos", "vec"]],
	&"leave": [["toy", "id"]],
	&"protection_end": [["toy", "id"]],
	&"switch": [["toy", "id"], ["weapon", "item"]],
	&"shot": [["toy", "id"], ["weapon", "item"], ["dir", "dir"], ["off_hand", "flag"], ["pos", "place"], ["vels", "vels"], ["uid", "uid"]],
	&"swing": [["toy", "id"], ["dir", "dir"], ["lunge", "flag"]],
	&"throw": [["toy", "id"], ["grenade", "item"], ["pos", "vec"], ["vel", "vec"], ["uid", "uid"]],
	&"blast": [["pos", "vec"], ["radius", "num"], ["power", "num"], ["owner", "id"], ["weapon", "item"], ["shake_reach", "num"], ["uid", "uid"]],
	&"hit": [["toy", "id"], ["attacker", "id"], ["weapon", "item"], ["kind", "byte"], ["amount", "num"], ["head", "flag"], ["pos", "place"]],
	&"blocked": [["toy", "id"], ["attacker", "id"], ["weapon", "item"]],
	&"pop": [["toy", "id"], ["killer", "id"], ["weapon", "item"], ["credit", "credit"], ["pos", "place"]],
	&"drop": [["item", "uid"], ["weapon", "item"], ["pos", "vec"], ["vel", "vec"], ["mag", "count"], ["reserve", "count"]],
	&"pickup": [["toy", "id"], ["item", "item"], ["uid", "uid"]],
	&"item_spawn": [["item", "item"], ["uid", "uid"], ["pos", "vec"], ["lifetime", "num"], ["point", "byte"]],
}
const CREDITS: Array[StringName] = [&"kill", &"team_kill", &"suicide"]
const INPUT_SIZE := 6


## One toy as a snapshot shows it.
class ToySample:
	extends RefCounted
	var id: int
	var tick: int
	var flags: int
	var deaths: int
	var pos: Vector2
	var vel: Vector2
	var aim: Vector2
	var stick: Vector2
	var thrust: float
	var health: float
	var battery: float
	var w0: int
	var w1: int


var rules: Ruleset
var items: Array[StringName] = []
var _index: Dictionary = {}
var _kinds: Array = EVENTS.keys()


func _init(ruleset: Ruleset) -> void:
	rules = ruleset
	items = [&""]
	items.append_array(rules.weapons.ids())
	items.append_array(WeaponTable.GRENADES)
	items.append_array([CombatSim.HEALTH_PACK, CombatSim.BATTERY_PACK, CombatSim.OUT_OF_BOUNDS, CombatSim.BARE_HANDS])
	for i in items.size():
		_index[items[i]] = i


func index_of(item: StringName) -> int:
	return _index.get(item, 0)


func item_at(i: int) -> StringName:
	return items[i] if i >= 0 and i < items.size() else &""


static func buffer(data: PackedByteArray = []) -> StreamPeerBuffer:
	var b := StreamPeerBuffer.new()
	b.data_array = data
	return b


# --- small parts ---------------------------------------------------------------------------

static func put_vec(b: StreamPeerBuffer, v: Vector2) -> void:
	b.put_float(v.x)
	b.put_float(v.y)


static func get_vec(b: StreamPeerBuffer) -> Vector2:
	var x := b.get_float()
	return Vector2(x, b.get_float())


static func _put_small(b: StreamPeerBuffer, v: Vector2, scale: float) -> void:
	b.put_16(clampi(roundi(v.x * scale), -32768, 32767))
	b.put_16(clampi(roundi(v.y * scale), -32768, 32767))


static func _get_small(b: StreamPeerBuffer, scale: float) -> Vector2:
	var x := b.get_16()
	return Vector2(x, b.get_16()) / scale


static func _put_dir(b: StreamPeerBuffer, v: Vector2) -> void:
	b.put_u16(posmod(roundi(v.angle() / TAU * TURN), int(TURN)))


static func _get_dir(b: StreamPeerBuffer) -> Vector2:
	return Vector2.from_angle(b.get_u16() / TURN * TAU)


# --- inputs --------------------------------------------------------------------------------

static func put_input(b: StreamPeerBuffer, i: InputIntent) -> void:
	var c := i.sanitized()
	b.put_u8((1 if c.move_held else 0) | (2 if c.fire else 0) | (4 if c.aim != Vector2.ZERO else 0))
	b.put_8(roundi(c.move.x * STICK))
	b.put_8(roundi(c.move.y * STICK))
	_put_dir(b, c.aim)
	b.put_u8(c.buttons)


static func get_input(b: StreamPeerBuffer) -> InputIntent:
	var i := InputIntent.new()
	var flags := b.get_u8()
	i.move_held = flags & 1 != 0
	i.fire = flags & 2 != 0
	var x := b.get_8()
	i.move = Vector2(x, b.get_8()) / STICK
	var aim := _get_dir(b)
	i.aim = aim if flags & 4 != 0 else Vector2.ZERO
	i.buttons = b.get_u8()
	return i.sanitized()


## The input as the match server will read it, so the prediction steps on the same numbers.
static func quantized(i: InputIntent) -> InputIntent:
	var b := StreamPeerBuffer.new()
	put_input(b, i)
	b.seek(0)
	return get_input(b)


# --- toys, as others see them --------------------------------------------------------------

func put_toy(b: StreamPeerBuffer, f: Fighter) -> void:
	var t := f.toy
	var main := f.main_weapon()
	var flags := 0
	if f.alive:
		flags |= F.ACTIVE
	if t.foot_contact:
		flags |= F.FOOT
	if t.crouched:
		flags |= F.CROUCHED
	if t.jetpack_on:
		flags |= F.JET
	if t.stick_held:
		flags |= F.HELD
	if f.protect_left > 0.0:
		flags |= F.PROTECTED
	if main != null and main.reloading():
		flags |= F.RELOADING
	if f.held == 1:
		flags |= F.SECOND
	if f.battery_pack_left > 0.0:
		flags |= F.PACK
	b.put_u16(f.id())
	b.put_u16(flags)
	b.put_u8(f.deaths & 255)
	put_vec(b, t.position)
	_put_small(b, t.velocity, SPEED)
	_put_dir(b, f.aim)
	b.put_8(roundi(t.stick.x * STICK))
	b.put_8(roundi(t.stick.y * STICK))
	b.put_u8(roundi(clampf(t.thrust, 0.0, 1.0) * 255.0))
	b.put_u8(ceili(clampf(t.health / rules.max_health, 0.0, 1.0) * 255.0))
	b.put_u8(roundi(clampf(t.battery / maxf(t.battery_max, 0.001), 0.0, 1.0) * 255.0))
	b.put_u8(index_of(f.weapons[0].id()) if f.weapons.size() > 0 else 0)
	b.put_u8(index_of(f.weapons[1].id()) if f.weapons.size() > 1 else 0)


func get_toy(b: StreamPeerBuffer, tick: int) -> ToySample:
	var s := ToySample.new()
	s.tick = tick
	s.id = b.get_u16()
	s.flags = b.get_u16()
	s.deaths = b.get_u8()
	s.pos = get_vec(b)
	s.vel = _get_small(b, SPEED)
	s.aim = _get_dir(b)
	var x := b.get_8()
	s.stick = Vector2(x, b.get_8()) / STICK
	s.thrust = b.get_u8() / 255.0
	s.health = b.get_u8() / 255.0 * rules.max_health
	s.battery = b.get_u8() / 255.0
	s.w0 = b.get_u8()
	s.w1 = b.get_u8()
	return s


# --- one toy in full: for its own player and for a new host --------------------------------

func put_fighter(b: StreamPeerBuffer, f: Fighter) -> void:
	var t := f.toy
	b.put_u8((1 if f.alive else 0) | (2 if t.foot_contact else 0) | (4 if t.crouched else 0) | (8 if t.jetpack_on else 0) \
		| (16 if t.stick_held else 0) | (32 if f.swing_landed else 0) | (64 if f.held == 1 else 0))
	put_vec(b, t.position)
	put_vec(b, t.velocity)
	put_vec(b, t.facing)
	put_vec(b, t.stick)
	put_vec(b, f.aim)
	put_vec(b, f.swing_dir)
	for v: float in [t.battery, t.thrust, t.airtime, t.since_thrust, t.since_jump, t.since_foot, t.crouch_timer, t.health,
			f.protect_left, f.respawn_left, f.lunge_meter, f.swing_left, f.pack_pending, f.battery_pack_left, f.out_of_bounds_time]:
		b.put_float(v)
	b.put_u8(f.weapons.size())
	for w in f.weapons:
		put_weapon(b, w)
	b.put_u8(f.grenades.size())
	for g: StringName in f.grenades:
		b.put_u8(index_of(g))
		b.put_u8(f.grenades[g])
	b.put_u8(index_of(f.grenade_type))
	b.put_u8(f.zoom_level)
	b.put_u8(f.zoom_mode)
	b.put_u8(f.zoom_memory.size())
	for id: StringName in f.zoom_memory:
		b.put_u8(index_of(id))
		b.put_u8(f.zoom_memory[id])
	b.put_u16(f.last_damager)
	b.put_u16(f.popped_by)
	b.put_u8(index_of(f.popped_with))
	b.put_32(f.offer)
	b.put_u8(f.prev_buttons)
	b.put_u16(f.deaths)


func get_fighter(b: StreamPeerBuffer, f: Fighter) -> void:
	var t := f.toy
	var flags := b.get_u8()
	f.alive = flags & 1 != 0
	t.active = f.alive
	t.foot_contact = flags & 2 != 0
	t.set_crouched(flags & 4 != 0)
	t.jetpack_on = flags & 8 != 0
	t.stick_held = flags & 16 != 0
	f.swing_landed = flags & 32 != 0
	t.position = get_vec(b)
	t.velocity = get_vec(b)
	t.facing = get_vec(b)
	t.stick = get_vec(b)
	f.aim = get_vec(b)
	f.swing_dir = get_vec(b)
	t.battery = b.get_float()
	t.thrust = b.get_float()
	t.airtime = b.get_float()
	t.since_thrust = b.get_float()
	t.since_jump = b.get_float()
	t.since_foot = b.get_float()
	t.crouch_timer = b.get_float()
	t.health = b.get_float()
	f.protect_left = b.get_float()
	f.respawn_left = b.get_float()
	f.lunge_meter = b.get_float()
	f.swing_left = b.get_float()
	f.pack_pending = b.get_float()
	f.battery_pack_left = b.get_float()
	f.out_of_bounds_time = b.get_float()
	f.weapons.clear()
	for k in b.get_u8():
		var w := get_weapon(b)
		if w != null:
			f.weapons.append(w)
	f.held = mini(1 if flags & 64 != 0 else 0, maxi(f.weapons.size() - 1, 0))
	f.grenades.clear()
	for k in b.get_u8():
		var g := item_at(b.get_u8())
		f.grenades[g] = b.get_u8()
	f.grenade_type = item_at(b.get_u8())
	f.zoom_level = b.get_u8()
	f.zoom_mode = clampi(b.get_u8(), 0, Fighter.ZoomMode.size() - 1) as Fighter.ZoomMode
	f.zoom_memory.clear()
	for k in b.get_u8():
		var id := item_at(b.get_u8())
		f.zoom_memory[id] = b.get_u8()
	f.last_damager = b.get_u16()
	f.popped_by = b.get_u16()
	f.popped_with = item_at(b.get_u8())
	f.offer = b.get_32()
	f.prev_buttons = b.get_u8()
	f.deaths = b.get_u16()


func put_weapon(b: StreamPeerBuffer, w: WeaponItem) -> void:
	b.put_u8(index_of(w.id()))
	b.put_u16(w.mag)
	b.put_u16(w.reserve)
	b.put_float(w.cooldown)
	b.put_float(w.reload_left)
	b.put_u8(w.burst_left)
	b.put_float(w.spin)


func get_weapon(b: StreamPeerBuffer) -> WeaponItem:
	var def := rules.weapons.get_def(item_at(b.get_u8()))
	var w := WeaponItem.new()
	w.def = def
	w.mag = b.get_u16()
	w.reserve = b.get_u16()
	w.cooldown = b.get_float()
	w.reload_left = b.get_float()
	w.burst_left = b.get_u8()
	w.spin = b.get_float()
	return w if def != null else null


# --- events --------------------------------------------------------------------------------

## An event as bytes; empty for one that stays on the match server.
func event_bytes(e: Dictionary) -> PackedByteArray:
	var k := _kinds.find(e.type)
	if k < 0:
		return PackedByteArray()
	var b := StreamPeerBuffer.new()
	b.put_u8(k)
	b.put_u16(int(e.tick) & 0xffff)
	for field: Array in EVENTS[e.type]:
		var v: Variant = e[field[0]]
		match field[1]:
			"id", "count": b.put_u16(int(v))
			"uid": b.put_u32(int(v))
			"byte": b.put_u8(int(v))
			"flag": b.put_u8(1 if v else 0)
			"item": b.put_u8(index_of(v))
			"credit": b.put_u8(CREDITS.find(v))
			"num": b.put_float(v)
			"vec": put_vec(b, v)
			"place": _put_small(b, v, PLACE)
			"dir": _put_dir(b, v)
			"vels":
				b.put_u8((v as PackedVector2Array).size())
				for x: Vector2 in v:
					_put_small(b, x, BULLET)
	return b.data_array


## Reads one event; `near` is a tick close to it, to fill in the high part of its own.
func get_event(b: StreamPeerBuffer, near: int) -> Dictionary:
	var k := b.get_u8()
	if k >= _kinds.size():
		return {}
	var e := {"type": _kinds[k]}
	var low := b.get_u16()
	e["tick"] = near - (((near & 0xffff) - low + 0x8000) & 0xffff) + 0x8000
	for field: Array in EVENTS[_kinds[k]]:
		var v: Variant
		match field[1]:
			"id", "count": v = b.get_u16()
			"uid": v = b.get_u32()
			"byte": v = b.get_u8()
			"flag": v = b.get_u8() != 0
			"item": v = item_at(b.get_u8())
			"credit": v = CREDITS[mini(b.get_u8(), CREDITS.size() - 1)]
			"num": v = b.get_float()
			"vec": v = get_vec(b)
			"place": v = _get_small(b, PLACE)
			"dir": v = _get_dir(b)
			"vels":
				var out: PackedVector2Array = []
				for n in b.get_u8():
					out.append(_get_small(b, BULLET))
				v = out
		e[field[0]] = v
	return e


# --- the whole match -----------------------------------------------------------------------

## Everything a new host needs to carry on (US-31.1): the tick, every toy in full, what is in
## the air and on the floor, the pickup points and the scores.
func state_bytes(sim: MatchSim, scores: Scoreboard) -> PackedByteArray:
	var c := sim.combat
	var b := StreamPeerBuffer.new()
	b.put_u32(sim.tick)
	b.put_u16(sim._next_id)
	b.put_u32(c._next_uid)
	b.put_u8(c.fighters.size())
	for f in c.fighters:
		b.put_u16(f.id())
		b.put_u8(f.team)
		b.put_utf8_string(String(f.toy.toy_type))
		b.put_utf8_string(String(f.toy.toy_look))
		put_fighter(b, f)
	b.put_u16(c.items.size())
	for it in c.items:
		b.put_u32(it.uid)
		b.put_u8(index_of(it.item))
		put_vec(b, it.pos)
		put_vec(b, it.vel)
		b.put_u8(1 if it.resting else 0)
		b.put_float(it.age)
		b.put_float(it.lifetime)
		b.put_8(it.point)
		if it.weapon != null:
			put_weapon(b, it.weapon)
	b.put_u8(c.points.size())
	for p in c.points:
		b.put_float(p.next_at)
		b.put_32(p.item_uid)
	b.put_u16(c.bullets.size())
	for x in c.bullets:
		b.put_u16(x.owner)
		b.put_u8(index_of(x.weapon))
		put_vec(b, x.pos)
		put_vec(b, x.vel)
		b.put_float(x.travelled)
		b.put_float(x.lag)
	b.put_u8(c.rockets.size())
	for r in c.rockets:
		b.put_u32(r.uid)
		b.put_u16(r.owner)
		b.put_u8(index_of(r.weapon))
		put_vec(b, r.pos)
		put_vec(b, r.vel)
		b.put_float(r.age)
	b.put_u8(c.grenades.size())
	for g in c.grenades:
		b.put_u32(g.uid)
		b.put_u16(g.owner)
		b.put_u8(index_of(g.type))
		put_vec(b, g.pos)
		put_vec(b, g.vel)
		b.put_float(g.age)
	b.put_u8(scores.order.size())
	for id in scores.order:
		var r := scores.row(id)
		b.put_u16(id)
		b.put_utf8_string(r.name)
		b.put_u8(r.team)
		b.put_u8(1 if r.bot else 0)
		for n: int in [r.kills, r.deaths, r.suicides, r.team_kills, r.streak, r.best_streak]:
			b.put_u16(n)
		b.put_float(r.damage)
	var raw := b.data_array
	var out := StreamPeerBuffer.new()
	out.put_u32(raw.size())
	out.put_data(raw.compress(FileAccess.COMPRESSION_ZSTD))
	return out.data_array


static func _open_state(data: PackedByteArray) -> StreamPeerBuffer:
	var size := data.decode_u32(0) if data.size() > 4 else 0
	if size <= 0 or size > 1 << 20:
		return null
	var raw := data.slice(4).decompress(size, FileAccess.COMPRESSION_ZSTD)
	return buffer(raw) if raw.size() == size else null


## The tick a state copy was taken at, or -1.
static func state_tick(data: PackedByteArray) -> int:
	var b := _open_state(data)
	return b.get_u32() if b != null else -1


## Makes `sim` and `scores` equal to the copy, adding and removing toys as needed. `keep` is a
## toy whose own state stays as it is (the player's, which the snapshots keep exact).
func read_state(data: PackedByteArray, sim: MatchSim, scores: Scoreboard, keep: int = 0) -> bool:
	var b := _open_state(data)
	if b == null:
		return false
	var c := sim.combat
	sim.tick = b.get_u32()
	c.time = sim.tick * SimClock.TICK
	var next_id := b.get_u16()
	c._next_uid = b.get_u32()
	var here := {}
	var order: Array[Fighter] = []
	for k in b.get_u8():
		var id := b.get_u16()
		var team := b.get_u8()
		var type := StringName(b.get_utf8_string())
		var look := StringName(b.get_utf8_string())
		here[id] = true
		var f := c.fighter(id)
		var fresh := f == null
		if fresh:
			f = Fighter.new()
			f.toy = sim.spawn_toy(0, type)
			f.toy.toy_id = id
			f.toy.toy_look = look
			f.toy.name = "Toy%d" % id
		f.team = team
		if id == keep and not fresh:
			var spare := Fighter.new()
			spare.toy = SimToy.new()
			spare.toy.build(rules)
			get_fighter(b, spare)
			spare.toy.free()
		else:
			get_fighter(b, f)
			f.toy.battery_max = sim.env.battery_full
			c._update_weight(f)
			if fresh:
				f.toy.prev_position = f.toy.position
		order.append(f)
	for f: Fighter in c.fighters.duplicate():
		if not here.has(f.id()):
			f.alive = false
			f.toy.active = false
			sim.remove_toy(f.toy)
	c.fighters = order
	sim._next_id = next_id
	c.items.clear()
	for k in b.get_u16():
		var it := CombatSim.FloorItem.new()
		it.uid = b.get_u32()
		it.item = item_at(b.get_u8())
		it.pos = get_vec(b)
		it.vel = get_vec(b)
		it.resting = b.get_u8() != 0
		it.age = b.get_float()
		it.lifetime = b.get_float()
		it.point = b.get_8()
		if rules.weapons.has(it.item):
			it.weapon = get_weapon(b)
		c.items.append(it)
	for i in b.get_u8():
		var next := b.get_float()
		var uid := b.get_32()
		if i < c.points.size():
			c.points[i].next_at = next
			c.points[i].item_uid = uid
	c.bullets = c.bullets.filter(func(x: CombatSim.Bullet) -> bool: return keep != 0 and x.owner == keep)
	for k in b.get_u16():
		var x := CombatSim.Bullet.new()
		x.owner = b.get_u16()
		x.weapon = item_at(b.get_u8())
		x.pos = get_vec(b)
		x.vel = get_vec(b)
		x.travelled = b.get_float()
		x.lag = b.get_float()
		var def := rules.weapons.get_def(x.weapon)
		if def != null and (keep == 0 or x.owner != keep):
			x.damage = def.damage
			x.range = def.range
			c.bullets.append(x)
	c.rockets = c.rockets.filter(func(x: CombatSim.Rocket) -> bool: return keep != 0 and x.owner == keep)
	for k in b.get_u8():
		var r := CombatSim.Rocket.new()
		r.uid = b.get_u32()
		r.owner = b.get_u16()
		r.weapon = item_at(b.get_u8())
		r.pos = get_vec(b)
		r.vel = get_vec(b)
		r.age = b.get_float()
		if keep == 0 or r.owner != keep:
			c.rockets.append(r)
	c.grenades = c.grenades.filter(func(x: CombatSim.Grenade) -> bool: return keep != 0 and x.owner == keep)
	for k in b.get_u8():
		var g := CombatSim.Grenade.new()
		g.uid = b.get_u32()
		g.owner = b.get_u16()
		g.type = item_at(b.get_u8())
		g.pos = get_vec(b)
		g.vel = get_vec(b)
		g.age = b.get_float()
		if keep == 0 or g.owner != keep:
			c.grenades.append(g)
	scores.rows.clear()
	scores.order.clear()
	for k in b.get_u8():
		var id := b.get_u16()
		var r := scores.add(id, b.get_utf8_string(), 0, false)
		r.team = b.get_u8()
		r.bot = b.get_u8() != 0
		r.kills = b.get_u16()
		r.deaths = b.get_u16()
		r.suicides = b.get_u16()
		r.team_kills = b.get_u16()
		r.streak = b.get_u16()
		r.best_streak = b.get_u16()
		r.damage = b.get_float()
	count_fighters(c, scores)
	return true


## A fighter's own counts are its row on the scoreboard, seen from the HUD's side.
static func count_fighters(c: CombatSim, scores: Scoreboard) -> void:
	for f in c.fighters:
		var r := scores.row(f.id())
		if r != null:
			f.kills = r.kills
			f.deaths = r.deaths
			f.suicides = r.suicides
			f.team_kills = r.team_kills
