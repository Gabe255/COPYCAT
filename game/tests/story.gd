extends Node3D
## Act One from the first line to the credits, doing each thing a player would do, without the walking in between.
## FROM=n starts at that job, TO=n stops after it.

var game: Game
var p: Player
var fails := 0
var _busy := false


func _ready() -> void:
	seed(4)
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	await _wait(0.5)
	var from := int(OS.get_environment("FROM"))
	var last := int(OS.get_environment("TO")) if OS.get_environment("TO") else 5
	if from > 1:
		p.gun.give("pistol", 30)
		await _put(Vector3(15, 0.2, 5))
	game.story.begin(from)
	for n in range(from, last + 1):
		await call("_play%d" % n)
		var t := 0.0
		while game.story.step == n and t < 12.0:
			t += await _tick()
		_ok(game.story.step == n + 1 or n == 5 and game.story.step == 99, "job %d done: %s ($%d)" % [n, Story.JOBS[n][0], game.money])
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _play0() -> void:
	var q: Person = game.party.guests[8]
	await _put(q.global_position + Vector3(0.7, 0.1, 0.4))
	await _tap("copy")
	await _goal("chain")
	var chain: Vector3 = game.loot[5].node.global_position
	await _put(chain + Vector3(0.0, 0.1, 1.0))
	await _hold("act", 1.2)
	await _goal("silver")
	await _wait(0.3)
	await _put(game.hud.mark + Vector3(-1.5, 0.1, 0.5))
	await _goal("garage")
	_ok(game.people.all(func(x: Person) -> bool: return x.face_name != "???"), "the man in silver is gone")
	await _put(Vector3(20, 0.2, 13))


func _play1() -> void:
	await _goal("Steal")
	p.thief.bag.append({"name": "x", "worth": 520})
	await _put(Game.DROP + Vector3(-1.3, 0, 0))
	await _hold("act", 0.9)
	await _wait(2.0)
	_ok(p.gun.spare.has("pistol") and game.money == 100, "rent paid, gun in hand")


func _play2() -> void:
	await _offered()
	await _goal("Vesper")
	var car: Car = game.traffic.cars[-1]
	await _put(car.door(1.0) + Vector3(0, 0.2, 0))
	await _hold("act", 0.8)
	_ok(p.car == car and game.heat >= 1, "in the Vesper, heat %d" % game.heat)
	car.global_position = Story.KERB
	car.velocity = Vector3.ZERO
	await _wait(1.0)
	_ok(game.story.on, "not with sirens behind him")
	game._calm()
	await _wait(0.5)


func _play3() -> void:
	await _offered()
	await _goal("van")
	var van: Car = game.traffic.cars[-1]
	var guard: Person = game.people.filter(func(q: Person) -> bool: return q.face_name == "Moss")[0]
	p.thief.faces.append({"look": guard.look(), "who": guard.body.who, "skin": guard.body.skin, "name": "Moss"})
	p.thief.become(p.thief.faces.size() - 1)
	await _wait(0.8)
	await _put(van.door(1.0) + Vector3(0, 0.2, 0))
	await _wait(1.5)
	_ok(game.heat == 0 and game.house.room(p.global_position) == "Private Pier", "the guards nod at one of their own")
	await _hold("act", 0.8)
	_ok(p.car == van and game.heat == 0, "and wave the van through")
	van.velocity = van.fwd() * 0.0
	var y := van.global_position.y
	Input.action_press("gas")
	await _wait(2.0)
	Input.action_release("gas")
	_ok(van.global_position.distance_to(Vector3(-2.6, 0.3, 92.0)) > 8.0, "it drives off the pier (%s, was y %.2f)" % [van.global_position.snappedf(0.1), y])
	van.global_position = Story.KERB
	van.velocity = Vector3.ZERO
	await _wait(0.6)


func _play4() -> void:
	await _offered()
	await _goal("Walk into")
	await _put(Vector3(112, 0.4, 0))
	await _goal("glass")
	await _put(Vector3(121.5, 0.4, -1))
	await _goal("Vivian")
	p.thief.faces.append({"look": Lantern.LARK, "who": "people/blazer", "skin": "_0", "name": "Vivian Lark"})
	p.thief.become(p.thief.faces.size() - 1)
	await _goal("face door")
	for q in game.house._staff:
		if q != game.house.vivian:
			q.global_position = Vector3(110, 0.3, 8)
			q.round = [[q.global_position, 0.0, 90.0]]
	await _put(Vector3(128.9, 0.4, 0))
	await _hold("act", 2.8)
	await _goal("Get out")
	p.thief.become(0)
	await _put(Vector3(112, 0.4, 24))
	await _wait(2.5)
	game._calm()
	await _goal("cat goes")
	await _put(Game.DROP + Vector3(-1.3, 0, 0))
	await _hold("act", 0.9)
	await _wait(1.0)


func _play5() -> void:
	await _offered()
	await _goal("wheel")
	await _put(Vector3(0, 0.4, 101))
	await _goal("Jade's car")
	_ok(game.heat >= 4, "everybody wants him, heat %d" % game.heat)
	var ride: Car = game.traffic.cars.filter(func(c: Car) -> bool: return c.tag == "job")[0]
	await _put(ride.door(1.0) + Vector3(0, 0.2, 0))
	await _hold("act", 0.8)
	_ok(p.car == ride, "in Jade's car")
	await _goal("Lose")
	game._calm()
	await _goal("roof")
	p.get_out()
	await _put(Vector3(17, 17.6, -14))
	var t := 0.0
	while game.story.step == 5 and t < 40.0:
		t += await _tick()


func _offered() -> void:
	await _goal("has a job")
	await _put(Story.JOBS[game.story.step][3])


## Until the goal on screen says this.
func _goal(word: String) -> void:
	var t := 0.0
	while word not in game.hud.goal and t < 30.0:
		t += await _tick()
	if word not in game.hud.goal:
		_ok(false, "waited for \"%s\", goal is \"%s\"" % [word, game.hud.goal])


func _process(_dt: float) -> void:
	if game and game.scene:
		game.hud.skip = true


func _put(at: Vector3) -> void:
	if p.car:
		p.get_out()
	p.global_position = at
	p.velocity = Vector3.ZERO
	p.reset_physics_interpolation()
	await _wait(0.4)


func _tick() -> float:
	await get_tree().physics_frame
	return 1.0 / 60.0


func _wait(secs: float) -> void:
	for i in int(secs * 60.0):
		await get_tree().physics_frame


func _hold(a: String, secs: float) -> void:
	Input.action_press(a)
	await _wait(secs)
	Input.action_release(a)
	await _wait(0.1)


func _tap(a: String) -> void:
	await _hold(a, 0.05)


func _ok(ok: bool, what: String) -> void:
	print("PASS " if ok else "FAIL ", what)
	fails += 0 if ok else 1
