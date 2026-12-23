extends "res://tests/gems.gd"
## The wall at Dre's and the three jobs on it. PART=1 be the owner (with Kai), 2 smash and grab (Jade), 3 the switch (Dre), 0 pictures of the board.


func _ready() -> void:
	seed(7)
	RenderingServer.render_loop_enabled = false
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	game.story.step = 99
	game.side.open()
	await wait(0.5)
	p.health = 1000.0
	var part := OS.get_environment("PART")
	var at: Array = City.at("wall")
	var front := Vector3(sin(at[1]), 0, cos(at[1]))
	if part == "0":
		for far in [2.2, 4.5]:
			p.global_position = at[0] + front * far
			p.face(at[1])
			await wait(0.6)
			await snap()
		game.menu.open("wall")
		for i in 3:
			await get_tree().create_timer(1.2, true).timeout
			game.heist.who = ["kai", "jade", "none"][i]
			game.menu.visible = true
			await snap()
			game.menu._next(1, "way")
		game.menu.close()
	else:
		ok("the board offers it", await do("PLAN", at[0] + front * 0.5 + Vector3(0, 0.9, 0), at[0] + front * 1.3, 0.6) or game.menu.page == "wall")
		game.menu.close()
		await wait(0.3)
		var h := game.heist
		h.way = ["quiet", "loud", "switch"][int(part) - 1]
		h.who = ["kai", "jade", "dre"][int(part) - 1]
		h.go()
		await wait(0.5)
		ok("on the job", h.on and game.hud.goal != "")
		await call("_" + h.way, h)
		await until(6.0, func() -> bool: return game.heat == 0)
		print("     ", game.hud.goal, " bag ", p.thief.worth())
		p.global_position = City.at("drop") + Vector3(0, 0.1, 0.6)
		await until(3.0, func() -> bool: return not h.on)
		var want: int = {"quiet": 3105, "loud": 0, "switch": 4210}[h.way]
		ok("paid $%d" % game.money, not h.on and h.done == 1 and (game.money == want if want else game.money > 3000))
		ok("the bag is empty", p.thief.bag.is_empty())
		await snap()
		ok("not again tonight", game.doors.gone(h.place[0], "wall"))
	print("RESULT ", bad, " bad")
	get_tree().quit()


func _in(h: Heist) -> Gems:
	await enter(h.place)
	return game.doors.now


func _leave(verb: String, r: Gems) -> void:
	var m: Array = [r.marks.door[0], 0.1] if verb == "LEAVE" else [r.marks.back[0] - 0.6, r.marks.back[1]]
	ok("out: " + verb, await do(verb, r.spot([m[0], m[1]], 0.9), r.spot([m[0], m[1] + 0.9]) if verb == "LEAVE" else r.spot([m[0] + 1.1, m[1]])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	await wait(0.3)


func _quiet(h: Heist) -> void:
	ok("the owner is out", h.owner_ != null and h.owner_.global_position.y < 3.0)
	p.global_position = h.owner_.global_position + Vector3(0.9, 0, 0)
	await wait(0.2)
	await tap("copy", 0.1)
	await wait(1.6)
	ok("got the face", p.thief.look() == h.owner_.look())
	await wait(0.3)
	await snap()
	var r := await _in(h)
	ok("no owner inside", r != null and r.boss == null)
	await wait(1.0)
	await snap()
	ok("Kai rings the shop", await until(12.0, func() -> bool: return r.clerk.round.size() == 1))
	await wait(3.0)
	await snap()
	ok("the keys", await do("UNLOCK", r.spot(r.marks.glass[4], 1.45), by(r, 4)))
	ok("the diamond", await do("TAKE", r.spot(r.marks.glass[4], 1.1), by(r, 4), 4.0))
	await wait(0.3)
	print("     ", game.hud.goal)
	await _leave("LEAVE", r)
	ok("nobody knows", game.heat == 0)


func _loud(h: Heist) -> void:
	ok("Jade's car is there", h.ride != null and h.ride.kind == "sports")
	await wait(1.0)
	var r := await _in(h)
	for q in game.people:
		if q.guard:
			q.struck(500.0, Vector3.ZERO, p)
	for i in [4, 0, 1, 3, 2]:
		p.global_position = by(r, i)
		var to: Vector3 = r.spot(r.marks.glass[i]) - p.global_position
		p.face(atan2(-to.x, -to.z))
		await wait(0.2)
		await tap("fire", 0.05)
		await wait(0.2)
		if not await do("TAKE", r.spot(r.marks.glass[i], 0.98), by(r, i), 4.0):
			ok("take %d" % i, false)
		if i == 0:
			await snap()
	ok("everything", r.shut.count(false) == 5 and p.thief.worth() == 1800 + 420 + 560 + 480 + 440)
	await wait(0.2)
	print("     ", game.hud.goal, " police in ", r.coming)
	await _leave("SLIP OUT", r)
	await wait(0.3)
	ok("wanted", game.heat >= 2)
	print("     ", game.hud.goal)
	p.global_position = h.ride.global_position + h.ride.global_basis.z * 1.7
	await wait(0.3)
	await snap()
	await tap("act", 1.6)
	await wait(0.5)
	ok("in the car", p.car == h.ride)
	print("     ", game.hud.goal)
	game.heat = 0
	game.hot.clear()
	await wait(0.2)
	p.get_out()


func _switch(h: Heist) -> void:
	var box: Vector3 = game.hud.mark
	await wait(0.2)
	box = game.hud.mark
	ok("the fake", await do("TAKE", box, box + Vector3(0.7, 0, 0), 2.0))
	await wait(0.3)
	var r := await _in(h)
	frozen(r)
	await wait(0.2)
	ok("swap it", await do("SWAP", r.spot(r.marks.glass[4], 1.45), by(r, 4), 4.0))
	ok("still a diamond under there", h.swapped and r.piece("take4").visible and not r.rung)
	await wait(0.2)
	await snap()
	for q in game.people:
		q.global_position.z = r.spot([0, 5.6]).z
	await _leave("LEAVE", r)
	ok("nobody knows", game.heat == 0)
