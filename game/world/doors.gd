class_name Doors extends Node3D
## Every door in the city that opens, and what the people behind it remember. One room exists at a time, far from everything.

const SHUT := 240.0                # seconds until a robbed place is open and full again

var game: Game
var now: Inside                    # where he is, if he is in somewhere
var moving := false                # between the two
var grudge := {}                   # place -> the faces they know in there
var took := {}                     # place -> what is gone -> when
var _was: House
var _out: Array = []               # everybody outside: [who, seen, awake]
var _town: Node3D


func _ready() -> void:
	_town = game.get_child(0)
	for d: Array in City.at("doors"):
		var knob := Node3D.new()
		knob.position = d[3] + Vector3(0, 0.9, 0)
		add_child(knob)
		if d[1] == "flat":
			add_child(_window(d))
		elif d[1] == "gems":
			add_child(_front(d))
		elif d[1] == "bank":
			var f := Motor.piece("bankfront")
			f.position = d[3] - Vector3(0, 0.15, 0)
			f.rotation.y = d[4]
			add_child(f)
		if d.size() > 5:
			add_child(_rear(d))
		for m: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
			m.visibility_range_end = 60.0
		game.uses.append({"verb": "CLIMB IN" if d[1] == "flat" else "GO IN", "name": d[2], "node": knob, "near": 1.75, "secs": 0.22, "do": go_in.bind(d), "when": func() -> bool: return now == null and not moving and not game.story.on})


func gone(place: String, what: String) -> bool:
	return Time.get_ticks_msec() * 0.001 - took.get(place, {}).get(what, -999.0) < SHUT


func mark_gone(place: String, what: String) -> void:
	took.get_or_add(place, {})[what] = Time.get_ticks_msec() * 0.001


func remember(place: String, look: String) -> void:
	grudge.get_or_add(place, {})[look] = true
	Save.store(game)


## A lock nobody looks at, on a wall nobody walks past.
func pick(d: Array) -> void:
	if game.watched():
		game.note("Not with them watching", "low")
	elif gone(d[0], "shut"):
		game.note("There's a chair against it", "low", "they remember last time")
	else:
		game.talk("backdoor", true)
		game.picks.begin(d[2], {"corner": 3, "gems": 4}.get(d[1], 5), go_in.bind(d, true))


func go_in(d: Array, rear := false) -> void:
	if game.watched():
		game.note("Not with them watching", "low")
		return
	if gone(d[0], "shut"):
		game.note("Closed", "low", "still sweeping up the glass")
		return
	if not rear and not game.day.open(d[1]):
		game.note("Nobody's asleep in there yet" if d[1] == "flat" else "Closed", "low", "try after dark" if d[1] == "flat" else "there's always the back door" if d.size() > 5 else "opens at %s" % Day.clock(Day.OPEN[d[1]][0] * 60))
		return
	moving = true
	game.player.body.play("touch", 0.6)
	Sound.play("door", -8.0)
	if d[1] != "flat" and not rear:
		Sound.play("bell", -14.0)
	await _veil(1.0)
	_was = game.house
	_out = game.people.map(func(q: Person) -> Array: return [q, q.visible, q.process_mode])
	game.people = []
	for o in _out:
		o[0].visible = false
		o[0].process_mode = Node.PROCESS_MODE_DISABLED
	_sleep(true)
	now = {"corner": Inside, "gems": Gems, "bank": Bank, "flat": Flat, "arcade": Hangout, "wash": Hangout}[d[1]].new()
	now.game = game
	now.place = d
	now.closed = rear and not game.day.open(d[1])
	game.house = now
	game.add_child(now)
	if rear:
		_stand(now.spot([now.marks.back[0] + 1.0, now.marks.back[1]]), -PI / 2.0)
	else:
		_stand(now.spot(now.marks.get("start", [now.marks.door[0], 2.9])), PI if d[1] == "flat" else 0.0)     # far enough in for the camera to fit behind him
	await get_tree().physics_frame
	await get_tree().physics_frame
	moving = false
	now.arrive()
	await _veil(0.0)


## Where the alley behind a place comes out.
static func behind(d: Array) -> Vector3:
	var out := Vector3(sin(d[4]), 0, cos(d[4]))
	var at: Vector3 = d[3] + out * 0.9
	var spots: Array = City.at("spots").map(func(s: Vector2) -> Vector3: return Vector3(s.x, 0.2, s.y)).filter(func(s: Vector3) -> bool: return s.distance_to(at) > 13.0 and (s - at).dot(out) < 1.0)
	spots.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_squared_to(at) < b.distance_squared_to(at))
	return spots[0] if spots else at


## Back to the street: by the front, or out into the alley where nobody is waiting.
func leave(back := false) -> void:
	if now == null or moving:
		return
	moving = true
	Sound.play("door", -8.0)
	await _veil(1.0)
	var was := now
	game.hud._queue.clear()                              # whatever was about to be said about that room
	close()
	var d: Array = was.place
	var out := Vector3(sin(d[4]), 0, cos(d[4]))
	var at: Vector3 = d[3] + out * 0.9
	var look: float = d[4] + PI
	if back != (d[1] == "flat"):                                          # not the way he came in
		at = behind(d)
		if d.size() > 5 and not game.heist.on:
			look = d[5][1] + PI
			at = d[5][0] + Vector3(sin(d[5][1]), 0, cos(d[5][1])) * 0.9
	_stand(at, look)
	was.after(d[3], at)
	await get_tree().physics_frame
	moving = false
	await _veil(0.0)


## The room goes, the city is back. Also when he leaves it in handcuffs.
func close() -> void:
	if now == null:
		return
	game.shadows.let_go()
	for l in now.stock:
		game.loot.erase(l)
	for u in now.mine:
		game.uses.erase(u)
	game.player.thief.target = {}
	game.player.thief.touching = null
	for q in game.people:
		q.process_mode = Node.PROCESS_MODE_DISABLED
	game.people.assign(_out.map(func(o: Array) -> Person: return o[0]))
	for o in _out:
		o[0].visible = o[1]
		o[0].process_mode = o[2]
	game.house = _was
	now.queue_free()
	now = null
	RenderingServer.global_shader_parameter_set("alarm", 0.0)
	Sound.alarm(false)
	City.go(City.now)
	game.player.cam.environment = null
	_sleep(false)


## Gold on the outside too: a sign over the door, and velvet in the windows.
func _front(d: Array) -> Node3D:
	var f := Node3D.new()
	f.position = d[3]
	f.rotation.y = d[4]
	for b: Array in [["gems_sign", Vector3(0, 3.40, 0.36), Vector2(5.5, 1.20), 1.5], ["gems_window", Vector3(-2.36, 1.36, 0.14), Vector2(3.4, 1.86), 1.0], ["gems_window", Vector3(2.36, 1.36, 0.14), Vector2(3.4, 1.86), 1.0]]:
		var m := MeshInstance3D.new()
		m.mesh = QuadMesh.new()
		m.mesh.size = b[2]
		m.position = b[1]
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_texture = load("res://assets/ui/%s.png" % b[0])
		mat.albedo_color = Color(b[3], b[3], b[3])
		m.material_override = mat
		f.add_child(m)
	return f


## Steel, a bulb in a cage, and a step worn down by people having a break.
func _rear(d: Array) -> Node3D:
	var w := Node3D.new()
	w.position = d[5][0]
	w.rotation.y = d[5][1]
	for b: Array in [[Vector3(0, 1.10, 0.02), Vector3(1.16, 2.26, 0.05), Color(0.10, 0.10, 0.13)], [Vector3(0, 1.06, 0.05), Vector3(0.98, 2.12, 0.05), Color(0.20, 0.27, 0.31)], [Vector3(0, 0.30, 0.08), Vector3(0.94, 0.36, 0.01), Color(0.33, 0.35, 0.38)],
			[Vector3(0.36, 1.02, 0.10), Vector3(0.09, 0.24, 0.05), Color(0.62, 0.55, 0.36)], [Vector3(0, 0.03, 0.34), Vector3(1.3, 0.10, 0.6), Color(0.24, 0.22, 0.27)], [Vector3(0, 1.62, 0.08), Vector3(0.56, 0.17, 0.01), Color(0.72, 0.62, 0.30)],
			[Vector3(0, 2.52, 0.12), Vector3(0.30, 0.10, 0.22), Color(0.14, 0.13, 0.16)], [Vector3(0, 2.44, 0.13), Vector3(0.20, 0.07, 0.14), Color(2.6, 1.9, 1.0)]]:
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		m.mesh.size = b[1]
		m.position = b[0]
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = b[2]
		m.material_override = mat
		w.add_child(m)
	var knob := Node3D.new()
	knob.position = Vector3(0, 0.9, 0.2)
	w.add_child(knob)
	game.uses.append({"verb": "PICK", "name": "the back door", "node": knob, "near": 1.6, "secs": 0.25, "do": pick.bind(d), "when": func() -> bool: return now == null and not moving and not game.story.on})
	return w


## A window somebody left open, with the curtain blowing out of it: they are home, and they are asleep.
func _window(d: Array) -> Node3D:
	var w := Node3D.new()
	w.position = d[3] + Vector3(0, 1.55, 0)
	w.rotation.y = d[4]
	for b: Array in [[Vector3(0, 0, 0.01), Vector3(1.0, 1.3, 0.02), Color(0.10, 0.07, 0.14)], [Vector3(0, 0.68, 0.05), Vector3(1.2, 0.10, 0.12), Color(0.42, 0.36, 0.40)], [Vector3(0, -0.70, 0.09), Vector3(1.3, 0.09, 0.22), Color(0.46, 0.40, 0.43)],
			[Vector3(-0.55, 0, 0.05), Vector3(0.09, 1.34, 0.12), Color(0.40, 0.34, 0.38)], [Vector3(0.55, 0, 0.05), Vector3(0.09, 1.34, 0.12), Color(0.40, 0.34, 0.38)], [Vector3(0, 0.34, 0.06), Vector3(1.02, 0.06, 0.06), Color(0.40, 0.34, 0.38)], [Vector3(0.18, -0.25, 0.025), Vector3(0.30, 0.42, 0.01), Color(0.45, 0.30, 0.16)]]:
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		m.mesh.size = b[1]
		m.position = b[0]
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = b[2]
		m.material_override = mat
		w.add_child(m)
	var c := MeshInstance3D.new()
	c.mesh = PlaneMesh.new()
	c.mesh.size = Vector2(0.92, 1.05)
	c.mesh.subdivide_width = 10
	c.mesh.subdivide_depth = 12
	c.mesh.orientation = PlaneMesh.FACE_Z
	c.position = Vector3(0, -0.20, 0.08)
	c.material_override = ShaderMaterial.new()
	c.material_override.shader = preload("res://world/curtain.gdshader")
	c.extra_cull_margin = 1.0
	w.add_child(c)
	return w


func _sleep(yes: bool) -> void:
	for n: Node3D in [_town, game.traffic, game.party, game.rides, _was]:
		n.visible = not yes
		n.process_mode = Node.PROCESS_MODE_DISABLED if yes else Node.PROCESS_MODE_INHERIT


func _stand(at: Vector3, look: float) -> void:
	var p := game.player
	p.global_position = at
	p.velocity = Vector3.ZERO
	p.face(look)
	p.yaw = look
	p._yaw_to = look
	p.pitch = -0.12
	p._pitch_to = -0.12
	p.reset_physics_interpolation()


func _veil(to: float) -> void:
	var t := create_tween()
	t.tween_property(game.hud, "veil", to, 0.22)
	await t.finished
