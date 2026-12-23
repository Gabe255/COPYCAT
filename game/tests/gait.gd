extends Node3D
## Checks feet do not skate, float or sink at any speed; with OUT set, also draws a film strip of each gait.

const SHOW := [["walk", 1.5, PI / 2], ["jog", 3.4, PI / 2], ["sprint", 6.4, PI / 2], ["sprint front", 6.4, 0.35], ["idle/air", 0.0, 0.5]]
var fails := 0


func _ready() -> void:
	var a := Avatar.new()
	if OS.get_environment("WHO") != "":
		a.who = OS.get_environment("WHO")
	add_child(a)
	await get_tree().process_frame
	a.set_process(false)
	for speed: float in [0.8, 1.5, 2.4, 3.4, 5.0, 6.4]:
		a.velocity = Vector3(0, 0, speed)
		for i in 400:
			a._process(1.0 / 120.0)
		var skate := 0.0
		var high := 0.0
		var low := 0.0
		var was := {}
		var used := 0
		for i in 240:
			a._process(1.0 / 120.0)
			for n: String in ["L", "R"]:
				var q := fposmod(a.stride_phase + (0.0 if n == "L" else 0.5), 1.0)
				var toe: Vector3 = a.skel.get_bone_global_pose(a._bone["Toe" + n]).origin * a.scale.x
				low = minf(low, toe.y - 0.03)
				if q > 0.09 and q < a._mix(Avatar.DUTY) - 0.03:
					if was.has(n):
						skate = maxf(skate, absf((toe.z - was[n]) * 120.0 + speed))
						high = maxf(high, toe.y - 0.03)
						used += 1
					was[n] = toe.z
				else:
					was.erase(n)
		var ok := skate < 0.12 * speed + 0.05 and high < 0.03 and low > -0.03 and used > 20
		print("PASS " if ok else "FAIL ", "%.1f m/s: skate %.2f m/s, planted foot %.3f m high, lowest %.3f" % [speed, skate, high, low])
		fails += 0 if ok else 1
	if OS.get_environment("OUT") != "":
		await _film(a)
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _film(a: Avatar) -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.36, 0.33, 0.42)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.62, 0.58, 0.72)
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.7, 1.0, 0.0)
	sun.light_energy = 1.4
	add_child(sun)
	var floor_ := MeshInstance3D.new()
	floor_.mesh = PlaneMesh.new()
	floor_.mesh.size = Vector2(9, 9)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.22, 0.20, 0.27)
	floor_.material_override = m
	add_child(floor_)
	var cam := Camera3D.new()
	cam.fov = 24.0
	add_child(cam)
	for r in SHOW.size():
		var s: Array = SHOW[r]
		cam.position = Vector3(sin(s[2]) * 5.0, 1.1, cos(s[2]) * 5.0)
		cam.look_at(Vector3(0, 0.93, 0))
		a.velocity = Vector3(0, 0, s[1])
		for i in 300:
			a._process(1.0 / 120.0)
		for k in 8:
			if s[1] > 0.0:
				while absf(wrapf(a.stride_phase - k / 8.0, -0.5, 0.5)) > 0.012:
					a._process(1.0 / 480.0)
			else:
				a.grounded = k < 2 or k > 5
				a.velocity = Vector3(0, [0, 0, 4.5, 1.0, -2.0, -5.0, 0, 0][k], 0 if k < 2 else 3.0)
				if k == 6:
					a.land(0.8)
				for i in (12 if k < 6 else 8):
					a._process(1.0 / 60.0)
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/g%d_%d.png" % [OS.get_environment("OUT"), r, k])
