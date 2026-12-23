extends Node3D
## Guns with the real buttons: aim, knock an officer out, take his rounds and his face, get shot at, wake up at Dre's.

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
	p.gun.give("pistol", 30)
	await _wait(0.5)
	var cop: Person = game.people.filter(func(q: Person) -> bool: return q.cop)[0]
	# clean slate, then guns
	await _clear()
	await _put(Vector3(-46.0, 0.2, 0.0))
	cop.global_position = Vector3(-46.0, 0.15, -9.0)
	cop.post = Vector3.INF
	p.face(0.0)
	await _wait(0.2)
	Input.action_press("aim")
	await _wait(0.6)
	_ok(p.gun.now == "pistol" and p.body.steady(), "draws and takes aim")
	p._yaw_to = atan2(-(cop.global_position.x - p.cam.global_position.x), -(cop.global_position.z - p.cam.global_position.z))
	p.touch.pad = true
	await _wait(0.5)
	_ok(p.gun.mark == cop, "the sights settle on him")
	var shots := 0
	while cop.down <= 0.0 and shots < 6:
		shots += 1
		await _tap("fire")
		await _wait(0.4)
	_ok(cop.down > 0.0, "down in %d" % shots)
	_ok(game.pickups.size() == 1, "he dropped some rounds")
	Input.action_release("aim")
	await _put(game.pickups[0].node.global_position + Vector3(0, 0.1, 0))
	_ok(game.pickups.is_empty(), "picked up: %d spare" % p.gun.spare.pistol)
	await _put(cop.global_position + Vector3(0.4, 0.1, 0))
	_ok(p.thief.touching == cop, "and his face is right there")
	cop.down = 0.2
	await _wait(1.6)
	_ok(cop.collision_layer == 2 and not cop.body.down, "he gets up again")

	# an armed answer
	var t := 0.0
	while game.out_of_play():
		await _tick()
	await _clear()
	game.accuse(p.thief.look(), p.global_position, 4)
	await _put(Vector3(-46.0, 0.2, 5.0))
	cop.global_position = Vector3(-46.0, 0.15, -8.0)
	cop.body.rotation.y = 0.0
	cop._chase(p)
	var fired := 0
	while p.health > 99.0 and t < 14.0 and not game.out_of_play():
		fired += int(cop.body.kick > 0.95)
		game.hot[p.thief.look()] = 30.0
		t += await _tick()
	_ok(p.health < 99.0 or fired > 1, "they shoot back (%.1f s, health %d, %d missed)" % [t, p.health, fired])
	p.health = 4.0
	t = 0.0
	while not game.out_of_play() and t < 14.0:
		t += await _tick()
	_ok(game.out_of_play(), "down he goes")
	await _wait(4.2)
	_ok(p.health > 99.0 and p.global_position.distance_to(Vector3(19.2, 0.2, 13.4)) < 1.0 and not p.body.down, "wakes up at Dre's")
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
