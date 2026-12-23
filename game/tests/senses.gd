extends "res://tests/shop.gd"
## PART=1: gun out, a shot, the barrel settles, gun away; the radio. PART=2: seen under a lamp and not in the dark, "somebody there?", and the blue one left behind.


func quiet(_door: Array, _outside: int) -> void:
	p.gun.give("pistol", 12)
	p.gun.give("shotgun", 12)
	p.global_position = Vector3(-20, 0.2, 0)
	p.yaw = 0.6
	p._yaw_to = 0.6
	p.face(0.6)
	p.pitch = -0.08
	p._pitch_to = -0.08
	await wait(0.4)
	p.gun.draw("pistol")
	ok("not in his hand yet", p.body.gun == null and p.body.playing("draw"))
	await wait(0.13)
	p.yaw = p.body.rotation.y + 2.4
	p._yaw_to = p.yaw
	await snap()
	await wait(0.2)
	ok("and now it is", p.body.gun != null)
	await snap()
	await wait(0.4)
	p.yaw = 0.6
	p._yaw_to = 0.6
	Input.action_press("aim")
	await wait(0.7)
	await snap()
	var was := p._pitch_to
	await tap("fire", 0.03)
	var top := p._pitch_to
	await wait(0.8)
	ok("the shot lifts it, and it settles (%.3f, %.3f, %.3f)" % [was, top, p._pitch_to], top > was + 0.01 and p._pitch_to < top - 0.005)
	Input.action_release("aim")
	await wait(1.0)
	p.gun.draw("shotgun")
	await wait(0.15)
	ok("the long one comes off his back", p.body.playing("unsling"))
	await snap()
	await wait(0.6)
	p.gun.draw("")
	await wait(0.5)
	ok("and away", p.body.gun == null)
	var c: Car = game.traffic.cars[0]
	c.locked = false
	for q in game.people:
		q.set_physics_process(false)
		q.global_position.y -= 40.0
	game._calm()
	game.drive_off(c)
	await wait(2.4)
	var first := game.radio.station()
	await snap()
	await tap("swap", 0.05)
	ok("the dial turns: %s to %s" % [first, game.radio.station()], p.car == c and game.radio.station() != first)
	while game.radio.station() != "WBRK News":
		await tap("swap", 0.05)
	game.radio._in = 0.1
	await wait(0.8)
	ok("and somebody has news (%s)" % game.hud.now, game.hud.now.begins_with("news_"))
	await snap()
	while game.radio.station() != first:
		await tap("swap", 0.05)


func loud(_door: Array, _outside: int) -> void:
	var lamp := Vector3.INF
	var dim := Vector3.INF
	var least := 9.0
	var most := 0.0
	for s: Vector2 in City.at("spots"):
		var l: Vector3 = StreetLight.lamp_at(Vector3(s.x, 1.35, s.y))[1]
		var v := l[l.max_axis_index()]
		if absf(s.x) < 60.0 and v < least:
			least = v
			dim = Vector3(s.x, 0.2, s.y)
		if absf(s.x) < 60.0 and v > most:
			most = v
			lamp = Vector3(s.x, 0.2, s.y)
	for q in game.people:
		if not q.law():
			q.set_physics_process(false)
			q.global_position.y -= 40.0
	var cop: Person = game.people.filter(func(q: Person) -> bool: return q.cop)[0]
	p.global_position = lamp
	await wait(1.0)
	var bright := cop.eyesight(p)
	p.global_position = dim
	await wait(1.0)
	ok("seen from %.1f m under a lamp, %.1f m in the dark (%.2f)" % [bright, cop.eyesight(p), game.shadows.lit], bright > 16.0 and cop.eyesight(p) < 10.5)
	Input.action_press("sneak")
	await wait(0.1)
	Input.action_release("sneak")
	await wait(0.8)
	await snap()
	p.global_position = lamp
	cop.global_position = lamp + Vector3(0, 0, 9.0)
	cop.body.rotation.y = PI
	cop.set_physics_process(true)
	game.hot[p.thief.look()] = 60.0
	game.heat = 1
	game.cool = 0.0
	game.last_known = lamp
	await until(5.0, func() -> bool: return cop.mood == Person.CHASE)
	ok("he is after him", cop.mood == Person.CHASE)
	for q in game.people:
		q.set_physics_process(false)
	await wait(0.3)
	game.last_known = lamp
	game.cool = 0.6
	p.global_position = lamp + Vector3(3.0, 0, 2.0)
	await wait(0.3)
	p.yaw = 0.8
	p._yaw_to = 0.8
	ok("a blue one stays where he was", game.shadows._ghost != null)
	await snap()
	game.in_sight()
	await wait(0.2)
	ok("gone when they see him again", game.shadows._ghost == null)
