extends Node
## Four eyes: the helicopter comes, its light finds him in the open, a roof or a new face beats it, and it goes home.

var fails := 0
var game: Game
var _n := 0


func ok(good: bool, what: String) -> void:
	print("ok " if good else "FAIL ", what)
	if not good:
		fails += 1


func wait(s: float) -> void:
	for i in int(s * 60.0):
		await get_tree().physics_frame


func snap(from := Vector3.INF, to := Vector3.ZERO) -> void:
	if not OS.get_environment("OUT"):
		return
	var c := Camera3D.new()
	if from != Vector3.INF:
		add_child(c)
		c.fov = 60.0
		c.environment = game.player.cam.environment
		c.look_at_from_position(from, to)
		c.make_current()
	RenderingServer.render_loop_enabled = true
	for i in 5:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/%d.png" % _n)
	_n += 1
	RenderingServer.render_loop_enabled = false
	game.player.cam.make_current()
	c.queue_free()


func _ready() -> void:
	seed(4)
	RenderingServer.render_loop_enabled = false
	Game.intro = false
	Game.alive = false
	City.now = OS.get_environment("CITY") if OS.get_environment("CITY") else "westbrook"
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	await wait(0.5)
	var up := game.traffic.chopper
	var p := game.player
	for q in game.people:                                           # nobody else about
		q.process_mode = Node.PROCESS_MODE_DISABLED
		q.global_position.y = -50.0
	game.traffic._next_cop = 9999.0
	game._more = 9999.0
	var pavement: Vector2 = City.at("spots")[2]
	p.global_position = Vector3(pavement.x, 0.3, pavement.y)
	await wait(0.3)
	game.accuse(p.thief.look(), p.global_position, 3)
	await wait(2.0)
	ok(not up.visible, "three eyes, no helicopter")
	game._watch = 0.0
	game.accuse(p.thief.look(), p.global_position, 4)
	await wait(0.2)
	ok(up.visible and game.heat == 4, "four eyes and it is on its way (%.0f m off)" % up.global_position.distance_to(p.global_position))
	await wait(7.0)
	ok(up.global_position.distance_to(p.global_position) < 60.0, "overhead (%.0f m)" % up.global_position.distance_to(p.global_position))
	var found := 0.0
	while not up.sees() and found < 14.0:
		await wait(0.1)
		found += 0.1
	ok(up.sees(), "the light finds him in the open")
	await wait(1.5)
	ok(up.sees() and game.cool < 0.5 and game.watched(), "and stays on him")
	await snap()
	await snap(p.global_position + Vector3(13, 2.2, 13), p.global_position + Vector3(0, 13, 0))
	await snap(up.global_position + Vector3(7, 0.6, 5), up.global_position)
	var spot := p.global_position
	p.thief.faces.append({"look": "people/guy_3", "who": "people/guy", "skin": "_3", "name": "Andre"})
	p.thief.now = 1
	await wait(3.0)
	ok(not game.known() and game.cool > 2.0, "a new face: the light wanders off him (%.1f)" % game.cool)
	p.thief.now = 0
	var lid := StaticBody3D.new()                                   # a roof over the street
	var box := CollisionShape3D.new()
	box.shape = BoxShape3D.new()
	box.shape.size = Vector3(14, 0.3, 14)
	lid.add_child(box)
	add_child(lid)
	lid.global_position = spot + Vector3(0, 4, 0)
	await wait(0.2)
	game.cool = 1.5
	await wait(2.0)
	ok(not up.sees() and game.cool > 3.0, "under a roof it has nothing (%.1f)" % game.cool)
	lid.queue_free()
	var inside := game.cool
	p.global_position = spot + Vector3(60, 0, 0)
	up.at = spot
	await wait(1.0)
	ok(not game.searched() and game.cool - inside > 1.4, "outside the search it cools faster (%.2f in a second)" % (game.cool - inside))
	await snap()
	game._calm()
	await wait(9.0)
	ok(not up.visible, "and it goes home")
	print("RESULT %d bad" % fails)
	get_tree().quit()
