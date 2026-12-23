class_name Inside extends House
## A shop he walked into. While he is in it this is the house, and nobody outside exists.
## Quiet: small things, the till behind their back, the safe with the owner's face or a good ear.
## Loud: a gun, a clerk with a bag, and half a minute.

const AT := Vector3(-600, 40, 0)
const FILL := 8.0                  # seconds of clerk to one full bag
const TILL := {"corner": 260, "gems": 420, "arcade": 180, "wash": 120, "bank": 900}
const SAFE := {"corner": 640, "gems": 0, "bank": 0}

var closed := false                # he came in the back way, and nobody is supposed to be here
var place: Array = []              # id, kind, name, where the door is outside, which way it faces
var marks := {}
var stock: Array[Dictionary] = []  # what can be taken in here
var mine: Array[Dictionary] = []   # and done
var root: Node3D
var clerk: Person
var boss: Person
var ask := ""                      # what the big button means right now, instead of whatever is in reach
var fill := 0.0                    # how full the bag on the counter is
var held := false                  # he pulled a gun in here
var reach := 0.0                   # seconds left to stop the clerk doing something brave
var coming := 0.0                  # seconds until the police walk in
var rung := false
var dial := {}                     # the safe: n clicks found, a where it points, v how fast, goal
var haul := 0
var knows := false                 # the clerk has told him the numbers
var robber := ""                   # the face they will describe
var _brave := randf_range(0.35, 0.7)
var _nerve := 0.0
var _hurry := 1.0                  # a shot into the ceiling: he packs faster, and the whole block heard it
var _safe_open := false
var _out_for := 0.0
var _stormed := false
var _solid: Array = []
var _walls: Array[CollisionShape3D] = []


func spot(m: Array, y := 0.0) -> Vector3:
	return AT + Vector3(m[0], y, -m[1])


func _ready() -> void:
	process_physics_priority = 10
	var kind: String = place[1]
	var file := "res://assets/inside/%s" % kind
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file + ".json"))
	marks = data.marks
	_solid = data.solid
	root = load(file + ".glb").instantiate()
	root.position = AT
	add_child(root)
	var plain: Shader = load("res://world/inside.gdshader")
	var glass := Shader.new()
	glass.code = plain.code.replace("//GLASS ", "")
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := ShaderMaterial.new()
			mat.shader = glass if m.mesh.surface_get_material(i).resource_name == "glass" else plain
			mat.set_shader_parameter("light", load(file + "_light.png"))
			mat.set_shader_parameter("env", load(file + "_env.png"))
			m.set_surface_override_material(i, mat)
	_build(data.solid)
	var w: float = marks.wide
	var d: float = marks.deep
	StreetLight.spots = data.lamps.map(func(l: Array) -> Array: return [l[0] + AT.x, l[1] + AT.y, l[2] + AT.z] + l.slice(3))
	StreetLight._grid.clear()
	RenderingServer.global_shader_parameter_set("probes", load(file + "_probes.png"))
	RenderingServer.global_shader_parameter_set("probe_box", Vector4(AT.x - w / 2, AT.z - d, w, d))
	Hud.plan = {"roads": [[AT.x - w / 2, AT.z - d, w, d]], "blocks": data.solid.map(func(s: Array) -> Array: return [AT.x + s[0] - s[3] / 2, AT.z + s[2] - s[5] / 2, s[3], s[5]])}
	var look: Environment = get_viewport().find_world_3d().environment.duplicate()     # the street is graded for night: indoors the eye relaxes
	look.fog_enabled = false
	look.tonemap_white = 4.0
	look.tonemap_exposure = 1.15 if place[1] != "flat" else 1.5
	look.glow_intensity = 0.42
	look.glow_hdr_threshold = 1.15
	look.adjustment_contrast = 1.0
	look.adjustment_saturation = 0.94
	game.player.cam.environment = look
	centre = AT + Vector3(0, 0, -d / 2)
	box = AABB(AT + Vector3(-w / 2, -1, -d), Vector3(w, 5, d))
	_open_up()


## Walls, shelves and counters: something to bump into, and something to walk around.
func _build(solid: Array) -> void:
	var body := StaticBody3D.new()
	body.position = AT
	add_child(body)
	var high: float = solid[0][4]
	var src := NavigationMeshSourceGeometryData3D.new()
	var w: float = marks.wide / 2
	var d: float = marks.deep
	src.add_faces(PackedVector3Array([Vector3(-w, 0, 0), Vector3(-w, 0, -d), Vector3(w, 0, -d), Vector3(-w, 0, 0), Vector3(w, 0, -d), Vector3(w, 0, 0)]), Transform3D.IDENTITY)
	for s: Array in solid + [[0, -0.25, -d / 2, w * 2 + 1, 0.5, d + 1], [0, high + 0.25, -d / 2, w * 2 + 1, 0.5, d + 1]]:
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = Vector3(s[3], s[4], s[5])
		shape.position = Vector3(s[0], s[1], s[2])
		body.add_child(shape)
		_walls.append(shape)
		if s[1] - s[4] / 2 < 1.6 and s[1] > 0.0:
			var cube := BoxMesh.new()
			cube.size = shape.shape.size
			src.add_faces(cube.get_faces(), Transform3D(Basis.IDENTITY, shape.position))
	var mesh := NavigationMesh.new()
	mesh.cell_size = 0.15
	mesh.cell_height = 0.1
	mesh.agent_radius = 0.3
	mesh.agent_height = 1.6
	mesh.agent_max_climb = 0.2
	NavigationServer3D.bake_from_source_geometry_data(mesh, src)
	var ways := NavigationRegion3D.new()
	ways.navigation_mesh = mesh
	ways.position = AT
	add_child(ways)


func piece(named: String) -> MeshInstance3D:
	return root.find_child(named, true, false)


func use(verb: String, named: String, at: Vector3, near: float, secs: float, do: Callable, when := Callable(), crime := false) -> void:
	var knob := Node3D.new()
	add_child(knob)
	knob.global_position = at
	var u := {"verb": verb, "name": named, "node": knob, "near": near, "secs": secs, "do": do, "crime": crime}
	if when.is_valid():
		u.when = when
	mine.append(u)
	game.uses.append(u)


## Who works there and who owns it: the same two people every night.
static func cast(place: Array) -> Array:
	var deck: Array = City.at("deck")
	var seed_of := absi(hash(place[0]))
	var both := []
	for i in 2:
		var d: Array = deck[(seed_of + i) % deck.size()]
		var n: int = (seed_of / 7 + i * 3) % d[1].size()
		both.append([d[0], n, d[1][n]])
	if place[1] == "wash" and both[0][0] == City.at("deck")[0][0]:          # Miss Pearl works there, and it is hers
		both.reverse()
	return both


## Who is in tonight, and what there is.
func _open_up() -> void:
	var cast := Inside.cast(place)
	roles = {"%s_%d" % [cast[0][0], cast[0][1]]: "clerk", "%s_%d" % [cast[1][0], cast[1][1]]: "boss"}
	var all := Rect2(box.position.x, box.position.z, box.size.x, box.size.z)
	rooms = [[_rect(marks.behind), "Behind the counter", ["clerk", "boss", "guard"]], [_rect(marks.office), "Back room", ["clerk", "boss", "guard"]]]
	if marks.has("vault"):
		rooms.append([_rect(marks.vault), "The vault", ["boss"]])
	rooms.append([all, place[2], ["guard", "boss", "clerk"] if closed else []])
	dark = INF if closed else 0.0
	if closed:
		game.player.cam.environment.tonemap_exposure *= 0.62
		_things()
		_ways_out()
		return
	var look := PI / 2.0 if marks.ask[0] > marks.clerk[0] else 0.0
	clerk = hire(cast[0][0], cast[0][1], cast[0][2], [[spot(marks.clerk), look, 1.0]])
	clerk.round = []
	clerk.post = spot(marks.clerk)
	var stops: Array = marks.browse.duplicate()
	stops.shuffle()
	if not game.heist.out(place):
		boss = hire(cast[1][0], cast[1][1], cast[1][2], [[spot(marks.boss), 0.0, 20.0], [spot(stops[0]), 1.0, 9.0], [spot(stops[1]), -1.6, 7.0]])
	for i in 2:
		var q := game.stranger()
		while roles.has(q.look()):                       # not a twin of the owner
			game.people.erase(q)
			q = game.stranger()
		q.round = range(3).map(func(k: int) -> Array: return [spot(stops[(i * 3 + k + 1) % stops.size()]), randf() * TAU, randf_range(6.0, 13.0)])
		q.position = q.round[0][0]
		add_child(q)
	_things()
	_ways_out()


func _ways_out() -> void:
	use("LEAVE", place[2], spot([marks.door[0], 0.1], 0.9), 2.0, 0.2, game.doors.leave)
	use("SLIP OUT", "the back", spot([marks.back[0] - 0.6, marks.back[1]], 0.9), 1.6, 0.3, game.doors.leave.bind(true))
	use("EMPTY", "the till", spot(marks.till, marks.till[2]) if marks.has("till") else Vector3.INF, 1.35, 1.5, _till, func() -> bool: return fill <= 0.0 and not game.doors.gone(place[0], "till"), true)
	if marks.has("safe"):
		use("OPEN", "the safe", spot(marks.safe, 0.7), 1.3, 0.5, _safe, func() -> bool: return dial.is_empty() and not _safe_open and SAFE[place[1]] > 0 and not game.doors.gone(place[0], "safe"), true)



## What can be carried out of here, except what already has been.
func _things() -> void:
	var i := 0
	for t: Array in marks.take:
		var m := piece("take%d" % i)
		if m and not game.doors.gone(place[0], t[0]):
			var what := t
			(m.get_active_material(0) as ShaderMaterial).set_shader_parameter("want", 1.0)
			var l := {"name": t[0], "worth": int(t[1]), "secs": t[2], "node": m, "there": true, "back": 0.0, "again": 1e9, "then": func() -> void: _bagged(what)}
			stock.append(l)
			game.loot.append(l)
		elif m:
			m.visible = false
		i += 1

func _rect(r: Array) -> Rect2:
	return Rect2(AT.x + r[0], AT.z - r[1] - r[3], r[2], r[3])


## The fade is over and he can move.
func arrive() -> void:
	var look := game.player.thief.look()
	if closed:
		game.talk("after_hours", true)
		return
	if not game.heist.on:
		game.talk({"corner": "shop_in"}.get(place[1], place[1]), true)
	if game.doors.grudge.get(place[0], {}).has(look):
		clerk.say(["YOU! Not again!", "Oh, no you don't. I KNOW you.", "Hey! That's HIM!"].pick_random(), 3.0)
		game.talk("shop_known")
		ring(3.0)


func _bagged(t: Array) -> void:
	haul += int(t[1])
	game.doors.mark_gone(place[0], t[0])


func _cash(named: String, worth: int) -> void:
	haul += worth
	game.player.thief.bag.append({"name": named, "worth": worth})
	game.note("+$%d" % worth, "gold", named)
	Sound.play("cash")


func _slide(m: Node3D, what: String, to: Variant, secs := 0.35) -> void:
	if m:
		create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(m, what, to, secs)


func _till() -> void:
	game.doors.mark_gone(place[0], "till")
	var m := piece("till")
	if m:
		_slide(m, "position", m.position + Vector3(-0.26, 0, 0))
	_cash("Till money", TILL[place[1]] / 5 * 4)


## The owner's face opens it. So do the numbers. Anybody else has to listen for them.
func _safe() -> void:
	if knows or roles.get(game.player.thief.look(), "") == "boss":
		_safe_opens()
	else:
		game.talk("shop_safe", true)
		dial = {"n": 0, "of": 3, "a": 0.0, "v": 2.0, "goal": randf_range(1.6, 4.6), "bad": 0.0, "wait": 0.35}


func _safe_opens() -> void:
	dial = {}
	_safe_open = true
	game.doors.mark_gone(place[0], "safe")
	_slide(piece("safe_door"), "rotation:y", -1.9, 0.7)
	Sound.play("door", -6.0, 0.7)
	_cash("The safe", SAFE[place[1]])


func trouble(_at: Vector3) -> void:
	ring()


func bang() -> void:
	_hurry = 1.8
	_brave = 9.0
	ring()


## Feet, coins, things falling over.
func heard(_at: Vector3, _loud: float, _what: String) -> void:
	pass


## Under the counter, out of sight, a button.
func ring(late := 0.0) -> void:
	if rung:
		return
	rung = true
	robber = game.player.thief.look()
	coming = 28.0 + late + (25.0 if game.heist.on and game.heist.who == "dre" else 0.0)
	game.doors.remember(place[0], robber)
	game.doors.mark_gone(place[0], "shut")
	game.talk("shop_alarm")
	if place[1] in ["gems", "bank"]:
		Sound.alarm(true)


func _physics_process(dt: float) -> void:
	if game.doors.moving:
		return
	ask = ""
	if clerk:
		_stick_up(dt)
	if not dial.is_empty():
		_listen(dt)
	if coming > 0.0:
		RenderingServer.global_shader_parameter_set("alarm", 0.55 if place[1] in ["gems", "bank"] else 0.0)
		coming -= dt
		if coming <= 0.0:
			_storm()
	elif _stormed:
		RenderingServer.global_shader_parameter_set("alarm", 0.35)
	elif closed and not rung and game.heat > 0:                    # somebody saw him, and that somebody has a radio
		ring()


## Keep it on him and the bag fills. Look away, or miss the moment he gets brave, and he finds the button.
func _stick_up(dt: float) -> void:
	var on := clerk.hands > 0.0 and clerk.down <= 0.0
	clerk._tell = -1.0                                   # he has a button for that
	if on and not held:
		held = true
		game.talk("shop_gun", true)
		game.doors.remember(place[0], game.player.thief.look())
		game.doors.mark_gone(place[0], "shut")
		for q in game.people:
			if q != clerk and not q.law() and q.down <= 0.0:
				q.panic(game.player.global_position)
				q._huddle = true
				q.fear = 60.0
	if not held or clerk.down > 0.0:
		return
	if reach > 0.0:
		reach -= dt
		ask = "SHOUT"
		clerk.body.act = Avatar.COWER
		if Input.is_action_just_pressed("act") or Input.is_action_just_pressed("fire"):
			reach = 0.0
			clerk.say(["OKAY! Okay okay okay!", "I wasn't! I was scratching!", "Sorry! Sorry! Habit!"].pick_random(), 2.2)
			game.player.shake(0.03)
		elif reach <= 0.0:
			clerk.say("Too slow, pal.", 2.0)
			ring()
		return
	if on:
		_nerve = 0.0
		if fill < 1.0 and not game.doors.gone(place[0], "till"):
			clerk.body.act = Avatar.DECKS                  # both hands in the drawer
			fill = minf(fill + dt / FILL * _hurry, 1.0)
			if int(fill * 8.0) != int((fill - dt / FILL * _hurry) * 8.0):
				Sound.play("cash", -16.0, randf_range(1.1, 1.4))
			if fill > _brave and not rung:
				_brave = 9.0
				reach = 1.5
				Sound.play("tick", -2.0, 0.7)
			if fill >= 1.0:
				game.doors.mark_gone(place[0], "till")
				_cash("Till money", TILL[place[1]] + randi_range(-4, 12) * 5)
				clerk.say("That's all of it! I swear on my mother's deli!", 3.0)
		elif not knows and not _safe_open and marks.has("safe"):
			_out_for += dt                                # still pointing it at him: he remembers something else
			if _out_for > 2.2:
				knows = true
				clerk.say("Okay! It's my boss's birthday! FOUR, eleven, NINETEEN!", 4.0)
				game.note("You know the numbers", "face", "the safe is in the back" if place[1] == "corner" else "they open the vault")
	elif not rung:
		_nerve += dt
		if _nerve > 2.0:
			clerk.say("He's not looking... he's not looking...", 2.0)
			ring()


## An ear on the safe: press when the needle is over the soft spot, three times.
func _listen(dt: float) -> void:
	ask = "CLICK"
	dial.wait -= dt
	dial.bad = maxf(dial.bad - dt * 2.0, 0.0)
	dial.a = fposmod(dial.a + dial.v * dt, TAU)
	if dial.wait <= 0.0 and Input.is_action_just_pressed("act"):
		if absf(wrapf(dial.a - dial.goal, -PI, PI)) < 0.30:
			dial.n += 1
			Sound.play("tick", 0.0, 0.8 + 0.2 * dial.n)
			if dial.n >= dial.of:
				_safe_opens()
				return
			dial.v *= -1.28
			dial.goal = fposmod(dial.a + signf(dial.v) * randf_range(2.0, 4.6), TAU)
		else:
			dial.bad = 1.0
			Sound.play("thud", -12.0, 1.5)
			game.shadows.noise(game.player.global_position, 5.5, "thud")
	var want := Input.get_vector("left", "right", "forward", "back")
	if maxf(want.length(), game.player.touch.stick.length()) > 0.6 or Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("sneak"):
		dial = {}


## They come in the way he did.
func _storm() -> void:
	_stormed = true
	game.hot[robber] = 70.0
	game.heat = maxi(game.heat, 2)
	game.cool = 0.0
	game.last_known = game.player.global_position
	Sound.play("whistle")
	for i in 3 if game.heat >= 3 else 2:
		var q := game._person("people/officer", i, Game.COPS[i])
		q.cop = true
		q.wallet = 0
		q.position = spot([marks.door[0] - 0.45 * i, 0.55 + 0.3 * i])
		q.body.rotation.y = PI
		add_child(q)
		q.look_into(game.player.global_position)
		if i == 0:
			q.say("POLICE! Nobody move!", 2.5)


## What the street knows about it.
func after(front: Vector3, at: Vector3) -> void:
	if haul > 0 and not rung and not held:
		var tip := int(haul * 0.25 / 5) * 5
		game.player.thief.bag.append({"name": "Clean getaway", "worth": tip})
		game.note("Clean getaway", "gold", "+$%d because nobody knows yet" % tip)
		game.talk("shop_clean")
		return
	if not rung and not (held and clerk and clerk.down <= 0.0):
		return
	robber = robber if robber else game.player.thief.look()
	game.hot[robber] = 60.0
	game.heat = maxi(game.heat, 2 if held or _stormed else 1)
	game.cool = 0.0
	game.last_known = front
	var near := game._awake()
	near.sort_custom(func(a: Person, b: Person) -> bool: return a.global_position.distance_squared_to(front) < b.global_position.distance_squared_to(front))
	for q in near.slice(0, game.heat + 1):
		q.look_into(front)
	if _stormed and at.distance_to(front) < 5.0:                   # they were right behind him
		for i in 2:
			var q := game._officer(Vector2(front.x + i * 0.6, front.z), i)
			q.temp = true
			q.look_into(at)
