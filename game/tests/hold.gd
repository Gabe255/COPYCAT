extends Node3D
## Every gun aimed and carried, seen from the front and the back. OUT=file


func _ready() -> void:
	var cam := Camera3D.new()
	cam.fov = 30.0
	add_child(cam)
	cam.look_at_from_position(Vector3(0.0, 1.0, 9.6), Vector3(0, 0.62, 0))
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.25, 0.23, 0.32)
	add_child(env)
	for i in Gun.KINDS.size() * 2:
		var n := Gun.KINDS.size()
		var a := Avatar.new()
		if OS.get_environment("WHO"):
			a.who = OS.get_environment("WHO")
		a.position = Vector3((i % n - n / 2) * 1.22, 0.62 if i < n else -1.35, 0)
		a.rotation.y = 0.95 if i < n else -2.3
		add_child(a)
		a.paint("lamp_dir", Vector3(0.4, 0.7, 0.6))
		a.paint("lamp_col", Vector3(1.0, 0.9, 0.8))
		a.hold(Gun.KINDS.keys()[i % n])
		a.aiming = not OS.has_environment("CARRY") or i < n
		if OS.has_environment("ONE"):
			a.one = i % n in [0, 1, 2, 3, 6]
			a.loot = 0.0 if i % n < 1 else i % n / 6.0
	for i in 70:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT"))
	get_tree().quit()
