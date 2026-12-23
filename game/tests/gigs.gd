extends Node3D
## Every kind of side job, start to finish, and the gadgets. PART=1 deliveries and the stand-in, PART=2 the wallet, the driver and the toys.

var game: Game
var p: Player
var bad := 0


func ok(what: String, yes: bool) -> void:
	bad += 0 if yes else 1
	print(("PASS " if yes else "FAIL ") + what)


func wait(secs: float) -> void:
	for i in roundi(secs * 60):
		await get_tree().physics_frame


func until(secs: float, done: Callable) -> bool:
	for i in roundi(secs * 60):
		if done.call():
			return true
		await get_tree().physics_frame
	return done.call()


func put(at: Vector3) -> void:
	p.global_position = at
	p.velocity = Vector3.ZERO
	await wait(0.15)


## The first of that kind, by its own prompt.
func begin(kind: String) -> Person:
	game._calm()
	var i := 0
	while game.gigs.kind(0) != kind:
		game.own["gigs"] = int(game.own.get("gigs", 0)) + 1
	var q := game.gigs.givers[i]
	await put(q.global_position + Vector3(0, 0.05, 1.3))
	ok("%s: WORK is on the button" % kind, p.thief.target.get("verb", "") == "WORK")
	var u: Dictionary = game.uses.filter(func(x: Dictionary) -> bool: return x.node == q)[0]
	u.do.call()
	await wait(0.2)
	ok("%s: it is on" % kind, game.gigs.on == kind and game.hud.goal != "")
	return q


func _ready() -> void:
	seed(5)
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	game.story.step = 3
	game.side.open()
	await wait(0.6)
	p.health = 1000.0
	ok("three people with work", game.gigs.givers.size() == 3)
	for q in game.gigs.givers:
		var probe := PhysicsShapeQueryParameters3D.new()
		probe.shape = CapsuleShape3D.new()
		probe.shape.radius = 0.24
		probe.shape.height = 1.7
		probe.transform = Transform3D(Basis.IDENTITY, q.global_position + Vector3(0, 1.05, 0))
		probe.collision_mask = 1
		var hit := get_world_3d().direct_space_state.intersect_shape(probe)
		ok("%s is not standing in anything %s" % [q.face_name, hit.map(func(h: Dictionary) -> String: return "%s at %s, shape %d" % [h.collider.name, q.global_position, h.shape])], hit.is_empty())
	if OS.get_environment("PART") != "2":
		await one()
	else:
		await two()
	print("RESULT ", bad, " bad")
	get_tree().quit()


func one() -> void:
	var had := game.money
	await begin("run")
	for i in 3:
		ok("a door to go to, and a clock", game.hud.mark != Vector3.INF and game.gigs.left < 300.0)
		await put(game.hud.mark + Vector3(1.2, 0.1, 0))
		await wait(0.2)
	await wait(0.3)
	ok("paid for three doors ($%d)" % (game.money - had), game.gigs.on == "" and game.money >= had + 100)
	had = game.money
	var q := await begin("run")
	game.gigs.left = 0.05
	await wait(0.4)
	ok("too slow pays nothing", game.gigs.on == "" and game.money == had)
	q = await begin("be")
	await put(q.global_position + Vector3(0, 0.1, 1.0))
	p.thief.copy(q)
	ok("wearing the face they lent him", await until(4.0, func() -> bool: return p.thief.look() == q.look()))
	await wait(0.3)
	await put(game.hud.mark + Vector3(1.4, 0.1, 0))
	print("     goal: ", game.hud.goal)
	ok("a boss who falls for it", await until(16.0, func() -> bool: return game.gigs.on == "") and game.money == had + 160)
	ok("the story can wait: %d s" % int(game.story.rest), game.story.rest >= 0.0)


func two() -> void:
	var had := game.money
	var q := await begin("wallet")
	var rat: Person = game.gigs._held[0]
	ok("somebody has it", rat.wallet > 0 and game.hud.goal.contains(rat.face_name))
	await put(rat.global_position + Vector3(0, 0.1, 1.0))
	p.thief.bag.append({"name": "Wallet", "worth": rat.rob()})
	await wait(0.2)
	ok("now take it back", game.hud.goal.begins_with("Take it back"))
	await put(q.global_position + Vector3(0, 0.1, 1.2))
	await wait(0.2)
	ok("the right person got it back", game.gigs.on == "" and game.money == had + 110)
	p.thief.bag.clear()
	had = game.money
	q = await begin("drive")
	var c := game.traffic.make("sedan", q.global_position + Vector3(0, 0, 5.2), 0.0)
	game.drive_off(c)
	await wait(1.0)
	ok("in he gets, and here they come", not q.visible and game.heat >= 2 and p.car == c)
	game._calm()
	await wait(0.3)
	ok("somewhere to drop him", game.hud.goal.begins_with("Drop"))
	c.global_position = game.hud.mark
	c.velocity = Vector3.ZERO
	await wait(0.4)
	ok("the ride is paid ($%d)" % (game.money - had), game.gigs.on == "" and game.money > had + 180 and q.visible)
	p.get_out()
	await wait(0.4)
	# the toys
	game.own["smoke"] = 2
	await put(Vector3(-46, 0.2, 0))
	var cop: Person = game._cops()[0]
	cop.global_position = Vector3(-46, 0.2, 6)
	cop.body.rotation.y = PI
	game.accuse(p.thief.look(), p.global_position, 2)
	cop.set_physics_process(false)
	cop.mood = Person.CHASE
	await wait(0.1)
	ok("he is looking right at him", cop.sees(p))
	Input.action_press("throw")
	await wait(0.1)
	Input.action_release("throw")
	ok("smoke: gone", not cop.sees(p) and int(game.own.smoke) == 1 and cop.mood != Person.CHASE)
	await wait(0.5)
	game.menu.open("toys")
	ok("Dre sells toys", game.menu.rows.size() == 8)
	game.menu.close()
