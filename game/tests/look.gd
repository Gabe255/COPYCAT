extends Node3D
## Pictures of the title, the menus and the story's own camera shots. OUT = folder, ONLY=title,menus,scenes,roof


func _ready() -> void:
	seed(4)
	var only := OS.get_environment("ONLY")
	Game.intro = only == "title"
	Game.alive = false
	var game: Game = load("res://world/game.tscn").instantiate()
	add_child(game)
	var p := game.player
	p.touch.active = OS.get_environment("TOUCH") == "1"
	await _wait(1.2)
	match only:
		"title":
			await _shot("title")
			game.menu.open("settings", "title")
			await _wait(0.5)
			await _shot("title2")
		"menus":
			game.money = 1240
			game.side.open()
			p.gun.give("pistol", 30)
			p.global_position = Vector3(23, 0.2, 13)
			p.face(-1.2)
			game.talk("jade")
			await _wait(1.4)
			await _shot("m_talk")
			for n: String in ["pause", "shop", "settings", "map"]:
				game.menu.open(n)
				await _wait(0.6)
				await _shot("m_" + n)
		"crew":
			for q: Person in [game.story.jade, game.story.dre, game.story.kai]:
				game.story.face(q, 0.5)
				await _wait(0.4)
				await _shot("c_" + q.face_name)
			game.story.shot(Vector3(12.0, 2.6, 23.5), Vector3(22.5, 1.0, 14.5), Vector3.ZERO, 60.0)
			await _wait(0.4)
			await _shot("c_all")
		"views", "views2", "views3", "views4", "views5", "views6":
			var at := [[Vector3(-14, 1.7, 6.5), Vector3(14, 3.5, -8)], [Vector3(-66, 1.7, 7), Vector3(-88, 6, -4)], [Vector3(38, 1.7, -28), Vector3(30, 2.5, -40)], [Vector3(6, 1.7, 40), Vector3(-10, 5, 62)],
				[Vector3(88, 1.7, 12), Vector3(110, 5, -2)], [Vector3(110.5, 1.7, 9), Vector3(121, 2.2, -8)], [Vector3(75, 1.7, -58), Vector3(40, 5, -70)], [Vector3(24.5, 1.8, 11), Vector3(12, 1.6, 23)],
				[Vector3(-7, 2.2, 22), Vector3(12, 3.6, 15)], [Vector3(4, 1.8, -20), Vector3(-6, 5.5, -44)], [Vector3(18, 2.2, 21), Vector3(28, 2.4, 14.5)], [Vector3(15.5, 2.0, 18.5), Vector3(8, 1.8, 22.6)],
				[Vector3(38, 2.0, -3), Vector3(52, 4.5, -12)], [Vector3(-26, 1.8, -5), Vector3(-15, 2.4, -10)], [Vector3(109.5, 1.9, -1.5), Vector3(120, 3.2, 3.5)], [Vector3(0, 60, 1), Vector3(0, 0, 0)],
				[Vector3(-6, 1.9, 84), Vector3(2, 4, 112)], [Vector3(-40, 1.8, 71.5), Vector3(-10, 5, 84)], [Vector3(-32, 1.8, 33), Vector3(-48, 3.5, 46)], [Vector3(141, 1.8, -13), Vector3(147, 2.2, 6)],
				[Vector3(40, 1.7, 33), Vector3(52, 3, 45)], [Vector3(-74, 1.8, 20), Vector3(-80, 4, 60)], [Vector3(21.5, 19.2, -10.5), Vector3(12, 18.5, -21)], [Vector3(38, 1.8, 8), Vector3(44, 2.4, 22)]]
			game.hud.visible = false
			for i in 4:
				var v: Array = at[i + ["views", "views2", "views3", "views4", "views5", "views6"].find(only) * 4]
				game.story.shot(v[0], v[1], Vector3.ZERO, 62.0)
				p.global_position = v[0] + Vector3(0, -1.5, 0) + (v[0] - v[1]).normalized() * Vector3(4, 0, 4)
				await _wait(0.8)
				await _shot("v%s%d" % [only.trim_prefix("views"), i])
		"scenes":
			game.story.step = 2
			game.story.face(game.story.jade, 0.5)
			game.story.say(["jade"])
			await _wait(1.8)
			await _shot("s_jade")
			game.hud.hush()
			game.hud._queue.clear()
			game.story.face(game.story.dre, -0.4)
			game.story.say(["dock"])
			await _wait(1.8)
			await _shot("s_dre")
			game.hud.hush()
			game.hud._queue.clear()
			game.story.cut()
			p.global_position = Vector3(22.0, 17.5, -20.6)
			var guest: Person = game.story._stranger(Vector3(23.6, 17.4, -21.4))
			await _wait(0.3)
			game.story._meet(guest, ["accident", "who"])
			await _wait(1.6)
			await _shot("s_guest1")
			while game.hud._who != "miles":
				await get_tree().process_frame
			await _wait(0.8)
			await _shot("s_guest2")
			game.story.cut()
			game.hud.title("Seeing Double", "the Lantern House, by invitation only", Hud.CREW.dre[1])
			await _wait(0.8)
			await _shot("s_title")
		"play":                                                       # CITY=miami: from behind his back, doing things
			game.story.step = 99
			game.side.open()
			game.money = 1240
			p.gun.give("pistol", 30)
			var walk := func(at: Vector3, yaw: float, secs: float) -> void:
				p.global_position = at
				p.yaw = yaw
				p.pitch = -0.06
				p.body.rotation.y = yaw + PI
				Input.action_press("forward")
				await _wait(secs)
				Input.action_release("forward")
			await walk.call(Vector3(67.5, 0.3, 30), 0.0, 1.4)
			await _shot("p_strip")
			await walk.call(Vector3(82, 0.3, 14), -1.2, 1.4)
			await _shot("p_beach")
			await walk.call(Vector3(-74, 0.5, 14), 0.35, 1.2)
			await _shot("p_marina")
			await walk.call(Vector3(-30, 0.3, -8), 0.0, 1.4)
			await _shot("p_lane")
			var c := game.traffic.make("sports", Vector3(62, 0.0, 40), PI / 2.0)
			p.get_in(c)
			Input.action_press("forward")
			await _wait(1.9)
			await _shot("p_drive")
			game.accuse(p.thief.look(), p.global_position, 4)
			await _wait(1.2)
			await _shot("p_chase")
			Input.action_release("forward")
			p.get_out()
			game._calm()
			p.global_position = Vector3(53.0, 0.3, 8.0)
			game.accuse(p.thief.look(), p.global_position, 3)
			p.gun.draw("pistol")
			p.yaw = -0.4
			await _wait(2.2)
			Input.action_press("aim")
			await _wait(0.6)
			Input.action_press("fire")
			await _wait(0.1)
			await _shot("p_fight")
			Input.action_release("fire")
			Input.action_release("aim")
			game._calm()
			p.gun.draw("")
			p.global_position = Vector3(-90, 4.7, 8)
			p.yaw = 0.0
			await _wait(1.0)
			await _shot("p_yacht")
		"roof":
			game.story.begin(5)
			game.story.fell = false
			p.global_position = Story.JOBS[5][3]
			await _wait(0.6)
			await _shot("r_card")
			await _skip(game)
			p.global_position = Vector3(0, 0.4, 101)
			await _wait(1.5)
			await _shot("r_wheel")
			await _skip(game)
			await _wait(0.9)
			await _shot("r_chase")
			var ride: Car = game.traffic.cars.filter(func(c: Car) -> bool: return c.tag == "job")[0]
			p.get_in(ride)
			await _wait(0.4)
			game._calm()
			await _wait(0.4)
			p.get_out()
			p.global_position = Vector3(17, 17.6, -14)
			for n: String in ["knew", "how", "good_week", "photo"]:
				get_viewport().disable_3d = true
				while Lines.ALL[n][0] != game.hud._who or not game.scene:
					await get_tree().process_frame
				await _wait(0.7)
				await _shot("r_" + n)
				game.hud.skip = true
			await _wait(2.6)
			await _shot("r_photo2")
	get_tree().quit()


func _skip(game: Game) -> void:
	get_viewport().disable_3d = true
	while game.scene:
		game.hud.skip = true
		await get_tree().process_frame


func _wait(secs: float) -> void:
	var t := 0.0
	get_viewport().disable_3d = true                               # only the frames that get kept are worth drawing
	while t < secs:
		await get_tree().process_frame
		t += get_process_delta_time() / Engine.time_scale
	get_viewport().disable_3d = false
	await get_tree().process_frame


func _shot(named: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/a_%s.png" % named)
	print("shot ", named)
