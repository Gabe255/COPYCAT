extends Node3D
## Photographs the block. OUT=folder godot --path game res://tests/shots.tscn
const VIEWS := {
	"street": [Vector3(-20, 1.9, -1.5), Vector3(6, 4.6, -7)], "corner": [Vector3(-3.5, 2.2, 4.5), Vector3(14, 6.5, -10)], "garage": [Vector3(9, 1.9, -2.5), Vector3(16, 2.6, 14)],
	"inside": [Vector3(26.8, 2.4, 23.6), Vector3(13, 1.4, 14)], "court": [Vector3(30, 2.6, 5), Vector3(44, 2.4, 20)], "roof": [Vector3(15.5, 19.6, -10.2), Vector3(15.6, 19.7, -23)],
	"roof2": [Vector3(9.6, 20.2, -19.8), Vector3(24, 18.6, -11)], "view": [Vector3(17, 25, -26), Vector3(6, 13, 12)], "escape": [Vector3(-3, 1.9, -22), Vector3(8, 8, -13)], "above": [Vector3(-46, 40, 46), Vector3(8, 4, -4)]}


func _ready() -> void:
	add_child(load("res://world/westbrook.tscn").instantiate())
	var cam := Camera3D.new()
	cam.fov = 62
	cam.far = 700
	add_child(cam)
	cam.make_current()
	for k: String in VIEWS:
		if OS.get_environment("ONLY") != "" and k not in OS.get_environment("ONLY").split(","):
			continue
		cam.look_at_from_position(VIEWS[k][0], VIEWS[k][1])
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/" + k + ".png")
		print("shot ", k, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()
