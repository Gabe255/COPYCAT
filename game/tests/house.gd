extends Node3D
## The Lantern House, start to finish: warned, thrown out, then robbed properly in the owner's own face.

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
	var h := game.house
	await _wait(0.5)
	# everybody can walk their round
	var map := get_world_3d().navigation_map
	var lost := []
	for q in h._staff:
		for i in q.round.size():
			var a: Vector3 = q.round[i][0]
			var b: Vector3 = q.round[(i + 1) % q.round.size()][0]
			var way := NavigationServer3D.map_get_path(map, a, b, true)
			if way.is_empty() or way[-1].distance_to(b) > 0.8:
				lost.append("%s %d" % [q.face_name, i])
	_ok(lost.is_empty(), "every round can be walked %s" % [lost])
	await _put(Vector3(112, 0.4, 0))
	_ok(h.room(p.global_position) == "Main Hall" and h.allowed(p.thief.look(), p.global_position), "anybody may stand in the hall")
	await _put(Vector3(132.6, 0.4, 0))
	_ok(h._open < 0.1 and not (h._wall.get_child(0) as CollisionShape3D).disabled, "the face door stays shut for him")

	# lost in the staff room
	var maid: Person = h._staff.filter(func(q: Person) -> bool: return q.face_name == "Ginger")[0]
	_clear_house(maid)
	maid.global_position = Vector3(127, 0.3, -7)
	maid.body.rotation.y = PI / 2.0
	maid.round = [[maid.global_position, PI / 2.0, 60.0]]
	maid._leg = 0
	maid._goal = Vector3.INF
	await _put(Vector3(132, 0.4, -7))
	var t := 0.0
	while maid.says == "" and t < 5.0:
		t += await _tick()
	_ok(maid.says != "" and game.heat == 0, "a warning first (%.1f s: %s)" % [t, maid.says])
	while game.heat == 0 and t < 9.0:
		t += await _tick()
	_ok(game.heat == 1 and t < 9.0, "then trouble (%.1f s)" % t)
	game.hot.clear()
	game._calm()
	h.loud = false

	# her face
	_clear_house(null)
	h.vivian.global_position = Vector3(115.5, 0.3, 2.2)
	await _put(Vector3(114.6, 0.4, 2.2))
	await _tap("copy")
	await _wait(0.3)
	_ok(p.thief.now == 0 and p.thief.faces.size() == 2, "copied, and still himself in front of everybody")
	h.vivian.global_position = Vector3(146, 0.3, 6)
	await _put(Vector3(134.4, 0.4, 0.4))
	p.thief.become(1)
	await _wait(0.8)
	_ok(p.thief.look() == Lantern.LARK and game.heat == 0, "changed where nobody saw")
	await _put(Vector3(133.2, 0.4, 0))
	await _wait(0.8)
	_ok(h._open > 0.9, "the door knows her")
	Input.action_press("left")
	p.face(0.0)
	await _wait(1.7)
	Input.action_release("left")
	_ok(h.room(p.global_position) == "Cat Room", "he walks through it (x %.1f)" % p.global_position.x)
	await _put(Vector3(128.9, 0.4, 0))
	_ok(p.thief.target.get("name", "") == "The Midnight Cat", "the cat is in reach (%s)" % p.thief.target.get("name", "nothing"))
	Input.action_press("act")
	await _wait(2.7)
	Input.action_release("act")
	_ok(p.thief.worth() == 2500, "and in the bag")
	await _wait(2.0)
	_ok(game.heat == 3 and game.is_hot(Lantern.LARK) and not game.is_hot("miles/miles_body"), "the whole house wants Vivian Lark")
	_ok(h.vivian.hands > 0.0, "including the real one: %s" % h.vivian.says)
	_clear_house(null)
	p.thief.become(0)
	await _wait(0.8)
	_ok(not game.known(), "and he is somebody else")
	await _put(Vector3(114, 0.4, 14.5))
	t = 0.0
	while game.heat > 0 and t < 30.0:
		t += await _tick()
	_ok(game.heat == 0, "lost them in %.0f s" % t)
	await _put(Game.DROP + Vector3(-1.2, 0, 0))
	await _hold("act", 0.9)
	_ok(game.money >= 2500, "cashed in: $%d" % game.money)

	# the other way in
	h.cat.there = true
	_clear_house(null)
	await _put(Vector3(139.2, 0.4, -1.5))
	_ok(p.thief.target.get("verb", "") == "PULL", "the fuse box")
	await _hold("act", 1.5)
	_ok(h.dark > 0.0, "lights out")
	await _put(Vector3(133.2, 0.4, 0))
	await _wait(0.6)
	_ok(h._open > 0.9 and p.thief.now == 0, "and the door gives up")
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _clear_house(but: Person) -> void:
	for q in game.house._staff:
		if q != but and q != game.house.vivian:
			q.global_position = Vector3(144, 0.3, -16)
			q.body.rotation.y = 0.0
			q.stand_down()
			q._goal = q.global_position
			q._wait = 90.0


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
	await _hold(a, 0.05)


func _ok(ok: bool, what: String) -> void:
	print("PASS " if ok else "FAIL ", what)
	fails += 0 if ok else 1
