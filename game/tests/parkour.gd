extends Node3D
## Real buttons: over a railing as thin as paper, up a tall wall, across the hood of a car, down a long drop, along the ground. OUT= saves pictures.
const AT := Vector3(-46.0, 0.2, 0.0)
var game: Game
var p: Player
var fails := 0
var shots := 0


func _ready() -> void:
	seed(4)
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	await _wait(0.4)
	for q in game.people:
		if q.global_position.distance_to(AT) < 30.0:
			q.global_position += Vector3(200, 0, 0)
	var rail := _wall(AT + Vector3(0, 0, -4.0), Vector3(3.0, 1.1, 0.0))
	await _try("over the railing", "kong", 5.0, 0.6, "k", 22)
	rail.queue_free()
	var tall := _wall(AT + Vector3(0, 0, -5.0), Vector3(3.0, 2.3, 2.0))
	await _try("up a tall one", "climb", 4.2, 2.3, "c", 30)
	tall.queue_free()
	var higher := _wall(AT + Vector3(0, 0, -5.0), Vector3(3.0, 3.1, 2.0))
	await _try("not one he cannot reach", "", 0.0, 0.0, "", 0)
	higher.queue_free()
	var car := game.traffic.make("sedan", AT + Vector3(1.55, 0, -4.4), 0.0)
	await _try("across the hood", "slide", 5.0, 0.0, "h", 24)
	game.traffic.remove(car)
	# off a roof
	p.global_position = AT + Vector3(0, 9.0, 0)
	p.velocity = Vector3(0, 0, -5.0)
	p.reset_physics_interpolation()
	Input.action_press("forward")
	Input.action_press("run")
	var rolled := false
	for i in 150:
		await get_tree().physics_frame
		rolled = rolled or p.body.playing("roll")
		if rolled and p.body._move_at < 0.98 and i % 5 == 0:
			await _film("r")
	_ok(rolled and p.global_position.y < 0.6, "rolls out of a long fall")
	# feet first
	p.global_position = AT + Vector3(0, 0, 3.0)
	p.reset_physics_interpolation()
	await _wait(0.8)
	Input.action_press("sneak")
	var slid := false
	for i in 60:
		await get_tree().physics_frame
		slid = slid or p.body.playing("glide")
		if i == 3:
			Input.action_release("sneak")
		if slid and i % 8 == 4 and p.body.playing("glide"):
			await _film("g")
	Input.action_release("forward")
	Input.action_release("run")
	_ok(slid, "slides along the ground (at %s, speed %.1f, run %s)" % [p.global_position - AT, p.velocity.length(), p._run_on])
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _try(what: String, how: String, far: float, high: float, film: String, after: int) -> void:
	p.global_position = AT
	p.velocity = Vector3.ZERO
	p.reset_physics_interpolation()
	p.face(0.0)
	await _wait(0.3)
	Input.action_press("forward")
	Input.action_press("run")
	var did := ""
	var top := 0.0
	for i in 110:
		await get_tree().physics_frame
		if AT.z - p.global_position.z > 2.6 and did == "" and i % 6 == 0:
			Input.action_press("jump")
			await get_tree().physics_frame
			Input.action_release("jump")
		if p._over:
			did = p._over.how
			if film and i % 5 == 0:
				await _film(film)
		top = maxf(top, p.global_position.y)
	Input.action_release("forward")
	Input.action_release("run")
	var gone := AT.z - p.global_position.z
	_ok(did == how and (how == "" or gone > far and top > high), "%s (%s, %.1f m on, top %.2f)" % [what, did if did else "nothing", gone, top])
	await _wait(0.2)


func _wall(at: Vector3, size: Vector3) -> StaticBody3D:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	if size.z == 0.0:                                     # one sheet, like the railings in the city
		var s := ConcavePolygonShape3D.new()
		var x := size.x * 0.5
		var y := size.y * 0.5
		s.backface_collision = true
		s.set_faces(PackedVector3Array([Vector3(-x, -y, 0), Vector3(x, -y, 0), Vector3(x, y, 0), Vector3(-x, -y, 0), Vector3(x, y, 0), Vector3(-x, y, 0)]))
		c.shape = s
	else:
		c.shape = BoxShape3D.new()
		c.shape.size = size
	b.add_child(c)
	var m := MeshInstance3D.new()
	m.mesh = BoxMesh.new()
	m.mesh.size = size + Vector3(0, 0, 0.03)
	b.add_child(m)
	b.position = at + Vector3(0, size.y * 0.5 - 0.05, -size.z * 0.5)
	add_child(b)
	return b


func _film(named: String) -> void:
	if OS.get_environment("OUT") == "":
		return
	var side := Camera3D.new()
	add_child(side)
	side.global_position = p.global_position + Vector3(3.4, 0.9, 1.2)
	side.look_at(p.global_position + Vector3(0, 0.9, -0.4))
	side.fov = 38.0
	side.make_current()
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s%02d.png" % [OS.get_environment("OUT"), named, shots])
	shots += 1
	p.cam.make_current()
	side.queue_free()


func _wait(s: float) -> void:
	for i in int(s * 60.0):
		await get_tree().physics_frame


func _ok(good: bool, what: String) -> void:
	print("PASS " if good else "FAIL ", what)
	fails += 0 if good else 1
