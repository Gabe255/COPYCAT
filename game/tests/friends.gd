extends Node
## The crew has a life, the phone works, an hour with somebody is worth it, and a car can be his.

var bad := 0
var g: Game


func check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
	print("PASS " if ok else "FAIL ", what)


func at(hour: float) -> void:
	g.life.absolute_minute = (g.life.day() + 1) * 1440 + int(hour * 60)
	g.friends.settle(true)


func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _ready() -> void:
	Game.intro = false
	g = load("res://world/game.tscn").instantiate()
	add_child(g)
	g.story.step = 99
	await frames(20)
	g.story.on = false
	var f := g.friends
	at(17.5)
	check(f.whereabouts("kai") == "outside the arcade" and f.who.kai.global_position.distance_to(Vector3(45, 0.15, -7.7)) < 1.0, "Kai is at the arcade at half five")
	check(f.whereabouts("lex") == "on the court" and f.whereabouts("dre") == "at Dre's", "Lex is on the court, Dre is where Dre is")
	at(3.0)
	check(not f.who.kai.visible and f.who.dre.visible, "at three in the morning Kai is asleep")
	g.story.step = 2
	g.story.on = true
	f.settle(true)
	check(f.who.kai.visible and f.who.jade.visible and f.whereabouts("jade") == "at Dre's", "there is work, so everybody is in")
	g.story.on = false
	g.story.step = 4
	at(16.5)
	check(f.whereabouts("jade") == "at the pier", "Jade is at the pier")
	at(14.98)
	for i in 240:
		await get_tree().physics_frame
	check(g.life.inbox.size() == 1 and g.life.inbox[0].sender == "jade", "Jade texts at three")
	g.menu.open("phone")
	check(g.menu.rows[0].side == "Say yes", "it is on his phone")
	g.menu.rows[0].act.call()
	await get_tree().create_timer(0.3, true).timeout
	check(g.life.inbox[0].status == "accepted" and g.hud.mark.distance_to(f.who.jade.global_position) < 1.0 and not get_tree().paused, "he says yes and there is a marker")
	g.player.global_position = f.who.jade.global_position + Vector3(0.9, 0, 1.0)
	await frames(8)
	check(g.player.thief.target.get("verb", "") == "HANG OUT", "HANG OUT when he gets there")
	var before := g.life.absolute_minute
	f.hang("jade")
	var t := 0
	while (g.scene or g.doors.moving or f.met("jade") == 0) and t < 3000:
		if t % 60 == 59:
			g.hud.skip = true
		t += 1
		await get_tree().physics_frame
	check(f.met("jade") == 1 and g.life.absolute_minute >= before + 60 and g.life.inbox[0].status == "done" and not g.scene, "an hour goes by (%d frames)" % t)
	check(g.garage.fee() == 0, "and Jade brings his car for nothing now")
	# a car of his own
	g.money = 1000
	var c := g.traffic.make("sports", City.at("kerb"), 0.0)
	check(g.garage.outside() == c, "the one outside could be his")
	g.garage.keep(c)
	check(g.money == 1000 - 840 and c.tag == "own" and g.garage.outside() == null and g.side.offer(c).get("verb", "") != "SELL", "it is his, and Dre will not buy it back")
	g.garage.paint(1)
	check(c.coat == Car.COATS[1] and g.money == 100, "cherry red, sixty dollars")
	g.player.global_position = Vector3(-46, 0.2, 6.5)
	g.garage.bring()
	t = 0
	while (not g.garage._alive() or g.garage.car == c) and t < 900:
		t += 1
		await get_tree().physics_frame
	var mine: Car = g.garage.car
	check(mine != c and mine.coat == Car.COATS[1] and mine.global_position.distance_to(g.player.global_position) < 70.0, "it comes when he calls, %.0f m away" % mine.global_position.distance_to(g.player.global_position))
	check(mine.fine.call(), "and it is not stealing")
	var kept: Dictionary = JSON.parse_string(JSON.stringify(g.life.snapshot()))
	g.life.vehicles = {}
	check(g.life.restore(kept) and g.garage.mine().model == "sports" and int(g.garage.mine().paint) == 1, "the save knows the car")
	g.garage.park(City.at("kerb"))
	check(g.garage.car.kind == "sports", "and parks it outside after loading")
	g.menu.open("car")
	check(g.menu.rows.any(func(r: Dictionary) -> bool: return r.text == "Paint"), "paint is on Dre's list")
	g.menu.open("settings")
	await get_tree().process_frame
	await get_tree().process_frame
	var on: bool = Save.prefs.subs
	var tap := InputEventScreenTouch.new()
	tap.pressed = true
	tap.position = g.menu._boxes[g.menu.rows.find_custom(func(r: Dictionary) -> bool: return r.text == "Subtitles")].get_center()
	await get_tree().create_timer(0.2, true).timeout
	g.menu._ready_at = 0                              # the test runs faster than the clock on the wall
	g.menu._input(tap)
	check(Save.prefs.subs != on, "a finger can turn the subtitles off")
	Save.prefs.subs = on
	print("RESULT ", "PASS" if bad == 0 else "FAIL %d" % bad)
	get_tree().quit(bad)
