extends Node3D
## Pictures of the theft loop as the player sees it. OUT = folder, TOUCH=1 shows the touch buttons.


func _ready() -> void:
	seed(4)
	Game.intro = OS.get_environment("FILM") == "1"
	Game.alive = false
	var game: Game = load("res://world/game.tscn").instantiate()
	add_child(game)
	var p := game.player
	p.touch.active = OS.get_environment("TOUCH") == "1"
	if Game.intro:                                         # FILM=1: only the opening
		for t: Array in [[1.1, "film1"], [0.9, "film2"], [0.7, "film3"], [1.1, "film4"], [1.4, "film5"], [2.0, "film6"]]:
			await _wait(t[0])
			await _shot(t[1])
		get_tree().quit()
		return
	await _wait(1.6)
	await _shot("party")
	await _put(p, Vector3(15.4, 17.5, -16.6), 0.4)
	await _wait(1.2)
	await _shot("dance")
	await _put(p, Vector3(20.2, 17.5, -13.6), -1.3)
	await _shot("bar")
	await _put(p, Vector3(11.6, 17.5, -16.0), 1.0)
	await _shot("chat")
	var keeper: Person = game.people[0]
	var cop: Person = game.people.filter(func(q: Person) -> bool: return q.cop)[0]
	await _put(p, Vector3(31.0, 0.2, -6.9), 0.5)
	keeper._looks = 1
	keeper._glance = 60.0
	game.people[7].global_position = Vector3(28.5, 0.15, -6.0)
	Input.action_press("act")
	await _wait(0.75)
	await _shot("lift")
	Input.action_release("act")
	game.accuse(p.thief.look(), p.global_position)
	await _put(p, Vector3(20.0, 0.2, -2.0), -1.2)
	cop.global_position = Vector3(26.5, 0.1, -4.0)
	cop._chase(p)
	p._yaw_to = -2.0
	Input.action_press("forward")
	Input.action_press("run")
	await _wait(0.8)
	await _shot("chase")
	Input.action_release("forward")
	Input.action_release("run")
	cop.global_position = Vector3(60, 0.1, 0)
	var mark: Person = game.people[8]
	mark.post = Vector3(-28.0, 0.15, 6.4)
	mark.global_position = mark.post
	await _put(p, Vector3(-28.9, 0.2, 7.2), -0.9)
	await _shot("touch")
	Input.action_press("copy")
	await _wait(0.30)
	await _shot("shift")
	Input.action_release("copy")
	await _wait(0.35)
	await _shot("card")
	await _wait(1.3)
	await _shot("after")
	p.thief.bag.append({"name": "x", "worth": 140})
	await _put(p, Vector3(22.6, 0.2, 18.4), 0.3)
	await _shot("garage")
	p.sneaking = true
	await _put(p, Vector3(-17.5, 0.2, 6.7), 2.6)
	await _shot("sneak")
	p.sneaking = true
	await _put(p, Vector3(-24.0, 0.2, 5.6), -PI / 2.0)
	p._yaw_to = 0.0
	p.yaw = 0.0
	Input.action_press("right", 1.0)
	await _wait(0.7)
	await _shot("creep")
	Input.action_release("right")
	p.sneaking = false
	p.thief.bag.append({"name": "x", "worth": 140})
	game.caught(cop)
	await _wait(0.7)
	await _shot("caught")
	get_tree().quit()


func _put(p: Player, at: Vector3, yaw: float) -> void:
	p.global_position = at
	p.velocity = Vector3.ZERO
	p.reset_physics_interpolation()
	p.face(yaw)
	await _wait(0.5)


func _wait(secs: float) -> void:
	RenderingServer.render_loop_enabled = false            # only the frames we photograph get drawn
	for i in int(secs * 60.0):
		await get_tree().physics_frame
	RenderingServer.render_loop_enabled = true


func _shot(named: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/s_" + named + ".png")
