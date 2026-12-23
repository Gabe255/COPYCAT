extends "res://tests/bank.gd"
## Things to do out there. PART=1: five shots, the three cups, the map. PART=2: a purse, twice: given back, and kept.


func quiet(_door: Array, _outside: int) -> void:
	game.side.open()
	game.story.on = false
	game.money = 200
	await wait(0.4)
	p.global_position = game.street.rival.post + Vector3(-1.2, 0.1, 0.6)
	await wait(0.4)
	ok("somebody wants to play (%s)" % p.thief.target.get("verb", ""), p.thief.target.get("verb", "") == "SHOOT")
	game.street.hoops()
	await wait(1.2)
	await snap()
	var t := 0.0
	while game.street.on == "hoops" and t < 45.0:
		t += 1.0 / 60.0
		var m := game.street.meter
		if m and absf(m.at - m.goal) < 0.04:
			await tap("act", 0.03)
			await wait(0.5)
			if game.street.score[2] < 2:
				await snap()
			await wait(0.55)
			if game.street.score[2] == 0:
				await snap()
		await get_tree().physics_frame
	ok("five for five pays (%d, %s)" % [game.money, game.street.score], game.street.on == "" and game.street.score[0] == 5 and game.money >= 200)
	p.global_position = game.street._table + Vector3(0, 0.1, -0.9) if City.at("cups")[1] == PI else game.street._table + Vector3(0.9, 0.1, 0)
	await wait(0.5)
	ok("three cups (%s)" % p.thief.target.get("verb", ""), p.thief.target.get("verb", "") == "PLAY")
	await snap()
	var had := game.money
	game.street.shuffle()
	await wait(0.6)
	await snap()
	t = 0.0
	var snapped := false
	while game.street.on == "cups" and t < 40.0:
		t += 1.0 / 60.0
		var d := game.street.cups
		if d.get("say", "") == "pick" and d.look == d.pea:
			if not snapped:
				snapped = true
				await snap()
			await tap("act", 0.03)
			await wait(0.2)
		elif d.get("say", "") == "again" and d.pot >= 80:
			Input.action_press("back")
			await wait(0.2)
			Input.action_release("back")
		elif d.get("say", "") == "again":
			await wait(0.5)
			await tap("act", 0.03)
		await get_tree().physics_frame
	ok("two right and walk away: %d to %d" % [had, game.money], game.money == had + 60)
	game.menu.open("map")
	await wait(0.6)
	game.menu._point(game.menu.size * 0.4)
	await snap()
	ok("a place to go", game.hud.tip != Vector3.INF)
	game.menu.close()


func loud(_door: Array, _outside: int) -> void:
	game.side.open()
	game.story.on = false
	game.money = 0
	await wait(0.4)
	for go in 2:
		var free := game.people.filter(func(q: Person) -> bool: return q.role == "" and not q.law() and not q.crew and q.post == Vector3.INF and not q.guest and q.visible and q.down <= 0.0)
		var a: Person = free[0]
		var b: Person = free[1]
		p.global_position = a.global_position + Vector3(0, 0.2, 6)
		b.global_position = a.global_position + Vector3(2.5, 0, 0)
		game.street.snatch(a, b)
		await until(8.0, func() -> bool: return game.street.purse.visible)
		ok("the purse is gone", game.street.purse.visible and b.run > 5.0)
		await wait(0.7)
		await snap()
		p.global_position = b.global_position + Vector3(0.6, 0.1, 0.6)
		await wait(0.1)
		ok("close enough to grab it (%s)" % p.thief.target.get("verb", ""), p.thief.target.get("verb", "") == "GRAB")
		await tap("act", 0.3)
		ok("down they go", b.down > 0.0)
		p.global_position = game.street.purse.global_position + Vector3(0.7, 0.2, 0)
		await wait(0.3)
		await snap()
		await tap("act", 0.5)
		ok("he has it", not game.street.purse.visible)
		if go == 0:
			p.global_position = a.global_position + Vector3(0, 0.2, 1.2)
			await wait(0.3)
			await tap("act", 0.5)
			await wait(0.2)
			ok("given back ($%d)" % game.money, game.money == 60 and game.own.get("kind", 0) == 1 and game.street.on == "")
		else:
			p.global_position = a.global_position + Vector3(0, 0.2, 64)
			await wait(0.4)
			ok("or kept ($%d)" % game.money, game.money >= 150 and game.street.on == "")
