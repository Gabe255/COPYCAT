extends "res://tests/shop.gd"
## Somebody's home: in by the window, soft feet, the duck, waking them up, being their dream, and being seen.
## PART=1 nobody ever knows, PART=2 they wake up.


func enter(d: Array) -> void:
	ok("the window says CLIMB IN", await do("CLIMB IN", d[3] + Vector3(0, 0.9, 0), d[3] + Vector3(sin(d[4]), 0, cos(d[4])) * 0.9, 1.0))
	await until(3.0, func() -> bool: return game.doors.now != null and not game.doors.moving)
	await wait(0.3)


## Walk in a straight line with the stick, sneaking or not.
func walk(to: Vector3, secs: float, run := false) -> void:
	for i in roundi(secs * 60):
		if run and i == 4:
			Input.action_press("run")
		var off := to - p.global_position
		if Vector2(off.x, off.z).length() < 0.25:
			break
		p.yaw = atan2(-off.x, -off.z)
		p._yaw_to = p.yaw
		Input.action_press("forward", 1.0)
		await get_tree().physics_frame
	Input.action_release("forward")
	Input.action_release("run")
	await wait(0.2)


func quiet(_door: Array, outside: int) -> void:
	var door: Array = City.at("doors").filter(func(d: Array) -> bool: return d[1] == "flat")[0]
	await enter(door)
	var r: Flat = game.doors.now
	ok("he is in, by the window", r != null and p.global_position.distance_to(r.spot(r.marks.start)) < 0.8)
	ok("somebody is asleep", r.them.asleep and r.them.body.down and game.people.size() == 1)
	await wait(1.5)
	await snap()
	p.sneaking = true
	await tap("sneak") if not p.sneaking else null
	await walk(r.spot([1.4, 4.4]), 6.0)
	ok("soft feet: barely a stir (%.2f)" % r.stir, r.stir < 0.2 and not r.up)
	p.global_position = r.spot([-1.9, 7.0])
	await wait(0.4)
	aim(r.them.global_position)
	await snap()
	var them := r.them
	ok("can take their face", p.thief.touching == them)
	await tap("copy", 0.1)
	await wait(1.6)
	ok("wearing the owner", p.thief.look() == them.look())
	var got := 0
	for l: Dictionary in r.stock.duplicate():
		var at: Vector3 = l.node.global_position
		for off: Vector3 in [Vector3(0, 0, 0.75), Vector3(0.75, 0, 0), Vector3(0, 0, -0.75), Vector3(-0.75, 0, 0)]:
			if l.there and r.box.has_point(Vector3(at.x, 40.5, at.z) + off):
				r.stir = 0.0
				if await do("TAKE", at, Vector3(at.x, 40.05, at.z) + off):
					got += 1
	ok("took everything that was there (%d of %d)" % [got, r.stock.size()], got == r.stock.size() and got >= 3)
	var before := p.thief.worth()
	r.stir = 0.0
	ok("still asleep", r.them.asleep)
	ok("out by the window", await do("CLIMB OUT", r.spot([r.marks.back[0], r.marks.back[1] + 0.6], 1.0), r.spot([r.marks.back[0], r.marks.back[1] - 0.3])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	await wait(0.3)
	ok("under the window again", p.global_position.distance_to(door[3]) < 2.0 and game.people.size() == outside)
	ok("clean, and paid for it", game.heat == 0 and p.thief.worth() > before)


func loud(_door: Array, outside: int) -> void:
	var door: Array = City.at("doors").filter(func(d: Array) -> bool: return d[1] == "flat")[1]
	await enter(door)
	var r: Flat = game.doors.now
	# their face first, while they are asleep
	p.global_position = r.spot([-1.9, 7.0])
	await wait(0.3)
	await tap("copy", 0.1)
	await wait(1.4)
	ok("wearing them, nobody saw", p.thief.look() == r.them.look() and r.them.asleep)
	# the duck
	p.global_position = r.spot([-1.35, 5.75])
	await wait(0.2)
	ok("the duck squeaks (%.2f)" % r.stir, r.stir > 0.25)
	await wait(0.4)
	aim(r.spot([-1.35, 5.75], 0.1))
	await snap()
	# running about
	p.sneaking = false
	p.global_position = r.spot([-0.4, 3.2])
	for i in 6:
		await walk(r.spot([3.2, 3.2] if i % 2 == 0 else [-0.4, 3.2]), 1.5, true)
		if r.up or r._fooled:
			break
	ok("running wakes them", r.up or r._fooled > 0)
	if r._fooled == 0:
		p.global_position = r.them.global_position + r.them.body.global_basis.z * 1.6
	await until(4.0, func() -> bool: return r._fooled > 0)
	ok("they think it's a dream", r._fooled == 1 and not r.rung)
	aim(r.them.chest())
	await snap()
	p.global_position = r.spot([3.6, 2.0])
	ok("back to bed", await until(14.0, func() -> bool: return r.them.asleep))
	await wait(1.0)
	ok("in the bed", r.them.global_position.distance_to(r.spot([r.marks.bed[0], r.marks.bed[1]], 0.5)) < 0.6)
	# as himself
	p.thief.become(0)
	await wait(1.0)
	r._louder(1.0)
	await wait(2.5)
	p.global_position = r.them.global_position + r.them.body.global_basis.z * 1.8
	await until(6.0, func() -> bool: return r.rung)
	ok("seen as himself: they scream and call it in", r.rung and r.coming > 10.0)
	aim(r.them.chest())
	await snap()
	ok("out by the front door", await do("LEAVE", r.spot([r.marks.door[0], 0.1], 0.9), r.spot([r.marks.door[0], 0.9])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	await wait(0.3)
	ok("back outside and wanted", game.heat >= 1 and game.people.size() >= outside)
