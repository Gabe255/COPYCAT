extends Node3D
## Pictures of every kind of room he can walk into. OUT=folder ONLY=corner,gems,flat

const VIEWS := {"corner": [["", 0], [Vector3(3.9, 2.5, -0.9), Vector3(-1.2, 1.0, -4.6)], [Vector3(-1.6, 1.7, -4.4), Vector3(-4.2, 1.1, -1.2)], [Vector3(-1.6, 1.9, -6.1), Vector3(-4.0, 0.7, -8.2)]],
	"gems": [["", 0], [Vector3(4.2, 2.7, -1.0), Vector3(-0.8, 1.0, -6.0)], [Vector3(-2.0, 1.6, -3.2), Vector3(0.6, 1.0, -5.4)], [Vector3(1.0, 1.9, -8.0), Vector3(2.4, 0.9, -10.2)]],
	"flat": [["", 0], [Vector3(4.2, 2.3, -0.9), Vector3(-1.8, 0.7, -4.4)], [Vector3(0.6, 1.8, -4.0), Vector3(-3.6, 0.6, -1.6)], [Vector3(-0.8, 1.8, -5.6), Vector3(-3.6, 0.6, -8.0)]]}


func _ready() -> void:
	seed(4)
	RenderingServer.render_loop_enabled = false
	Game.intro = false
	Game.alive = false
	if OS.get_environment("CITY"):
		City.now = OS.get_environment("CITY")
	var game: Game = load("res://world/game.tscn").instantiate()
	add_child(game)
	for i in 30:
		await get_tree().physics_frame
	var only := OS.get_environment("ONLY").split(",", false)
	if only and only[0] in ["windows", "fronts"]:                  # how they look from the street
		City.now = City.now
		var n := 0
		for d: Array in City.at("doors"):
			if d[1] != ("flat" if only[0] == "windows" else "gems"):
				continue
			var c := Camera3D.new()
			add_child(c)
			c.fov = 60.0
			var out := Vector3(sin(d[4]), 0, cos(d[4]))
			c.look_at_from_position(d[3] + out * (3.6 if only[0] == "windows" else 7.0) + out.cross(Vector3.UP) * 1.6 + Vector3(0, 1.7, 0), d[3] + Vector3(0, 1.3 if only[0] == "windows" else 1.8, 0))
			c.make_current()
			game.player.global_position = d[3] + out * 0.9
			game.player.face(d[4] + PI)
			game.hud.visible = false
			RenderingServer.render_loop_enabled = true
			for i in 8:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/%s%d.png" % [City.now, n])
			RenderingServer.render_loop_enabled = false
			n += 1
		print("RESULT ok")
		get_tree().quit()
		return
	for kind: String in VIEWS:
		if only and kind not in only:
			continue
		var d: Array = City.at("doors").filter(func(x: Array) -> bool: return x[1] == kind)[0] if kind != "flat" else ["x", "flat", "the flat", Vector3(0, 0, 0), 0.0]
		await game.doors.go_in(d)
		for i in 60 * 5:
			await get_tree().physics_frame
		var n := 0
		for v: Array in VIEWS[kind]:
			var c := Camera3D.new()
			add_child(c)
			c.fov = 62.0
			c.environment = game.player.cam.environment
			if v[0] is Vector3:
				c.look_at_from_position(Inside.AT + v[0], Inside.AT + v[1])
				c.make_current()
			RenderingServer.render_loop_enabled = true
			for i in 4:
				await get_tree().process_frame
			for q in game.people:
				for i in 60:
					q.body._process(1.0 / 60.0)
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/%s%d.png" % [kind, n])
			RenderingServer.render_loop_enabled = false
			game.player.cam.make_current()
			c.queue_free()
			n += 1
		await game.doors.leave()
	print("RESULT ok")
	get_tree().quit()
