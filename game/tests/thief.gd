extends Node3D
## Plays the theft loop with the real buttons: lift, get seen, get chased, change face, lose them, cash in, and get caught.

var game: Game
var p: Player
var fails := 0


func _ready() -> void:
	seed(4)
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	await _wait(0.5)
	var map := get_world_3d().navigation_map
	while NavigationServer3D.map_get_path(map, Vector3(-30, 0, 0), Vector3(30, 0, 0), true).is_empty():
		await get_tree().physics_frame
	var keeper: Person = game.people[0]
	var cop: Person = game.people.filter(func(q: Person) -> bool: return q.cop)[0]

	# one: a clean lift while the keeper looks away
	_clear_street([keeper])
	await _put(Vector3(31.0, 0.2, -7.0))
	keeper.body.rotation.y = PI / 2.0
	keeper._looks = 0
	keeper._glance = 60.0
	keeper.facing = PI / 2.0 - PI * 0.9
	_ok(p.thief.target.get("name", "") == "Star 72s", "the shoes offer themselves (%s)" % p.thief.target.get("name", "nothing"))
	await _hold("act", 1.5)
	_ok(p.thief.worth() == 140 and game.heat == 0, "lifted clean: bag $%d, heat %d" % [p.thief.worth(), game.heat])

	# two: same trick in front of a keeper who is watching
	var two: Person = game.people[1]
	_clear_street([two])
	two.global_position = two.post
	cop.global_position = Vector3(58.0, 0.15, -7.0)
	two._looks = 1
	two._glance = 60.0
	two.body.rotation.y = -PI / 2.0
	two.facing = -PI / 2.0
	await _put(Vector3(42.0, 0.2, -7.0))
	await _hold("act", 2.2)
	_ok(game.heat >= 1 and game.is_hot("miles/miles_body"), "she saw it: heat %d, his own face is hot" % game.heat)
	_ok(cop.mood != Person.CALM, "an officer comes to look")
	var t := 0.0
	while cop.mood != Person.CHASE and t < 14.0:
		t += await _tick()
	_ok(cop.mood == Person.CHASE, "and chases once he sees that face (%.1f s)" % t)

	# three: out of sight, touch somebody, be them
	var mark: Person = game.people[7]
	p.global_position = Vector3(-46.0, 0.2, 7.0)
	p.reset_physics_interpolation()
	mark.global_position = Vector3(-46.0, 0.15, 6.0)
	mark.post = mark.global_position
	await _wait(0.4)
	_ok(p.thief.touching == mark, "he can touch %s" % mark.face_name)
	await _tap("copy")
	await _wait(0.8)
	_ok(p.thief.look() == mark.look() and p.body.who == mark.body.who, "he is %s now" % mark.face_name)
	_ok(cop.mood != Person.CHASE, "the officer is chasing nobody")
	var spent := p.thief.stamina
	_ok(spent < 90.0, "it costs him (%d left)" % spent)
	t = 0.0
	mark.global_position.x += 30.0
	while game.heat > 0 and t < 30.0:
		t += await _tick()
	_ok(game.heat == 0 and t < 12.0, "lost them in %.1f s" % t)
	_ok(game.is_hot("miles/miles_body"), "his own face is still hot for a while")

	# four: cash in
	await _put(Vector3(22.0, 0.2, 17.4))
	_ok(p.thief.target.get("kind", "") == "drop", "the duffel at Dre's takes the bag")
	var worth := p.thief.worth()
	await _hold("act", 1.0)
	_ok(game.money == worth and p.thief.bag.is_empty() and worth > 0, "cashed in $%d" % game.money)

	# five: hold the shape too long and it runs out
	p.thief.stamina = 3.0
	await _wait(2.4)
	_ok(p.thief.now == 0 and p.body.who == "miles/miles", "drained: he is himself again")

	# six: caught, no violence: the bag is gone and Kai walks him out
	p.thief.bag.append({"name": "test", "worth": 50})
	await _put(Vector3(0.0, 0.2, 6.0))
	cop.global_position = Vector3(0.0, 0.15, -4.0)
	cop.stand_down()
	cop.body.rotation.y = 0.0
	t = 0.0
	while not game.out_of_play() and t < 9.0:
		t += await _tick()
	_ok(game.out_of_play(), "caught standing still in front of an officer who knows his face (%.1f s)" % t)
	await _wait(3.2)
	_ok(p.thief.bag.is_empty() and game.heat == 0 and p.global_position.distance_to(Vector3(19.2, 0.2, 13.4)) < 1.0, "Kai walks him out at the garage, bag gone")

	# seven: running away works, standing still does not
	game.hot["miles/miles_body"] = 45.0
	await _put(Vector3(-8.0, 0.2, 0.0))
	cop.global_position = Vector3(1.0, 0.15, 0.0)
	cop.body.rotation.y = -PI / 2.0
	cop.stand_down()
	p.face(PI / 2.0)
	t = 0.0
	while cop.mood != Person.CHASE and t < 3.0:                          # he is looking right at him
		cop.body.rotation.y = -PI / 2.0
		t += await _tick()
	t = 0.0
	Input.action_press("forward")
	Input.action_press("run")
	while t < 7.0 and not game.out_of_play():
		t += await _tick()
	_ok(cop.mood == Person.CHASE and not game.out_of_play() and p.global_position.x < -42.0, "sprints away from him (%.0f m ahead)" % p.global_position.distance_to(cop.global_position))
	Input.action_release("forward")
	Input.action_release("run")

	# eight: on foot anywhere he can go, stairs included
	game.hot.clear()
	game._calm()
	cop.global_position = Vector3(4.0, 0.15, -8.0)
	cop.look_into(Vector3(15.5, 17.4, -12.0))
	t = 0.0
	while t < 45.0 and cop.global_position.y < 17.0:
		t += await _tick()
	_ok(cop.global_position.y > 17.0, "an officer climbs the fire escape to the roof (%.0f s, height %.1f)" % [t, cop.global_position.y])
	# nine: more faces than he has room for: the oldest goes, and he is always who he last touched
	game._calm()
	var right := true
	var worn: Array = []
	p.thief.reset()
	p.thief.faces.resize(1)
	for n: int in [6, 7, 8, 9, 10, 11]:
		var q: Person = game.people[n]
		p.thief.stamina = 100.0
		await _put(Vector3(-46.0, 0.2, 7.0))
		q.post = Vector3(-46.0, 0.15, 6.0)
		q.global_position = q.post
		await _wait(0.1)
		await _tap("copy")
		await _wait(1.1)                                 # the first time is in slow motion
		worn.append(q.look())
		right = right and p.thief.look() == q.look() and p.body.who + p.body.skin == q.look() and p.thief.faces.size() <= Thief.SLOTS
		q.global_position.x += 25.0
		q.post = q.global_position
		if n == 8:                                       # step back into an earlier one before taking a fourth
			await _tap("face3")
			await _wait(1.1)
			right = right and p.thief.look() == worn[1]
	_ok(right and p.thief.faces[0].look == "miles/miles_body", "six faces through four slots, always the right one")
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _clear_street(keep: Array) -> void:
	for q in game.people:
		if q not in keep and not q.cop and q.global_position.y < 5.0:
			q.global_position = Vector3(-65.0, 0.15, 7.0)
			q.stand_down()
			q._wait = 200.0
		if q.cop:
			q.global_position = Vector3(6.0, 0.15, 45.0)
			q.stand_down()


func _put(at: Vector3) -> void:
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
	Input.action_press(a)
	await _wait(0.05)
	Input.action_release(a)


func _ok(ok: bool, what: String) -> void:
	print("PASS " if ok else "FAIL ", what)
	fails += 0 if ok else 1
