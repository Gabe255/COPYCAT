extends Node3D
## Every gun in the drawer: chosen from the wheel, fired at somebody, reloaded. OUT = folder for pictures.

var game: Game
var p: Player
var fails := 0
var side: Camera3D


func _ready() -> void:
	seed(4)
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	for k: String in Gun.KINDS:
		p.gun.give(k, 40)
	p.touch.pad = true
	await _wait(0.5)
	game.traffic.process_mode = Node.PROCESS_MODE_DISABLED
	for c in game.traffic.cars:
		c.global_position = Vector3(-65.0, 0.0, 70.0)
	side = Camera3D.new()
	side.fov = 34.0
	add_child(side)
	var some: Array = game.people.filter(func(q: Person) -> bool: return not q.cop and not q.crew)
	for q: Person in game.people:
		q.global_position = Vector3(-65.0, 0.15, 7.0)
		q.process_mode = Node.PROCESS_MODE_DISABLED
	var spot := Vector3(-46.0, 0.2, 0.0)
	for i in Gun.KINDS.size():
		var k: String = Gun.KINDS.keys()[i]
		if OS.has_environment("ONLY") and k not in OS.get_environment("ONLY").split(","):
			continue
		game.hot.clear()
		game._calm()
		var mates := some.slice(0, 3 if k == "popper" else 1)
		var far := {"zapper": 7.0, "shotgun": 8.0}.get(k, 8.2) as float          # the shop fronts start at 9.1
		for j in mates.size():
			var q: Person = mates[j]
			q.process_mode = Node.PROCESS_MODE_INHERIT
			q.stand_down()
			q.fear = 0.0
			q._wait = 200.0
			q.down = 0.0
			q.hp = 100.0
			q.body.down = false
			q.collision_layer = 2
			q.global_position = spot + Vector3((j - (mates.size() - 1) * 0.5) * 1.5, 0, -far)
			q.reset_physics_interpolation()
		p.global_position = spot
		p.velocity = Vector3.ZERO
		p.reset_physics_interpolation()
		p.face(0.0)
		# hold the button, point, let go
		Input.action_press("swap")
		await _wait(0.4)
		var all := p.gun.all()
		p.gun.pick = Vector2.from_angle(all.find(k) * TAU / all.size() - PI / 2.0)
		await _wait(0.1)
		if k == "smg":
			await _shoot("wheel")
			_ok(Engine.time_scale < 0.3, "time holds its breath")
		Input.action_release("swap")
		await _wait(0.4)
		_ok(p.gun.now == k, "%s from the wheel" % k)
		Input.action_press("aim")
		await _wait(0.6)
		for again in 3:
			var to: Vector3 = mates[mates.size() / 2].chest() - p.cam.global_position
			p._yaw_to = atan2(-to.x, -to.z)
			p._pitch_to = atan2(to.y, Vector2(to.x, to.z).length())
			await _wait(0.15)
		await _shoot(k, k != "scope")
		var n: int = p.gun.clip[k]
		Input.action_press("fire")
		await _wait(0.06)
		await _shoot(k + "_fire")
		var t := 0.0
		while mates.any(func(q: Person) -> bool: return q.down <= 0.0) and t < 6.0:
			t += await _tick()
			game.hot.clear()
			game._calm()
			if k not in ["smg"] and Engine.get_physics_frames() % 12 == 0:
				Input.action_release("fire")
				await _tick()
				Input.action_press("fire")
		Input.action_release("fire")
		_ok(mates.all(func(q: Person) -> bool: return q.down > 0.0), "%s: %d down in %.1f s, %d rounds" % [k, mates.size(), t, n - p.gun.clip[k]])
		if k == "popper":
			await _wait(0.25)
			await _shoot("confetti")
			var paper: Array = game.get_children().filter(func(c: Node) -> bool: return c is CPUParticles3D and c.amount > 200)
			_ok(paper and (paper[-1] as CPUParticles3D).capture_aabb().get_center().length() < 3.0, "the paper flies where it landed")
		for q: Person in mates:
			q.global_position = Vector3(-65.0, 0.15, 7.0)
		p.gun.clip[k] = 0
		await _wait(Gun.KINDS[k].load + 0.3)
		_ok(p.gun.clip[k] > 0, "%s loads again" % k)
		Input.action_release("aim")
		await _wait(0.8)
	# one hand: a quick tap on AIM, the trigger without aiming, and with a full bag
	p.global_position = spot
	p.gun.draw("pistol")
	await _wait(0.4)
	Input.action_press("aim")
	await _wait(0.08)
	Input.action_release("aim")
	await _wait(0.6)
	_ok(p.gun.aiming and p.body.one and p.body.steady(), "a tap on AIM and he holds it out in one hand")
	await _shoot("one", true)
	Input.action_press("forward")
	await _wait(0.8)
	_ok(Vector2(p.velocity.x, p.velocity.z).length() > 3.0, "and can jog like that")
	Input.action_release("forward")
	Input.action_press("aim")
	await _wait(0.6)
	_ok(not p.body.one, "holding AIM brings the other hand up")
	Input.action_release("aim")
	await _wait(1.0)
	_ok(not p.gun.aiming, "and down it goes")
	p.thief.bag.append({"name": "Test money", "worth": 2500})
	p.gun.draw("shotgun")
	Input.action_press("aim")
	await _wait(0.7)
	_ok(p.body.one and p.body.bag != null, "the pump in one hand, the bag in the other")
	await _shoot("bag", true)
	p.gun.clip.shotgun = 1
	Input.action_press("reload")
	await _wait(1.0)
	Input.action_release("reload")
	await _shoot("flip", true)
	await _wait(1.4)
	_ok(p.gun.clip.shotgun == 5, "loaded with one wrist")
	p.gun.draw("scope")
	await _wait(0.7)
	_ok(not p.body.one and p.body._slung > 0.9, "the long one needs both, so the bag goes on his back")
	Input.action_release("aim")
	p.thief.bag.clear()
	p.gun.draw("")
	var cop: Person = game.people.filter(func(q: Person) -> bool: return q.cop)[0]
	p.gun.spare.erase("smg")
	cop.global_position = spot + Vector3(0, 0, -6)
	cop.body.hold("smg")
	cop.struck(300.0, Vector3(0, 0, 1), p)
	await _tick()
	_ok(game.pickups.size() == 1 and game.pickups[0].kind == "smg", "he drops what he was holding")
	p.global_position = game.pickups[0].node.global_position
	await _wait(0.3)
	_ok(p.gun.spare.has("smg"), "finders keepers")
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _shoot(named: String, near := false) -> void:
	if OS.has_environment("OUT"):
		game.hud.visible = not near
		if near:
			var at := p.global_position + Vector3(0, 1.38, -0.25)
			side.look_at_from_position(at + Vector3(1.75, 0.12, -0.75), at)
			side.make_current()
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/" + named + ".png")
		p.cam.make_current()


func _tick() -> float:
	await get_tree().physics_frame
	return 1.0 / 60.0


func _wait(secs: float) -> void:
	for i in ceili(secs * 60.0):
		await get_tree().physics_frame


func _ok(good: bool, what: String) -> void:
	fails += 0 if good else 1
	print("PASS " if good else "FAIL ", what)
