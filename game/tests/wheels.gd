extends Node3D
## Cars with the real buttons: take a parked one, drive, crash, take one with somebody in it, get chased by a patrol car.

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
	await _clear()
	var parked: Car = game.traffic.cars[3]
	parked.locked = false                                  # tests/bank.gd does the locks

	# a parked car, nobody looking
	await _put(parked.door(1.0) + Vector3(0, 0.2, 0))
	_ok(p.thief.target.get("verb", "") == "DRIVE", "a parked car offers itself (%s)" % p.thief.target.get("name", "nothing"))
	await _hold("act", 0.8)
	_ok(p.car == parked and game.heat == 0, "behind the wheel, heat %d" % game.heat)
	await _wait(0.6)                                       # he has to get his legs in first
	var from := parked.global_position
	Input.action_press("gas")
	await _wait(3.0)
	var top := parked.speed()
	Input.action_release("gas")
	_ok(top > 12.0 and parked.global_position.distance_to(from) > 12.0, "pulls away (%.0f m/s after 3 s, %.0f m)" % [top, parked.global_position.distance_to(from)])
	Input.action_press("brake")
	var t := 0.0
	while parked.speed() > 0.5 and t < 4.0:
		t += await _tick()
	Input.action_release("brake")
	_ok(t < 2.0, "stops in %.1f s" % t)

	# steering, both ways
	parked.global_position = Vector3(20, 0, 0)
	parked.rotation.y = PI
	parked.velocity = parked.fwd() * 10.0
	Input.action_press("gas")
	Input.action_press("right")
	await _wait(0.7)
	Input.action_release("right")
	var turned := wrapf(parked.rotation.y - PI, -PI, PI)
	_ok(turned < -0.3, "right turns right (%.2f)" % turned)
	Input.action_release("gas")

	# into a wall, with nobody else in the way
	for c in game.traffic.cars.duplicate():
		if c != parked and c.global_position.distance_to(Vector3(28.5, 0, 0)) < 16.0:
			game.traffic.remove(c)
	parked.global_position = Vector3(28.5, 0, 0)
	parked.rotation.y = PI / 2.0
	parked.velocity = parked.fwd() * 20.0
	var fit := parked.fit
	await _wait(1.0)
	_ok(parked.fit < fit - 5.0 and parked.global_position.z > -11.0 and absf(parked.speed()) < 12.0, "whatever he hits wins (%.0f left, stopped at z %.1f)" % [parked.fit, parked.global_position.z])
	parked.velocity = Vector3.ZERO
	await _wait(0.3)
	await _hold("act", 0.4)
	_ok(p.car == null and p.body.visible and p.global_position.distance_to(parked.global_position) < 3.0, "and gets out beside it")

	# traffic keeps moving and nobody is inside anybody
	await _put(Vector3(30, 0.2, 7))
	parked.global_position = Vector3(36, 0, -30)
	await _wait(9.0)
	var going: Array = game.traffic.cars.filter(func(c: Car) -> bool: return c.mode == Car.TRAFFIC)
	var far := {}
	for i in 24:                                             # a whole turn of the lights: waiting at a red one is not a jam
		await _wait(1.0)
		for c: Car in going:
			far[c] = far.get(c, 0.0) + c.pace
	var moving := going.filter(func(c: Car) -> bool: return far[c] > 12.0).size()
	_ok(going.size() >= 10 and moving >= going.size() - 1, "traffic flows (%d of %d got somewhere: %s m)" % [moving, going.size(), far.values().map(func(m: float) -> int: return int(m))])
	var stacked := 0
	for a: Car in going:
		for b: Car in going:
			if a != b and a.global_position.distance_to(b.global_position) < 2.4:
				stacked += 1
	_ok(stacked == 0, "nobody drives through anybody (%d)" % stacked)

	# step out in front of one: it stops; then it is his
	var mark: Car = going.filter(func(c: Car) -> bool: return not c.turning and c.along < 25.0 and c.pace > 4.0)[0]
	await _put(mark.global_position + mark.fwd() * 11.0 + Vector3(0, 0.2, 0))
	t = 0.0
	while mark.pace > 0.3 and t < 5.0:
		t += await _tick()
	_ok(p.health > 99.0 and mark.pace < 0.4, "a car stops for him (%.1f m short)" % (mark.global_position.distance_to(p.global_position) - 2.1))
	await _put(mark.door(1.0) + Vector3(0, 0.2, 0))
	var were := game.people.size()
	_ok(p.thief.target.get("verb", "") == "TAKE IT", "and can be taken")
	await _hold("act", 0.6)
	_ok(p.car == mark and game.people.size() == were + 1 and game.heat >= 1, "the driver is out on the street, heat %d" % game.heat)
	_ok(mark.hot > 0.0, "the car is hot now")

	# patrol cars come
	game.accuse(p.thief.look(), p.global_position, 3)
	t = 0.0
	while game.traffic.patrol_cars().is_empty() and t < 15.0:
		t += await _tick()
	_ok(not game.traffic.patrol_cars().is_empty(), "a patrol car turns up (%.0f s)" % t)
	var law: Car = game.traffic.patrol_cars()[0]
	var gap := law.global_position.distance_to(p.global_position)
	t = 0.0
	while is_instance_valid(law) and law.global_position.distance_to(p.global_position) > 16.0 and t < 25.0 and not game.out_of_play():
		t += await _tick()
		for q in game.people:                                                # the ones who come running would have him first
			if q.body.who == "people/officer" and q.global_position.distance_to(p.global_position) < 12.0:
				q.global_position = Vector3(-60, 0.2, 100)
	_ok(t < 25.0 and not game.out_of_play(), "and finds him (%.0f m in %.0f s)" % [gap, t])
	p.get_out()
	t = 0.0
	while game._cops().filter(func(q: Person) -> bool: return q.temp and q.global_position.distance_to(p.global_position) < 22.0).is_empty() and t < 12.0 and not game.out_of_play():
		t += await _tick()
	_ok(t < 12.0, "officers get out when he does (%.0f s)" % t)
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _clear() -> void:
	game.hot.clear()
	game._calm()
	for q in game.people:
		if q.global_position.y < 5.0:
			q.global_position = Vector3(-65.0, 0.15, 7.0) if not q.cop else Vector3(6.0, 0.15, 45.0)
			q.stand_down()
			q.fear = 0.0
			q._wait = 200.0
	await _wait(0.1)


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
