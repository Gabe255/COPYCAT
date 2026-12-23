extends Node3D
## Real buttons: over a low wall, onto a wide one, not over a tall one; fists; a quiet knock-out from behind; a guard who finds the body.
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
	var walls: Array = [["over a low wall", Vector3(3.0, 1.0, 0.3), 1.0], ["up on a wide one", Vector3(3.0, 0.9, 6.0), 1.0], ["not over a tall one", Vector3(3.0, 2.2, 0.3), 0.0]]
	for w: Array in walls:
		var b := StaticBody3D.new()
		var c := CollisionShape3D.new()
		c.shape = BoxShape3D.new()
		c.shape.size = w[1]
		b.add_child(c)
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		m.mesh.size = w[1]
		b.add_child(m)
		b.position = AT + Vector3(0, w[1].y * 0.5 - 0.05, -4.0 - w[1].z * 0.5)
		add_child(b)
		p.global_position = AT
		p.velocity = Vector3.ZERO
		p.reset_physics_interpolation()
		p.face(0.0)
		await _wait(0.3)
		Input.action_press("forward")
		Input.action_press("run")
		var went := false
		var top := 0.0
		for i in 100:
			await get_tree().physics_frame
			went = went or not p._over.is_empty()
			top = maxf(top, p.global_position.y)
			if w == walls[0] and p._over and i % 3 == 0:
				await _film("v")
		Input.action_release("forward")
		Input.action_release("run")
		var far := AT.z - p.global_position.z
		if w[2] > 0.0:
			_ok(went and far > 5.5 and (w != walls[1] or absf(p.global_position.y - 1.0) < 0.3 or far > 10.0), "%s (%.1f m on, height %.2f)" % [w[0], far, top])
		else:
			_ok(not went and far < 4.2, "%s (%.1f m)" % [w[0], far])
		b.queue_free()
		await _wait(0.2)
	# fists
	var cops: Array = game.people.filter(func(q: Person) -> bool: return q.cop)
	var cop: Person = cops[0]
	_stand(cop, AT + Vector3(0, 0, -1.3), 0.0)
	p.global_position = AT
	p.face(0.0)
	await _wait(0.2)
	var hits := 0
	while cop.down <= 0.0 and hits < 8:
		hits += 1
		Input.action_press("fire")
		for i in 26:
			await get_tree().physics_frame
			if hits == 1 and i % 3 == 0:
				await _film("p")
			if i == 5:
				Input.action_release("fire")
		if hits < 3:
			print("note: hp ", cop.hp, " at ", cop.global_position - p.global_position, " out ", game.out_of_play(), " gun ", p.gun.now, p.gun.spare, " punch ", p.body.punch)
		if not game.out_of_play() and cop.down <= 0.0:
			p.global_position = cop.global_position + Vector3(0, 0, 1.2)
	_ok(cop.down > 0.0 and hits >= 3, "down in %d punches, gloves up" % hits)
	_ok(game.heat > 0, "and it was seen (heat %d)" % game.heat)
	# from behind, quietly
	while game.out_of_play():
		await get_tree().physics_frame
	game.heat = 0
	game.hot.clear()
	p.global_position = AT + Vector3(0, 0, 8.0)
	await _wait(0.1)
	cop.down = 30.0
	var other: Person = cops[1]
	_stand(other, AT + Vector3(12, 0, -1.0), PI)
	p.global_position = AT + Vector3(12, 0, 0.2)
	p.face(0.0)
	await _wait(0.2)
	_ok(p.thief.target.get("verb", "") == "KNOCK OUT", "offers it from behind (%s)" % p.thief.target.get("verb", "nothing"))
	Input.action_press("act")
	await _wait(0.8)
	Input.action_release("act")
	_ok(other.down > 0.0, "one is enough")
	_ok(game.heat == 0, "nobody knows (heat %d)" % game.heat)
	# somebody finds him
	p.global_position = AT + Vector3(0, 0, 40.0)
	var third: Person = cops[2]
	_stand(third, AT + Vector3(12, 0, 6.0), PI)
	third.post = Vector3.INF
	await _wait(1.0)
	_ok(third._found == other and other.down <= 9.0, "a third one finds him (%s)" % third.says)
	print("RESULT ", "PASS" if fails == 0 else "FAIL")
	get_tree().quit(fails)


func _stand(q: Person, at: Vector3, facing: float) -> void:
	q.global_position = at
	q.post = at
	q.facing = facing
	q._wait = 60.0                       # no wandering off in the middle of it
	q._goal = Vector3.INF
	q.body.rotation.y = facing
	q.stand_down()
	q.reset_physics_interpolation()


func _film(named: String) -> void:
	if OS.get_environment("OUT") == "":
		return
	p.cam.set_process(false)
	var side := Camera3D.new()
	add_child(side)
	side.global_position = p.global_position + Vector3(3.6, 1.2, -0.6)
	side.look_at(p.global_position + Vector3(0, 0.9, -0.4))
	side.fov = 34.0
	side.make_current()
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s%02d.png" % [OS.get_environment("OUT"), named, shots])
	shots += 1
	p.cam.make_current()
	side.queue_free()


func _tap(a: String) -> void:
	Input.action_press(a)
	await get_tree().physics_frame
	await get_tree().physics_frame
	Input.action_release(a)


func _wait(s: float) -> void:
	for i in int(s * 60.0):
		await get_tree().physics_frame


func _ok(good: bool, what: String) -> void:
	print("PASS " if good else "FAIL ", what)
	fails += 0 if good else 1
