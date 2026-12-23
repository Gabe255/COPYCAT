extends Node3D
## The story from the first line on, doing each thing a player would do, without the walking in between.
## FROM=n starts at that job, TO=n stops after it. OUT=folder keeps a picture of every camera shot (run it under xvfb).

var game: Game
var p: Player
var fails := 0
var _busy := false
var _film := OS.get_environment("OUT")
var _last := Vector3.INF
var _shots := 0
var _held := 0


func _ready() -> void:
	seed(4)
	Game.intro = false
	Game.alive = false
	var from := int(OS.get_environment("FROM"))
	City.go("losangeles" if from > 9 else "miami" if from > 6 else "westbrook")
	await _open()
	var last := int(OS.get_environment("TO")) if OS.get_environment("TO") else Story.JOBS.size() - 1
	game.hud.hush()
	game.hud._queue.clear()
	if from > 1:
		p.gun.give("pistol", 30)
		await _put(City.at("home") if from > 6 else Vector3(15, 0.2, 5))
	game.story.begin(from)
	for n in range(from, last + 1):
		await call("_play%d" % n)
		var t := 0.0
		while game.story.step == n and t < 12.0:
			t += await _tick()
		_ok(game.story.step == n + 1 or n == Story.JOBS.size() - 1 and game.story.step == 99, "job %d done: %s ($%d)" % [n, Story.JOBS[n][0], game.money])
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _open() -> void:
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	await _wait(0.5)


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
	await _goal("Fire escape")
	_ok(game.people.all(func(x: Person) -> bool: return x.face_name != "???"), "the man in silver is gone")
	await _put(Vector3(7.4, 0.3, -9.0))
	await _goal("Jade's car")
	var ride: Car = game.traffic.cars[-1]
	await _put(ride.door(1.0) + Vector3(0, 0.2, 0))
	await _hold("act", 0.8)
	await _wait(0.4)
	_ok(p.car == ride and game.heat == 2 and not game.story.jade.visible, "Jade slides over, and here they come (heat %d)" % game.heat)
	await _goal("Lose the cops")
	ride.global_position = Story.KERB
	ride.velocity = Vector3.ZERO
	game._calm()
	await _wait(1.0)
	_ok(p.car == null and game.story.jade.visible, "home, and she is out before he is")


func _play1() -> void:
	await _goal("Steal")
	p.thief.bag.append({"name": "x", "worth": 520})
	var left := game.money + p.thief.worth() - 500
	await _put(Game.DROP + Vector3(-1.3, 0, 0))
	await _hold("act", 0.9)
	await _wait(2.0)
	_ok(p.gun.spare.has("pistol") and game.money == left, "rent paid, gun in hand")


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


func _play6() -> void:
	if City.now == "westbrook":
		await _offered()
		await game.flew
		_ok(City.now == "miami", "landed in %s" % City.now)
		game.queue_free()
		await get_tree().process_frame
		City.landed = false                                       # not the save on this computer: the job being tested
		await _open()
		game.story.begin(6)
	await _goal("new car")
	var car: Car = game.traffic.cars.filter(func(c: Car) -> bool: return c.tag == "job")[0]
	await _put(car.door(1.0) + Vector3(0, 0.2, 0))
	await _hold("act", 0.8)
	_ok(p.car == car and game.heat == 0, "Jade's new car, and nobody minds")
	for i in 3:
		await _goal("%d / 3" % i)
		await _put(Story.VIEWS[i][0] + Vector3(0, 0.1, 0))
	await _goal("fire")
	await _put(Story.FIRE + Vector3(-4.0, 0.3, 2.0))


func _play7() -> void:
	await _offered()
	await _goal("Copy Paco")
	var paco: Person = game.people.filter(func(q: Person) -> bool: return q.face_name == "Paco")[0]
	await _put(paco.global_position + Vector3(0.6, 0.1, 0.3))
	await _tap("copy")
	for i in 3:
		await _goal("Be Paco")
		await _put(Story.FLAMINGO + Vector3(0, 0.1, 0))
		await _goal("gave you the keys")
		var car: Car = game.traffic.cars.filter(func(c: Car) -> bool: return c.tag == "job" and c.fit > 0.0)[-1]
		_ok(car.global_position.distance_to(Vector3(56.2, 0, 16.6)) < 1.0, "a %s pulls up (%s)" % [car.kind, car.global_position.snappedf(0.1)])
		await _put(car.door(-1.0) + Vector3(0, 0.2, 0))
		await _hold("act", 0.8)
		_ok(p.car == car and game.heat == 0, "handed over, heat %d" % game.heat)
		if i == 2:
			await _wait(21.0)
			_ok(game.heat >= 2, "the last one is missed, heat %d" % game.heat)
			game._calm()
		car.global_position = City.at("kerb")
		car.velocity = Vector3.ZERO
		await _wait(0.5)
		_ok(p.car == null, "parked %d" % (i + 1))


func _play8() -> void:
	await _offered()
	var h := game.house as Mirage
	await _goal("Copy one")
	var q: Person = game.people.filter(func(x: Person) -> bool: return x.global_position.distance_to(Vector3(-73.7, 0.4, 0.0)) < 2.0)[0]
	_ok(not h.allowed("miles/miles_body", Mirage.GATE), "not with his own face")
	await _put(q.global_position + Vector3(0.6, 0.1, 0.3))
	await _tap("copy")
	await _wait(0.8)
	_ok(h.allowed(p.thief.look(), Mirage.GATE), "%s is on the list" % q.face_name)
	await _goal("ramp")
	await _put(Mirage.GATE + Vector3(-0.8, 0.1, 0.0))
	await _goal("steward")
	_ok(game.heat == 0 and h.alarm <= 0.0, "aboard, and nobody blinks")
	_ok(not h.allowed(p.thief.look(), Vector3(-87.2, 1.3, -9.0)), "the galley is for staff")
	var teo: Person = h._staff.filter(func(x: Person) -> bool: return x.face_name == "Teo")[0]
	p.thief.faces.append({"look": teo.look(), "who": teo.body.who, "skin": teo.body.skin, "name": "Teo"})
	p.thief.become(p.thief.faces.size() - 1)
	await _wait(0.8)
	await _put(Vector3(-87.2, 1.3, -9.0))
	await _goal("study")
	await _put(Mirage.STAND + Vector3(0.2, 0.1, 1.0))
	await _hold("act", 1.2)
	await _goal("Walk out")
	_ok(p.thief.now == 0 and game.heat == 0 and h.allowed(p.thief.look(), Mirage.STAND), "himself again, and free to go (face %d, heat %d, room %s, fell %s)" % [p.thief.now, game.heat, h.room(p.global_position), game.story.fell])
	_ok(h.vincent.gloves, "gloves on")
	await _put(Vector3(-72.0, 0.4, 0.0))
	await _goal("motel")
	await _put(City.at("home"))
	var t := 0.0
	while game.story.step == 8 and t < 30.0:
		t += await _tick()


func _play9() -> void:
	if City.now == "miami":
		await _offered()
		await game.flew
		_ok(City.now == "losangeles", "landed in %s" % City.now)
		game.queue_free()
		await get_tree().process_frame
		City.landed = false                                       # not the save on this computer: the job being tested
		await _open()
		game.story.begin(9)
	var h := game.house as Halfmoon
	await _goal("Copy somebody")
	_ok(not h.allowed("miles/miles_body", Vector3(-30.0, 0.2, -14.0)), "the lot is not for him")
	await _copy("Inez", Story.TACOS)
	await _goal("studio gate")
	await _put(Vector3(-30.6, 0.2, -11.4))
	await _wait(1.0)
	_ok(game.heat == 0 and h.allowed(p.thief.look(), p.global_position), "waved through")
	await _goal("call sheet")
	await _put(game.hud.mark + Vector3(0.9, -0.5, 0.6))
	await _hold("act", 1.2)
	await _goal("close to Stage 9")
	await _put(game.hud.mark + Vector3(-0.4, 0.05, 0.4))
	await _goal("Get off the lot")
	_ok(game.heat >= 2, "Inez is back from lunch, heat %d" % game.heat)
	await _home()


func _play10() -> void:
	await _offered()
	var h := game.house as Halfmoon
	await _goal("Copy Rex")
	await _copy("Rex Valentine", h.rex.global_position)
	await _goal("Be Rex")
	await _put(Halfmoon.GATE + Vector3(0.6, 0.1, -1.0))
	await _wait(1.0)
	_ok(game.heat == 0 and h.room(p.global_position) != "", "nobody stops a movie star")
	await _put(Halfmoon.MARKS[1] + Vector3(0, 0.1, 2.0))
	for i in 3:
		await _goal(["red", "gold", "blue"][i] + " mark")
		await _put(Halfmoon.MARKS[i] + Vector3(0, 0.1, 0))
	await _goal("Get off the lot")
	_ok(game.heat >= 3 and not h.filming, "two of him is one too many, heat %d" % game.heat)
	await _home()


func _play11() -> void:
	await _offered()
	var h := game.house as Halfmoon
	await _goal("white coat")
	await _put(Halfmoon.GATE + Vector3(0.6, 0.1, -1.0))
	var coat: Person = h._staff.filter(func(q: Person) -> bool: return q.face_name == "Lindqvist")[0]
	await _put(coat.global_position + Vector3(0.6, 0.1, 0.3))
	await _tap("copy")
	p.thief.become(p.thief.faces.size() - 1)                    # behind the water tower
	await _wait(0.8)
	_ok(p.thief.look() == coat.look() and h.allowed(coat.look(), Vector3(-18, 0.2, -40)), "in the white coat")
	await _goal("Into Stage 9")
	await _put(Vector3(-26.0, 0.2, -39.2))
	await _goal("archive")
	_ok(p.thief.now == 0 and h.seen > 0.5 and game.heat == 0, "his own face, on every screen (%.2f)" % h.seen)
	await _put(Halfmoon.REEL + Vector3(0.8, -0.9, 0.7))
	await _hold("act", 1.2)
	await _goal("fake street")
	_ok(game.heat >= 3, "and now they mind, heat %d" % game.heat)
	await _put(Vector3(-41.0, 0.2, -20.0))
	await _goal("Jade left a car")
	var car: Car = game.traffic.cars.filter(func(c: Car) -> bool: return c.tag == "job")[0]
	await _put(car.door(1.0) + Vector3(0, 0.2, 0))
	await _hold("act", 0.8)
	_ok(p.car == car, "in the car")
	if _film:                                                   # nobody dodges bullets with a camera crew
		await _home()
		return
	await _goal("river")
	car.global_position = Vector3(-85.0, -3.9, 30.0)
	car.velocity = Vector3.ZERO
	await _wait(1.0)
	_ok(p.global_position.y < -2.0, "in the river, at %s" % p.global_position.snappedf(0.1))
	await _home()


## Next to somebody, and a hand on their shoulder.
func _copy(named: String, near: Vector3) -> void:
	var q: Person = game.people.filter(func(x: Person) -> bool: return x.face_name == named and x.global_position.distance_to(near) < 3.0)[0]
	await _put(q.global_position + Vector3(0.6, 0.1, 0.3))
	await _tap("copy")
	await _wait(0.8)
	_ok(p.thief.look() == q.look(), "he is %s now (%s)" % [named, p.thief.look()])


func _home() -> void:
	var step := game.story.step
	game._calm()
	await _put(City.at("home"))
	var t := 0.0
	while game.story.step == step and t < 60.0:
		game._calm()
		t += await _tick()


func _offered() -> void:
	game.story.breathe(999.0)                                     # no waiting for the phone
	await _goal("has a job")
	await _put(Story.JOBS[game.story.step][3])
	await _wait(0.2)
	_ok(not game.story.on and p.thief.target.get("verb", "") == "START", "it waits for a yes")
	await _hold("act", 0.7)


## Until the goal on screen says this.
func _goal(word: String) -> void:
	var t := 0.0
	while word not in game.hud.goal and t < 30.0:
		t += await _tick()
	if word not in game.hud.goal:
		_ok(false, "waited for \"%s\", goal is \"%s\" (heat %d, car %s, busy %s, scene %s, at %s)" % [word, game.hud.goal, game.heat, p.car, game.side.busy(), game.out_of_play(), p.global_position.snappedf(0.1)])
	await get_tree().process_frame                                # and the marker to move there
	await get_tree().process_frame


func _put(at: Vector3) -> void:
	if p.car:
		p.get_out()
	p.global_position = at
	p.velocity = Vector3.ZERO
	p.reset_physics_interpolation()
	await _wait(0.4)


func _tick() -> float:
	await get_tree().physics_frame
	return 0.0 if game.scene and OS.get_environment("FULL") else 1.0 / 60.0      # a scene takes as long as it takes


func _wait(secs: float) -> void:
	while secs > 0.001:
		secs -= await _tick()


func _hold(a: String, secs: float) -> void:
	Input.action_press(a)
	for i in int(secs * 60.0):                                     # a thumb does not know there is a scene on
		await get_tree().physics_frame
	Input.action_release(a)
	for i in 6:
		await get_tree().physics_frame


func _tap(a: String) -> void:
	await _hold(a, 0.05)


func _ok(ok: bool, what: String) -> void:
	print("PASS " if ok else "FAIL ", what)
	fails += 0 if ok else 1


## One picture from every shot the story cuts to, a second in, and nothing drawn in between.
func _process(_dt: float) -> void:
	if not is_instance_valid(game):
		return
	if not _film:
		game.hud.skip = game.hud.skip or game.scene and not OS.get_environment("FULL")      # FULL=1: watch every scene to the end
		return
	if game.story._from != _last and game.scene:
		_last = game.story._from
		_held = 0
	_held += 1
	get_viewport().disable_3d = (_held < 36 or _held > 38) and game.hud.visible      # hud away: the scene is taking a picture itself
	if _held == 39:
		get_viewport().get_texture().get_image().save_png("%s/a_%02d.png" % [_film, _shots])
		_shots += 1
	elif _held > 39 and game.scene and _held % 6 == 0:
		game.hud.skip = true
