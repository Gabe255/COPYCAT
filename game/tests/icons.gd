extends SceneTree
## Side-on pictures of the guns for the screen. OUT=folder


func _initialize() -> void:
	for kind: String in ["pistol", "shotgun", "zapper"]:
		var v := SubViewport.new()
		v.size = Vector2i(384, 256)
		v.transparent_bg = true
		v.own_world_3d = true
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(v)
		var m := Motor.piece(kind)
		Motor.paint(m, "lamp_dir", Vector3(0.3, 0.8, 0.6))
		Motor.paint(m, "lamp_col", Vector3(3.4, 3.2, 3.6))
		Motor.paint(m, "polish", 1.0)
		v.add_child(m)
		var cam := Camera3D.new()
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		var box := m.get_aabb()
		cam.size = maxf(box.size.x / 1.5, box.size.y) * 1.12
		v.add_child(cam)
		cam.look_at_from_position(box.get_center() + Vector3(0, 0, 3), box.get_center())
		cam.make_current()
		for i in 4:
			await process_frame
		var img := v.get_texture().get_image()
		img.resize(192, 128, Image.INTERPOLATE_LANCZOS)
		img.save_png(OS.get_environment("OUT") + "/gun_%s.png" % kind)
	quit()
