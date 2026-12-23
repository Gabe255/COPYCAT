extends Node3D
## Pictures of Miles standing, walking, running and jumping on the party roof. OUT = folder.

func _ready() -> void:
	Game.intro = false
	var game: Node3D = load("res://world/game.tscn").instantiate()
	add_child(game)
	var p: Player = game.player
	for i in 40:
		await get_tree().physics_frame
	p.set_physics_process(false)
	var cam := Camera3D.new()
	cam.fov = 34.0
	add_child(cam)
	cam.make_current()
	p.global_position = Vector3(12.6, p.global_position.y, -15.0)
	p.body.rotation.y = 0.0
	var at := p.global_position
	for s: Array in [["idle", 0.0, true, 0.45, 50], ["walk", 2.3, true, 1.35, 47], ["run", 6.2, true, 1.35, 49], ["jump", 5.0, false, 0.9, 30]]:
		p.body.velocity = Vector3(0.0, 2.0 if not s[2] else 0.0, s[1])
		p.body.grounded = s[2]
		for i in s[4]:
			await get_tree().process_frame
		cam.global_position = at + Vector3(sin(s[3]) * 4.0, 1.25, cos(s[3]) * 4.0)
		cam.look_at(at + Vector3(0.0, 0.98, 0.0))
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/pose_" + s[0] + ".png")
	get_tree().quit()
