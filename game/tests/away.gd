extends Node
## Miami the way a player gets there: a real save, the airport cab, the real scene changes, and what there is to do on the other side.

var fails := 0
var game: Game


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	seed(4)
	if get_parent() == get_tree().root and get_tree().current_scene == self:         # step aside: the game has to be the scene that reloads
		var twin := Node.new()
		twin.set_script(get_script())
		get_tree().root.add_child.call_deferred(twin)
		return
	for f: String in [Save.AT, Save.PREFS]:
		if FileAccess.file_exists(f):
			DirAccess.rename_absolute(f, f + ".mine")
	Save._write(Save.AT, {"city": "westbrook", "money": 3000, "step": 7, "own": {"vest": true}, "spare": {"pistol": 24}, "clip": {"pistol": 6}, "side": {}, "said": []})
	Game.alive = true
	get_tree().change_scene_to_file("res://world/game.tscn")
	await _landed()
	await _press("ui_accept")
	await _wait(1.5)
	_ok(City.now == "westbrook" and "airport cab" in game.hud.goal, "Westbrook, and told where to go: %s" % game.hud.goal)
	game.player.thief.faces.append({"look": "people/guy_3", "who": "people/guy", "skin": "_3", "name": "Andre"})
	await _put(City.at("airport"))
	await _hold("act", 1.0)
	_ok(game.scene, "in the cab")
	await get_tree().process_frame
	var old := game
	while is_instance_valid(old):
		await get_tree().process_frame
	await _landed()
	await _wait(1.5)
	_ok(City.now == "miami" and not game.title and game.film <= 0.0, "straight out of the airport, no title")
	_ok(game.money == 3000 and game.own.has("vest") and game.player.gun.spare.has("pistol") and game.player.thief.faces.size() == 2, "with everything he had ($%d, %d faces)" % [game.money, game.player.thief.faces.size()])
	_ok("Dre has a job" in game.hud.goal and game.player.global_position.distance_to(City.at("home")) < 3.0, "at the motel: %s" % game.hud.goal)
	_ok(game.house is Mirage and game.people.size() > 40, "%d people about" % game.people.size())
	var cops := game.people.filter(func(q: Person) -> bool: return q.cop).size()
	_ok(cops >= 3, "%d of them police" % cops)
	# something to take
	var jar: Variant = game.loot[0]
	await _put(jar.node.global_position + Vector3(-1.1, 0.1, 0))
	await _hold("act", 1.4)
	_ok(game.player.thief.bag.size() == 1, "the first thing on the list")
	game._calm()
	await _put(City.at("drop") + Vector3(-1.0, 0, 0.3))
	await _hold("act", 1.2)
	await _wait(1.5)
	_ok(game.player.thief.bag.is_empty() and game.money > 3000, "Dre buys it ($%d)" % game.money)
	# a sticker
	var at: Vector3 = City.at("stickers")[1]
	await _put(at + Vector3(0.6, -0.9, 0.6))
	await _hold("act", 0.7)
	_ok(game.side.found.size() == 1, "a sticker")
	# somebody minds
	await _put(Vector3(7, 0.2, 7))
	game.accuse(game.player.thief.look(), game.player.global_position, 3)
	var near := 999.0
	var t := 0.0
	while t < 25.0 and near > 14.0:
		t += await _wait(0.25)
		for q in game.people:
			if q.law() and q.mood == Person.CHASE:
				near = minf(near, q.global_position.distance_to(game.player.global_position))
	_ok(near <= 14.0, "police on him after %.0f s, %.0f m off" % [t, near])
	game._calm()
	# Jade's lap, one gate at a time
	var c := game.traffic.make("sports", City.at("start"), 0.0)
	c.fine = func() -> bool: return true
	await _wait(0.4)
	await _put(c.door(1.0) + Vector3(0, 0.2, 0))
	await _hold("act", 0.8)
	_ok(game.player.car == c, "in a car")
	await _wait(0.4)
	await _hold("act", 0.6)
	_ok(game.side.gate == 0, "the race is on")
	await _wait(3.4)
	while game.side.gate >= 0 and game.side.gate < City.at("gates").size():
		c.global_position = City.at("gates")[game.side.gate] + Vector3(0, 0.2, 0)
		c.velocity = Vector3.ZERO
		await _wait(0.15)
	_ok(game.side.wins == 1, "and won")
	game.player.get_out()
	await _wait(0.5)
	# stop, and come back to the same place
	var had := game.money
	old = game
	game.menu.open("pause")
	game.menu._quit()
	while is_instance_valid(old):
		await get_tree().process_frame
	await _landed()
	_ok(game.title and City.now == "westbrook", "back at the title, on the first roof")
	old = game
	await _press("ui_accept")
	while is_instance_valid(old):
		await get_tree().process_frame
	await _landed()
	await _wait(1.0)
	_ok(City.now == "miami" and game.money == had and game.side.found.size() == 1 and game.side.wins == 1 and not game.title, "Continue is Miami again ($%d, %d sticker, %d win)" % [game.money, game.side.found.size(), game.side.wins])
	for f: String in [Save.AT, Save.PREFS]:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)
		if FileAccess.file_exists(f + ".mine"):
			DirAccess.rename_absolute(f + ".mine", f)
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _landed() -> void:
	while not get_tree().current_scene is Game or not get_tree().current_scene.is_node_ready():
		await get_tree().process_frame
	game = get_tree().current_scene
	await _wait(0.5)


func _put(at: Vector3) -> void:
	game.player.global_position = at
	game.player.velocity = Vector3.ZERO
	game.player.reset_physics_interpolation()
	await _wait(0.3)


func _hold(a: String, secs: float) -> void:
	Input.action_press(a)
	await _wait(secs)
	Input.action_release(a)
	await _wait(0.1)


func _wait(secs: float) -> float:
	for i in int(secs * 60.0):
		await get_tree().physics_frame
	return secs


func _press(a: String) -> void:
	OS.delay_msec(130)
	for down: bool in [true, false]:
		var e := InputEventAction.new()
		e.action = a
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(0.05)


func _ok(ok: bool, what: String) -> void:
	print("PASS " if ok else "FAIL ", what)
	fails += 0 if ok else 1
