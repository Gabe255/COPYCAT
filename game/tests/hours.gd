extends Node3D
## The same places at different times: AT is "hour,weather,x,y,z>x,y,z" with spaces between, and saves OUT/h<n>.png. The people are there too.


func _ready() -> void:
	seed(4)
	Game.intro = false
	get_window().size = Vector2i(1280, 720)
	var game: Game = load("res://world/game.tscn").instantiate()
	add_child(game)
	game.hud.get_parent().visible = OS.get_environment("HUD") != ""
	game.story.step = 99
	game.side._open = true
	var cam := Camera3D.new()
	cam.fov = 62.0
	cam.far = 900.0
	add_child(cam)
	var i := 0
	for t: String in OS.get_environment("AT").split(" ", false):
		var n := Array(t.replace(">", ",").split(","))
		game.life.absolute_minute = roundi(float(n[0]) * 60.0)
		game.life.set_weather(n[1])
		Fx.wet = Day.DRY[n[1]]
		game.day._cloud = float(n[1] != "clear")
		var p := n.slice(2).map(func(q: String) -> float: return float(q))
		cam.make_current()
		cam.look_at_from_position(Vector3(p[0], p[1], p[2]), Vector3(p[3], p[4], p[5]))
		game.player.global_position = Vector3(p[0], p[1], p[2]) + (Vector3(p[3], p[4], p[5]) - Vector3(p[0], p[1], p[2])).normalized() * 5.0 if n.size() > 8 else game.player.global_position
		for k in 12:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/h%s%d.png" % [OS.get_environment("OUT"), OS.get_environment("TAG"), i])
		i += 1
	get_tree().quit()
