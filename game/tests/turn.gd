extends Node3D
## One character alone in plain light: WHO = body under assets/ (Miles if empty), OUT = folder, VIEWS = "angle,height,distance,look_height[,fov];..."

func _ready() -> void:
	var a := Avatar.new()
	if OS.get_environment("WHO") != "":
		a.who = OS.get_environment("WHO")
	a.skin = OS.get_environment("SKIN") if OS.get_environment("SKIN") else a.skin
	a.young = OS.get_environment("YOUNG") != ""
	add_child(a)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.36, 0.33, 0.42)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.62, 0.58, 0.72)
	env.environment.ambient_light_energy = 0.6
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.6, 0.6, 0.0)
	sun.light_energy = 1.5
	add_child(sun)
	var cam := Camera3D.new()
	cam.fov = 28.0
	add_child(cam)
	if OS.get_environment("REST") != "":
		await get_tree().process_frame
		a.set_process(false)
		a.skel.reset_bone_poses()
	a.mood = OS.get_environment("MOOD").to_int()
	a.feels = 99.0
	for i in 12 if a.mood == 0 else 50:
		await get_tree().process_frame
	var n := 0
	for v: String in OS.get_environment("VIEWS").split(";"):
		var q := v.split_floats(",")
		var at := Vector3(0.0, q[3], 0.0)
		cam.position = at + Vector3(sin(q[0]) * q[2], q[1], cos(q[0]) * q[2])
		cam.look_at(at)
		cam.fov = q[4] if q.size() > 4 else 28.0
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/turn%d.png" % [OS.get_environment("OUT"), n])
		n += 1
	get_tree().quit()
