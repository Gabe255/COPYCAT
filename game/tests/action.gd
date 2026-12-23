extends Node3D
## Pictures of driving, shooting and being chased, as the player sees them. OUT = folder, TOUCH=1 shows the touch buttons, ONLY=name,name


func _ready() -> void:
	seed(4)
	Game.intro = false
	Game.alive = false
	var game: Game = load("res://world/game.tscn").instantiate()
	add_child(game)
	var p := game.player
	p.touch.active = OS.get_environment("TOUCH") == "1"
	await _wait(0.6)
	var only := OS.get_environment("ONLY").split(",", false)
	if only.is_empty() or "drive" in only:
		var c: Car = game.traffic.make("sports", Vector3(-20, 0, 2.2), 0.0)
		p.global_position = c.global_position
		p.get_in(c)
		p.face(-PI / 2.0)
		Input.action_press("gas")
		c.velocity = Vector3(16, 0, 0)
		await _wait(0.9)
		await _shot("drive1")
		c.steer = 1.0
		Input.action_press("right")
		Input.action_press("drift")
		await _wait(0.45)
		await _shot("drive2")
		for a: String in ["gas", "right", "drift"]:
			Input.action_release(a)
		p.get_out()
	if only.is_empty() or "chase" in only:
		var c: Car = game.traffic.make("sedan", Vector3(-70, 0, 63), 0.0)
		p.global_position = c.global_position
		p.get_in(c)
		p.face(-PI / 2.0)
		game.accuse(p.thief.look(), p.global_position, 3)
		for i in 2:
			var law: Car = game.traffic.make("police", Vector3(-55.0 + i * 12.0, 0, 67.0 - i * 4.0), PI)
			law.driver = "officer"
			law.mode = Car.POLICE
			law.siren = true
			law.lamps(true)
		await _wait(0.8)
		await _shot("chase1")
		c.velocity = Vector3(14, 0, 0)
		Input.action_press("gas")
		p._yaw_to = PI / 2.0 + 0.4
		p._idle_look = 0.0
		await _wait(0.5)
		await _shot("chase2")
		Input.action_release("gas")
		p.get_out()
		for q: Car in game.traffic.patrol_cars():
			game.traffic.remove(q)
		game._calm()
	if only.is_empty() or "aim" in only:
		var cop: Person = game.people.filter(func(q: Person) -> bool: return q.cop)[0]
		game.hot.clear()
		await _put(p, Vector3(36, 0.2, 5.4), 0.0)
		cop.global_position = Vector3(36.8, 0.15, -6.0)
		game.heat = 4
		game.accuse(p.thief.look(), p.global_position, 4)
		cop._chase(p)
		Input.action_press("aim")
		p.touch.pad = true
		await _wait(0.75)
		await _shot("aim1")
		Input.action_press("fire")
		await _wait(0.05)
		await _shot("aim2")
		Input.action_release("fire")
		cop.struck(200.0, Vector3(0, 0, -3), p)
		await _wait(1.0)
		await _shot("aim3")
		Input.action_release("aim")
		game._calm()
	if only.is_empty() or "stick" in only:
		var q: Person = game.people[7]
		await _put(p, Vector3(-30, 0.2, 6.4), PI / 2.0)
		q.global_position = Vector3(-34, 0.15, 6.4)
		q.body.rotation.y = PI / 2.0
		p.gun.give("shotgun", 10)
		p.gun.draw("shotgun")
		Input.action_press("aim")
		p.touch.pad = true
		await _wait(0.9)
		await _shot("stick")
		Input.action_release("aim")
	if only.is_empty() or "wheel" in only:
		await _put(p, Vector3(5.4, 0.3, 84), PI)
		await _wait(0.5)
		await _shot("wheel")
	get_tree().quit()


func _put(p: Player, at: Vector3, yaw: float) -> void:
	p.global_position = at
	p.velocity = Vector3.ZERO
	p.reset_physics_interpolation()
	p.face(yaw)
	await _wait(0.5)


func _wait(secs: float) -> void:
	var t := 0.0
	while t < secs:
		await get_tree().process_frame
		t += get_process_delta_time()


func _shot(named: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/a_%s.png" % named)
	print("shot ", named)
