extends Node3D
## What the player sees at a few spots. OUT = folder.

func _ready() -> void:
	Game.intro = false
	var game: Node3D = load("res://world/game.tscn").instantiate()
	add_child(game)
	var p: Player = game.player
	for s: Array in [["roof", Vector3(15.5, 17.5, -11.6), 0.0, 0.0], ["street", Vector3(6.0, 0.3, 2.0), -0.9, 2.3], ["corner", Vector3(3.0, 0.3, 4.5), -2.3, 6.2], ["garage", Vector3(19.0, 0.4, 12.5), 2.6, 0.0]]:
		p.global_position = s[1]
		p.velocity = Vector3.ZERO
		p.face(s[2])
		for i in 50:
			await get_tree().physics_frame
		p.set_physics_process(false)
		p.body.velocity = Vector3(-sin(s[2]), 0.0, -cos(s[2])) * s[3]
		p.body.grounded = true
		for i in 25:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/view_" + s[0] + ".png")
		p.set_physics_process(true)
	get_tree().quit()
