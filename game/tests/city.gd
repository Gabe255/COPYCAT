extends Node
## The city keeps time: shops open and shut, the party goes home, he can sleep till dark, and the save remembers the hour.

var bad := 0


func check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
	print("PASS " if ok else "FAIL ", what)


func _ready() -> void:
	Game.intro = false
	var g: Game = load("res://world/game.tscn").instantiate()
	add_child(g)
	g.story.step = 99
	g.story.on = false
	for i in 20:
		await get_tree().physics_frame
	g.story.on = false
	check(g.life.hour() == 22 and Day.lamps == 1.0 and Day.sun.v == 0.0, "it starts at ten at night with every lamp on")
	check(Day.clock(0) == "12:00 AM" and Day.clock(12 * 60 + 5) == "12:05 PM" and Day.clock(1439) == "11:59 PM", "the clock reads right")
	var before := g.life.absolute_minute
	for i in 180:
		await get_tree().physics_frame
	check(g.life.absolute_minute > before, "time passes")
	g.life.absolute_minute = 24 * 60 + 13 * 60
	await get_tree().process_frame
	await get_tree().process_frame
	check(Day.lamps == 0.0 and Day.sun.v > 0.8, "at one in the afternoon the sun is out and the lamps are off")
	check(Day.sun_at(Vector3(0, 1, 0)) > Day.sun_at(Vector3(18, 1, 17)), "the crossing is in the sun, Dre's garage is not")
	check(g.day.open("corner") and g.day.open("gems") and not g.day.open("flat"), "shops open, nobody asleep")
	var flat: Array = City.at("doors").filter(func(d: Array) -> bool: return d[1] == "flat")[0]
	await g.doors.go_in(flat)
	check(g.doors.now == null, "so that window stays shut")
	g.player.global_position = Vector3(15.5, 17.6, -12.0)
	for i in 10:
		await get_tree().physics_frame
	check(not g.party.guests[0].visible, "no party at lunchtime")
	g.life.absolute_minute = 48 * 60 + 4 * 60 + 30
	check(not g.day.open("corner") and not g.day.open("gems") and g.day.open("flat"), "half four in the morning: the other way round")
	await g.day.rest()
	check(g.life.hour() == 8 and g.life.absolute_minute % 60 == 0, "he sleeps till eight")
	await g.day.rest()
	check(g.life.hour() == 21, "and then till nine at night")
	g.life.set_weather("rain")
	for i in 700:
		await get_tree().process_frame
	check(Fx.wet > 0.9 and g.day._rain.emitting, "it rains")
	g.life.absolute_minute = 15 * 60
	g.day.tonight()
	check(g.life.hour() == 21 and g.life.absolute_minute % 60 == 0, "a job taken in the afternoon happens that night")
	var kept: Dictionary = JSON.parse_string(JSON.stringify(g.life.snapshot()))
	g.life.absolute_minute = 0
	check(g.life.restore(kept) and g.life.hour() == 21, "the save remembers what time it was")
	print("RESULT ", "PASS" if bad == 0 else "FAIL %d" % bad)
	get_tree().quit(bad)
