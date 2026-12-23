extends Node3D
## Not being seen, with the real buttons: a coin that turns heads, feet people hear, the quiet way down, somewhere to put them, and somewhere to hide.
## OUT=folder also takes pictures.

const DIR := Vector3(0, 0, -1)
var game: Game
var p: Player
var s: Shadows
var bad := 0
var spot := Vector3(-46, 0.2, 0)


func ok(what: String, yes: bool, more: Variant = "") -> void:
	print(("PASS " if yes else "FAIL ") + what, "  ", more if not yes else "")
	bad += 0 if yes else 1


func secs(t: float) -> void:
	for i in int(t * 60.0):
		await get_tree().physics_frame


func press(a: String, t := 0.08) -> void:
	Input.action_press(a)
	await secs(t)
	Input.action_release(a)
	await secs(0.05)


func snap(named: String, from := Vector3.INF, to := Vector3.ZERO) -> void:
	var out := OS.get_environment("OUT")
	if not out:
		return
	RenderingServer.render_loop_enabled = true
	var c := Camera3D.new()
	if from != Vector3.INF:
		add_child(c)
		c.fov = 50.0
		c.far = 400.0
		c.look_at_from_position(from, to)
		c.make_current()
	for i in 4:
		await get_tree().process_frame
	for q in game.people:                       # nobody poses while nothing is drawn
		if q.process_mode != Node.PROCESS_MODE_DISABLED:
			for i in 90:
				q.body._process(1.0 / 60.0)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out + "/" + named + ".png")
	p.cam.make_current()
	c.queue_free()
	RenderingServer.render_loop_enabled = false


func stand(q: Person, at: Vector3, look: float) -> void:
	q.global_position = at
	q.home = at
	q.body.rotation.y = look
	q.facing = look
	q.post = at if not q.cop else Vector3.INF
	q._way = PackedVector3Array()
	q._goal = Vector3.INF
	q._wait = 30.0
	q.mood = Person.CALM
	q.alert = 0.0
	q._lured = 0.0
	q._ears = 0.0
	q._looks = 0
	q.down = 0.0
	q.reset_physics_interpolation()


func place(at: Vector3, look := 0.0) -> void:
	p.global_position = at
	p.velocity = Vector3.ZERO
	p.face(look)
	p._pitch_to = -0.13
	p.reset_physics_interpolation()
	await secs(0.25)


func _ready() -> void:
	seed(4)
	RenderingServer.render_loop_enabled = false
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	s = game.shadows
	await secs(0.5)
	var map := get_world_3d().navigation_map
	while NavigationServer3D.map_get_path(map, Vector3(-30, 0, 0), Vector3(30, 0, 0), true).is_empty():
		await get_tree().physics_frame
	for q in game.people:                       # an empty street, so nobody else has a say
		q.global_position.y -= 60.0
		q.process_mode = Node.PROCESS_MODE_DISABLED
	var cops := game.people.filter(func(q: Person) -> bool: return q.cop)
	var cop: Person = cops[0]
	var two: Person = cops[1]
	cop.process_mode = Node.PROCESS_MODE_INHERIT
	two.process_mode = Node.PROCESS_MODE_INHERIT
	stand(two, spot + Vector3(40, 0, 0), PI / 2.0)

	if OS.get_environment("PART") != "2":
		await _quiet(cop)
	if OS.get_environment("PART") != "1":
		await _hidden(cop, two)
	print("RESULT %d bad" % bad)
	get_tree().quit()


func _quiet(cop: Person) -> void:
	# --- the coin
	await place(spot)
	stand(cop, spot + Vector3(0, 0, -7), PI)              # his back to us
	ok("no coin while he stands up", p.touch.labels.throw == "")
	await press("sneak")
	await secs(0.2)
	ok("the button is there when he sneaks", p.touch.labels.throw == "COIN")
	p._yaw_to = -0.95
	p._pitch_to = 0.02
	await secs(0.3)
	Input.action_press("throw")
	await secs(0.4)
	ok("he sees where it will go", s.path.size() > 5, s.path.size())
	await snap("1_aim")
	var land := s.path[-1]
	Input.action_release("throw")
	await secs(1.6)
	ok("one coin flew", s._coins.size() == 1, s._coins.size())
	ok("it came down where he was shown", s._coins.size() == 1 and s._coins[0].node.global_position.distance_to(land) < 4.0, s._coins)
	ok("the officer goes to look", cop.mood == Person.LOOK, cop.mood)
	ok("nobody is after him", game.heat == 0, game.heat)
	await secs(1.0)
	await snap("2_lured")
	var was := cop.global_position
	ok("walking, not running", Vector2(cop.velocity.x, cop.velocity.z).length() < 2.4 or cop.body.velocity.length() < 2.4, cop.body.velocity.length())
	await secs(11.0)
	ok("and then forgets about it", cop.mood == Person.CALM, [cop.mood, cop._looks, was, cop.global_position])

	# --- feet
	stand(cop, spot + Vector3(0, 0, -9), PI)
	p.sneaking = false
	await place(spot + Vector3(0, 0, 0.5))
	Input.action_press("forward")
	await secs(0.2)
	Input.action_press("run")
	await secs(1.0)
	Input.action_release("run")
	Input.action_release("forward")
	await secs(0.4)
	ok("he hears somebody running up behind him", cop._lured > 0.0 or cop.alert > 0.0, [cop._ears, cop._lured, cop.alert, p.global_position.distance_to(cop.global_position)])
	stand(cop, spot + Vector3(0, 0, -7), PI)
	await place(spot)
	p.sneaking = true
	Input.action_press("forward")
	for i in 60 * 7:
		await get_tree().physics_frame
		if p.global_position.distance_to(cop.global_position) < 1.25:
			break
	Input.action_release("forward")
	await secs(0.15)
	ok("he never hears a sneak", cop.alert < 0.05 and cop.mood == Person.CALM and cop._lured <= 0.0, [cop.alert, cop.mood, cop._lured])
	ok("close enough", p.thief.target.get("kind", "") == "down", [p.thief.target, p.global_position.distance_to(cop.global_position)])
	ok("it says so", p.thief.target.get("verb", "") == "TAKE DOWN", p.thief.target.get("verb", ""))
	await snap("3_behind", p.global_position + Vector3(3.2, 1.5, 1.2), p.global_position + Vector3(0, 0.9, -0.6))
	await press("act", 1.0)
	ok("down he goes", cop.down > 10.0, cop.down)
	ok("and nobody knows", game.heat == 0 and game.hot.is_empty(), [game.heat, game.hot])


func _hidden(cop: Person, two: Person) -> void:
	# --- tidy up
	stand(cop, spot + Vector3(0, 0, -1.0), PI)
	await place(spot)
	cop.struck(200.0, Vector3.ZERO, p)
	cop.body.on_back = true
	p.sneaking = true
	await secs(0.8)
	ok("he can be moved", p.thief.target.get("verb", "") == "DRAG", p.thief.target)
	await press("act", 0.45)
	ok("under the arms", s.dragging == cop)
	Input.action_press("back")
	await secs(1.6)
	await snap("4_drag", p.global_position + Vector3(3.4, 1.3, -1.2), p.global_position + Vector3(0, 0.6, -0.6))
	Input.action_release("back")
	ok("he comes along", cop.global_position.distance_to(p.global_position) < 1.7 and s.dragging == cop, cop.global_position.distance_to(p.global_position))
	var d: Dictionary = s._dens[0]
	p.global_position = d.at + (Basis(Vector3.UP, d.yaw) * Vector3(0, 0.1, -1.5))
	cop.global_position = p.global_position
	p.reset_physics_interpolation()
	await secs(0.4)
	ok("a dumpster is right there", p.thief.target.get("verb", "") == "STASH", p.thief.target)
	await press("act", 0.65)
	ok("out of sight", d.who == cop and not cop.visible and s.dragging == null, [d.who, cop.visible])

	# --- hide from a chase
	await secs(0.6)
	var e: Dictionary = s._dens.filter(func(x: Dictionary) -> bool: return x.high > 1.0 and x != d)[0]
	var front: Vector3 = Basis(Vector3.UP, e.yaw) * Vector3(0, 0, -1)
	await place(e.at + front * 1.5 + Vector3(0, 0.1, 0))
	p.sneaking = false
	ok("he can get in", p.thief.target.get("verb", "") == "HIDE", p.thief.target)
	stand(two, e.at + front * 14.0, atan2(front.x, front.z))
	game.accuse(p.thief.look(), p.global_position, 1)
	await secs(0.1)
	two.body.rotation.y = atan2(front.x, front.z)
	two.mood = Person.LOOK
	await press("act", 0.4)
	ok("he is in it", s.den == e)
	ok("nobody saw", not s.burned)
	await secs(0.9)
	ok("he cannot be seen", not two.sees(p))
	await snap("5_hidden")
	await snap("6_eyes", e.at + front * 3.0 + Vector3(0.6, 1.5, 0), e.at + Vector3(0, 1.0, 0))
	stand(two, e.at + front * 1.3, atan2(-front.x, -front.z))
	await secs(0.6)
	ok("not even from here", game.heat <= 1 and two.mood != Person.CHASE, [two.mood, game.heat])
	ok("he can be pulled in", p.thief.target.get("kind", "") == "in", p.thief.target)
	await snap("7_pull")
	await press("act", 0.7)
	ok("and in he goes", e.who == two and two.down > 0.0, [e.who, two.down])
	await secs(0.4)
	Input.action_press("forward")
	await secs(0.5)
	Input.action_release("forward")
	ok("out again", s.den.is_empty() and p.global_position.distance_to(e.at) > 1.0 and not p._box.disabled, [s.den.size(), p.global_position, e.at])
	await secs(0.5)
	ok("on his feet", p.is_on_floor(), p.global_position)

	# --- climbing in with somebody watching does not work
	e.who = null
	two._wake()
	var g: Dictionary = s._dens.filter(func(x: Dictionary) -> bool: return x.high > 1.0 and x != d and x != e)[1]
	front = Basis(Vector3.UP, g.yaw) * Vector3(0, 0, -1)
	await place(g.at + front * 1.5 + Vector3(0, 0.1, 0))
	stand(two, g.at + front * 6.0, atan2(-front.x, -front.z))
	two.mood = Person.CHASE
	game.accuse(p.thief.look(), p.global_position, 1)
	two.mood = Person.CHASE
	await press("act", 0.4)
	ok("he saw that", s.burned or game._out > 0.0, [s.burned, two.mood])
	for i in 60 * 9:
		await get_tree().physics_frame
		if game._out > 0.0 or game.heat == 0:
			break
	ok("and pulls him out by the ear", game._out > 0.0, [game._out, two.global_position.distance_to(p.global_position), two.mood])
