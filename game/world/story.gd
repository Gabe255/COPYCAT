class_name Story extends Node
## The story, job by job. Each job is one function that reads like the scene it plays: say this, show that, wait until he has done it.
## A job that goes wrong is offered again. Nothing in here explains the accident, on purpose: that is still an open question.

## name, a line under it, who it is from, where they are, what it pays, which city
const JOBS := [
	["Wrong Face, Wrong Place", "somebody else's roof, somebody else's party", "kai", Vector3.INF, 0],
	["Rent", "five hundred dollars before sunrise", "dre", Vector3.INF, 0],
	["Borrowed Time", "Jade wants a car. Not just any car.", "jade", Vector3(19.4, 0.2, 13.2), 900],
	["Night Shift", "three guards, one van, no questions", "dre", Vector3(12.4, 0.2, 13.0), 1200, "westbrook", [Vector3(-6.0, 1.9, 84.0), Vector3(2.0, 4.0, 112.0), Vector3(0.25, 0.05, 0.4)]],
	["Seeing Double", "the Lantern House, by invitation only", "dre", Vector3(12.4, 0.2, 13.0), 500, "westbrook", [Vector3(88.0, 1.7, 12.0), Vector3(110.0, 5.0, -2.0), Vector3(0.5, 0.08, -0.1)]],
	["Come As Yourself", "a card with a mirror on it, and no name", "kai", Vector3(13.4, 0.2, 20.6), 0, "westbrook", [Vector3(-6.5, 2.4, 92.0), Vector3(0.0, 9.0, 112.0), Vector3(0.3, 0.3, 0.2)]],
	["Welcome to Miami", "eleven hundred miles from Detective Cruz", "kai", Vector3(13.4, 0.2, 20.6), 0, "westbrook", [Vector3(-66.0, 1.9, 7.0), Vector3(-88.0, 7.0, -4.0), Vector3(-0.2, 0.3, -0.2)]],
	["Keys, Please", "nobody looks at the man in the red jacket", "dre", Vector3(26.2, 0.15, 24.2), 900, "miami", [Vector3(57.6, 1.4, 24.0), Vector3(47.0, 4.2, 15.6), Vector3(-0.1, 0.12, -0.5)]],
	["The Man in White", "sixty metres of boat, and one locked door", "kai", Vector3(14.9, 0.15, 29.4), 0, "miami", [Vector3(-66.0, 3.6, 25.0), Vector3(-90.0, 5.0, -2.0), Vector3(-0.5, 0.05, -0.6)]],
	["Golden Hour", "a whole city of people pretending", "kai", Vector3(14.9, 0.15, 29.4), 0, "miami", [Vector3(96.0, 2.2, -14.0), Vector3(48.0, 9.0, 14.0), Vector3(-0.3, 0.15, 0.3)]],
	["Stand-In", "scene twelve: Rex meets Rex", "lex", Vector3(35.0, 0.2, -22.2), 1500, "losangeles", [Vector3(-30.0, 1.4, -2.0), Vector3(-30.0, 9.0, -34.0), Vector3(0.0, 0.4, -0.7)]],
	["Every Angle", "he has been filming somebody", "kai", Vector3(24.4, 0.2, -23.0), 0, "losangeles", [Vector3(-30.6, 1.2, -29.0), Vector3(-26.0, 3.4, -44.0), Vector3(0.05, 0.1, -0.5)]]]
const ROOF := Vector3(17.0, 17.4, -13.2)
const ESCAPE := Vector3(7.4, 17.4, -17.4)    # the top of the fire escape
const KERB := Vector3(22.6, 0.1, 6.2)        # in front of Dre's
const PACO := "people/suit_7"
const REX := "people/rex_0"
const TACOS := Vector3(17.4, 0.15, 36.4)
const FLAMINGO := Vector3(53.4, 0.15, 13.4)  # the key stand
const FIRE := Vector3(99.0, 0.1, -48.5)
## where, what he stands in front of, where the picture is taken from, what is written on it, who says something
const VIEWS := [[Vector3(-27.4, 0.15, 27.6), Vector3(-30.0, 1.6, 32.5), Vector3(-25.6, 1.7, 23.6), "Banyan Park", "bird"], [Vector3(53.0, 0.15, 19.6), Vector3(47.0, 3.4, 16.6), Vector3(56.6, 1.5, 22.6), "The Flamingo", "everything"],
	[Vector3(97.4, 0.1, -25.2), Vector3(101.0, 2.6, -30.0), Vector3(94.6, 1.3, -21.4), "South end, no crimes", "smile"]]
const TONES := {"kai": Color(0.16, 0.85, 0.78), "dre": Color(1.0, 0.55, 0.16), "jade": Color(1.0, 0.27, 0.30), "lex": Color(0.66, 0.44, 1.0), "guest": Color(0.85, 0.88, 0.95)}

const LANDS := {6: "miami", 9: "losangeles"}                  # jobs that start in one city and end in another

signal _never

const REST := 150.0                # his own time after a job, before the phone buzzes again. Doing something else brings it closer
var rest := 0.0
var game: Game
var step := 99                    # 99: nothing to tell, the city is his
var on := false                   # in the middle of a job
var fell := false                 # caught or knocked out since the job began
var jade: Person
var dre: Person
var kai: Person
var lex: Person                   # not in every city
var _cam := Camera3D.new()
var _from := Vector3.ZERO
var _to := Vector3.ZERO
var _drift := Vector3.ZERO
var _t := 0.0
var _where := Callable()          # what the marker follows
var _out := []                          # who has left their post, and what they were doing there
var _extras: Array[Node] = []


func _ready() -> void:
	_cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_cam)
	var at: Array = City.at("crew")
	jade = crew("jade/jade", "_body", "Jade", at[0][0], at[1][0], at[2][0])
	dre = crew("crew/dre", "_body", "Dre", at[0][1], at[1][1], at[2][1])
	kai = crew("crew/kai", "_body", "Kai", at[0][2], at[1][2], at[2][2])
	if at[0].size() > 3:
		lex = crew("crew/lex", "_body", "Lex", at[0][3], at[1][3], at[2][3])


## Somebody on his side: stands where they are put, sees nothing, cannot be copied or hurt.
func crew(who: String, skin: String, named: String, at: Vector3, facing: float, act: int) -> Person:
	var q := Person.new()
	q.game = game
	q.body.who = who
	q.body.skin = skin
	q.face_name = named
	q.crew = true
	q.guest = true
	q.post = at
	q.position = at
	q.facing = facing
	q.body.act = act
	game.people.append(q)
	add_child(q)
	return q


func begin(at: int) -> void:
	step = at
	_run()


func _run() -> void:
	while step < JOBS.size():
		var job: Array = JOBS[step]
		if step > 1:
			game.side.open()
		if step > 1 and LANDS.get(step, "") != City.now:                       # those are half done already: they just landed
			await _offer(job)
		on = true
		game.day.tonight()
		game.friends.settle(true)
		fell = false
		if job.size() > 6 and job[5] != City.now:                              # they landed in the middle of this one
			pass
		elif job.size() > 6:
			game.hud.title(job[0], job[1], Hud.CREW[job[2]][1])
			shot(job[6][0], job[6][1], job[6][2], 54.0)
			await _wait(2.6)
		else:
			game.hud.title(job[0], job[1], Hud.CREW[job[2]][1])
		var done: bool = await call("_job%d" % step)
		on = false
		_where = Callable()
		game.hud.goal = ""
		game.hud.mark = Vector3.INF
		_lunch_over()
		for n in _extras:
			if is_instance_valid(n):
				if n is Person:
					game.people.erase(n)
				if n is Car:
					if game.player.car != n:
						game.traffic.remove(n)
				else:
					n.queue_free()
		_extras.clear()
		game.house.extra.clear()
		if not done:
			await _wait(1.5)
			game.note("Not tonight", "low", "try that one again")
			continue
		step += 1
		if job[4]:
			game.money += job[4]
			Sound.play("cash")
		if step > 1:
			Sound.play("win")
			game.hud.title("Job done", "+$%d" % job[4] if job[4] else job[0], Color(0.80, 0.55, 0.12))
		rest = REST if step > 1 else 0.0
		Save.store(game)
		await _wait(3.2)
	step = 99
	game.side.open()


## Something that was not a job for the crew: the next one comes a little sooner.
func breathe(secs := 60.0) -> void:
	rest = maxf(rest - secs, 0.0)


func _offer(job: Array) -> void:
	var who: String = Hud.CREW[job[2]][0]
	var at: Vector3 = job[3]
	var town: String = job[5] if job.size() > 5 else "westbrook"
	while City.now != town:                                       # flying there loads the other city, and this starts again
		game.hud.goal = "%s is waiting in %s. Take the airport cab" % [who, City.ALL[town].name]
		game.hud.tone_of_mark = TONES[job[2]]
		game.hud.mark = Side.desk(town)
		await _tick()
	# standing next to somebody is not a yes: he has to say so
	var yes := [false]
	var here := Node3D.new()
	here.position = at
	add_child(here)
	var ask := {"verb": "START", "name": job[0], "node": here, "near": 2.6, "secs": 0.45, "do": func() -> void: yes[0] = true,
		"when": func() -> bool: return not (game.player.car or game.heat > 0 or game.out_of_play() or game.side.busy())}
	game.uses.append(ask)
	while not yes[0]:
		if not game.side.busy():
			var was := rest
			breathe(0.0 if game.out_of_play() else get_physics_process_delta_time())
			if was > 0.0 and rest <= 0.0:
				Sound.play("buzz", -8.0)
				game.note(who, "face", "Got something. Whenever you're ready")
			game.hud.goal = "%s has a job, whenever you're ready" % who if rest <= 0.0 else "Your own time. $ on the map is work" if rest > REST - 14.0 else ""
			if game.friends._going == "":                          # or he is on his way to somebody
				game.hud.tone_of_mark = TONES[job[2]]
				game.hud.mark = at if rest <= 0.0 else Vector3.INF
		await _tick()
	game.uses.erase(ask)
	here.queue_free()
	rest = 0.0
	game.hud.mark = Vector3.INF
	game.hud.goal = ""


# ---- the jobs -------------------------------------------------------------------------------------------------

## The first minute. Kai is telling it, whether or not anybody asked: the city, the roof, a man in a good suit, and who he really is.
func opening() -> void:
	var p := game.player
	var hud := game.hud
	var roof := ROOF.y
	_quiet()
	hud.black = 1.0
	_place(Vector3(15.4, roof, -10.2), PI, Avatar.STAND)                       # out of everybody's way
	p.body.visible = false
	shot(Vector3(-46.0, 74.0, 66.0), Vector3(15.0, 16.0, -16.0), Vector3(8.6, -8.2, -10.6), 48.0)
	await _wait(0.8)
	say(["open_1"])
	await _fade(0.0, 1.8)
	hud.say_where("Westbrook. Friday, 11:48 PM.")
	await _wait(3.0)
	await hush()
	# three of the free faces
	var her: Person = null
	var him: Person = null
	for q in game.party.guests:
		if q.body.act in [Avatar.CUP, Avatar.TALK, Avatar.BOUNCE]:
			if q.body.who == "people/lady" and her == null:
				her = q
			elif q.body.who == "people/guy" and him == null:
				him = q
	var big := _hire("people/suit", "_2", "Tiny", Vector3(21.3, roof, -22.1), -PI / 2.0 + 0.2)
	say(["open_2"])
	face(him, 0.5)
	await _wait(1.5)
	face(her, -0.5)
	await _wait(1.4)
	shot(Vector3(19.5, roof + 1.5, -21.5), Vector3(21.3, roof + 1.5, -22.05), Vector3(0.05, 0, 0.02), 38.0)
	await hush()
	# and one that is not free at all
	var bell := _hire("people/blazer", "_3", "Ms. Bell", Vector3(21.9, roof, -21.3), -0.9)
	bell.set_physics_process(false)
	var way: Array[Vector3] = [Vector3(21.9, roof, -21.3), Vector3(20.0, roof, -19.9), Vector3(19.55, roof, -16.0), Vector3(19.2, roof, -11.6)]
	shot(Vector3(18.3, roof + 1.25, -16.9), Vector3(20.9, roof + 1.45, -20.6), Vector3(0.12, 0.02, 0.10), 40.0)
	big.say("Evening, Ms. Bell.", 2.2)
	var gone := 0.0
	while gone < 6.2 and not hud.skip_all:
		gone += get_physics_process_delta_time() * 1.55
		var left := gone
		for k in 3:
			var leg := way[k].distance_to(way[k + 1])
			if left <= leg or k == 2:
				bell.global_position = way[k].move_toward(way[k + 1], left)
				var to := way[k].direction_to(way[k + 1])
				bell.body.velocity = to * 1.55
				bell.facing = lerp_angle(bell.facing, atan2(to.x, to.z), 0.09)
				bell.body.rotation.y = bell.facing
				break
			left -= leg
		if gone > 2.7:                                                          # then right behind him, through all of them
			var ahead := Vector3(sin(bell.facing), 0, cos(bell.facing))
			if _cam.fov != 52.0:
				shot(Vector3.ZERO, Vector3.ONE, Vector3.ZERO, 52.0)
			_from = bell.global_position - ahead * 1.7 + ahead.cross(Vector3.UP) * 0.55 + Vector3(0, 1.72, 0)
			_to = bell.global_position + ahead * 4.0 + Vector3(0, 1.35, 0)
			_t = 0.0
		await _tick()
	# one step into the light, and it is Miles
	_drop(bell)
	_place(way[3], 0.0, Avatar.STAND)
	p.body.wear("people/blazer", "_3")
	p.thief.faces.append({"look": "people/blazer_3", "who": "people/blazer", "skin": "_3", "name": "Ms. Bell"})
	p.thief.now = 1
	face(p, 0.32)
	say(["open_3"])
	await _wait(1.0)
	p.thief.become(0, true)
	hud.flash(0.35)
	await _wait(0.7)
	p.body.mood = 1
	p.body.feels = 4.0
	await hush()
	await _wait(0.5)
	face(p, -0.5)
	say(["open_4"])
	await hush()
	face(kai, 0.4)
	hud.introduce("Kai", "the brother. The brains, if you ask him", TONES.kai)
	say(["open_5"])
	await hush()
	await _wait(0.6)
	# downstairs, somebody is waiting with the engine running
	var ride := _ride()
	var cop := _hire("people/officer", "_1", "Officer Kim", Vector3(6.4, 0.15, -17.2), 0.2)
	_move(jade, Vector3(5.2, 0.15, -12.4), 0.25)
	shot(Vector3(5.5, 1.45, -9.0), Vector3(4.7, 1.22, -13.4), Vector3(0.02, 0, -0.10), 44.0)
	hud.introduce("Jade", "the driver. That is not her car", TONES.jade)
	say(["open_6"])
	await hush()
	_drop(cop)
	face(dre, -0.4)
	hud.introduce("Dre", "the mechanic. The grown-up", TONES.dre)
	say(["open_7"])
	await hush()
	# and back up, over his shoulder, and it is yours
	p.pose = Avatar.STAND
	_place(way[3] + Vector3(-2.0, 0, 0.6), PI, Avatar.STAND)
	p.face(0.0)
	shot(p.global_position + Vector3(1.3, 1.5, 5.2), p.global_position + Vector3(0, 1.5, -6.0), Vector3(-0.35, 0.02, -0.55), 58.0)
	hud.introduce("Miles", "all of the above", Hud.CREW.miles[1])
	say(["open_8"])
	await hush()
	_drop(big)
	_extras.erase(ride)
	game.traffic.remove(ride)
	_move(jade, City.at("crew")[0][0], City.at("crew")[1][0])
	p.thief.faces.resize(1)
	p.thief.now = 0
	p.thief._to = -1
	p.thief.torn = 0.0
	p.thief.stamina = 100.0
	p.thief._first = true
	p.body.wear(p.thief.faces[0].who, p.thief.faces[0].skin)
	hud._card = {}
	hud._name = []
	hud.black = 0.0
	hud.caption = ""
	cut()


func _fade(to: float, secs: float) -> void:
	var from := game.hud.black
	var t := 0.0
	while t < secs and not game.hud.skip_all:
		t += get_physics_process_delta_time()
		game.hud.black = lerpf(from, to, t / secs)
		await _tick()
	game.hud.black = to


func _hire(who: String, skin: String, named: String, at: Vector3, facing: float) -> Person:
	var q := crew(who, skin, named, at, facing, Avatar.STAND)
	_extras.append(q)
	return q


func _drop(q: Person) -> void:
	_extras.erase(q)
	game.people.erase(q)
	q.queue_free()


## Jade's idea of parked.
func _ride() -> Car:
	var c := _car("sedan", Vector3(3.3, 0.0, -13.4), PI / 2.0)
	c.lamps(true)
	return c


func _job0() -> bool:
	var p := game.player
	var t := p.thief
	game.talk("party")
	goal("Stand next to somebody and press COPY")
	await until(func() -> bool: return t.now > 0)
	await _wait(1.6)
	say(["chain"])
	var chain: Dictionary = game.loot.filter(func(l: Dictionary) -> bool: return l.name == "DJ's Gold Chain")[0]
	goal("Lift the DJ's gold chain", func() -> Vector3: return chain.node.global_position)
	await until(func() -> bool: return not chain.there)
	await _wait(1.0)
	var guest := _stranger(Vector3(20.2, 17.4, -13.0))                         # across the floor, and the only one standing still
	shot(guest.global_position + guest.global_position.direction_to(p.global_position) * 3.4 + Vector3(0, 1.35, 0), guest.global_position + Vector3(0, 1.45, 0), Vector3(0.05, 0, 0.05), 34.0)
	say(["waving"])
	await hush()
	cut()
	goal("Find the man in the silver suit", func() -> Vector3: return guest.global_position, Color(0.85, 0.88, 0.95))
	await until(func() -> bool: return _near(guest.global_position, 2.3))
	Sound.still = true                                                         # the music goes before he says it
	await _meet(guest, ["accident", "who"])
	await _gone(guest)
	await _logo()
	await _raid()
	var ride := _ride()
	_move(jade, Vector3(5.2, 0.15, -12.4), 0.25)
	goal("Get off this roof! Fire escape", func() -> Vector3: return ESCAPE)
	await until(func() -> bool: return p.global_position.y < 13.0)
	say(["escape"])
	goal("Get in Jade's car", func() -> Vector3: return ride.global_position, TONES.jade)
	fell = false
	if await until(func() -> bool: return p.car == ride or _near(Game.DROP, 7.0)) and p.car:
		jade.visible = false                                                   # she slides over
		say(["you_drive"])
		ride.hot = 80.0
		game.accuse(t.look(), ride.global_position, 2)
		goal("Lose the cops, then Dre's garage", func() -> Vector3: return KERB if p.car else Game.DROP, TONES.jade)
		await until(func() -> bool: return game.heat == 0 and (p.car != null and _near(KERB, 7.0) and absf(p.car.speed()) < 4.0 or p.car == null and _near(Game.DROP, 7.0)))
	while game.heat > 0 or game.out_of_play() or p.car == null and not _near(Game.DROP, 7.0):      # caught on the way is only a longer walk
		goal("Dre's garage", func() -> Vector3: return Game.DROP)
		await _tick()
	if p.car:
		p.get_out()
		say(["clean_getaway"])
	_move(jade, City.at("crew")[0][0], City.at("crew")[1][0])
	jade.visible = true
	return true


## No music, one man on a roof, all of that city. Then the name of the thing.
func _logo() -> void:
	var p := game.player
	_quiet()
	p.body.mood = 4
	p.body.feels = 3.0
	face(p, -0.3)
	await _wait(1.5)
	var from := p.global_position + Vector3(0.6, 2.0, 2.6)
	var far := p.global_position + Vector3(-5.0, 15.0, 30.0)
	shot(from, p.global_position + Vector3(0, 1.4, 0), Vector3.ZERO, 50.0)
	var t := 0.0
	var hit := false
	while t < 6.6 and not game.hud.skip_all:
		t += get_physics_process_delta_time()
		var u := smoothstep(0.0, 5.0, t)
		_from = from.lerp(far, u)
		_to = p.global_position + Vector3(0, lerpf(1.4, 9.0, u), lerpf(0.0, -40.0, u))
		_t = 0.0
		if t > 1.5 and not hit:
			hit = true
			game.hud.show_logo(true)
			Sound.play("boom", -2.0, 0.8)
		await _tick()
	game.hud.show_logo(false)
	Sound.still = false
	cut()


## Somebody called somebody.
func _raid() -> void:
	var roof := ROOF.y
	var in_blue: Array[Person] = []
	for i in 3:
		in_blue.append(_hire("people/officer", "_%d" % i, "Officer", Vector3(21.7 + i * 0.5, roof, -21.4 - i * 0.5), -0.8))
		in_blue[i].set_physics_process(false)
	for q in game.party.guests:
		q._habit = Avatar.HANDS
		q.body.act = Avatar.HANDS
	say(["nobody", "raid"])
	shot(Vector3(18.4, roof + 1.5, -16.6), Vector3(20.8, roof + 1.2, -20.4), Vector3(0.1, 0, 0.1), 46.0)
	Sound.play("whistle")
	in_blue[0].say("POLICE! Party's OVER!", 2.6)
	var t := 0.0
	while t < 2.4 and not game.hud.skip_all:
		t += get_physics_process_delta_time()
		for i in 3:
			var q := in_blue[i]
			var to := Vector3(-0.72, 0, 0.69).rotated(Vector3.UP, (i - 1) * 0.35)
			q.global_position += to * 2.3 * get_physics_process_delta_time() * float(t < 1.7 + i * 0.3)
			q.body.velocity = to * (2.3 if t < 1.7 + i * 0.3 else 0.0)
			q.body.rotation.y = atan2(to.x, to.z)
		await _tick()
	for q in in_blue:
		q.body.velocity = Vector3.ZERO
	cut()


func _job1() -> bool:
	face(dre, 0.6)
	await scene(["rent"])
	goal("", func() -> Vector3: return Game.DROP if game.player.thief.bag else _loot_near())
	while game.money < 500:
		game.hud.goal = "Steal something nice, cash it in at Dre's  $%d / $500" % game.money
		await _tick()
	await until(func() -> bool: return not game.out_of_play())
	face(dre, -0.5)
	await scene(["rounds"])
	game.money -= 500
	game.player.gun.give("pistol", 30)
	game.note("+30 rounds", "gold", "hold AIM, then FIRE. Rubber: they get up again")
	say(["stickers"])
	return true


func _job2() -> bool:
	var car := _car("sports", Vector3(-69.0, 0.0, 4.0), 0.0)
	shot(Vector3(-64.2, 0.7, 7.6), Vector3(-68.8, 0.9, 4.2), Vector3(-0.25, 0.10, 0.10), 46.0)
	await _wait(2.6)
	face(jade, 0.5)
	await scene(["jade", "vesper"])
	goal("Take the Vesper by the cinema", func() -> Vector3: return car.global_position, TONES.jade)
	if not await until(func() -> bool: return game.player.car == car or car.fit <= 0.0):
		return false
	if game.heat == 0:                                            # its owner was at the window the whole time
		car.hot = 80.0
		game.accuse(game.player.thief.look(), car.global_position, 2)
	say(["parade"])
	goal("Lose them, then bring it to Jade", func() -> Vector3: return KERB if game.player.car == car else car.global_position, TONES.jade)
	if not await until(func() -> bool: return car.fit <= 0.0 or game.player.car == car and game.heat == 0 and _near(KERB, 6.0) and absf(car.speed()) < 4.0):
		return false
	if car.fit <= 0.0:
		say(["wrecked"])
		return false
	var clean := car.fit > 88.0
	game.player.get_out()
	face(jade, -0.5)
	await scene(["pretty" if clean else "bent"])
	if not clean:
		game.money -= 450
	return true


func _job3() -> bool:
	face(dre, -0.4)
	await scene(["dock", "shift"])
	var van := _car("van", Vector3(-2.6, 0.3, 92.0), PI / 2.0)
	van.fine = func() -> bool: return Lantern.ROLES.get(game.player.thief.look(), "") == "guard"
	game.house.extra = [[Rect2(-9.0, 85.0, 18.0, 16.0), "Private Pier", ["guard", "boss"]]]
	for g: Array in [[0, "Moss", [[Vector3(-5.8, 0.3, 87.0), PI, 8.0], [Vector3(4.0, 0.3, 87.5), PI, 8.0]]], [1, "Tully", [[Vector3(0.6, 0.3, 95.0), 2.0, 11.0], [Vector3(0.6, 0.3, 90.0), 1.6, 7.0]]], [2, "Gus", [[Vector3(5.5, 0.3, 99.0), -2.4, 9.0], [Vector3(-5.0, 0.3, 98.0), 2.6, 9.0]]]]:
		var q := game._person("people/suit", g[0], g[1])
		q.role = "guard"
		q.guard = true
		q.home = Vector3(0, 0.3, 92)
		q.leash = 46.0
		q.round = g[2]
		q.position = g[2][0][0]
		add_child(q)
		_extras.append(q)
	goal("Get the van off the pier. Be one of them, or be loud", func() -> Vector3: return van.global_position, TONES.dre)
	if not await until(func() -> bool: return game.player.car == van or van.fit <= 0.0):
		return false
	say(["eggs"])
	goal("Bring the van to Dre's", func() -> Vector3: return KERB if game.player.car == van else van.global_position, TONES.dre)
	if not await until(func() -> bool: return van.fit <= 0.0 or game.player.car == van and game.heat == 0 and _near(KERB, 7.0) and absf(van.speed()) < 4.0) or van.fit <= 0.0:
		return false
	game.player.get_out()
	face(dre, 0.5)
	await scene(["mirrors", "silver"])
	return true


func _job4() -> bool:
	var h := game.house
	var t := game.player.thief
	h.reset()
	face(dre, 0.4)
	await scene(["cat", "case"])
	goal("Walk into the Lantern House", func() -> Vector3: return Vector3(110.0, 0.3, 0.0), TONES.dre)
	if not await until(func() -> bool: return h.room(game.player.global_position) != ""):
		return false
	goal("Look at the cat through the glass", func() -> Vector3: return h.cat.node.global_position, TONES.dre)
	if not await until(func() -> bool: return not h.cat.there or _near(h.cat.node.global_position, 7.6)):
		return false
	say(["door"])
	goal("Copy Vivian Lark", func() -> Vector3: return h.vivian.global_position, TONES.dre)
	if not await until(func() -> bool: return not h.cat.there or h.dark > 0.0 or t.faces.any(func(f: Dictionary) -> bool: return f.look == Lantern.LARK)):
		return false
	goal("Change where nobody can see, then the face door", func() -> Vector3: return Lantern.DOOR if game.player.global_position.x > 124.0 else Vector3(124.0, 0.3, -8.7), TONES.dre)
	if not await until(func() -> bool: return not h.cat.there):
		return false
	goal("Get out. Be anybody else")
	if not await until(func() -> bool: return h.room(game.player.global_position) == "" and game.heat == 0):
		return false
	say(["cruz", "any_of_you"])
	goal("The cat goes to Dre's", func() -> Vector3: return Game.DROP, TONES.dre)
	if not await until(func() -> bool: return not t.bag.any(func(b: Dictionary) -> bool: return b.name == "The Midnight Cat")):
		return false
	if not h.loud:
		game.money += 1000
		game.note("Ghost  +$1000", "gold", "nobody in that house ever saw a thief")
	face(dre, -0.5)
	await scene(["sister", "not_small"])
	return true


func _job5() -> bool:
	var p := game.player
	_card()
	await scene(["card"], Vector3(22.75, 1.0, 15.75), Vector3(23.12, 0.62, 16.42))
	face(kai, 0.4)
	await scene(["trap"])
	var guest := _stranger(Vector3(0.0, 0.3, 103.0))
	goal("The big wheel, end of the pier. Come as yourself", func() -> Vector3: return guest.global_position, Color(0.85, 0.88, 0.95))
	if not await until(func() -> bool: return game.heat == 0 and p.thief.now == 0 and _near(guest.global_position, 2.5) and not p.car):
		return false
	await _meet(guest, ["own_face", "what", "counting", "run"])
	await _gone(guest)
	var cruz := game._person("crew/elena", 0, "Det. Cruz")
	cruz.body.skin = "_body"
	cruz.cop = true
	cruz.sharp = true
	cruz.wallet = 0
	cruz.position = Vector3(-4.0, 0.3, 82.0)
	add_child(cruz)
	_extras.append(cruz)
	for x: float in [-6.5, 5.0]:
		var q := game._officer(Vector2(x, 81.0), randi())
		q.temp = true
	var ride := _car("sports", Vector3(7.0, 0.0, 74.0), 0.0)
	game.accuse(p.thief.look(), p.global_position, 4)
	cruz._chase(p)
	say(["police", "move"])
	goal("Jade's car, front of the pier!", func() -> Vector3: return ride.global_position, TONES.jade)
	if not await until(func() -> bool: return p.car != null or game.heat == 0):
		return false
	ride.hot = 60.0
	goal("Lose Detective Cruz")
	if not await until(func() -> bool: return game.heat == 0):
		return false
	say(["clear"])
	goal("Everybody's on the roof", func() -> Vector3: return ROOF, TONES.kai)
	_stand([Vector3(15.3, 17.45, -12.0), Vector3(18.9, 17.45, -12.0), Vector3(16.5, 17.45, -11.8)], [0.35, -0.35, 0.05], [Avatar.CUP, Avatar.CUP, Avatar.TALK])
	if not await until(func() -> bool: return _near(ROOF, 5.5) and not p.car):
		return false
	game.scene = true
	p.global_position = Vector3(17.75, 17.45, -11.8)
	p.reset_physics_interpolation()
	p.body.rotation.y = 0.0
	if p.thief.now > 0:
		p.thief.become(0, true)
	for v: Array in [["knew", Vector3(18.5, 19.1, -10.0), Vector3(17.3, 18.95, -11.9), Vector3(-0.05, 0, 0)], ["how", Vector3(15.7, 19.1, -9.9), Vector3(16.8, 18.95, -11.9), Vector3(0.05, 0, 0)],
			["good_week", Vector3(18.0, 19.2, -10.1), Vector3(19.1, 18.95, -12.1), Vector3(0.04, 0, 0)], ["photo", Vector3(17.1, 19.0, -8.3), Vector3(17.1, 18.55, -11.9), Vector3(0, 0.02, -0.06)]]:
		shot(v[1], v[2], v[3])
		game.talk(v[0], false, true)
		await hush()
	Sound.play("tick")
	game.hud.flash(1.0)
	dre.body.act = Avatar.HANDS
	jade.body.act = Avatar.STAND
	kai.body.act = Avatar.STAND
	shot(Vector3(17.1, 18.9, -8.6), Vector3(17.1, 18.5, -11.9), Vector3.ZERO, 42.0)
	await _wait(1.2)
	game.hud.title("End of Act One", "somebody is counting your faces", Color(0.50, 0.24, 0.92))
	await _wait(3.4)
	shot(Vector3(27.0, 25.0, 4.0), Vector3(17.0, 17.5, -14.0), Vector3(-0.5, 0.6, 0.9), 55.0)
	await game.hud.roll()
	cut()
	_stand(City.at("crew")[0], City.at("crew")[1], City.at("crew")[2])
	return true


## Out of Westbrook before Cruz knocks, then one evening off: her car, three pictures, a fire on the beach.
func _job6() -> bool:
	var p := game.player
	if City.now == "westbrook":
		face(kai, 0.4)
		await scene(["board"])
		face(dre, -0.4)
		await scene(["motel"])
		face(jade, 0.4)
		await scene(["ocean"])
		game.fly("miami")
		await until(func() -> bool: return false)
	game.scene = true
	await _wait(0.3)
	game.hud.title("Miami", "eleven hundred miles from Detective Cruz", Color(0.95, 0.30, 0.50))
	for v: Array in [["", Vector3(113.0, 12.0, 34.0), Vector3(62.0, 6.0, -8.0), Vector3(-0.6, -0.3, -1.6), 58.0, 3.4], ["nobody_knows", Vector3(66.6, 2.2, 38.0), Vector3(56.0, 5.0, 6.0), Vector3(-0.1, 0.05, -1.5), 52.0], ["fish", Vector3(-30.0, 2.0, -7.0), Vector3(-31.5, 2.6, -40.0), Vector3(0, 0, -1.4), 52.0],
			["own_lights", Vector3(-66.0, 3.6, 25.0), Vector3(-90.0, 5.0, -2.0), Vector3(-0.5, 0.05, 0.6), 50.0], ["floats", Vector3(30.6, 4.4, 42.6), Vector3(20.0, 0.8, 29.0), Vector3(-0.5, -0.12, -0.3), 56.0]]:
		shot(v[1], v[2], v[3], v[4])
		if v[0]:
			say([v[0]])
			await hush()
		else:
			await _wait(v[5])
	cut()
	var car := _car("sports", City.at("kerb") + Vector3(-0.6, 0.0, -2.0), PI / 2.0)
	car.fine = func() -> bool: return true
	goal("Jade's new car is out front. Take it", func() -> Vector3: return car.global_position, TONES.jade)
	await until(func() -> bool: return p.car != null or _near(VIEWS[0][0], 12.0))
	say(["pretty_road"])
	for i in VIEWS.size():
		var v: Array = VIEWS[i]
		goal("Lex wants pictures  %d / 3" % i, func() -> Vector3: return v[0], TONES.kai)
		await until(func() -> bool: return _near(v[0], 6.0) and game.heat == 0 and (not p.car or absf(p.car.speed()) < 3.0))
		await _picture(v, [[Avatar.TALK, Avatar.CUP], [Avatar.HANDS, Avatar.HANDS], [Avatar.STAND, Avatar.TALK]][i])
	var seat := func(q: float) -> Vector3: return FIRE + Vector3(cos(q), 0, -sin(q)) * 2.3
	var turn := func(q: float) -> float: return atan2(-cos(q), sin(q))
	_stand([seat.call(0.5), seat.call(2.1), seat.call(3.7)], [turn.call(0.5), turn.call(2.1), turn.call(3.7)], [Avatar.SIT, Avatar.SIT, Avatar.SIT])
	goal("Dre lit a fire on the beach", func() -> Vector3: return FIRE, TONES.dre)
	await until(func() -> bool: return _near(FIRE, 6.5) and not p.car and game.heat == 0)
	_place(seat.call(5.2), turn.call(5.2), Avatar.SIT)
	shot(FIRE + Vector3(-5.6, 1.9, 4.2), FIRE + Vector3(0, 0.7, 0), Vector3(0.12, -0.03, 0.1), 46.0)
	say(["toast"])
	await hush()
	face(jade, 0.5)
	await scene(["tan"])
	game.scene = true
	shot(FIRE + Vector3(3.6, 1.3, -2.2), FIRE + Vector3(-0.6, 0.85, 1.6), Vector3(-0.08, 0, 0.05), 38.0)
	await _wait(1.2)
	face(kai, -0.4)
	say(["which_one"])
	await hush()
	face(p, 0.4)
	say(["what_for"])
	await hush()
	face(kai, 0.35)
	say(["gross"])
	await hush()
	shot(FIRE + Vector3(-7.0, 2.4, 1.0), FIRE + Vector3(4.0, 1.4, -1.0), Vector3(-0.5, 0.25, 0.1), 50.0)
	await _wait(2.6)
	p.pose = Avatar.STAND
	cut()
	_stand(City.at("crew")[0], City.at("crew")[1], City.at("crew")[2])
	return true


## Three cars, one red jacket. Whoever is wearing it gets handed the keys.
func _job7() -> bool:
	var p := game.player
	var t := p.thief
	var kerb: Vector3 = City.at("kerb")
	var paco := game._person("people/suit", 7, "Paco")
	paco.post = FLAMINGO + Vector3(-1.0, 0, 0.6)
	paco.facing = PI / 2.0
	paco.guest = true
	paco.position = paco.post
	add_child(paco)
	_extras.append(paco)
	face(dre, 0.4)
	await scene(["jacket"])
	face(kai, 0.4)
	await scene(["paco"])
	goal("Copy Paco, the Flamingo's valet", func() -> Vector3: return paco.global_position, TONES.dre)
	if not await until(func() -> bool: return t.faces.any(func(f: Dictionary) -> bool: return f.look == PACO)):
		return false
	say(["elevator"])
	paco.post = Vector3.INF                                       # off to rescue nobody
	paco.round = [[Vector3(41.0, 0.15, 7.0), 0.0, 400.0]]
	paco.say("My COUSIN? I don't have a... which elevator?!", 3.5)
	for i in 3:
		var car := _arrive(["sedan", "sports", "sports"][i], [Car.COATS[2], Car.COATS[1], Color(0.86, 0.85, 0.88)][i])
		goal("Be Paco, by the key stand  %d / 3" % i, func() -> Vector3: return FLAMINGO, TONES.dre)
		if not await until(func() -> bool: return t.look() == PACO and t.torn == 0.0 and _near(FLAMINGO, 5.0) and game.heat == 0 and not p.car):
			return false
		if not await _roll_up(car, ["If she comes back with SAND in her, I'll know.", "Keep the change. There isn't any.", "You. Red jacket. Do NOT open the glovebox."][i]):
			return false
		goal("He gave you the keys. Take it", func() -> Vector3: return car.global_position, TONES.dre)
		if not await until(func() -> bool: return p.car == car or car.fit <= 0.0) or car.fit <= 0.0:
			return false
		if i == 2:
			say(["envelope"])
		var left := [48.0, 38.0, 20.0][i] as float                    # until somebody asks where their car is
		var told := false
		while not (p.car == car and _near(kerb, 6.5) and absf(car.speed()) < 4.0 and game.heat == 0):
			if fell or car.fit <= 0.0:
				if car.fit <= 0.0:
					say(["wrecked"])
				return false
			left -= get_physics_process_delta_time()
			if left <= 0.0 and not told:
				told = true
				car.hot = 80.0
				game.accuse(PACO, car.global_position, 2 + i / 2)
				say(["asked"])
			goal("Lose them, then the motel" if game.heat > 0 else "Park it at the motel  0:%02d" % ceili(left) if left > 0.0 else "Park it at the motel", func() -> Vector3: return kerb if p.car == car else car.global_position, TONES.dre)
			await _tick()
		p.get_out()
		game.traffic.remove(car)
		Sound.play("cash")
		if i < 2:
			game.note("%d / 3" % (i + 1), "gold", "Dre already has the plates off")
			say(["one_down" if i == 0 else "two_down"])
	face(dre, 0.4)
	await scene(["mirage"])
	face(kai, -0.4)
	await scene(["everybody"])
	return true


## Aboard with a guest's face, through the galley with a steward's, into the study with nobody's. And then he is not alone.
func _job8() -> bool:
	var p := game.player
	var t := p.thief
	var h := game.house as Mirage
	h.welcome = false
	face(kai, 0.4)
	await scene(["one_guest"])
	face(dre, -0.4)
	await scene(["study"])
	for i in 2:
		var q := game.stranger()
		q.guest = true
		q.post = [Vector3(-73.6, 0.35, 1.0), Vector3(-73.8, 0.35, -0.9)][i]
		q.position = q.post
		q.facing = [PI - 0.4, 0.4][i]
		q.body.act = [Avatar.TALK, Avatar.CUP][i]
		h.roles[q.look()] = "guest"
		add_child(q)
		_extras.append(q)
	goal("Copy one of his guests, at the bottom of the ramp", func() -> Vector3: return Vector3(-73.7, 0.4, 0.0), TONES.kai)
	if not await until(func() -> bool: return h.room(p.global_position) != "" or t.faces.any(func(f: Dictionary) -> bool: return h.roles.get(f.look, "") == "guest" and f.look != "miles/miles_body")):
		return false
	goal("Up the ramp, with that face on", func() -> Vector3: return Mirage.GATE, TONES.kai)
	if not await until(func() -> bool: return h.room(p.global_position) != ""):
		return false
	say(["tray"])
	goal("Copy a steward, then the galley door", func() -> Vector3: return Vector3(-85.2, 1.3, -8.8), TONES.kai)
	if not await until(func() -> bool: return h.room(p.global_position) in ["Galley", "The Study"]):
		return false
	goal("Through the galley, into his study", func() -> Vector3: return Mirage.STAND, TONES.kai)
	var stand := Node3D.new()
	stand.position = Mirage.STAND
	add_child(stand)
	_extras.append(stand)
	var seen := [false]
	var use := {"verb": "LOOK", "name": "under the glass", "node": stand, "near": 1.8, "secs": 0.9, "do": func() -> void: seen[0] = true}
	game.uses.append(use)
	var found := await until(func() -> bool: return seen[0])
	game.uses.erase(use)
	if not found:
		return false
	# nothing under the glass but his own face
	game._calm()
	game.hot.clear()
	h.welcome = true
	var v := h.vincent
	v.round = [[Vector3(-91.3, 1.22, -6.7), PI, 900.0]]
	v.global_position = Vector3(-91.3, 1.22, -6.7)
	v.facing = PI
	v.body.rotation.y = PI
	v.reset_physics_interpolation()
	t.become(0, true)
	_place(Vector3(-91.6, 1.24, -8.75), PI, Avatar.STAND)
	shot(Vector3(-90.4, 2.75, -11.6), Vector3(-91.7, 2.3, -8.8), Vector3(-0.08, 0, 0.03), 44.0)
	say(["just_mirror"])
	await hush()
	p.body.rotation.y = 0.0
	for id: String in ["nine", "bathroom", "second_door", "my_name", "notice", "shake", "compliment", "offer", "have_job", "enjoy"]:
		if Lines.ALL[id][0] == "miles":
			face(p, -0.4 if id != "my_name" else 0.3)
		elif id in ["nine", "enjoy"]:
			shot(Vector3(-90.7, 3.0, -10.6), Vector3(-91.35, 2.55, -6.7), Vector3(0.04, 0, 0.10), 40.0)
		else:
			face(v, 0.4 if id != "compliment" else -0.2)
		if id == "shake":
			p.body.reach = 1.0
		say([id])
		await hush()
	cut()
	v.round = [[Vector3(-90.0, 4.5, -6.6), 0.0, 400.0]]
	goal("Walk out. Nobody is stopping you", func() -> Vector3: return Vector3(-70.0, 0.4, 0.0), TONES.guest)
	say(["let_you"])
	if not await until(func() -> bool: return h.room(p.global_position) == "" and p.global_position.x > -82.0 and game.heat == 0):
		return false
	goal("Back to the motel", func() -> Vector3: return City.at("home"), TONES.kai)
	if not await until(func() -> bool: return _near(City.at("home"), 9.0) and not p.car and game.heat == 0):
		return false
	face(dre, 0.4)
	await scene(["paid"])
	face(kai, -0.4)
	await scene(["told_nobody"])
	face(jade, 0.4)
	await scene(["we_run"])
	game.scene = true
	face(p, 0.35)
	say(["look_at_him"])
	await hush()
	shot(Vector3(-62.0, 3.0, 22.0), Vector3(-90.0, 6.0, -4.0), Vector3(0.7, 0.35, 0.5), 44.0)
	game.hud.title("To be continued", "he knew your name", Color(0.52, 0.46, 0.80))
	await _wait(5.0)
	cut()
	return true


## A film studio, a face off the taco queue, and one sheet of paper. And a blue light under the wrong door.
func _job9() -> bool:
	var p := game.player
	var t := p.thief
	if City.now == "miami":
		face(kai, 0.4)
		await scene(["la_room"])
		face(jade, -0.4)
		await scene(["boarding"])
		face(dre, 0.4)
		await scene(["not_it"])
		game.fly("losangeles")
		await until(func() -> bool: return false)
	var h := game.house as Halfmoon
	game.scene = true
	await _wait(0.3)
	game.hud.title("Los Angeles", "everybody here is pretending to be somebody", Color(0.95, 0.52, 0.16))
	for v: Array in [["", Vector3(64.0, 15.0, 16.0), Vector3(124.0, 25.0, -2.0), Vector3(-0.9, 0.35, -1.5), 46.0, 3.4], ["pretending", Vector3(13.0, 1.7, -1.5), Vector3(19.5, 7.4, 13.0), Vector3(0.5, 0.05, 0.0), 58.0], ["two_sides", Vector3(-30.0, 4.6, 3.0), Vector3(-30.0, 5.2, -30.0), Vector3(0.0, 0.5, -1.1), 56.0],
			["drive_in", Vector3(20.5, 2.6, -30.0), Vector3(31.0, 9.6, -53.0), Vector3(0.35, 0.05, 0.3), 58.0]]:
		shot(v[1], v[2], v[3], v[4])
		if v[0]:
			say([v[0]])
			await hush()
		else:
			await _wait(v[5])
	cut()
	face(lex, 0.4)
	await scene(["carrying", "lunch"])
	_lunch()
	goal("Copy somebody from the film crew, at the taco truck", func() -> Vector3: return TACOS, TONES.lex)
	if not await until(func() -> bool: return _holds(h, "crew")):
		return false
	goal("Through the studio gate, with that pass on", func() -> Vector3: return Halfmoon.GATE, TONES.kai)
	if not await until(func() -> bool: return h.room(p.global_position) != ""):
		return false
	say(["through"])
	var sheet := _paper(Vector3(-39.4, 0.80, -39.2))
	if not await _hands_on("TAKE", "the call sheet", sheet, "Find the call sheet, on Stage 4", TONES.kai):
		return false
	sheet.hide()
	say(["scene_twelve"])
	await hush()
	say(["blue_light"])
	var door := Vector3(-28.6, 0.15, -39.2)
	goal("Get close to Stage 9", func() -> Vector3: return door, TONES.kai)
	if not await until(func() -> bool: return _near(door, 2.4) and game.heat == 0):
		return false
	shot(Vector3(-31.4, 1.9, -36.8), Vector3(-20.0, 2.0, -43.6), Vector3(0.10, 0.0, -0.05), 50.0)
	await scene(["filming_what", "subject"])
	_lunch_over()
	say(["at_lunch"])
	game.accuse(t.look(), p.global_position, 2)
	if not await _off_the_lot(h):
		return false
	face(jade, 0.4)
	await scene(["who_looks"])
	face(p, 0.35)
	await scene(["everyone_looks"])
	return true


## Rex Valentine by his pool, Rex Valentine on his marks, and then Rex Valentine in the doorway.
func _job10() -> bool:
	var p := game.player
	var t := p.thief
	var h := game.house as Halfmoon
	face(lex, 0.4)
	await scene(["rude", "by_pool"])
	_move(h.rex, Vector3(-35.4, 0.15, 14.6), -1.5)
	h.rex.round = [[Vector3(-35.4, 0.15, 14.6), -1.5, 26.0], [Vector3(-44.4, 0.42, 22.6), PI, 14.0]]
	goal("Copy Rex Valentine, by his pool", func() -> Vector3: return h.rex.global_position, TONES.lex)
	if not await until(func() -> bool: return _holds(h, "star")):
		return false
	say(["no_shoes"])
	goal("Be Rex. They want you on Stage 4", func() -> Vector3: return Halfmoon.GATE if h.room(p.global_position) == "" else Halfmoon.MARKS[1], TONES.lex)
	var hello := false
	while not (h.room(p.global_position) == "Stage 4" and t.look() == REX):
		if fell:
			return false
		if not hello and t.look() == REX and _near(Halfmoon.GATE, 5.0):
			hello = true
			h._staff[0].say("Mr. Valentine! My wife loved the twin one!", 3.2)
		await _tick()
	h.filming = true
	h.margot.round = [[Vector3(-39.8, 0.15, -40.8), PI, 900.0]]
	_move(h.margot, Vector3(-39.8, 0.15, -40.8), PI)
	face(h.margot, 0.4)
	await scene(["finally"])
	for i in 3:
		say([["take_one", "take_two", "take_three"][i]])
		var mark := Halfmoon.MARKS[i]
		goal("Hit the %s mark, and hold it  %d / 3" % [["red", "gold", "blue"][i], i], func() -> Vector3: return mark, [TONES.jade, TONES.dre, TONES.kai][i])
		var held := 0.0
		var lost := false
		while held < 0.8:
			if fell:
				h.filming = false
				return false
			if t.look() != REX and not lost:
				lost = true
				h.margot.say("Who is THIS?! Where's Rex?!", 3.0)
			lost = lost and t.look() != REX
			held = held + get_physics_process_delta_time() if t.look() == REX and _near(mark, 1.1) and p.velocity.length() < 0.6 else 0.0
			await _tick()
		_place(mark, 0.0, [Avatar.HANDS, Avatar.COWER, Avatar.GROOVE][i])
		shot(Vector3(-42.0, 1.75, -42.4), mark + Vector3(0, 1.25, 0), Vector3.ZERO, 30.0)
		await _wait(0.9)
		await game.hud.snap(["Take one: shock", "Take two: terror", "Take three: oh no"][i])
		Sound.play("tick")
		game.hud.flash(0.9)
		await _wait(0.7)
		p.pose = Avatar.STAND
		cut()
	face(h.margot, -0.4)
	await scene(["felt"])
	# and now the man himself
	_place(Vector3(-41.6, 0.27, -47.4), 0.0, Avatar.STAND)
	h.rex.round = [[Vector3(-41.0, 0.15, -43.6), PI, 900.0]]
	_move(h.rex, Vector3(-41.0, 0.15, -43.6), PI)
	shot(p.global_position + Vector3(0.7, 1.75, -1.5), h.rex.global_position + Vector3(0, 1.45, 0), Vector3(-0.1, 0, 0), 46.0)
	for id: String in ["who_is_that", "im_you", "id_know", "print_both", "six_hours", "did_who", "gloves"]:
		if id != "who_is_that":
			face({"miles": p, "rex": h.rex, "margot": h.margot}[Lines.ALL[id][0]], -0.4 if id in ["id_know", "gloves"] else 0.4)
		say([id])
		await hush()
	p.pose = Avatar.STAND
	cut()
	h.filming = false
	say(["two_of_him"])
	game.accuse(t.look(), p.global_position, 3)
	h.rex.round = [[Vector3(-15.2, 0.15, -10.9), 0.2, 40.0], [Vector3(-20.6, 0.15, -17.2), 2.6, 14.0]]
	if not await _off_the_lot(h):
		return false
	face(lex, 0.4)
	await scene(["a_movie"])
	face(kai, -0.4)
	await scene(["not_sending"])
	face(lex, -0.3)
	await scene(["define"])
	return true


## Every screen on Stage 9 has his own face on it, whoever he happens to be wearing.
func _job11() -> bool:
	var p := game.player
	var t := p.thief
	var h := game.house as Halfmoon
	face(kai, 0.4)
	await scene(["white_coats"])
	face(dre, -0.4)
	await scene(["film_cans"])
	_lunch()
	var coat: Person = h._staff.filter(func(q: Person) -> bool: return q.face_name == "Lindqvist")[0]
	coat.round = [[Vector3(-32.0, 0.15, -48.4), 0.6, 400.0]]
	_move(coat, Vector3(-32.0, 0.15, -48.4), 0.6)
	goal("Get on the lot, and copy the white coat by the water tower", func() -> Vector3: return coat.global_position if h.room(p.global_position) else Halfmoon.GATE, TONES.kai)
	if not await until(func() -> bool: return _holds(h, "tech")):
		return false
	goal("Into Stage 9, in the white coat", func() -> Vector3: return Vector3(-26.4, 0.15, -39.2), TONES.kai)
	if not await until(func() -> bool: return h.room(p.global_position) == "Stage 9"):
		return false
	# he walks in as somebody else, and it makes no difference
	game._calm()
	game.hot.clear()
	h.filming = true
	_place(Halfmoon.RING + Vector3(0.0, 0.0, 0.4), PI, Avatar.STAND)
	var up := create_tween()
	up.tween_property(h, "seen", 1.0, 3.2)
	shot(Vector3(-18.6, 1.5, -38.6), Vector3(-17.4, 2.7, -49.0), Vector3(0.12, 0.10, 0.10), 66.0)
	await _wait(2.6)
	say(["on_screen"])
	await hush()
	t.become(0, true)
	for id: String in ["not_that", "seen_all", "the_walk", "how_long", "since_roof", "what_want", "properly"]:
		if Lines.ALL[id][0] == "miles":
			face(p, 0.4 if id != "how_long" else -0.4)
		else:                                                   # there is nobody to look at. Only him, forty times
			var a: float = {"seen_all": 0.4, "the_walk": 2.5, "since_roof": 4.0, "properly": 5.4}[id]
			shot(Halfmoon.RING + Vector3(cos(a) * 3.2, 1.0, sin(a) * 3.2), Halfmoon.RING + Vector3(-cos(a) * 3.0, 2.3, -sin(a) * 3.0), Vector3(-sin(a), 0.05, cos(a)) * 0.22, 68.0)
		say([id])
		await hush()
	p.pose = Avatar.STAND
	cut()
	var can := _tin(Halfmoon.REEL)
	if not await _hands_on("TAKE", "the reel with your name on it", can, "The archive. Take a reel", TONES.dre):
		h.filming = false
		return false
	can.hide()
	h.filming = false
	Westbrook.screens.set_shader_parameter("broken", 1.0)
	Sound.play("glass", -4.0, 0.6)
	game.hud.flash(0.5)
	say(["power"])
	game.accuse(t.look(), p.global_position, 3)
	var car := _car("sports", Vector3(-21.0, 0.0, -3.9), PI)
	car.fine = func() -> bool: return true
	var street := Vector3(-41.0, 0.15, -20.0)
	goal("Out the big door, and through the fake street", func() -> Vector3: return street, TONES.dre)
	if not await until(func() -> bool: return _near(street, 7.0) or h.room(p.global_position) == ""):
		return false
	say(["our_block", "plywood"])
	goal("Jade left a car outside the gate", func() -> Vector3: return car.global_position, TONES.jade)
	if not await until(func() -> bool: return p.car != null):
		return false
	say(["the_river"])
	goal("Down the ramp, into the river", func() -> Vector3: return Vector3(-73.0, 0.5, 56.0), TONES.jade)
	if not await until(func() -> bool: return p.global_position.y < -2.0 or game.heat == 0):
		return false
	if not await _off_the_lot(h):
		return false
	await _the_last_reel()
	return true


## They thread it up on the big screen. It is not a film about the past.
func _the_last_reel() -> void:
	var p := game.player
	var screen := Westbrook.show
	for q in game.party.guests:
		q.visible = false
	_stand([Vector3(27.2, 0.15, -30.0), Vector3(33.6, 0.15, -30.2), Vector3(29.2, 0.15, -30.8)], [PI, PI, PI], [Avatar.STAND, Avatar.CUP, Avatar.STAND])
	_move(lex, Vector3(35.4, 0.15, -30.6), PI)
	_place(Vector3(31.4, 0.15, -30.6), PI, Avatar.STAND)
	screen.set_shader_parameter("found", load("res://assets/faces/miles_body.png"))
	screen.set_shader_parameter("tonight", 1.0)
	shot(Vector3(25.0, 1.9, -26.0), Vector3(31.0, 7.4, -52.0), Vector3(0.12, 0.02, 0.0), 60.0)
	await _wait(1.0)
	say(["socks", "skip_end"])
	await hush()
	shot(Vector3(42.2, 3.2, -27.2), Vector3(30.0, 4.2, -38.0), Vector3.ZERO, 50.0)          # what somebody behind them can see
	if DisplayServer.get_name() != "headless":
		for i in 3:
			await _tick()
		game.hud.visible = false
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		game.hud.visible = true
		im.resize(960, 480)
		screen.set_shader_parameter("found", ImageTexture.create_from_image(im))
		screen.set_shader_parameter("wide", 1.0)
	shot(Vector3(30.8, 1.7, -25.4), Vector3(30.8, 8.4, -52.0), Vector3(0.0, 0.03, -0.25), 56.0)
	await _wait(1.4)
	say(["thats_here", "right_now"])
	await hush()
	face(p, 0.35)
	say(["nobody_move"])
	await hush()
	var him := crew("people/vincent", "_0", "Vincent Cross", Vector3(87.0, 6.44, -3.3), -PI / 2.0, Avatar.STAND)
	_extras.append(him)
	shot(Vector3(62.0, 6.0, -22.0), Vector3(87.0, 7.6, -2.8), Vector3(0, 0, 0), 6.0)
	await _wait(2.8)
	him.visible = false
	Sound.play("glass", -8.0, 0.7)
	game.hud.flash(0.5)
	await _wait(1.6)
	# later: nobody left but the popcorn
	for q: Person in [jade, dre, kai, lex]:
		q.visible = false
	p.visible = false
	var cruz := crew("crew/elena", "_body", "Det. Cruz", Vector3(30.8, 0.15, -32.0), PI, Avatar.STAND)
	_extras.append(cruz)
	shot(Vector3(28.2, 0.8, -26.6), Vector3(31.0, 5.2, -50.0), Vector3(0.08, 0.05, -0.12), 58.0)
	await _wait(1.6)
	say(["hiding"])
	await hush()
	face(cruz, 0.4)
	say(["from_him"])
	await hush()
	shot(Vector3(30.8, 2.0, -36.4), Vector3(30.8, 1.5, -31.0), Vector3(0.0, 0.5, -0.9), 44.0)
	game.hud.title("End of Act Two", "he was never the only one being watched", Color(0.95, 0.52, 0.16))
	await _wait(5.0)
	screen.set_shader_parameter("tonight", 0.0)
	screen.set_shader_parameter("wide", 0.0)
	for q in game.party.guests:
		q.visible = true
	for q: Person in [jade, dre, kai, lex]:
		q.visible = true
	p.visible = true
	p.pose = Avatar.STAND
	cut()
	_stand(City.at("crew")[0], City.at("crew")[1], City.at("crew")[2])
	_move(lex, City.at("crew")[0][3], City.at("crew")[1][3])


## Two of the film crew, on their break, at Tacos La Luna. They leave the lot to do it, so there is only ever one of each.
func _lunch() -> void:
	for i in 2:
		var q: Person = game.house._staff.filter(func(x: Person) -> bool: return x.face_name == ["Dez", "Inez"][i])[0]
		_out.append([q, q.round, q._habit])
		var at: Vector3 = TACOS + [Vector3(-1.4, 0, 0.0), Vector3(-0.3, 0, -0.9)][i]
		q.round = [[at, [1.9, -1.2][i], 900.0]]
		q._habit = [Avatar.CUP, Avatar.TALK][i]
		_move(q, at, [1.9, -1.2][i])


func _lunch_over() -> void:
	for v: Array in _out:
		v[0].round = v[1]
		v[0]._habit = v[2]
		_move(v[0], v[1][0][0], v[1][0][1])
	_out.clear()


## Whether he is carrying the face of somebody who does that for a living.
func _holds(h: House, role: String) -> bool:
	return game.player.thief.faces.any(func(f: Dictionary) -> bool: return h.roles.get(f.look, "") == role)


func _off_the_lot(h: House) -> bool:
	while h.room(game.player.global_position) != "" or game.heat > 0 or not _near(City.at("home"), 8.0) or game.player.car:
		if fell:
			return false
		var on_it := h.room(game.player.global_position) != ""
		goal("Get off the lot" if on_it else "Lose them" if game.heat > 0 else "Back to the Moonbeam", func() -> Vector3: return Halfmoon.GATE if on_it else City.at("home"), TONES.kai)
		await _tick()
	return true


## Something to pick up, or press, or read: marks it, waits for his hands.
func _hands_on(verb: String, named: String, thing: Node3D, line: String, tone: Color) -> bool:
	var done := [false]
	var use := {"verb": verb, "name": named, "node": thing, "near": 1.9, "secs": 0.7, "do": func() -> void: done[0] = true}
	game.uses.append(use)
	goal(line, func() -> Vector3: return thing.global_position, tone)
	var ok := await until(func() -> bool: return done[0])
	game.uses.erase(use)
	return ok


func _prop(mesh: Mesh, at: Vector3, colour: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var paint := StandardMaterial3D.new()
	paint.albedo_color = colour
	paint.emission_enabled = true
	paint.emission = colour * 0.35
	m.mesh = mesh
	m.material_override = paint
	m.position = at
	add_child(m)
	_extras.append(m)
	return m


func _paper(at: Vector3) -> MeshInstance3D:
	var b := BoxMesh.new()
	b.size = Vector3(0.24, 0.02, 0.32)
	return _prop(b, at, Color(0.95, 0.93, 0.86))


func _tin(at: Vector3) -> MeshInstance3D:
	var c := CylinderMesh.new()
	c.top_radius = 0.19
	c.bottom_radius = 0.19
	c.height = 0.06
	return _prop(c, at, Color(0.95, 0.72, 0.25))


## Somebody, somewhere else, this instant.
func _move(q: Person, at: Vector3, facing: float) -> void:
	q.global_position = at
	if q.post != Vector3.INF:
		q.post = at
	q.facing = facing
	q.body.rotation.y = facing
	q._goal = Vector3.INF
	q._way.clear()
	q.reset_physics_interpolation()


## A car for the valet: waits up the road until somebody is there to take the keys.
func _arrive(kind: String, coat: Color) -> Car:
	var c := _car(kind, Vector3(58.0, 0.0, -44.0), -PI / 2.0)
	c.coat = coat
	Motor.paint(c._body, "coat", coat)
	c.lamps(true)
	c.fine = func() -> bool: return game.player.thief.look() == PACO
	return c


## Down the road, in to the kerb, and whoever is in it gets out.
func _roll_up(c: Car, words: String) -> bool:
	var u := 0.0
	c.process_mode = Node.PROCESS_MODE_DISABLED
	while u < 1.0:
		if fell:
			c.process_mode = Node.PROCESS_MODE_INHERIT
			return false
		u += get_physics_process_delta_time() / 4.6
		var k := 1.0 - (1.0 - u) * (1.0 - u)
		c.global_position = Vector3(lerpf(58.0, 56.2, smoothstep(0.62, 1.0, k)), 0.0, lerpf(-44.0, 16.6, minf(k, 1.0)))
		await _tick()
	c.process_mode = Node.PROCESS_MODE_INHERIT
	c.reset_physics_interpolation()
	Sound.play("door", -8.0)
	var q := game.stranger()
	q.guest = true
	q.position = Vector3(54.4, 0.15, 17.0)
	q.facing = -PI / 2.0
	q.round = [[Vector3(49.6, 0.15, 16.4), -PI / 2.0, 500.0]]
	add_child(q)
	_extras.append(q)
	q.say(words, 4.0)
	return true


## Miles, put somewhere for a scene.
func _place(at: Vector3, turn: float, act: int) -> void:
	var p := game.player
	_quiet()
	p.global_position = at
	p.velocity = Vector3.ZERO
	p.body.rotation.y = turn
	p.pose = act
	p.body.act = act
	p.body.velocity = Vector3.ZERO
	p.body._process(1.0)
	p.reset_physics_interpolation()


## The two of them in front of something, a flash, and it is on paper.
func _picture(v: Array, acts: Array) -> void:
	var p := game.player
	if p.car:
		p.get_out()
	if p.thief.now > 0:
		p.thief.become(0, true)
	var to: Vector3 = v[2] - v[0]
	var turn := atan2(to.x, to.z)
	var side := Vector3(cos(turn), 0, -sin(turn)) * 0.42
	_place(v[0] + side, turn - 0.15, acts[0])
	kai._habit = acts[1]
	kai.global_position = v[0] - side
	kai.facing = turn + 0.15
	kai.body.rotation.y = turn + 0.15
	kai.post = kai.global_position
	kai.reset_physics_interpolation()
	shot(v[2], (v[0] + Vector3(0, 1.35, 0)).lerp(v[1], 0.35), Vector3.ZERO, 46.0)
	say([v[4]])
	await hush()
	await _wait(0.4)
	await game.hud.snap(v[3])
	Sound.play("tick")
	game.hud.flash(1.0)
	await _wait(0.3)
	p.pose = Avatar.STAND
	cut()
	kai.global_position = City.at("crew")[0][2]
	kai.post = kai.global_position
	kai.facing = City.at("crew")[1][2]
	kai._habit = City.at("crew")[2][2]
	kai.reset_physics_interpolation()


# ---- how scenes are told --------------------------------------------------------------------------------------

## Waits for something. False if he was caught or knocked out first.
func until(what: Callable) -> bool:
	while not what.call():
		if fell and step > 1:
			return false
		await _tick()
	return true


func goal(line: String, where := Callable(), tone := Hud.VIOLET) -> void:
	game.hud.goal = line
	game.hud.tone_of_mark = tone
	_where = where
	if not where.is_valid():
		game.hud.mark = Vector3.INF


func say(ids: Array) -> void:
	if game.hud.skip_all and game.scene:
		return
	for id: String in ids:
		game.talk(id, false, true)


func hush() -> void:
	await _tick()
	while not game.hud.quiet():
		if game.hud.skip:
			game.hud.hush()
		await _tick()


## From here on it is a scene: whatever was in his ear can wait.
func _quiet() -> void:
	if not game.scene:
		game.hud.let_go()
		game.hud.hush()
		game.hud._queue.clear()
	game.scene = true
	game.player.gun.draw("")


## Cut to a camera of its own: where it is, what it looks at, how it drifts each second.
func shot(from: Vector3, at: Vector3, drift := Vector3.ZERO, fov := 38.0) -> void:
	_quiet()
	_from = from
	_to = at
	_drift = drift
	_t = 0.0
	_cam.fov = fov
	_cam.make_current()
	_light((from - at).normalized().rotated(Vector3.UP, 0.75) + Vector3(0, 0.45, 0), 0.55)
	game.player.body.visible = true


func cut() -> void:
	game.scene = false
	game.hud.skip_all = false
	game.hud.let_go()
	game.player.body.visible = true
	game.player.cam.make_current()
	_light(Vector3.UP, 0.0)


## A close look at somebody's face, from a little to one side.
func face(q: Node3D, side: float) -> void:
	var turn: float = q.body.rotation.y
	var ahead := Vector3(sin(turn), 0, cos(turn))
	var eyes := q.global_position + Vector3(0, 1.62 if q.body.act != Avatar.SIT else 1.20, 0)
	var best := side
	var far := 0.0
	for s: float in [side, -side, side * 0.3, side * 2.0, -side * 2.0]:             # the first side with nothing in the way
		var room := _room(eyes, eyes + (ahead * 1.85).rotated(Vector3.UP, s))
		if room > far + 0.05:
			far = room
			best = s
	shot(eyes + (ahead * minf(far - 0.1, 1.75)).rotated(Vector3.UP, best) + Vector3(0, -0.06, 0), eyes + Vector3(0, -0.10, 0), (ahead * -0.05).rotated(Vector3.UP, best + 1.2))
	if q != game.player and Geometry3D.get_closest_point_to_segment(game.player.global_position + Vector3(0, 1.6, 0), _from, eyes).distance_to(game.player.global_position + Vector3(0, 1.6, 0)) < 0.8:
		game.player.body.visible = false                          # he is standing in the way
	_light(ahead * 0.9 + (_from - eyes).normalized() * 0.5 + Vector3(0, 0.45, 0), 0.34 if q is Person and q.face_name in ["???", "Vincent Cross"] else 0.80)


func _light(to: Vector3, much: float) -> void:
	RenderingServer.global_shader_parameter_set("key", Vector4(to.x, to.y, to.z, much))


func _room(from: Vector3, to: Vector3) -> float:
	var ray := PhysicsRayQueryParameters3D.create(from, to, 1 | 8)
	var hit := game.get_world_3d().direct_space_state.intersect_ray(ray)
	return from.distance_to(hit.position if hit else to)


## Where Jade, Dre and Kai are, which way they look, and what they do there.
func _stand(at: Array, facing: Array, acts: Array) -> void:
	for i in 3:
		var q: Person = [jade, dre, kai][i]
		q.post = at[i]
		q.global_position = at[i]
		q.facing = facing[i]
		q.body.act = acts[i]
		q._habit = acts[i]
		q.body._process(1.0)                                      # already doing it when the camera gets there
		q.reset_physics_interpolation()


## Lines over whatever the camera is on, then back to him.
func scene(ids: Array, from := Vector3.INF, at := Vector3.ZERO) -> void:
	if from != Vector3.INF:
		shot(from, at, Vector3(0.06, 0, 0.04), 45.0)
	say(ids)
	await hush()
	cut()


## Miles and the man in silver, cutting between them on every line.
func _meet(guest: Person, ids: Array) -> void:
	var p := game.player
	var to := guest.global_position.direction_to(p.global_position)
	guest.facing = atan2(to.x, to.z)
	guest.body.rotation.y = guest.facing
	p.body.rotation.y = guest.facing + PI
	p.gun.draw("")
	for i in ids.size():
		if Lines.ALL[ids[i]][0] == "miles":
			face(p, -0.45)
		elif i == 0:                                        # over his shoulder first
			var eye := p.global_position + Vector3(0, 1.75, 0)
			var back := (to * 1.1).rotated(Vector3.UP, 0.5)
			if _room(eye, eye + back) < 1.0:
				back = (to * 1.1).rotated(Vector3.UP, -0.5)
			shot(eye + back * clampf(_room(eye, eye + back) - 0.15, 0.2, 1.0), guest.global_position + Vector3(0, 1.5, 0), -to * 0.05)
		else:
			face(guest, 0.4)
		say([ids[i]])
		await hush()


## A blink, and nobody is there.
func _gone(guest: Person) -> void:
	Sound.play("glass", -8.0, 0.7)
	game.hud.flash(0.6)
	var at := guest.global_position
	_where = Callable()
	game.hud.mark = Vector3.INF
	game.people.erase(guest)
	guest.queue_free()
	var eye := game.player.global_position + Vector3(0, 2.1, 0)
	var back := Vector3.ZERO
	for a: float in [0.0, 0.6, -0.6, 1.1, -1.1]:                                     # straight back, or wherever there is no wall
		var way := (at.direction_to(game.player.global_position) * 2.6).rotated(Vector3.UP, a)
		way *= maxf(_room(eye, eye + way) - 0.2, 0.0) / 2.6
		if way.length() > back.length() + 0.05:
			back = way
	shot(eye + back, at + Vector3(0, 1.0, 0), Vector3(0, 0.05, 0), 50.0)
	await _wait(1.5)
	cut()


## What he left on Dre's table: black, with a mirror where the name should be.
func _card() -> void:
	var card := Node3D.new()
	card.position = Vector3(23.12, 0.585, 16.42)
	card.rotation.y = 0.5
	var paper := BoxMesh.new()
	paper.size = Vector3(0.19, 0.006, 0.115)
	var glass := CylinderMesh.new()
	glass.top_radius = 0.034
	glass.bottom_radius = 0.034
	glass.height = 0.008
	for part: Array in [[paper, Color(0.03, 0.02, 0.05), 0.0], [glass, Color(0.86, 0.90, 1.0), 1.0]]:
		var m := MeshInstance3D.new()
		m.mesh = part[0]
		var paint := StandardMaterial3D.new()
		paint.albedo_color = part[1]
		paint.emission_enabled = part[2] > 0.0
		paint.emission = Color(0.55, 0.58, 0.75)
		m.material_override = paint
		card.add_child(m)
	add_child(card)
	_extras.append(card)


func _stranger(at: Vector3) -> Person:
	var to := game.player.global_position - at
	var q := crew("people/suit", "_5", "???", at, atan2(to.x, to.z), Avatar.STAND)
	_extras.append(q)
	return q


func _car(kind: String, at: Vector3, yaw: float) -> Car:
	for c in game.traffic.cars.duplicate():                 # nobody else is parked there tonight
		if c.global_position.distance_to(at) < 6.0 and c != game.player.car:
			game.traffic.remove(c)
	var c := game.traffic.make(kind, at, yaw)
	c.tag = "job"
	_extras.append(c)
	return c


func _near(at: Vector3, far: float) -> bool:
	return game.player.global_position.distance_to(at) < far


func _loot_near() -> Vector3:
	var best := Vector3.INF
	for l in game.loot:
		if l.there and l.worth < 1000 and l.node.global_position.distance_to(game.player.global_position) < best.distance_to(game.player.global_position):
			best = l.node.global_position
	return best


func _wait(secs: float) -> void:
	while secs > 0.0 and not (game.scene and game.hud.skip_all):
		await _tick()
		secs -= get_physics_process_delta_time()


## Next frame. If the city has been swapped out in the meantime this never comes back, and the telling stops there.
func _tick() -> void:
	await get_tree().physics_frame
	if not is_inside_tree():
		await _never


func _process(dt: float) -> void:
	_t += dt
	if _where.is_valid():
		game.hud.mark = _where.call()
	if game.scene:
		_cam.global_position = _from + _drift * _t + Vector3(sin(_t * 0.9), sin(_t * 1.3), 0) * 0.006
		_cam.look_at(_to)
