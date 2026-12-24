extends Node3D
## Westbrook past the tracks: every place there can be walked to, driven to and got out of. PART=1 the ground, 2 the doors, 3 the traffic, 4 the map screen.

var game: Game
var p: Player
var fails := 0


func _ready() -> void:
	seed(7)
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	while NavigationServer3D.map_get_path(get_world_3d().navigation_map, Vector3(0, 0, -40), Vector3(0, 0, 0), true).is_empty():
		await get_tree().physics_frame
	await _wait(0.5)
	match OS.get_environment("PART"):
		"2": await _doors()
		"3": await _traffic()
		"4": await _map()
		_: await _ground()
	print("RESULT north ", OS.get_environment("PART"), ": ", fails, " bad")
	get_tree().quit(fails)


func _ground() -> void:
	var from := Vector3(0, 0.1, -40)
	var bad := []
	for s: Vector2 in City.at("spots"):
		if _short(from, Vector3(s.x, 0.15, s.y)) > 1.0:
			bad.append(s)
	_ok(bad.is_empty(), "everywhere people stroll to can be reached %s" % [bad])
	bad = []
	for d: Array in City.at("doors"):
		for at: Vector3 in [d[3]] + ([d[5][0]] if d.size() > 5 else []):
			if _short(from, at) > 1.5:
				bad.append([d[0], at, _short(from, at)])
	_ok(bad.is_empty(), "every door %s" % [bad])
	bad = []
	for l: Array in City.at("loot"):
		if l[6].y < 5.0 and _short(from, l[6]) > 1.0:
			bad.append(l[1])
	_ok(bad.is_empty(), "everything worth picking up %s" % [bad])
	bad = []
	for s: Vector3 in City.at("stickers").slice(12):
		if _short(from, Vector3(s.x, 0.15, s.z)) > 2.2:
			bad.append([s, _short(from, Vector3(s.x, 0.15, s.z))])
	_ok(bad.is_empty(), "the new stickers %s" % [bad])
	bad = []
	var ask := PhysicsShapeQueryParameters3D.new()
	ask.shape = BoxShape3D.new()
	ask.shape.size = Vector3(4.2, 0.8, 1.7)
	ask.collision_mask = 1
	for a: Array in City.at("parked").slice(18):
		ask.transform = Transform3D(Basis(Vector3.UP, a[2]), Vector3(a[0], 1.0, a[1]))
		for hit in get_world_3d().direct_space_state.intersect_shape(ask, 1):
			bad.append([a, hit.collider.get_path()])
	_ok(bad.is_empty(), "no car is parked in a wall %s" % [bad])
	# he can walk the length of it, and the ground is there all the way
	for w: Array in [["up Tenth", Vector3(1, 0.2, -90), Vector3(1, 0.2, -132)], ["over the bridge", Vector3(-49, 0.3, -160), Vector3(-49, 0.3, -192)], ["through Market Hall", Vector3(24, 0.3, -134), Vector3(24, 0.3, -169)], ["out of the pond", Vector3(-55, -0.3, -176), Vector3(-66, 0.3, -176)]]:
		p.global_position = w[1]
		p.velocity = Vector3.ZERO
		var t := 0.0
		var low := 0.0
		while t < 16.0 and Vector2(p.global_position.x - w[2].x, p.global_position.z - w[2].z).length() > 1.5:
			p.face(atan2(-(w[2].x - p.global_position.x), -(w[2].z - p.global_position.z)))
			Input.action_press("forward")
			if w[0] == "out of the pond" and fmod(t, 1.0) > 0.9:
				Input.action_press("jump")
			t += await _tick()
			Input.action_release("jump")
			low = minf(low, p.global_position.y)
		Input.action_release("forward")
		_ok(t < 16.0 and low > -0.8, "%s in %.0f s (lowest %.1f)" % [w[0], t, low])


func _doors() -> void:
	for n: String in ["wb_deli4", "wb_deli5", "wb_token2", "wb_wash3", "wb_flat4", "wb_flat5", "wb_flat6"]:
		var d: Array = City.at("doors").filter(func(x: Array) -> bool: return x[0] == n)[0]
		game.life.advance(posmod((2 if d[1] == "flat" else 13) * 60 - game.life.absolute_minute % 1440, 1440))
		await _wait(0.1)
		p.global_position = d[3] + Vector3(sin(d[4]), 0.2, cos(d[4])) * 0.8
		p.velocity = Vector3.ZERO
		await _wait(0.3)
		_ok(p.global_position.distance_to(d[3]) < 1.6 and p.is_on_floor(), "%s: he can stand at the door" % n)
		var has := game.uses.any(func(u: Dictionary) -> bool: return u.name == d[2] and u.node.global_position.distance_to(p.global_position) < u.near + 0.2)
		await game.doors.go_in(d)
		await _wait(0.3)
		_ok(has and game.doors.now != null and game.doors.now.box.has_point(p.global_position), "%s: and get in" % n)
		await game.doors.leave()
		await _wait(0.6)
		_ok(game.doors.now == null and p.is_on_floor() and p.global_position.y > 0.0 and _short(p.global_position, d[3]) < 1.5, "%s: and out again (%.1f m from it)" % [n, p.global_position.distance_to(d[3])])


func _traffic() -> void:
	var t := game.traffic
	var one_way := []
	for a: int in t.roads:
		for b: int in t.roads[a]:
			if not t.roads[b].has(a):
				one_way.append([a, b])
	_ok(one_way.is_empty() and t.roads.size() == t.cross.size(), "every street goes both ways %s" % [one_way])
	p.global_position = Vector3(0, 0.3, -140)
	var went := {}
	var was := {}
	var off := {}
	var near := 0
	for i in 60 * 75:
		await get_tree().physics_frame
		if i % 15:
			continue
		for c: Car in t.cars:
			if c.mode != Car.TRAFFIC:
				continue
			var at := c.global_position
			if was.has(c) and at.distance_to(was[c]) < 12.0:
				went[c] = went.get(c, 0.0) + at.distance_to(was[c])
			was[c] = at
			var best := INF
			for a: int in t.roads:
				for b: int in t.roads[a]:
					best = minf(best, at.distance_to(Geometry3D.get_closest_point_to_segment(at, t.cross[a], t.cross[b])))
			if best > 6.5:
				off[c] = best
			if i > 60 * 40 and at.distance_to(p.global_position) < 90.0:
				near += 1
	var slow := went.values().filter(func(m: float) -> bool: return m < 60.0)
	_ok(went.size() >= 8 and slow.size() <= went.size() / 5, "%d cars about, %d of them getting nowhere" % [went.size(), slow.size()])
	_ok(off.is_empty(), "none of them off the road %s" % [off.values()])
	_ok(near > 35 * 4, "and there is traffic where he is (%.1f cars within 90 m)" % (near / 140.0))


func _map() -> void:
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP     # 1280 x 720 whatever the window is
	p.global_position = Vector3(0, 0.3, -140)
	await _wait(0.3)
	var m := game.menu
	m.open("map")
	OS.delay_msec(700)                                     # it ignores the finger that opened it for a moment
	await _wait(0.2)
	var s := m._sheet()
	var here := s * Vector2(p.global_position.x, p.global_position.z)
	_ok(Rect2(30, 30, m.size.x - 330, m.size.y - 60).has_point(here), "he is on the screen when it opens %s" % here)
	var far := s.affine_inverse() * Vector2(400, 300)
	_finger(Vector2(400, 300), true)
	for i in 12:
		var e := InputEventScreenDrag.new()
		e.position = get_viewport().get_final_transform() * Vector2(400, 300 - 20 * i)
		e.relative = get_viewport().get_final_transform().basis_xform(Vector2(0, -20))
		Input.parse_input_event(e)
	_finger(Vector2(400, 60), false)
	await _wait(0.1)
	var now := m._sheet().affine_inverse() * Vector2(400, 300)
	_ok(absf(now.y - far.y - 240.0 / s.get_scale().x) < 2.0 and game.hud.tip == Vector3.INF, "a finger pushes it along (%.0f m) and picks nothing" % (now.y - far.y))
	_finger(Vector2(400, 300), true)
	_finger(Vector2(402, 301), false)
	await _wait(0.1)
	_ok(game.hud.tip != Vector3.INF and Vector2(game.hud.tip.x, game.hud.tip.z).distance_to(now) < 20.0, "a tap picks the place under it")
	for i in 60:
		m._push(Vector2(0, -400))
	await _wait(0.1)
	var top := m._sheet().affine_inverse() * Vector2(30, 30)
	_ok(absf(top.y - City.at("map").position.y) < 1.0, "and it stops at the edge")
	m.close()


func _finger(at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.position = get_viewport().get_final_transform() * at
	e.pressed = down
	Input.parse_input_event(e)


## How far short of it the way there ends.
func _short(from: Vector3, to: Vector3) -> float:
	var way := NavigationServer3D.map_get_path(get_world_3d().navigation_map, from, to, true)
	return Vector2(way[-1].x - to.x, way[-1].z - to.z).length() if way else INF


func _tick() -> float:
	await get_tree().physics_frame
	return 1.0 / 60.0


func _wait(secs: float) -> void:
	for i in int(secs * 60.0):
		await get_tree().physics_frame


func _ok(ok: bool, what: String) -> void:
	print("PASS " if ok else "FAIL ", what)
	fails += 0 if ok else 1
