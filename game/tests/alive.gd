extends Node3D
## Checks that faces are alive: eyes shut and open, the mouth moves only while talking, heads turn to the speaker. With OUT set, draws them.
const WHO := [["miles/miles", "_body"], ["jade/jade", "_body"], ["crew/kai", "_body"], ["crew/elena", "_body"], ["people/guy", "_3"], ["people/lady", "_3"], ["people/blazer", "_4"]]
var bad := 0


func ok(right: bool, what: String) -> void:
	if not right:
		bad += 1
		print("FAIL ", what)


func _ready() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.35, 0.30, 0.45)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.66, 0.60, 0.76)
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.5, 0.7, 0.0)
	sun.light_energy = 1.4
	add_child(sun)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 0.42 if OS.get_environment("SIZE") == "" else float(OS.get_environment("SIZE"))
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	add_child(cam)
	cam.position = Vector3(1.26, 1.68, 4.0)
	var all: Array[Avatar] = []
	for row in 4:                                  # at rest, eyes shut, talking, looking left
		for i in WHO.size():
			var a := Avatar.new()
			a.who = WHO[i][0]
			a.skin = WHO[i][1]
			a.position = Vector3(i * 0.42, 0.0, 0.0)
			add_child(a)
			a.position.y = 1.67 - 1.67 * a.scale.y
			a.set_process(false)
			all.append(a)
	for f in 40:
		for i in all.size():
			var a := all[i]
			var row := i / WHO.size()
			a._blink = 0.065 if row == 1 else 3.0
			a.chat = 1.0 if row == 2 else 0.0
			a.watch = a.head() + Vector3(4.0, 0.6, 3.0) if row == 3 else Vector3.INF
			a._glance_in = 9.0
			a._saw = Vector2.ZERO
			a._process(1.0 / 60.0)
			if row == 2 and f == 39:
				a._t = 0.147
				a._jaw = 1.0
				a._live(0.0001)
	for i in all.size():
		var row := i / WHO.size()
		var who: String = WHO[i % WHO.size()][0]
		ok((all[i]._part.eye.get_shader_parameter("lid") > 0.9) == (row == 1), who + " eyelids")
		ok((all[i]._part.body.get_shader_parameter("loose").length() > 0.004) == (row == 2), who + " mouth")
		ok((all[i]._look.x > 0.6) == (row == 3), who + " looks where told")
	if OS.get_environment("OUT") != "":
		var sheet: Image
		for row in 4:
			for i in all.size():
				all[i].visible = i / WHO.size() == row
			for i in 3:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			if not sheet:
				sheet = Image.create_empty(im.get_width(), im.get_height() * 4, false, im.get_format())
			sheet.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(0, im.get_height() * row))
		sheet.save_png(OS.get_environment("OUT"))
	print("RESULT ", "PASS" if bad == 0 else "FAIL")
	get_tree().quit(bad)
