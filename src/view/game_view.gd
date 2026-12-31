class_name GameView
extends Node2D
## The app side of a match on one device: runs the match server's sim on the fixed clock,
## feeds it the local player's intent each tick, and draws it (rules A1 to A3). In a LAN match
## it draws this phone's copy, which someone else steps (`show_match`); nothing here decides a
## rule.

## How long the picture stands still on the player's own pop, s (US-15.4).
const HIT_STOP := 0.07
## How far the camera sees below the map, u: a toy on the floor stands clear of the ammo plate.
const BELOW := 27.0

## The map to play. Default: the bedroom (maps/bedroom); the blockout stays for tests.
@export var map_scene: PackedScene
## The ruleset directory to run.
@export var ruleset_dir: String = RulesetLoader.STANDARD_DIR
@export var show_overlay: bool = true
@export var show_hitboxes: bool = false
## Which of the map's spawn points the player starts at.
@export var spawn_index: int = 0
## The player's team; 0 is no team (free-for-all).
@export var player_team: int = Fighter.NO_TEAM
## The player's toy and its look (US-41.1).
@export var player_toy: StringName = &"soldier"
@export var player_look: StringName = &"base"
## Seeds every random roll of the match (spread, pickups, spawns).
@export var combat_seed: int = 0

var sim: MatchSim
var clock := SimClock.new()
var player: SimToy
var source: InputSource
var camera: GameCamera
var overlay: DebugOverlay
## HUD and touch controls (US-23, US-25).
var player_hud: PlayerHud
var toy_views: Array[ToyView] = []
var combat: CombatSim
var me: Fighter
var combat_view: CombatView
## Fixed intents for other toys by toy id, for test scenes and scripted runs.
var extra_intents: Dictionary = {}
## A ruleset to run instead of loading `ruleset_dir`, e.g. one with a host's choices in it.
var ruleset: Ruleset = null
## Steps the match one tick with the intents, when set (a `MatchRunner` adds bots and rules).
var stepper: Callable = Callable()
## F1 to F7 for whoever builds or tunes the game; the app turns them off for players (US-37.7).
var debug_keys: bool = true
var marks: DebugMarks
var aim_mark: AimMark
## Everyone else's name over their toy, by toy id (US-26.3).
var name_tags: Dictionary = {}
## The player's intents go in here while it is set (US-37.4).
var recording: InputTake = null

var _last_frame: float = 0.0
## The match is stepped by its owner; this view only draws it and reads the controls.
var _driven: bool = false
var _last_hit: String = ""
var _hold: float = 0.0


## Draws a match that runs elsewhere, already in the tree: its sim, the clock that steps it and
## the player's fighter. Call before adding the view.
func show_match(running: MatchSim, its_clock: SimClock, mine: Fighter) -> void:
	_driven = true
	sim = running
	clock = its_clock
	combat = sim.combat
	me = mine
	player = me.toy
	ruleset = sim.rules


func _ready() -> void:
	InputActions.ensure()
	if not _driven and not _make_match():
		return
	_build_view()


func _make_match() -> bool:
	var loaded := RulesetLoader.load_dir(ruleset_dir) if ruleset == null else null
	if loaded != null and not loaded.ok():
		_refuse(loaded.errors)
		return false
	if ruleset == null:
		ruleset = loaded.ruleset
	if map_scene == null:
		map_scene = load("res://maps/bedroom/bedroom.tscn")
	sim = MatchSim.new()
	sim.name = "MatchSim"
	sim.setup(ruleset, map_scene.instantiate())
	add_child(sim)
	player = sim.spawn_toy(spawn_index, player_toy)
	player.toy_look = player_look
	combat = sim.start_combat(combat_seed)
	me = combat.join(player, player_team)
	return true


func _build_view() -> void:
	for t in sim.toys:
		_add_toy_view(t)
	combat_view = CombatView.new(combat, me)
	add_child(combat_view)
	aim_mark = AimMark.new(combat, me)
	add_child(aim_mark)
	marks = DebugMarks.new(combat, me)
	add_child(marks)
	combat.event.connect(_note_hit)
	combat.event.connect(_stop_on_pop)
	camera = GameCamera.new(sim.rules)
	add_child(camera)
	camera.make_current()
	var b := sim.map.bounds
	camera.limit_left = int(b.position.x)
	camera.limit_top = int(b.position.y)
	camera.limit_right = int(b.end.x)
	camera.limit_bottom = int(b.end.y + BELOW)
	player_hud = PlayerHud.new()
	player_hud.name = "PlayerHud"
	add_child(player_hud)
	player_hud.setup(sim, player.toy_id, camera)
	overlay = DebugOverlay.new()
	overlay.visible = show_overlay
	add_child(overlay)
	if source == null:
		source = TouchInput.new()
	if source is TouchInput:
		(source as TouchInput).controls = player_hud.touch
	if source.get_parent() == null:
		add_child(source)
	_sync_views(0.0)


func _process(delta: float) -> void:
	if sim == null:
		return
	_last_frame = delta
	_hold = maxf(0.0, _hold - delta)
	if _driven:
		_match_toys()
		_sync_views(delta)
		return
	for i in clock.advance(delta):
		var intent := next_intent()
		var intents := extra_intents.duplicate()
		intents[player.toy_id] = intent
		if stepper.is_valid():
			stepper.call(intents)
		else:
			sim.step(intents)
	_sync_views(delta)


## The player's intent for a tick, for whoever steps the match.
func next_intent() -> InputIntent:
	var intent := source.intent_for(self, sim.tick)
	player_hud.on_intent(intent)
	if recording != null:
		recording.add(intent)
	return intent


## Toys that joined or left since the last frame.
func _match_toys() -> void:
	var drawn := {}
	for v: ToyView in toy_views.duplicate():
		if is_instance_valid(v.toy) and sim.toys.has(v.toy):
			drawn[v.toy] = true
		else:
			toy_views.erase(v)
			v.queue_free()
	for t in sim.toys:
		if not drawn.has(t):
			_add_toy_view(t)


func _sync_names() -> void:
	var mine: ToyView = null
	for v in toy_views:
		if v.toy == player:
			mine = v
	for v in toy_views:
		if v == mine:
			continue
		var tag: NameTag = name_tags.get(v.toy.toy_id)
		if tag == null:
			tag = NameTag.new()
			tag.z_index = 20
			name_tags[v.toy.toy_id] = tag
			add_child(tag)
		tag.target = v
		tag.viewer = mine
		tag.player_name = player_hud.source.names.get(v.toy.toy_id, "")
		tag.team = SimHudSource.hud_team(combat.fighter(v.toy.toy_id))


## US-15.4: the picture stands still for a blink when the player pops someone. The match and the
## controls run on under it.
func _stop_on_pop(e: Dictionary) -> void:
	if e.type == &"pop" and me != null and e.get("killer", -1) == me.id() and e.toy != me.id():
		_hold = HIT_STOP


func _sync_views(delta: float) -> void:
	if _hold > 0.0:
		return
	var alpha := clock.alpha()
	for v in toy_views:
		v.show_hitboxes = show_hitboxes
		v.visible = v.toy.active
		v.sync(alpha, delta)
	_sync_names()
	combat_view.sync(delta)
	aim_mark.sync(player_view_position(), delta)
	marks.on = show_hitboxes
	marks.sync(delta)
	camera.follow(player_view_position(), delta)
	player_hud.frame()
	overlay.show_toy(player, sim.tick, _last_frame, show_hitboxes, _last_hit)


## Where the player's toy is drawn this frame.
func player_view_position() -> Vector2:
	return player.prev_position.lerp(player.position, clock.alpha())


## The rules changed under the running match (the tuning sandbox).
func rules_changed() -> void:
	sim.refresh_rules()
	camera.rig.rules.read(sim.rules)
	player_hud.touch.apply_settings()


## The last hit the player gave or took, for the overlay (US-37.2).
func _note_hit(e: Dictionary) -> void:
	if e.type == &"hit" and me != null and (e.toy == me.id() or e.attacker == me.id()):
		_last_hit = "%.1f HP %s%s" % [e.amount, "taken" if e.toy == me.id() else "given", ", head" if e.head else ""]


func _unhandled_input(event: InputEvent) -> void:
	if not debug_keys:
		return
	if event.is_action_pressed(InputActions.DEBUG_OVERLAY):
		show_overlay = not show_overlay
		overlay.visible = show_overlay
	elif event.is_action_pressed(InputActions.DEBUG_HITBOXES):
		show_hitboxes = not show_hitboxes
	elif _driven:
		return
	elif event.is_action_pressed(InputActions.DEBUG_RESPAWN):
		_respawn()
	elif event.is_action_pressed(InputActions.DEBUG_DUMMY_ENEMY):
		add_dummy(player_team + 1)
	elif event.is_action_pressed(InputActions.DEBUG_DUMMY_MATE):
		add_dummy(player_team if player_team != Fighter.NO_TEAM else Fighter.NO_TEAM)


## A target toy that stands still: an enemy on another team, or a teammate on the player's.
## `at` puts its feet there; otherwise the match picks a fair spawn point.
func add_dummy(team: int, at: Variant = null, protect: bool = true) -> Fighter:
	var f: Fighter
	if at == null:
		f = combat.spawn(team)
	else:
		f = combat.join(sim.spawn_toy(0, &"soldier", at), team, protect)
	var others := ToyCast.deal(toy_views.size(), combat_seed, player_toy)
	if not others.is_empty():
		f.toy.toy_type = others.back()[0]
		f.toy.toy_look = others.back()[1]
	_add_toy_view(f.toy)
	return f


## Draws a toy that joined after the start (a bot, a lesson's target).
func add_toy_view(t: SimToy) -> void:
	_add_toy_view(t)


func _add_toy_view(t: SimToy) -> void:
	var v := ToyView.new(t, sim.rules, combat)
	v.show_hitboxes = show_hitboxes
	toy_views.append(v)
	add_child(v)


func _respawn() -> void:
	var points := sim.map.spawn_points()
	player.position = points[spawn_index % points.size()].global_position + Vector2(0.0, sim.rules.body_bottom - SimToy.SAFE_MARGIN)
	player.prev_position = player.position
	player.velocity = Vector2.ZERO
	player.battery = sim.env.battery_full
	player.jetpack_on = false


func _refuse(errors: PackedStringArray) -> void:
	push_error("ruleset refused: %s" % "; ".join(errors))
	var label := Label.new()
	label.text = "Ruleset refused:\n" + "\n".join(errors)
	label.add_theme_color_override("font_color", Color(1, 0.4, 0.4))
	var layer := CanvasLayer.new()
	layer.add_child(label)
	add_child(layer)
