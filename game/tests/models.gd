extends Node3D
## Do the people belong in the place? Miles, a passer-by, an officer and somebody in a suit, in the street of CITY. OUT = folder.


func _ready() -> void:
	seed(4)
	Game.intro = false
	Game.alive = false
	get_window().size = Vector2i(1280, 720)
	if OS.get_environment("BIG") != "":
		get_viewport().scaling_3d_scale = 2.0
	var game: Game = load("res://world/game.tscn").instantiate()
	add_child(game)
	game.hud.visible = false
	game.player.touch.visible = false
	game.story.step = 99
	game.scene = true
	var spot: Vector3 = {"westbrook": Vector3(24.0, 0.15, -6.6), "miami": Vector3(53.4, 0.15, 4.0), "losangeles": Vector3(24.0, 0.15, 7.4)}[City.now]
	var p := game.player
	p.global_position = spot
	p.body.rotation.y = 0.35 if City.now == "westbrook" else 1.2 if City.now == "miami" else PI - 0.35
	var ahead := p.body.global_basis.z.normalized()
	var side := Vector3(ahead.z, 0, -ahead.x)
	var cast: Array = [["people/lady", 3], ["people/officer", 0], ["people/guy", 2], ["people/suit", 2]]
	for i in 4:
		var q := game._person(cast[i][0], cast[i][1], "Somebody")
		q.guest = true
		q.crew = true
		q.post = spot + side * [-1.0, 1.0, -2.1, 2.1][i] - ahead * [0.2, 0.3, 0.9, 1.0][i]
		q.position = q.post
		q.facing = p.body.rotation.y + [0.25, -0.25, 0.4, -0.35][i]
		add_child(q)
		q.body.manner = [1, 3, 2, 4][i]
		q.body._t = 4.0 + i * 3.1
	var cam := Camera3D.new()
	cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(cam)
	cam.make_current()
	for i in 16:
		await get_tree().physics_frame
	var views := [[spot - ahead * 3.1 + side * 0.5 + Vector3(0, 1.75, 0), spot + ahead * 6.0 + Vector3(0, 1.1, 0), 62.0], [spot + ahead * 4.4 + side * 0.6 + Vector3(0, 1.45, 0), spot + Vector3(0, 0.98, 0), 50.0],
		[spot + ahead * 1.35 + side * 0.35 + Vector3(0, 1.62, 0), spot + Vector3(0, 1.56, 0), 34.0], [spot + ahead * 1.5 - side * 1.6 + Vector3(0, 1.55, 0), spot - side * 1.0 + Vector3(0, 1.45, 0), 34.0]]
	for i in views.size():
		cam.fov = views[i][2]
		cam.look_at_from_position(views[i][0], views[i][1])
		for k in 5:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s%d.png" % [OS.get_environment("OUT"), City.now, i])
	get_tree().quit()
