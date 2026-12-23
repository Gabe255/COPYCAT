extends "res://tests/shop.gd"
## The jeweler. PART=1: a case with patience, the owner's face, the vault. PART=2: a fist, the alarm, and running for it.


func shop() -> Array:
	return City.at("doors").filter(func(d: Array) -> bool: return d[1] == "gems")[0]


func frozen(r: Inside) -> void:
	for q in game.people:
		q.set_process(false)
		q.set_physics_process(false)
		q.body.rotation.y = 0.0
		q.global_position = r.spot([-0.6 + 0.6 * game.people.find(q), 0.6])


## Where he stands to get at a case: the room side of it.
func by(r: Gems, i: int) -> Vector3:
	var g: Array = r.marks.glass[i]
	return r.spot([g[0] - signf(g[0]) * 0.85, g[1]]) if i < 4 else r.spot([g[0], g[1] - 0.95])


func quiet(_door: Array, outside: int) -> void:
	await enter(shop())
	var r: Gems = game.doors.now
	ok("he is at the jeweler's", r != null and r.box.has_point(p.global_position))
	ok("a clerk, an owner, a guard, two customers", game.people.size() == 5 and game.people.any(func(q: Person) -> bool: return q.guard))
	ok("nothing to grab while the glass is shut", r.stock.size() == 8 and r.shut.count(true) == 5 and not game.loot.any(func(l: Dictionary) -> bool: return l.name == "The Encore"))
	await wait(2.0)
	await snap()
	frozen(r)
	ok("a case, slowly", await do("EASE OPEN", r.spot(r.marks.glass[0], 0.98), by(r, 0), 5.0))
	ok("open, and nobody heard", not r.shut[0] and not r.rung)
	ok("the rings", await do("TAKE", r.stock[0].node.get_aabb().get_center() * r.stock[0].node.global_basis.inverse() + r.stock[0].node.global_position, by(r, 0)))
	ok("worth it", p.thief.worth() == r.stock[0].worth)
	ok("the vault door is shut", r._bolt.disabled == false)
	# the owner, now
	p.global_position = r.boss.global_position + Vector3(0, 0, -1.1)
	p.thief.copy(r.boss)
	await wait(1.6)
	ok("wearing the owner", p.thief.look() == r.boss.look())
	ok("the owner has keys", await do("UNLOCK", r.spot(r.marks.glass[4], 1.45), by(r, 4)))
	await wait(0.5)
	await snap()
	ok("the vault knows that face", await do("OPEN", r.spot([2.3, 7.6], 1.0), r.spot([2.3, 6.95])))
	await wait(1.4)
	ok("open, no dial", r._safe_open and r.dial.is_empty() and r._bolt.disabled)
	await snap()
	p.global_position = r.spot([2.3, 6.95])
	p.yaw = 0.0
	p._yaw_to = 0.0
	Input.action_press("forward")
	await wait(1.6)
	Input.action_release("forward")
	ok("he can walk in", -(p.global_position.z - Inside.AT.z) > 8.4)
	await snap()
	var g: Dictionary = r.stock[5]
	ok("gold", await do("TAKE", r.spot([1.3, 10.06], 0.99), r.spot([1.3, 9.2])))
	ok("out the back", await do("SLIP OUT", r.spot([r.marks.back[0] - 0.6, r.marks.back[1]], 0.9), r.spot([r.marks.back[0] + 0.5, r.marks.back[1]])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	ok("clean", game.heat == 0 and game.people.size() == outside and g.worth > 0)
	await enter(shop())
	r = game.doors.now
	ok("what he took is still gone, what he left is back under glass", r != null and not r.shut[0] and r.shut[1] and r.shut[4] and r._safe_open)


func loud(_door: Array, _outside: int) -> void:
	await enter(shop())
	var r: Gems = game.doors.now
	await wait(0.6)
	for q in game.people:                                         # somebody dealt with him first
		if q.guard:
			q.struck(500.0, Vector3.ZERO, p)
	p.global_position = by(r, 4)
	p.face(0.0)
	await wait(0.3)
	ok("close enough to smash", r.near_glass == 4)
	await snap()
	await tap("fire", 0.05)
	await wait(0.25)
	await snap()
	ok("smashed", not r.shut[4] and not r.piece("glass4").visible)
	ok("alarm, and police on the way", r.rung and r.coming > 20.0)
	ok("he is wanted already", game.heat >= 1)
	ok("they are on the floor", game.people.any(func(q: Person) -> bool: return not q.law() and q.fear > 0.0))
	ok("The Encore", await do("TAKE", r.spot(r.marks.glass[4], 1.1), by(r, 4), 4.0))
	p.global_position = r.spot([-4.0, 9.4])                      # already on his way out
	r.coming = minf(r.coming, 0.6)
	await until(3.0, func() -> bool: return r._stormed)
	await wait(0.4)
	await snap()
	ok("police through the door", game.people.filter(func(q: Person) -> bool: return q.cop).size() >= 2)
	ok("out", await do("SLIP OUT", r.spot([r.marks.back[0] - 0.6, r.marks.back[1]], 0.9), r.spot([r.marks.back[0] + 0.5, r.marks.back[1]])))
	await until(3.0, func() -> bool: return game.doors.now == null and not game.doors.moving)
	ok("and still wanted outside", game.doors.now == null and game.heat >= 2)
	ok("the shop is shut now", game.doors.gone(shop()[0], "shut"))
