class_name Lantern extends Node3D
## The Lantern House: who works there, who may stand in which room, and the one door that only opens for Vivian Lark.

const ROLES := {"people/suit_0": "guard", "people/suit_1": "guard", "people/suit_2": "guard", "people/suit_3": "staff", "people/suit_4": "staff", "people/blazer_1": "staff", "people/blazer_2": "staff", "people/blazer_0": "boss"}
## x, z, wide, deep: what it is called, who may be in it
const ROOMS := [[Rect2(124.0, -4.0, 7.5, 8.0), "Cat Room", ["boss"]], [Rect2(131.5, -4.0, 6.5, 8.0), "Back Hall", ["boss", "guard"]], [Rect2(124.0, 4.0, 14.0, 8.8), "Vivian's Office", ["boss", "guard"]],
	[Rect2(124.0, -12.8, 14.0, 8.8), "Staff Room", ["boss", "guard", "staff"]], [Rect2(138.0, -19.0, 14.5, 38.0), "Yard", ["boss", "guard", "staff"]], [Rect2(108.0, -12.8, 16.0, 25.6), "Main Hall", []]]
const DOOR := Vector3(131.5, 0.3, 0.0)
const LARK := "people/blazer_0"

var game: Game
var vivian: Person
var cat: Dictionary
var dark := 0.0                    # seconds the lights stay off
var alarm := 0.0
var extra: Array = []              # rooms a job adds somewhere else
var loud := false                  # somebody raised a hand at him in here tonight
var _staff: Array[Person] = []
var _panels: Array[MeshInstance3D] = []
var _ring: MeshInstance3D
var _wall := StaticBody3D.new()
var _open := 0.0
var _nag := 0.0


func _ready() -> void:
	var F := 0.30
	vivian = _hire("people/blazer", 0, "Vivian Lark", [[Vector3(115.5, F, 2.2), -1.2, 30.0], [Vector3(129.6, F, 7.4), 0.4, 22.0], [Vector3(146.0, F, 6.0), 1.2, 24.0], [Vector3(121.2, F, -1.8), -PI / 2.0, 14.0]])
	_hire("people/suit", 0, "Bruno", [[Vector3(122.9, F, -10.4), -PI / 2.0, 99.0]])
	_hire("people/suit", 1, "Castle", [[Vector3(111.0, F, -8.5), 0.6, 9.0], [Vector3(111.0, F, 8.5), 2.2, 9.0], [Vector3(121.0, F, 9.5), -PI / 2.0, 7.0]])
	_hire("people/suit", 2, "Mr. Pike", [[Vector3(134.4, F, 0.0), -PI / 2.0, 12.0], [Vector3(129.0, F, 9.0), 0.0, 9.0], [Vector3(134.4, F, -6.5), 0.0, 6.0], [Vector3(145.0, F, -9.0), 1.0, 10.0]])
	_hire("people/suit", 3, "Desmond", [[Vector3(112.5, F, -3.0), PI / 2.0, 8.0], [Vector3(117.5, F, 6.5), PI, 8.0], [Vector3(126.2, F, -9.6), PI, 9.0]])
	_hire("people/blazer", 1, "Noelle", [[Vector3(118.0, F, -7.0), 0.4, 9.0], [Vector3(113.0, F, 5.0), 1.0, 9.0], [Vector3(131.0, F, -10.6), 0.0, 8.0]])
	_hire("people/suit", 4, "Kip", [[Vector3(148.5, F, -12.0), -0.6, 16.0], [Vector3(133.0, F, -8.0), 0.0, 10.0]])
	_hire("people/blazer", 2, "Ginger", [[Vector3(126.4, F, -6.4), 0.0, 14.0], [Vector3(121.5, F, -5.0), -PI / 2.0, 11.0]])
	for g: Array in [[Vector3(117.0, F, 1.0), -1.9, Avatar.CUP], [Vector3(116.2, F, 3.6), 0.6, Avatar.TALK], [Vector3(121.9, F, 1.6), PI / 2.0, Avatar.STAND], [Vector3(112.0, F, -5.6), 0.9, Avatar.CUP], [Vector3(112.8, F, -4.9), -2.2, Avatar.TALK], [Vector3(119.6, F, 9.2), 0.0, Avatar.CUP]]:
		var q := game.stranger()                     # money, come to look at other money
		q.guest = true
		q.post = g[0]
		q.position = g[0]
		q.facing = g[1]
		q.body.act = g[2]
		q.wallet *= 4
		add_child(q)
		if g[2] == Avatar.CUP:
			q.body.hold_cup(Color(0.95, 0.80, 0.42))
		_staff.append(q)
	_make_door()
	var item := Motor.piece("cat")
	add_child(item)
	item.position = Vector3(127.8, 1.32, 0.0)
	item.rotation.y = PI
	item.scale = Vector3.ONE * 1.7
	Motor.paint(item, "lamp_dir", Vector3(-0.5, 0.8, 0.2))
	Motor.paint(item, "lamp_col", Vector3(2.6, 2.1, 1.5))
	Motor.paint(item, "want", 1.0)
	cat = {"name": "The Midnight Cat", "worth": 2500, "secs": 2.4, "node": item, "there": true, "back": 0.0, "again": 420.0, "then": _taken}
	game.loot.append(cat)
	game.put(["chain", "Vivian's Pearls", 450, 1.4, Vector3(133.6, 0.3, 11.6), PI])
	game.put(["token", "House Chip", 260, 1.2, Vector3(109.6, 0.3, 11.4), PI])
	var box := Node3D.new()
	box.position = Vector3(138.4, 1.2, -1.5)
	add_child(box)
	game.uses.append({"verb": "PULL", "name": "the fuse", "node": box, "near": 1.7, "secs": 1.3, "do": _blackout, "when": func() -> bool: return dark <= 0.0})


func _hire(who: String, n: int, named: String, beat: Array) -> Person:
	var q := game._person(who, n, named)
	q.role = ROLES[q.look()]
	q.guard = q.role == "guard"
	q.home = Vector3(127, 0.3, 0)
	q.leash = 36.0
	q.round = beat
	q.position = beat[0][0]
	q.facing = beat[0][1]
	q.wallet *= 2
	add_child(q)
	_staff.append(q)
	return q


func _make_door() -> void:
	for side: float in [-1.0, 1.0]:
		var m := Motor.piece("crate", Color(0.42, 0.32, 0.20))
		var box := BoxMesh.new()
		box.size = Vector3(0.10, 2.7, 0.8)
		m.mesh = box
		add_child(m)
		m.position = DOOR + Vector3(0, 1.35, 0.4 * side)
		Motor.light(m, m.position)
		_panels.append(m)
	_ring = MeshInstance3D.new()                          # an eye that lights up
	_ring.mesh = TorusMesh.new()
	(_ring.mesh as TorusMesh).inner_radius = 0.13
	(_ring.mesh as TorusMesh).outer_radius = 0.17
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_ring.material_override = glow
	_ring.rotation.z = PI / 2.0
	_ring.position = DOOR + Vector3(0.07, 1.62, 1.12)
	add_child(_ring)
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = Vector3(0.2, 2.7, 1.6)
	col.position = DOOR + Vector3(0, 1.35, 0)
	_wall.add_child(col)
	add_child(_wall)


## The name of the room this is, or nothing outside.
func room(at: Vector3) -> String:
	for r: Array in extra:
		if r[0].has_point(Vector2(at.x, at.z)):
			return r[1]
	if absf(at.x - 130.0) > 23.0 or absf(at.z) > 19.0 or at.y > 6.0:
		return ""
	for r: Array in ROOMS:
		if r[0].has_point(Vector2(at.x, at.z)):
			return r[1]
	return ""


func allowed(look: String, at: Vector3) -> bool:
	var here := room(at)
	for r: Array in ROOMS + extra:
		if r[1] == here and r[2]:
			return ROLES.get(look, "guard" if "officer" in look else "") in r[2]
	return true


## A new night: the cat is back on its stand and nobody remembers anything.
func reset() -> void:
	cat.there = true
	cat.node.visible = true
	loud = false
	alarm = 0.0
	dark = 0.0


func copied(q: Person) -> void:
	if q == vivian:
		game.talk("got_her", true, true)


func trouble(at: Vector3) -> void:
	if room(at) != "" and alarm <= 0.0:
		loud = true


func _blackout() -> void:
	dark = 26.0
	Sound.play("zap", -4.0, 0.7)
	game.note("Lights out!", "face", "every door is open until they come back")
	for q in _staff:
		if q.guard and q.mood == Person.CALM and q.global_position.distance_to(game.player.global_position) < 26.0:
			q.look_into(Vector3(138.4, 0.3, -1.5))
			q.say("Who touched the fuse box?")
			break


## It is off its stand, and the whole house knows whose hands did it.
func _taken() -> void:
	var who := game.player.thief.look()
	alarm = 38.0
	Sound.alarm(true)
	game.talk("herself" if who == LARK else "bag", false, true)
	await get_tree().create_timer(1.6).timeout
	game.accuse(who, game.player.global_position, 3)
	if who == LARK and vivian.down <= 0.0:                        # they get to her first
		vivian.hands = 16.0
		vivian.say("I am STANDING right HERE!", 5.0)
		for q in _staff:
			if q.guard and q.down <= 0.0:
				q.say("Hands up, Ms. Lark!", 4.0)
				break


func _physics_process(dt: float) -> void:
	var p := game.player
	var near := p.global_position.distance_to(Vector3(127, 0, 0)) < 75.0
	for q in _staff:                                              # nobody works while nobody is watching
		q.process_mode = Node.PROCESS_MODE_INHERIT if near else Node.PROCESS_MODE_DISABLED
		q.visible = near
	if not near and game.heat == 0:
		loud = false
	if alarm > 0.0:
		alarm -= dt
		if alarm <= 0.0 or not near:
			alarm = 0.0
			Sound.alarm(false)
	dark = maxf(dark - dt, 0.0)
	RenderingServer.global_shader_parameter_set("dim", smoothstep(0.0, 0.4, dark) * smoothstep(26.0, 25.8, dark))
	_nag -= dt
	var here := room(p.global_position)
	Sound.quiet = 1.0 if here != "" else 0.0
	if here != "" and not allowed(p.thief.look(), p.global_position):
		game.talk("staff", true)
	var close := p.global_position.distance_to(DOOR) < 2.3
	var hers := close and p.thief.look() == LARK and p.thief.torn == 0.0
	var other := _staff.any(func(q: Person) -> bool: return q.role and q.down <= 0.0 and (q == vivian or q.mood == Person.CHASE) and q.global_position.distance_to(DOOR) < 2.3)
	var go := hers or other or dark > 0.0 or here == "Cat Room" and close
	var was := _open
	_open = move_toward(_open, 1.0 if go else 0.0, dt * 2.2)
	if was == 0.0 and _open > 0.0:
		Sound.play("door", -10.0, 1.3)
		if hers:
			game.note("Welcome back, Ms. Lark", "face")
	elif close and not go and _nag <= 0.0:
		_nag = 7.0
		Sound.play("empty", -6.0, 0.6)
		game.note("It only knows one face", "low", "Vivian Lark's")
	for i in 2:
		_panels[i].position.z = (0.4 + 0.78 * smoothstep(0.0, 1.0, _open)) * (1.0 if i else -1.0)
	(_wall.get_child(0) as CollisionShape3D).disabled = _open > 0.6
	(_ring.material_override as StandardMaterial3D).albedo_color = Color(0.2, 1.0, 0.75) if go else Color(1.0, 0.25, 0.25) if close else Color(1.0, 0.72, 0.3)
