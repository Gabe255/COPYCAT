extends "res://tests/gems.gd"
## Locks and the bank. PART=1: a slim jim, a smashed window, the front way in, the manager's face, the vault and the little doors. PART=2: at night, round the back.


func shop() -> Array:
	return City.at("doors").filter(func(d: Array) -> bool: return d[1] == "bank")[0]


## Works the lock he is at. True if it gave.
func work(miss := false) -> bool:
	var k := game.picks
	var t := 0.0
	await wait(0.4)
	if miss:
		while absf(k.at - k.goal) < Picks.NEAR + 0.1:
			await get_tree().physics_frame
		await tap("act", 0.03)
		await wait(0.1)
	while k.pins > 0 and t < 20.0:
		t += 1.0 / 60.0
		if absf(k.at - k.goal) < 0.05 and k._wait <= 0.0:
			await tap("act", 0.03)
			await wait(0.1)
		await get_tree().physics_frame
	return t < 20.0


func quiet(_door: Array, outside: int) -> void:
	game.people.map(func(q: Person) -> void: q.set_physics_process(false); q.global_position.y -= 30.0)
	var c: Car = game.traffic.cars[0]
	ok("most parked cars are locked", game.traffic.cars.filter(func(k: Car) -> bool: return k.locked).size() >= 9 and c.locked)
	p.global_position = c.door(1.0) + Vector3(0, 0.2, 0)
	await wait(0.3)
	ok("a slim jim (%s)" % p.thief.target.get("verb", ""), p.thief.target.get("verb", "") == "SLIM JIM")
	Input.action_press("act")
	await until(2.0, func() -> bool: return game.picks.pins > 0)
	Input.action_release("act")
	ok("two pins", game.picks.pins == 2)
	await wait(0.4)
	await snap()
	ok("it gives, and he is in", await work() and not c.locked)
	await until(2.0, func() -> bool: return p.car == c)
	ok("no alarm, nobody saw", p.car == c and c.alarm <= 0.0 and game.heat == 0)
	p.get_out()
	await wait(0.5)
	var v: Car = game.traffic.cars[1]
	p.global_position = v.door(1.0) + Vector3(0, 0.2, 0)
	p.turn_to(v.global_position)
	p.gun.now = ""
	await wait(0.3)
	await tap("fire", 0.05)
	await wait(0.5)
	ok("or his fist: open, and very loud", not v.locked and v.alarm > 5.0)
	game._calm()
	game.life.absolute_minute = 12 * 60
	await wait(0.2)
	await enter(shop())
	var r: Bank = game.doors.now
	ok("the bank, at noon", r != null and not r.closed and r.box.has_point(p.global_position))
	ok("two tellers, a manager, three guards, a queue (%d)" % game.people.size(), game.people.size() == 11 and game.people.filter(func(q: Person) -> bool: return q.guard).size() == 3)
	await wait(1.6)
	await snap()
	p.global_position = r.spot([-2.6, 5.4])
	p.yaw = -0.5
	p._yaw_to = -0.5
	await wait(0.6)
	await snap()
	frozen(r)
	p.global_position = r.boss.global_position + Vector3(0, 0, -1.1)
	p.thief.copy(r.boss)
	await wait(1.6)
	ok("wearing the manager", p.thief.look() == r.boss.look())
	p.global_position = r.spot([1.2, 9.3])
	p.yaw = -0.7
	p._yaw_to = -0.7
	await wait(0.6)
	await snap()
	ok("the vault knows that face", await do("OPEN", r.spot([r.marks.safe[0], r.marks.safe[1] + 0.65], 1.0), r.spot([r.marks.safe[0], r.marks.safe[1] - 0.1])))
	await wait(2.6)
	ok("open", r._safe_open and r._bolt.disabled)
	p.global_position = r.spot([2.2, 9.2])
	p.yaw = 0.0
	p._yaw_to = 0.0
	await snap()
	Input.action_press("forward")
	await wait(1.7)
	Input.action_release("forward")
	ok("he can walk in", -(p.global_position.z - Inside.AT.z) > 11.2)
	await wait(0.5)
	await snap()
	ok("cash", await do("TAKE", r.spot([1.0, 14.22], 0.9), r.spot([1.0, 13.3])))
	var b: Array = r.marks.boxes[2]
	ok("a little door", await do("PICK", r.spot([b[0] - 0.3, b[1]], 1.2), r.spot([b[0] - 0.8, b[1]])))
	ok("three pins, one slip on the way", await work(true))
	await wait(0.6)
	await snap()
	ok("somebody's diamonds", await do("TAKE", r.spot([b[0], b[1]], b[2]), r.spot([b[0] - 0.8, b[1]])))
	ok("out the back", await do("SLIP OUT", r.spot([r.marks.back[0] - 0.6, r.marks.back[1]], 0.9), r.spot([r.marks.back[0] + 0.5, r.marks.back[1]])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	ok("clean, and in the alley behind it", game.heat == 0 and p.global_position.distance_to(shop()[5][0]) < 2.5 and game.people.size() == outside)


func loud(_door: Array, _outside: int) -> void:
	game.people.map(func(q: Person) -> void: q.set_physics_process(false); q.global_position.y -= 30.0)
	game.life.absolute_minute = 23 * 60
	var d := shop()
	p.global_position = d[3] + Vector3(0, 0.1, -5.5)
	p.yaw = PI
	p._yaw_to = PI
	await wait(0.6)
	await snap()
	p.global_position = d[5][0] + Vector3(0, 0.1, 3.0)
	p.yaw = 0.0
	p._yaw_to = 0.0
	await wait(0.6)
	await snap()
	p.global_position = d[5][0] + Vector3(0, 0.1, 0.9)
	await wait(0.3)
	ok("a back door (%s)" % p.thief.target.get("verb", ""), p.thief.target.get("verb", "") == "PICK")
	Input.action_press("act")
	await until(2.0, func() -> bool: return game.picks.pins > 0)
	Input.action_release("act")
	await wait(0.3)
	await snap()
	ok("five pins", game.picks.pins == 5 and await work())
	await until(3.0, func() -> bool: return game.doors.now != null and not game.doors.moving)
	var r: Bank = game.doors.now
	ok("in, after hours", r != null and r.closed and r.box.has_point(p.global_position))
	ok("only the guards are (%d)" % game.people.size(), game.people.size() == 3 and game.people.all(func(q: Person) -> bool: return q.guard))
	ok("and he is not supposed to be", not r.allowed(p.thief.look(), p.global_position) and r.allowed("people/officer_1", p.global_position))
	await wait(0.6)
	await snap()
	game.people[0].global_position = r.spot([-3.2, 6.0])
	game.people[0].set_physics_process(true)
	game.people[0].facing = 0.0
	game.people[0].body.rotation.y = 0.0
	game.people[0].round = [[r.spot([-3.2, 6.0]), 0.0, 30.0]]
	game.people[0]._leg = 0
	game.people[0]._goal = Vector3.INF
	p.global_position = r.spot([-3.2, 3.4])
	await until(6.0, func() -> bool: return r.rung)
	await snap()
	ok("a guard who sees him rings it in", r.rung and game.heat >= 2)
	r.coming = minf(r.coming, 0.5)
	await until(3.0, func() -> bool: return r._stormed)
	ok("three stars for a bank", game.heat >= 3)
