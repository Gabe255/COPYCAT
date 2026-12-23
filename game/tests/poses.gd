extends Node3D
## Photographs one body in each pose, side by side. OUT=file WHO=body
const WHO := ["people/suit:_0", "people/suit:_1", "people/suit:_3", "people/suit:_5", "people/blazer:_0", "people/blazer:_1", "people/blazer:_2", "people/blazer:_3", "people/suit:_4", "people/suit:_2"]          # CAST=1 shows these instead
const SHOWS := ["stand", "pistol", "shotgun", "zapper up", "strafe", "hands", "cower", "down back", "down front", "getting up"]


func _ready() -> void:
	var cam := Camera3D.new()
	cam.fov = 40.0
	add_child(cam)
	cam.look_at_from_position(Vector3(0.0, 1.5, 7.4 if OS.get_environment("CAST") else 9.4), Vector3(0, 0.85, 0))
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.25, 0.23, 0.32)
	add_child(env)
	for i in SHOWS.size():
		var a := Avatar.new()
		if OS.get_environment("CAST"):
			a.who = WHO[i].get_slice(":", 0)
			a.skin = WHO[i].get_slice(":", 1)
		if OS.get_environment("WHO"):
			a.who = OS.get_environment("WHO").get_slice(":", 0)
			a.skin = OS.get_environment("WHO").get_slice(":", 1)
		a.position = Vector3((i % 5 - 2) * 1.35, 0.0, (i / 5) * -0.0) + Vector3(0, -1.25 if i > 4 else 0.95, 0)
		a.rotation.y = -0.75 if not OS.get_environment("CAST") else 0.2
		add_child(a)
		a.paint("lamp_dir", Vector3(0.4, 0.7, 0.6))
		a.paint("lamp_col", Vector3(1.6, 1.4, 1.2))
		match SHOWS[i] if not OS.get_environment("CAST") else "":
			"pistol": a.hold("pistol"); a.aiming = true
			"shotgun": a.hold("shotgun"); a.aiming = true
			"zapper up": a.hold("zapper"); a.aiming = true; a.aim_pitch = 0.45
			"strafe": a.hold("pistol"); a.aiming = true; a.twist = 1.1; a.velocity = Vector3(1, 0, 1) * 1.6
			"hands": a.act = Avatar.HANDS
			"cower": a.act = Avatar.COWER
			"down back": a.down = true
			"down front": a.down = true; a.on_back = false
			"getting up": a.down = true
	for i in 90:
		await get_tree().process_frame
	(get_child(get_child_count() - 1) as Avatar).down = false
	await get_tree().create_timer(0.75).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT"))
	get_tree().quit()
