extends Node3D
## Pictures of everyone, for checking the sculpts: OUT=folder.


func _ready() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.36, 0.33, 0.42)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.62, 0.58, 0.72)
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.6, 0.6, 0.0)
	sun.light_energy = 1.3
	add_child(sun)
	var cam := Camera3D.new()
	cam.fov = 20.0
	add_child(cam)
	var all: Array[Avatar] = []
	var all_of := [["miles/miles", "_body"], ["people/officer", "_0"], ["people/officer", "_1"], ["people/officer", "_2"], ["people/guy", "_0"], ["people/guy", "_1"], ["people/guy", "_2"], ["people/lady", "_0"], ["people/lady", "_1"], ["people/lady", "_2"]]
	if OS.get_environment("WHO") != "":                                 # WHO=shore_0,sun_2
		all_of = Array(OS.get_environment("WHO").split(",")).map(func(w: String) -> Array: return ["people/" + w.get_slice("_", 0), "_" + w.get_slice("_", 1)])
	for k: Array in all_of:
		var a := Avatar.new()
		a.who = k[0]
		a.skin = k[1]
		a.position.x = (all.size() - 4.5) * 0.95
		a.scale = Vector3.ONE * (0.93 if "lady" in a.who or "sun" in a.who else 1.0)
		add_child(a)
		all.append(a)
	for shot: Array in [["line", Vector3(0, 0.95, 13.0), Vector3(0, 0.93, 0), 0.0, 0.0], ["back", Vector3(0, 0.95, 13.0), Vector3(0, 0.93, 0), PI, 0.0], ["cop", Vector3(-3.0, 1.62, 2.6), Vector3(-2.95, 1.55, 0), 0.35, 0.0], ["guy", Vector3(-0.0, 1.62, 2.6), Vector3(0.0, 1.55, 0), 0.35, 0.0], ["lady", Vector3(2.9, 1.55, 2.6), Vector3(2.9, 1.48, 0), 0.35, 0.0], ["run", Vector3(0, 0.95, 13.0), Vector3(0, 0.93, 0), 0.9, 5.5]]:
		cam.position = shot[1]
		cam.look_at(shot[2])
		for a in all:
			a.rotation.y = shot[3]
			a.velocity = a.global_basis.z * shot[4]
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/p_%s.png" % [OS.get_environment("OUT"), shot[0]])
	get_tree().quit()
