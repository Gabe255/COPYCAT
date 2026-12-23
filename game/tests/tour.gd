extends Node3D
## Photographs places around the city. OUT=folder ONLY=name,name
const VIEWS := {"marlow_east": [Vector3(40, 2.4, 0), Vector3(108, 5, 0)], "marlow_west": [Vector3(-40, 2.4, 1), Vector3(-88, 5, 0)], "tenth_south": [Vector3(0, 2.4, 40), Vector3(0, 9, 112)], "tenth_north": [Vector3(0, 2.4, -34), Vector3(0, 5, -70)],
	"square": [Vector3(86, 3, 10), Vector3(108, 4, -1)], "hall": [Vector3(109.5, 2.2, 5), Vector3(124, 1.6, -1)], "cat": [Vector3(130.8, 2.4, 2.6), Vector3(126, 1.0, -1)], "office": [Vector3(125, 2.2, 5), Vector3(133, 1.0, 11)], "staff": [Vector3(137, 2.4, -5), Vector3(126, 1.2, -11)],
	"canal": [Vector3(-50, 2.6, -65), Vector3(10, 4, -65)], "dock": [Vector3(-40, 3, 74), Vector3(20, 5, 84)], "pier": [Vector3(4, 2.4, 82), Vector3(-1, 5, 112)], "lot": [Vector3(52, 2.4, -28), Vector3(30, 2.0, -40)], "ring": [Vector3(79, 2.4, 50), Vector3(79, 4, -20)],
	"above": [Vector3(-60, 70, 120), Vector3(30, 0, 0)], "alley": [Vector3(110, 2.2, 16), Vector3(140, 2.0, 16)]}


func _ready() -> void:
	add_child(load("res://world/westbrook.tscn").instantiate())
	var cam := Camera3D.new()
	cam.fov = 66.0
	cam.far = 900.0
	add_child(cam)
	cam.make_current()
	var only := OS.get_environment("ONLY").split(",", false)
	for v: String in VIEWS:
		if only and v not in only:
			continue
		cam.look_at_from_position(VIEWS[v][0], VIEWS[v][1])
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/v_%s.png" % v)
	get_tree().quit()
