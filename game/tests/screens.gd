extends Node
## Pictures of the things only a hand on the controls ever opens: the wheel, the scope, confetti, Dre's pages. TOUCH=1 for thumbs.

var game: Game
var _n := 0


func wait(s: float) -> void:
	for i in int(s * 60.0):
		await get_tree().physics_frame


func snap() -> void:
	RenderingServer.render_loop_enabled = true
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/%d.png" % _n)
	_n += 1
	RenderingServer.render_loop_enabled = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	seed(4)
	RenderingServer.render_loop_enabled = false
	Game.intro = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	await wait(0.5)
	game.money = 5200
	var p := game.player
	if OS.get_environment("TOUCH"):
		p.touch.active = true
	for k: String in Gun.KINDS:
		p.gun.give(k, 12)
	var s: Vector2 = City.at("spots")[3]
	p.global_position = Vector3(s.x, 0.3, s.y)
	p.face(PI * 0.5)
	await wait(1.0)
	Input.action_press("swap")
	await wait(0.5)
	p.gun.pick = Vector2(0.7, 0.4)
	await get_tree().process_frame
	await snap()
	Input.action_release("swap")
	await wait(0.3)
	p.gun.draw("scope")
	Input.action_press("aim")
	await wait(1.0)
	await snap()
	Input.action_release("aim")
	p.gun.draw("popper")
	p.pitch = -0.32
	await wait(0.6)
	Input.action_press("aim")
	await wait(0.5)
	Input.action_press("fire")
	await wait(0.1)
	Input.action_release("fire")
	await wait(0.5)
	await snap()
	Input.action_release("aim")
	await wait(0.4)
	if OS.get_environment("TOUCH"):                                  # sneaking, with a coin to toss
		Input.action_press("sneak")
		await wait(0.2)
		Input.action_release("sneak")
		await wait(0.6)
		await snap()
	for page: String in ["shop", "guns", "ammo", "pause"]:
		game.menu.open(page)
		for i in 40:
			await get_tree().process_frame
		await snap()
		get_tree().paused = false
		game.menu.page = ""
	print("RESULT ok")
	get_tree().quit()
