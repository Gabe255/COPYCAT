extends Node3D
## Pictures of a city from "x,y,z>x,y,z" pairs in AT. CITY picks which one; PEOPLE=1 puts the game in it.


func _ready() -> void:
	seed(4)
	get_window().size = Vector2i(1280, 720)
	add_child(load(City.at("scene")).instantiate())
	var cam := Camera3D.new()
	cam.fov = 62.0
	cam.far = 900.0
	add_child(cam)
	cam.make_current()
	var i := 0
	for t: String in OS.get_environment("AT").split(" ", false):
		var ends := t.split(">")
		var p: Array = Array(ends[0].split(",")).map(func(q: String) -> float: return float(q))
		var q: Array = Array(ends[1].split(",")).map(func(w: String) -> float: return float(w))
		cam.look_at_from_position(Vector3(p[0], p[1], p[2]), Vector3(q[0], q[1], q[2]))
		for k in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/a_%s%02d.png" % [OS.get_environment("OUT"), OS.get_environment("TAG"), i])
		i += 1
	get_tree().quit()
