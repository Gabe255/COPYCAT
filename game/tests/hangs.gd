extends Node3D
## Pictures of the crew out in the city: OUT/g<n>.png. PART=1 the four places, PART=2 the phone, the shop page and a talk.


func _ready() -> void:
	seed(5)
	Game.intro = false
	get_window().size = Vector2i(1280, 720)
	var g: Game = load("res://world/game.tscn").instantiate()
	add_child(g)
	g.story.step = 99
	for i in 20:
		await get_tree().physics_frame
	g.story.on = false
	var part := OS.get_environment("PART")
	var shoot := func(n: int) -> void:
		for k in 5:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/g%s%d.png" % [OS.get_environment("OUT"), part, n])
	if part == "1":
		var n := 0
		for v: Array in [["jade", 16.0, Vector3(2.4, 0, -2.6)], ["kai", 18.0, Vector3(-1.6, 0, 3.0)], ["lex", 12.0, Vector3(-3.0, 0, 1.6)], ["lex", 17.0, Vector3(3.0, 0, 2.0)]]:
			g.life.absolute_minute = 1440 + int(v[1] * 60)
			g.friends.settle(true)
			var q: Person = g.friends.who[v[0]]
			g.player.global_position = q.global_position + v[2]
			g.player.face(atan2(v[2].x, v[2].z))
			await get_tree().create_timer(0.3).timeout
			await shoot.call(n)
			n += 1
	else:
		g.life.absolute_minute = 1440 + 17 * 60 + 30
		g.money = 900
		g.life.invite("kai")
		g.friends.settle(true)
		g.garage.keep(g.traffic.make("sports", City.at("kerb"), 0.0))
		g.menu.open("phone")
		await shoot.call(0)
		g.menu.open("car")
		await shoot.call(1)
		g.menu.open("map")
		await shoot.call(2)
		await g.menu.close()
		var q: Person = g.friends.who.kai
		g.player.global_position = q.global_position + Vector3(0.6, 0, 1.6)
		await get_tree().create_timer(0.5).timeout
		g.friends.hang("kai")
		await get_tree().create_timer(1.6).timeout
		await shoot.call(3)
	get_tree().quit()
