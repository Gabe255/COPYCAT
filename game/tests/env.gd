extends Node3D
## Photographs the street in all six directions; art/westbrook/env.py turns that into the picture shiny things reflect.


func _ready() -> void:
	get_window().size = Vector2i(512, 512)
	add_child(load(City.at("scene")).instantiate())
	if OS.has_environment("HOUR"):                                        # env_day.png: HOUR=12
		RenderingServer.global_shader_parameter_set("probes_day", load(City.file("probes_day.png")))
		Day.light(float(OS.get_environment("HOUR")), 0.0)
	var cam := Camera3D.new()
	cam.fov = 90.0
	cam.far = 900.0
	add_child(cam)
	cam.make_current()
	cam.position = City.at("eye")
	var ways := {"px": Vector3(0, -PI / 2, 0), "nx": Vector3(0, PI / 2, 0), "py": Vector3(PI / 2, 0, 0), "ny": Vector3(-PI / 2, 0, 0), "nz": Vector3.ZERO, "pz": Vector3(0, PI, 0)}
	for k: String in ways:
		cam.rotation = ways[k]
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/env_%s.png" % k)
	get_tree().quit()
