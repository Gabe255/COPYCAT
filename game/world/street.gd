class_name Street extends Node3D
## What goes on out here whether he has a job or not: a hoop and a wager, three cups and a pea, and somebody running off with a purse.

const BET := 40
const LINE := 4.7                  # metres from under the rim

var game: Game
var on := ""                       # hoops, cups, snatch
var still := false                 # he is standing at it
var meter := {}                    # the shot: {at, goal, near}
var score := [0, 0, 0]             # his, theirs, balls gone
var cups := {}                     # {x: where each cup is, lift, pea, look, pot, say}
var rival: Person
var dealer: Person
var thief: Person
var mark: Person
var purse := Node3D.new()
var _ball := MeshInstance3D.new()
var _next := 55.0                  # until somebody grabs a purse
var _shut := 0.0                   # the dealer has had enough of him
var _table: Vector3


func _ready() -> void:
	var skin := func(c: Color) -> StandardMaterial3D:
		var m := StandardMaterial3D.new()
		m.albedo_color = c
		m.roughness = 0.7
		m.emission_enabled = true
		m.emission = c * 0.35
		return m
	_ball.mesh = SphereMesh.new()
	_ball.mesh.radius = 0.12
	_ball.mesh.height = 0.24
	_ball.mesh.radial_segments = 20
	_ball.mesh.rings = 10
	_ball.material_override = skin.call(Color(0.86, 0.36, 0.10))
	_ball.visible = false
	add_child(_ball)
	for b: Array in [[Vector3.ZERO, Vector3(0.30, 0.20, 0.11), Color(0.85, 0.12, 0.36)], [Vector3(0, 0.05, 0), Vector3(0.31, 0.04, 0.12), Color(0.95, 0.72, 0.25)], [Vector3(0, 0.17, 0), Vector3(0.16, 0.02, 0.02), Color(0.95, 0.72, 0.25)]]:
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		m.mesh.size = b[1]
		m.position = b[0]
		m.material_override = skin.call(b[2])
		purse.add_child(m)
	purse.visible = false
	add_child(purse)
	var can := func() -> bool: return on == "" and game.side._open and not game.story.on and not game.side.busy() and game.heat == 0
	var h: Array = City.ALL[City.now].get("hoop", [])
	if h:
		rival = _local(Vector3(h[0].x, 0.15, h[0].z) + h[1] * (LINE + 0.4) + h[1].cross(Vector3.UP) * 1.9, atan2(-h[1].x, -h[1].z))
		game.uses.append({"verb": "SHOOT", "name": "five for $%d" % BET, "node": rival, "near": 2.6, "secs": 0.3, "do": hoops, "when": can})
	var c: Array = City.at("cups")
	_table = c[0]
	var out := Vector3(sin(c[1]), 0, cos(c[1]))
	dealer = _local(c[0] - out * 0.62, c[1])
	for b: Array in [[Vector3(0, 0.40, 0), Vector3(0.92, 0.80, 0.42), Color(0.36, 0.20, 0.10)], [Vector3(0, 0.83, 0), Vector3(1.04, 0.05, 0.54), Color(0.10, 0.36, 0.24)], [Vector3(-0.26, 0.93, 0.05), Vector3(0.13, 0.16, 0.13), Color(0.85, 0.20, 0.16)], [Vector3(0, 0.93, 0.05), Vector3(0.13, 0.16, 0.13), Color(0.85, 0.20, 0.16)], [Vector3(0.26, 0.93, 0.05), Vector3(0.13, 0.16, 0.13), Color(0.85, 0.20, 0.16)]]:
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new() if b[1].y != 0.16 else CylinderMesh.new()
		if m.mesh is BoxMesh:
			m.mesh.size = b[1]
		else:
			m.mesh.height = 0.16
			m.mesh.top_radius = 0.05
			m.mesh.bottom_radius = 0.075
		m.position = _table + b[0].rotated(Vector3.UP, c[1])
		m.rotation.y = c[1]
		m.material_override = skin.call(b[2])
		add_child(m)
	var solid := StaticBody3D.new()
	solid.collision_layer = 1
	solid.position = _table + Vector3(0, 0.4, 0)
	solid.rotation.y = c[1]
	solid.add_child(CollisionShape3D.new())
	solid.get_child(0).shape = BoxShape3D.new()
	solid.get_child(0).shape.size = Vector3(1.0, 0.8, 0.5)
	add_child(solid)
	game.uses.append({"verb": "PLAY", "name": "three cups, $20", "node": dealer, "near": 2.0, "secs": 0.3, "do": shuffle, "when": func() -> bool: return can.call() and _shut <= 0.0 and game.money >= 20})


func _local(at: Vector3, turn: float) -> Person:
	var q := game.stranger()
	q.post = at
	q.facing = turn
	q.position = at
	add_child(q)
	return q


## For the map: where, what sort of sign, what it is called, and whether it is on.
func places() -> Array:
	var all := []
	for d: Array in City.at("doors"):
		if d[1] != "flat":
			all.append([d[3], d[1], d[2].substr(0, 1).to_upper() + d[2].substr(1), game.day.open(d[1]) and not game.doors.gone(d[0], "shut")])
	if game.side._open:
		if rival:
			all.append([rival.post, "hoop", "Hoops", true])
		all.append([_table, "cups", "Three cups", _shut <= 0.0])
		all.append([City.at("start"), "race", "Jade's race", true])
		for i in game.gigs.givers.size():
			if game.gigs.open(i):
				all.append([game.gigs.givers[i].global_position, "job", "Work: " + Gigs.NAMES[game.gigs.kind(i)], true])
	return all


## He has had enough, or something else has.
func _off() -> bool:
	var p := game.player
	var want := maxf(Input.get_vector("left", "right", "forward", "back").length(), p.touch.stick.length())
	return want > 0.6 or Input.is_action_just_pressed("jump") or game.heat > 0 or p.body.down or game.out_of_play() or p.car != null


func _frame() -> float:
	await get_tree().physics_frame
	if not is_inside_tree():
		await game.story._never
	return get_physics_process_delta_time()


func _rest(secs: float) -> bool:
	while secs > 0.0:
		secs -= await _frame()
		if _off():
			return false
	return true


# ---- the hoop --------------------------------------------------------------------------------------------------------

func hoops() -> void:
	var h: Array = City.at("hoop")
	var p := game.player
	var stake := mini(BET, game.money)
	on = "hoops"
	still = true
	score = [0, 0, 0]
	p.global_position = Vector3(h[0].x, p.global_position.y, h[0].z) + h[1] * LINE
	p.velocity = Vector3.ZERO
	p.face(atan2(h[1].x, h[1].z))
	rival.say(["Five shots. Loser pays.", "You any good? You don't look any good.", "Money first. Then embarrassment."].pick_random(), 3.0)
	game.talk("hoops", true)
	var good := await _rest(0.8)
	while good and score[2] < 5:
		meter = {"at": 0.0, "goal": randf_range(0.55, 0.86), "near": 0.115 - 0.011 * score[2]}
		_ball.visible = true
		var t := 0.0
		var shot := false
		while not shot and good:
			var dt := await _frame()
			t += dt
			meter.at = 0.5 - 0.5 * cos(t * (2.6 + 0.35 * score[2]))
			_ball.global_position = p.global_position + p.body.global_basis * Vector3(0, 1.22, 0.36)
			good = not _off()
			shot = t > 0.3 and (Input.is_action_just_pressed("act") or Input.is_action_just_pressed("fire"))
		if not good:
			break
		var off: float = absf(meter.at - meter.goal)
		var clean: bool = off < meter.near
		var long: float = signf(meter.at - meter.goal)
		meter = {}
		await _shoot(p.body, clean, long)
		score[0] += int(clean)
		if clean:
			rival.say(["Lucky.", "Okay. OKAY.", "Who taught you that?", "The wind did that."].pick_random(), 1.6)
		good = await _rest(0.35)
		if not good:
			break
		var hit := randf() < 0.52
		await _shoot(rival.body, hit, [-1.0, 1.0].pick_random())
		score[1] += int(hit)
		score[2] += 1
		good = await _rest(0.4)
	_ball.visible = false
	meter = {}
	still = false
	on = ""
	if not good:
		game.money -= stake
		game.note("-$%d" % stake, "low", "walking off is losing")
	elif score[0] > score[1]:
		game.money += stake + 20
		game.note("+$%d" % (stake + 20), "gold", "%d to %d" % [score[0], score[1]])
		Sound.play("win", -4.0)
		rival.say(["Same time tomorrow. I'll stretch first.", "Take it. TAKE it. Go."].pick_random(), 3.0)
	elif score[0] == score[1]:
		game.note("%d all" % score[0], "low", "everybody keeps their money")
		rival.say("Call it even? Even.", 3.0)
	else:
		game.money -= stake
		game.note("-$%d" % stake, "low", "%d to %d" % [score[0], score[1]])
		rival.say(["Thank you for shopping.", "Don't cry on the court. It gets slippery."].pick_random(), 3.0)
	Save.store(game)


## Up off his fingers, and either through or off the iron.
func _shoot(who: Avatar, clean: bool, long: float) -> void:
	var h: Array = City.at("hoop")
	who.play("shoot", 0.95)
	_ball.visible = true
	var t := 0.0
	while t < 0.60:                                                  # with him, on the way up
		t += await _frame()
		var k := smoothstep(0.28, 0.60, t)
		_ball.global_position = who.global_position + who.global_basis * Vector3(0, lerpf(1.22 - 0.25 * smoothstep(0.0, 0.28, t), 2.28, k), lerpf(0.36, 0.22, k))
	Sound.play("whoosh", -14.0, 1.3)
	var from := _ball.global_position
	var to: Vector3 = h[0] + (Vector3.ZERO if clean else -h[1] * long * 0.23 + Vector3(0, 0.08, 0))
	var v := (to - from) / 0.95 + Vector3(0, 9.8 * 0.95 * 0.5, 0)
	t = 0.0
	while t < 0.95:
		t += await _frame()
		_ball.global_position = from + v * t + Vector3(0, -4.9 * t * t, 0)
		_ball.rotation.x += 0.2
	v = Vector3(0, -3.2, 0) if clean else h[1] * randf_range(1.2, 2.4) + h[1].cross(Vector3.UP) * randf_range(-1.6, 1.6) + Vector3(0, 2.4, 0)
	Sound.play("whoosh" if clean else "thud", -6.0 if clean else -8.0, 1.7 if clean else 1.5)
	if clean:
		Fx.sparks(game, h[0] - Vector3(0, 0.2, 0), Color(1.0, 0.85, 0.4), 8, Vector3.DOWN)
	var hops := 0
	while hops < 2:
		var dt := await _frame()
		v.y -= 9.8 * dt
		_ball.global_position += v * dt
		if _ball.global_position.y < who.global_position.y + 0.12 and v.y < 0.0:
			v = Vector3(v.x * 0.6, -v.y * 0.62, v.z * 0.6)
			hops += 1
			Sound.play("thud", -14.0 - 4.0 * hops, 1.7)


# ---- three cups ------------------------------------------------------------------------------------------------------

func shuffle() -> void:
	on = "cups"
	still = true
	var p := game.player
	var pot := 20
	var goes := 0
	game.money -= pot
	p.turn_to(dealer.global_position)
	game.talk("cups", true)
	dealer.say(["Watch the pea. Watch the pea!", "Round and round. Nobody ever loses. Much."].pick_random(), 3.0)
	cups = {"x": [0.0, 1.0, 2.0], "y": [0.0, 0.0, 0.0], "pea": randi() % 3, "lift": 1.0, "look": -1, "pot": pot, "say": ""}
	var good := await _rest(1.1)
	while good:
		while cups.lift > 0.0:
			cups.lift -= await _frame() * 3.0
		cups.lift = 0.0
		for n in 4 + goes * 2:                                         # two change places, one round the front, one round the back
			var a := randi() % 3
			var b := (a + 1 + randi() % 2) % 3
			var xa: float = cups.x[a]
			var xb: float = cups.x[b]
			var secs := maxf(0.42 - 0.07 * goes, 0.16)
			var t := 0.0
			Sound.play("tick", -14.0, randf_range(0.6, 0.8))
			while t < 1.0:
				t = minf(t + await _frame() / secs, 1.0)
				var k := smoothstep(0.0, 1.0, t)
				cups.x[a] = lerpf(xa, xb, k)
				cups.x[b] = lerpf(xb, xa, k)
				cups.y[a] = sin(k * PI)
				cups.y[b] = -sin(k * PI)
			good = not _off()
			if not good:
				break
		if not good:
			break
		var order := [0, 1, 2]                                         # left to right, whoever is there now
		order.sort_custom(func(i: int, j: int) -> bool: return cups.x[i] < cups.x[j])
		cups.say = "pick"
		var since := 0.0
		var chosen := -1
		while chosen < 0 and good:
			since += await _frame()
			cups.look = order[[0, 1, 2, 1][int(since / 0.55) % 4]]
			good = not _off()
			if since > 0.25 and Input.is_action_just_pressed("act"):
				chosen = cups.look
		if not good:
			break
		cups.say = ""
		while cups.lift < 1.0:
			cups.lift = minf(cups.lift + await _frame() * 3.0, 1.0)
		if chosen != cups.pea:
			Sound.play("empty", -4.0)
			dealer.say(["Ohhh. SO close.", "It's never the one you think. Thank you, goodnight.", "The pea says no."].pick_random(), 3.0)
			game.note("-$%d" % (20 if goes == 0 else cups.pot), "low", "it was right there")
			cups.pot = 0
			await _rest(1.6)
			break
		goes += 1
		cups.pot *= 2
		Sound.play("coin", -3.0, 0.9 + 0.1 * goes)
		if goes == 4:
			_shut = 420.0
			dealer.say("You're CHEATING. I know, because I am, and it didn't work.", 4.0)
			await _rest(1.4)
			break
		cups.say = "again"
		since = 0.0
		var again := false
		while not again and since < 6.0 and good:                       # his to walk away with, or not
			since += await _frame()
			good = not _off()
			again = since > 0.35 and Input.is_action_just_pressed("act")
		cups.say = ""
		if not again:
			break
	if int(cups.pot) > 20 or goes > 0 and cups.pot > 0:
		game.money += cups.pot
		game.note("+$%d" % cups.pot, "gold", "good eyes")
		Sound.play("cash", -6.0)
	cups = {}
	still = false
	on = ""
	Save.store(game)


# ---- the purse -------------------------------------------------------------------------------------------------------

func _physics_process(dt: float) -> void:
	_shut -= dt
	if on != "" or not game.side._open or game.story.on or game.side.busy() or game.heat > 0 or game.out_of_play() or game.doors.now or game.player.car:
		return
	_next -= dt
	if _next <= 0.0:
		_next = 20.0
		var p := game.player
		var near := game.people.filter(func(q: Person) -> bool: return q.hears_out(p) and not q.law() and q.role == "" and q.post == Vector3.INF and not q.guest and q.visible)
		near.sort_custom(func(a: Person, b: Person) -> bool: return a.global_position.distance_to(p.global_position) < b.global_position.distance_to(p.global_position))
		for q: Person in near:
			var far := q.global_position.distance_to(p.global_position)
			if far > 7.0 and far < 26.0 and near.size() > 2:
				var who: Person = near.filter(func(o: Person) -> bool: return o != q and o.global_position.distance_to(q.global_position) > 3.0).reduce(func(a: Person, b: Person) -> Person: return a if a.global_position.distance_to(q.global_position) < b.global_position.distance_to(q.global_position) else b)
				if who:
					_next = randf_range(150.0, 260.0)
					snatch(q, who)
				return


func snatch(victim: Person, by: Person) -> void:
	on = "snatch"
	mark = victim
	thief = by
	var p := game.player
	victim.halt = true
	thief._go(victim.global_position)
	thief.run = 4.4
	var t := 0.0
	while thief.global_position.distance_to(victim.global_position) > 1.0 and t < 14.0 and thief.down <= 0.0:
		t += await _frame()
		if thief._done():
			thief._go(victim.global_position)
	if t >= 14.0 or thief.down > 0.0 or game.story.on or game.heat > 0:
		_over()
		return
	victim.body.play("stagger", 0.6)
	victim.say("My PURSE! Somebody stop them!", 4.0)
	thief.say(["Finders keepers!", "Sorry! Not sorry!", "It's a loan!"].pick_random(), 2.0)
	Sound.play("panic", -12.0)
	game.talk("snatch", true)
	purse.visible = true
	thief.run = 5.5
	thief._run_from(victim.global_position)
	var grab := {"verb": "GRAB", "name": "the purse", "node": thief, "near": 2.1, "secs": 0.05, "do": func() -> void: thief.struck(500.0, (thief.global_position - p.global_position).normalized() * 3.0, p); p.body.play("touch", 0.4), "when": func() -> bool: return on == "snatch" and thief.down <= 0.0}
	game.uses.append(grab)
	game.hud.goal = "Stop the purse snatcher"
	game.hud.tone_of_mark = Hud.RED
	t = 0.0
	while thief.down <= 0.0 and t < 50.0 and thief.global_position.distance_to(p.global_position) < 75.0 and not game.story.on and game.heat == 0:
		t += await _frame()
		purse.global_position = thief.global_position + thief.body.global_basis * Vector3(0.34, 1.0, 0.12)
		purse.rotation.y = thief.body.rotation.y
		game.hud.mark = thief.global_position
		if thief._done():
			thief._run_from(p.global_position)
	game.uses.erase(grab)
	if thief.down <= 0.0:
		game.note("They got away", "low", "purse and all")
		_over()
		return
	thief.run = 0.0
	purse.global_position = thief.global_position + Vector3(0.5, 0.14, 0.3)
	var held := [false]
	var said := [""]
	var worth := randi_range(9, 16) * 10
	var rows := [{"verb": "TAKE", "name": "the purse", "node": purse, "near": 1.8, "secs": 0.25, "do": func() -> void: held[0] = true, "when": func() -> bool: return not held[0]},
		{"verb": "GIVE", "name": "it back", "node": victim, "near": 2.2, "secs": 0.25, "do": func() -> void: said[0] = "back", "when": func() -> bool: return held[0]}]
	game.uses.append_array(rows)
	t = 0.0
	while said[0] == "" and t < 70.0 and not game.story.on:
		t += await _frame()
		game.hud.mark = victim.global_position if held[0] else purse.global_position
		game.hud.goal = "Give it back. Or walk away with it" if held[0] else "Pick up the purse"
		if held[0]:
			if purse.visible:
				Sound.play("take")
				game.talk("snatch_done", true)
			purse.visible = false
			if p.global_position.distance_to(victim.global_position) > 60.0:
				break
	for r: Dictionary in rows:
		game.uses.erase(r)
	if said[0] == "back":
		game.money += 60
		game.own["kind"] = int(game.own.get("kind", 0)) + 1
		victim.say(["You're an angel. A sweaty, sweaty angel.", "Nobody ever chases them! NOBODY!", "Here. Take this. Buy something nice for your knees."].pick_random(), 4.5)
		game.note("+$60", "gold", "returned to its owner")
		Sound.play("win", -5.0)
	elif held[0]:
		game.money += worth
		game.note("+$%d" % worth, "gold", "stolen twice in one night")
	_over()
	Save.store(game)


func _over() -> void:
	purse.visible = false
	if is_instance_valid(mark):
		mark.halt = false
	if is_instance_valid(thief):
		thief.run = 0.0
	if on == "snatch":
		game.hud.goal = ""
		game.hud.mark = Vector3.INF
	on = ""
