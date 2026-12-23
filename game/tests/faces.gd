extends Node3D
## Draws the little round portraits the HUD uses (assets/faces) and, with OUT set, a picture of the things worth stealing.


func _ready() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.66, 0.60, 0.76)
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.5, 0.7, 0.0)
	sun.light_energy = 1.4
	add_child(sun)
	var cam := Camera3D.new()
	cam.fov = 16.0
	add_child(cam)
	var looks: Array = [["miles/miles", "_body"], ["jade/jade", "_body"], ["crew/elena", "_body"]]
	for i in 3:
		looks.append(["people/officer", "_%d" % i])
	for i in 14:
		looks.append_array([["people/guy", "_%d" % i], ["people/lady", "_%d" % i]])
	for i in 9:
		looks.append_array([["people/shore", "_%d" % i], ["people/sun", "_%d" % i]])
	looks.append(["people/vincent", "_0"])
	looks.append(["people/rex", "_0"])
	looks.append(["people/guy", "_14"])
	for i in range(10):
		looks.append(["people/suit", "_%d" % i])
	for i in 6:
		looks.append(["people/blazer", "_%d" % i])
	if OS.get_environment("ONLY") != "":
		looks = looks.filter(func(l: Array) -> bool: return (l[0] + l[1]).get_file() in OS.get_environment("ONLY").split(","))
	await get_tree().create_timer(0.6).timeout
	for l: Array in looks:
		var a := Avatar.new()
		a.who = l[0]
		a.skin = l[1]
		a.rotation.y = 0.28
		add_child(a)
		env.environment.background_color = Color(0.30, 0.20, 0.46) if "officer" not in l[0] else Color(0.16, 0.26, 0.46)
		for i in 3:
			await get_tree().process_frame
		var eyes: float = a.skel.global_transform.origin.y + (a.skel.get_bone_global_pose(a.skel.find_bone("Head")).origin.y + 0.09) * a.scale.y
		cam.position = Vector3(0.03, eyes + 0.02, 1.75)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGBA8)
		var n := im.get_height()
		im = im.get_region(Rect2i((im.get_width() - n) / 2, 0, n, n))
		im.resize(280, 280, Image.INTERPOLATE_LANCZOS)
		for y in 280:
			for x in 280:
				var c := im.get_pixel(x, y)
				c.a = clampf(139.5 - Vector2(x - 139.5, y - 139.5).length(), 0.0, 1.0)
				im.set_pixel(x, y, c)
		im.save_png("res://assets/faces/%s.png" % (l[0] + l[1]).get_file())
		if l[0] in ["people/vincent", "people/rex"] or l == ["people/blazer", "_4"]:                                         # and one for when he talks, framed by art/ui.py
			env.environment.background_color = Color(0.13, 0.11, 0.17)
			cam.fov = 13.0
			cam.position = Vector3(0.22, eyes - 0.02, 1.72)
			cam.look_at(Vector3(0.0, eyes - 0.035, 0.0))
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("res://../art/%s.png" % {"people/vincent": "vincent", "people/rex": "rex"}.get(l[0], "margot"))
			cam.rotation = Vector3.ZERO
			cam.fov = 16.0
		a.queue_free()
	if OS.get_environment("OUT") != "":
		env.environment.background_color = Color(0.36, 0.33, 0.42)
		var i := 0
		for m: MeshInstance3D in load("res://assets/loot/loot.glb").instantiate().find_children("*", "MeshInstance3D", true, false):
			var c: MeshInstance3D = m.duplicate()
			c.position = Vector3((["shoes", "token", "records", "tips", "boombox", "chain", "duffel"].find(str(m.name).get_slice("_", 0)) - 3) * 0.75, 0, 0)
			c.rotation.y = 0.35
			var mat := ShaderMaterial.new()
			mat.shader = load("res://player/toon.gdshader")
			mat.set_shader_parameter("tex", load("res://assets/westbrook/plain.png"))
			c.set_surface_override_material(0, mat)
			add_child(c)
		cam.position = Vector3(0, 1.5, 11.0)
		cam.fov = 17.0
		cam.look_at(Vector3(0, 0.5, 0))
		for k in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/loot.png")
	get_tree().quit()
