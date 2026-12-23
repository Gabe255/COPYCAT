extends Node3D
## Looks at single models under the real shader. OUT=file ONLY=name:turn:tilt,...


func _ready() -> void:
	get_window().size = Vector2i(760, 480)
	var all: Node3D = load("res://assets/motors/motors.glb").instantiate()
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color(0.20, 0.17, 0.28)
	add_child(world)
	var cam := Camera3D.new()
	cam.fov = 26.0
	add_child(cam)
	cam.make_current()
	var n := 0
	for w: String in OS.get_environment("ONLY").split(","):
		var b := w.split(":")
		var holder := Node3D.new()
		add_child(holder)
		var parts: Array[MeshInstance3D] = [all.find_child(b[0], true, false).duplicate()]
		if b[0] in ["sedan", "sports", "van", "police", "taxi"]:
			for x: float in {"sports": [-1.26, 1.32], "van": [-1.38, 1.40]}.get(b[0], [-1.28, 1.34]):
				for s: float in [-1.0, 1.0]:
					var t: MeshInstance3D = all.find_child("tyre", true, false).duplicate()
					t.position = Vector3(x, 0.35, 0.80 * s)
					t.rotation.y = PI if s > 0.0 else 0.0
					parts.append(t)
		for p in parts:
			var m := ShaderMaterial.new()
			m.shader = load("res://player/shiny.gdshader")
			m.set_shader_parameter("env", load("res://assets/westbrook/env.png"))
			m.set_shader_parameter("coat", [Color(0.32, 0.10, 0.60), Color(0.06, 0.42, 0.46), Color(0.70, 0.12, 0.14)][n % 3])
			m.set_shader_parameter("seams", {"sports": Vector4(0.62, -0.62, 0.92, -1.42), "van": Vector4(1.10, 0.02, 1.48, 9.0)}.get(b[0], Vector4(0.66, -0.36, 0.98, -1.42)) if b[0] in ["sedan", "sports", "van", "police", "taxi"] else Vector4(9, 9, 9, 9))
			if b[0] in ["police", "taxi"] and p == parts[0]:
				m.set_shader_parameter("decal", load("res://assets/motors/%s_doors.png" % b[0]))
			m.set_shader_parameter("lamp_dir", Vector3(-0.4, 0.8, 0.5).normalized())
			m.set_shader_parameter("lamp_col", Vector3(1.1, 0.85, 0.65))
			p.set_surface_override_material(0, m)
			holder.add_child(p)
		var box := parts[0].get_aabb()
		var a := deg_to_rad(float(b[1]) if b.size() > 1 else 35.0)
		var e := deg_to_rad(float(b[2]) if b.size() > 2 else 12.0)
		var mid := box.get_center()
		cam.look_at_from_position(mid + Vector3(cos(e) * sin(a), sin(e), cos(e) * cos(a)) * box.size.length() * 1.75, mid)
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/%02d.png" % n)
		n += 1
		holder.free()
	get_tree().quit()
