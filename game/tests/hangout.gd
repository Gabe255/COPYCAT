extends "res://tests/shop.gd"
## Last Token and Loose Change Laundry, with real buttons. PART=1 the arcade, PART=2 the laundromat. OUT=folder for pictures.


func quiet(_door: Array, _outside: int) -> void:
	await enter(City.at("doors").filter(func(d: Array) -> bool: return d[1] == "arcade")[0])
	var r: Hangout = game.doors.now
	ok("he is in the arcade", r != null and r.box.has_point(p.global_position) and p.is_on_floor())
	await wait(1.5)
	await snap()
	p.global_position = r.spot([-3.0, 1.4])
	aim(r.spot([2.5, 8.0], 1.2))
	await wait(0.6)
	await snap()
	game.money = 50
	ok("PLAY Getaway", await do("PLAY", r.spot(r.marks.play, 1.0), r.spot([0.0, 4.1])) or r.dial.get("play", "") == "drive")
	ok("two dollars gone", game.money == 48)
	await wait(0.5)
	r.dial.next = 3.4
	await tap("right", 0.12)
	ok("he steers", r.dial.lane == 3)
	r.dial.cars = [[0.0, 0.1, 0, 0], [1.0, 0.45, 2, 0], [4.0, 0.3, 3, 0], [2.0, 0.6, -1, 0]]
	await wait(0.2)
	await snap()
	var was: float = r.dial.get("honks", 0)
	if not r.dial.over:
		await tap("act")
		ok("he honks", r.dial.honks == was - 1)
	r.dial.far = 50.0
	r.dial.cars = [[float(r.dial.lane), 0.80, 1, 0]]
	r.dial.x = float(r.dial.lane)
	await wait(0.3)
	ok("a crash ends it", r.dial.over and game.own.get("best", 0) > 4200)
	ok("Lex is beaten: $250", game.money == 298)
	await wait(1.0)
	await snap()
	await tap("jump")
	ok("and he can walk away", r.dial.is_empty())
	await wait(0.3)
	ok("PLAY the claw", await do("PLAY", r.spot(r.marks.claw, 1.0), r.spot([2.75, 6.3])) or r.dial.get("play", "") == "claw")
	await wait(0.5)
	r.dial.toys[2][0] = r.dial.x
	r.dial.t = asin(clampf(r.dial.x / 0.92, -1.0, 1.0))
	r.set_physics_process(false)
	Input.action_press("act")
	r._listen(0.0)
	Input.action_release("act")
	r.dial.toys[2][0] = r.dial.x
	r.set_physics_process(true)
	await wait(1.0)
	await snap()
	await wait(1.0)
	ok("it comes up with something", r.dial.over and p.thief.bag.size() == 1)
	await tap("jump")
	ok("KICK the change machine", await do("KICK", r.spot(r.marks.change, 1.0), r.spot([3.75, 6.7])) and game.money > 293)
	ok("LEAVE", await do("LEAVE", r.spot([r.marks.door[0], 0.1], 0.9), r.spot([0.0, 1.3])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	ok("back on the street", game.doors.now == null and p.global_position.y < 2.0)


func loud(_door: Array, _outside: int) -> void:
	await enter(City.at("doors").filter(func(d: Array) -> bool: return d[1] == "wash")[0])
	var r: Hangout = game.doors.now
	ok("he is in the laundromat", r != null and r.box.has_point(p.global_position) and p.is_on_floor())
	await wait(1.5)
	await snap()
	p.global_position = r.spot([3.0, 1.2])
	aim(r.spot([-1.5, 8.0], 1.2))
	await wait(0.6)
	await snap()
	game.money = 100
	game.heat = 2
	game.hot["people/guy_1"] = 60.0
	game.doors.grudge["wb_deli"] = {"people/guy_1": true}
	ok("WASH", await do("WASH", r.spot(r.marks.washer, 0.9), r.spot([-3.4, 3.5])))
	await until(4.0, func() -> bool: return not game.doors.moving)
	ok("nobody remembers him, for $90", game.heat == 0 and game.hot.is_empty() and game.doors.grudge.wb_deli.is_empty() and game.money == 10)
	ok("CHECK the pockets", await do("CHECK", r.spot(r.marks.dryers[0], 1.0), r.spot([r.marks.dryers[0][0], 7.2])) and game.money > 10)
	ok("only once", p.thief.target.get("verb", "") != "CHECK")
	p.health = 20.0
	game.money = 20
	ok("BUY a snack", await do("BUY", r.spot(r.marks.snacks, 1.0), r.spot([-4.2, 1.9])) and p.health == 70.0 or p.health > 69.0 and game.money == 17)
	p.health = 1000.0
	p.thief.bag.append({"name": "Watch", "worth": 100})
	ok("CASH IN with Miss Pearl", await do("CASH IN", r.spot(r.marks.ask, 1.0), r.spot([3.0, 4.9])) and p.thief.bag.is_empty() and game.money == 97)
	await snap()
	ok("SLIP OUT", await do("SLIP OUT", r.spot([r.marks.back[0] - 0.6, r.marks.back[1]], 0.9), r.spot([-4.1, 7.0])))
	ok("Miss Pearl is a lady", r.clerk.body.who == "people/lady")
