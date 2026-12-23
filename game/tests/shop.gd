extends Node3D
## The corner shop, with real buttons: in by the door, small things, the till, a hold-up, the safe, the alarm, and out again.
## PART=1 quiet and the safe, PART=2 loud. OUT=folder for pictures.

var game: Game
var p: Player
var bad := 0
var shots := 0


func ok(what: String, yes: bool) -> void:
	bad += 0 if yes else 1
	print(("ok   " if yes else "FAIL ") + what)


func wait(secs: float) -> void:
	for i in roundi(secs * 60):
		await get_tree().physics_frame


func tap(what: String, secs := 0.1) -> void:
	Input.action_press(what)
	await wait(secs)
	Input.action_release(what)
	await wait(0.06)


func until(secs: float, done: Callable) -> bool:
	for i in roundi(secs * 60):
		if done.call():
			return true
		await get_tree().physics_frame
	return done.call()


## Stand by it, look at it, hold the button.
func do(verb: String, at: Vector3, from: Vector3, secs := 3.0) -> bool:
	p.global_position = from
	p.velocity = Vector3.ZERO
	aim(at)
	p.face(p.yaw + PI)
	await wait(0.25)
	if p.thief.target.get("verb", "") != verb:
		print("     found ", p.thief.target.get("verb", "nothing"), " ", p.thief.target.get("name", ""), " instead of ", verb)
		return false
	var was: Object = p.thief.target.node
	Input.action_press("act")
	var done := await until(secs, func() -> bool: return game.doors.moving or p.thief.target.get("node") != was)
	Input.action_release("act")
	await wait(0.1)
	return done


func aim(at: Vector3) -> void:
	var to := p.cam.global_position.direction_to(at) if p.cam.global_position.distance_to(p.global_position) < 6.0 else p.global_position.direction_to(at)
	p.yaw = atan2(-to.x, -to.z)
	p.pitch = asin(to.y)
	p._yaw_to = p.yaw
	p._pitch_to = p.pitch


func snap() -> void:
	if not OS.get_environment("OUT"):
		return
	RenderingServer.render_loop_enabled = true
	for i in 4:
		await get_tree().process_frame
	for q in game.people:
		for i in 50:
			q.body._process(1.0 / 60.0)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/s%s%d.png" % [OS.get_environment("PART"), shots])
	shots += 1
	RenderingServer.render_loop_enabled = false


func enter(d: Array) -> void:
	var out := Vector3(sin(d[4]), 0, cos(d[4]))
	ok("the door says GO IN", await do("GO IN", d[3] + Vector3(0, 0.9, 0), d[3] + out * 0.9, 1.0))
	await until(3.0, func() -> bool: return game.doors.now != null and not game.doors.moving)
	await wait(0.3)


func _ready() -> void:
	seed(7)
	RenderingServer.render_loop_enabled = false
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	await wait(0.5)
	p.health = 1000.0
	var door: Array = City.at("doors")[0]
	var outside := game.people.size()
	if OS.get_environment("PART") != "2":
		await quiet(door, outside)
	else:
		await loud(door, outside)
	print("RESULT ", bad, " bad")
	get_tree().quit()


func quiet(door: Array, outside: int) -> void:
	await enter(door)
	var r := game.doors.now
	ok("he is in the shop", r != null and r.box.has_point(p.global_position))
	ok("only the shop's people exist", game.people.size() == 4)
	ok("floor under him", p.is_on_floor())
	await wait(3.0)
	ok("they walk about", r.boss.global_position.y > 39.5 and r.boss.global_position.distance_to(r.spot(r.marks.boss)) < 9.0)
	await snap()
	# something small, with nobody looking
	for q in game.people:
		q.set_process(false)
		q.set_physics_process(false)
		q.body.rotation.y = 0.0
		q.global_position = r.spot([3.9, 0.6 + 0.6 * game.people.find(q)])
	var l: Dictionary = r.stock[1]
	var at: Vector3 = r.spot([l.node.get_aabb().get_center().x, -l.node.get_aabb().get_center().z]) if l.node.position == Vector3.ZERO else l.node.global_position
	var took := false
	for off: Vector3 in [Vector3(0.8, 0, 0), Vector3(-0.8, 0, 0), Vector3(0, 0, 0.8), Vector3(0, 0, -0.8)]:
		if not took:
			took = await do("TAKE", at, Vector3(at.x, 40.05, at.z) + off) 
	ok("took " + l.name, took and p.thief.worth() == l.worth)
	# the till, from behind the counter
	ok("the till, behind their backs", await do("EMPTY", r.spot(r.marks.till, r.marks.till[2]), r.spot(r.marks.clerk)))
	ok("the till paid", p.thief.worth() == l.worth + 208)
	# the safe, by ear
	ok("at the safe", await do("OPEN", r.spot(r.marks.safe, 0.7), r.spot([r.marks.safe[0] + 0.75, r.marks.safe[1] - 0.45])) or not r.dial.is_empty())
	ok("the dial is up", not r.dial.is_empty())
	await wait(0.5)
	await snap()
	var tries := 0
	while not r.dial.is_empty() and tries < 12:
		await until(6.0, func() -> bool: return absf(wrapf(r.dial.a - r.dial.goal, -PI, PI)) < 0.12)
		await tap("act", 0.05)
		tries += 1
	ok("three clicks and it opens (%d tries)" % tries, r._safe_open and tries <= 4)
	ok("the safe paid", p.thief.worth() == l.worth + 208 + 640)
	await wait(0.8)
	await snap()
	var before := p.thief.worth()
	ok("out by the back", await do("SLIP OUT", r.spot([r.marks.back[0] - 0.6, r.marks.back[1]], 0.9), r.spot([r.marks.back[0] + 0.5, r.marks.back[1]])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	await wait(0.3)
	ok("back in the city, everybody is there", game.people.size() == outside and p.global_position.y < 3.0)
	ok("away from the front door", p.global_position.distance_to(door[3]) > 10.0)
	ok("nobody is after him", game.heat == 0)
	ok("paid extra for a clean job", p.thief.worth() == before + int((before) * 0.25 / 5) * 5)
	# what is gone stays gone for a while
	await enter(door)
	r = game.doors.now
	ok("the till is still empty", r != null and game.doors.gone(door[0], "till") and r.stock.size() == 3)
	# as the owner, the back room is his
	for f in [r.boss]:
		p.thief.copy(f)
	await wait(1.6)
	ok("wearing the owner", r.roles.get(p.thief.look(), "") == "boss" and r.allowed(p.thief.look(), r.spot(r.marks.safe)))
	ok("out by the front", await do("LEAVE", r.spot([r.marks.door[0], 0.1], 0.9), r.spot([r.marks.door[0], 1.0])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	ok("on the pavement", p.global_position.distance_to(door[3]) < 2.5)


func loud(door: Array, outside: int) -> void:
	p.gun.give("pistol", 30)
	await enter(door)
	var r := game.doors.now
	await wait(0.5)
	p.global_position = r.spot(r.marks.ask)
	Input.action_press("aim")
	for i in 60:
		aim(r.clerk.chest())
		await get_tree().physics_frame
	ok("hands up", r.clerk.hands > 0.0 and r.held)
	ok("the customers are on the floor", game.people.any(func(q: Person) -> bool: return q != r.clerk and q.fear > 0.0))
	await wait(1.0)
	await snap()
	var brave := false
	for i in 60 * 14:
		aim(r.clerk.chest())
		if r.reach > 0.0 and not brave:
			brave = true
			await wait(0.3)
			await snap()
			await tap("act", 0.05)
			ok("a shout stops him", r.reach <= 0.0 and not r.rung)
		if r.fill >= 1.0:
			break
		await get_tree().physics_frame
	ok("he got brave once", brave)
	ok("the bag is full", r.fill >= 1.0 and p.thief.worth() >= 240)
	for i in 60 * 4:
		aim(r.clerk.chest())
		await get_tree().physics_frame
	ok("he blurts out the numbers", r.knows)
	await snap()
	Input.action_release("aim")
	await until(5.0, func() -> bool: return r.rung)
	ok("look away and he rings", r.rung and r.coming > 20.0)
	ok("they know that face now", game.doors.grudge.get(door[0], {}).has(p.thief.look()))
	ok("the numbers open the safe", await do("OPEN", r.spot(r.marks.safe, 0.7), r.spot([r.marks.safe[0] + 0.75, r.marks.safe[1] - 0.45])))
	ok("open", r._safe_open)
	await snap()
	r.coming = 0.5
	await wait(1.5)
	ok("the police come in by the door", game.people.filter(func(q: Person) -> bool: return q.cop).size() >= 2)
	ok("wanted", game.heat >= 2)
	p.global_position = r.spot([0.6, 3.2])
	await wait(1.2)
	await snap()
	ok("out by the back", await do("SLIP OUT", r.spot([r.marks.back[0] - 0.6, r.marks.back[1]], 0.9), r.spot([r.marks.back[0] + 0.5, r.marks.back[1]])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	await wait(0.3)
	ok("back in the city, still wanted", game.heat >= 2 and game.people.size() >= outside and p.global_position.y < 3.0)
	ok("the shop is shut", game.doors.gone(door[0], "shut"))
	# caught inside: the room has to go away too
	game.heat = 0
	game.hot.clear()
	game.doors.took.clear()
	await wait(0.2)
	await game.doors.go_in(door)
	await wait(0.3)
	game.caught(game.people[0])
	await until(6.0, func() -> bool: return game.doors.now == null)
	await wait(1.0)
	ok("arrested in the shop, wakes up in the city", game.doors.now == null and p.global_position.y < 5.0 and p.cam.environment == null)
