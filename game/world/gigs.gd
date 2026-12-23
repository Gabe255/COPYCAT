class_name Gigs extends Node3D
## Strangers with work, at any hour: groceries that are getting cold, somebody to be for ten minutes, a wallet that was theirs,
## a fast car at a back door. One stands near each of the first three shop doors in every city.

const KINDS := ["run", "be", "wallet", "drive"]
const NAMES := {"run": "a delivery", "be": "a stand-in", "wallet": "a lost wallet", "drive": "a driver"}
const ASK := {
	"run": ["Three bags, three doors. Careful with the eggs.", "My delivery guy quit. You have legs."],
	"be": ["My boss counts heads tonight. Go be me. Just... nod.", "I have a date and a poker game. You take the date."],
	"wallet": ["That one lifted my wallet! Lift it back.", "See that person? See my wallet? I do. In THEIR pocket."],
	"drive": ["You got a car? Bring it here. Keep it running.", "I need a ride, and I need it before they check the register."]}
const THANKS := ["Still warm! Marry me.", "About time. I was eating the couch.", "You're not the usual guy. You're better.", "Keep the change. All two dollars."]
const BOSS := [["You're late. Again.", "And you look... taller?", "Hm. Fine. You're here. Good job, I guess."], ["Well. You showed up.", "You're much better at listening than last time.", "Same time next week? I'll wear the hat."]]

var game: Game
var givers: Array[Person] = []
var on := ""                       # the kind of job he is on
var left := INF                    # seconds
var _quit := false
var _clap := 0.0
var _paid := {}                    # who has tipped him tonight
var _held: Array[Person] = []      # people asked to stand still for it


func _ready() -> void:
	for d: Array in City.at("doors").filter(func(q: Array) -> bool: return q[1] != "flat").slice(0, 3):
		var out := Vector3(sin(d[4]), 0, cos(d[4]))
		var q := game.stranger()
		q.post = d[3] + out * 1.15 + out.cross(Vector3.UP) * 2.4
		q.facing = d[4]
		q.position = q.post
		add_child(q)
		givers.append(q)
		var i := givers.size() - 1
		_settle(q, d[3] + out * 1.15, out.cross(Vector3.UP))
		game.uses.append({"verb": "WORK", "name": "for %s" % q.face_name, "node": q, "near": 2.1, "secs": 0.15, "do": take.bind(i), "when": open.bind(i)})


## He is dancing in the street. People stop for it, and once each they pay for it.
func busk(dt: float) -> void:
	_clap -= dt
	if _clap > 0.0 or game.heat > 0:
		return
	_clap = 1.3
	var p := game.player
	for q in game.people:
		if _paid.has(q) or not q.visible or not q.hears_out(p) or q.global_position.distance_to(p.global_position) > 7.5:
			continue
		_paid[q] = true
		q.listen(p.global_position, 7.0)
		if q.law():
			q.say(["Move along. ...After this song.", "I didn't see any of that. Do the spin."].pick_random())
			return
		var tip := randi_range(2, 7)
		game.money += tip
		game.note("$%d" % tip, "gold", "tip")
		Sound.play("coin", -6.0, randf_range(0.95, 1.1))
		q.say(["Okayyy!", "He's got it!", "Somebody film this!", "My cousin does that. Worse.", "Again! Do it again!", "Is this for charity? Here."].pick_random())
		return


## Next to the door, wherever there is no plant or crate.
func _settle(q: Person, at: Vector3, side: Vector3) -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
	if not is_inside_tree():
		return
	var probe := PhysicsShapeQueryParameters3D.new()
	probe.shape = CapsuleShape3D.new()
	probe.shape.radius = 0.32
	probe.shape.height = 1.7
	probe.collision_mask = 1 | 8
	for off: float in [2.4, -2.4, 1.6, -1.6, 3.4, -3.4, 4.4, -4.4]:
		probe.transform = Transform3D(Basis.IDENTITY, at + side * off + Vector3(0, 1.05, 0))
		if get_world_3d().direct_space_state.intersect_shape(probe, 1).is_empty():
			q.post = at + side * off
			q.global_position = q.post
			q.reset_physics_interpolation()
			return


func kind(i: int) -> String:
	return KINDS[(i + int(game.own.get("gigs", 0))) % KINDS.size()]


func open(i: int) -> bool:
	var q := givers[i]
	return on == "" and game.side._open and not game.story.on and not game.side.busy() and game.heat == 0 and q.down <= 0.0 and q.fear <= 0.0 and q.visible


func drop() -> void:
	_quit = true


func take(i: int) -> void:
	on = kind(i)
	_quit = false
	left = INF
	var q := givers[i]
	q.say(ASK[on].pick_random(), 4.5)
	game.hud.title({"run": "Hot bags", "be": "Stand-in", "wallet": "Finders keepers", "drive": "Getaway"}[on], "for %s" % q.face_name, Hud.GOLD.darkened(0.25))
	var pay: int = await call("_" + on, q)
	for p in _held:
		if is_instance_valid(p):
			p.post = Vector3.INF
	_held.clear()
	q.visible = true
	on = ""
	left = INF
	game.hud.goal = ""
	game.hud.mark = Vector3.INF
	if pay <= 0:
		game.note("No deal", "low", "%s will find somebody else" % q.face_name if not _quit else "another time")
		return
	game.own["gigs"] = int(game.own.get("gigs", 0)) + 1
	game.money += pay
	Sound.play("cash")
	game.note("+$%d" % pay, "gold", "%s owes you one" % q.face_name)
	game.story.breathe()
	Save.store(game)


## Until it is done; false if the clock runs out, he is caught, or he has had enough.
func _go(line: String, where: Callable, ready: Callable, bad := Callable()) -> bool:
	while not ready.call():
		await get_tree().physics_frame
		if not is_inside_tree():
			await game.story._never                                  # the city has changed; this ends here
		if _quit or left <= 0.0 or game._out > 0.0 or game.player.health <= 0.0 or bad.is_valid() and bad.call():
			return false
		if game.out_of_play():
			continue
		left -= get_physics_process_delta_time()
		game.hud.goal = line + ("   %d:%02d" % [int(left) / 60, int(left) % 60] if left < 900.0 else "")
		game.hud.tone_of_mark = Hud.GOLD if left > 8.0 or fmod(left, 0.5) > 0.25 else Hud.RED
		game.hud.mark = where.call() if not game.doors.now else Vector3.INF
	return true


## Somebody already out on the street, that far from here.
func _somebody(from: Vector3, least: float, most: float) -> Person:
	var all := game.people.filter(func(q: Person) -> bool: return not q.law() and not q.crew and not q.guest and q.role == "" and q.post == Vector3.INF and q.down <= 0.0 and q.visible and q.global_position.y < 3.0 and q not in givers and q not in _held)
	all.sort_custom(func(a: Person, b: Person) -> bool: return _off(a, from, least, most) < _off(b, from, least, most))
	return all[0] if all else givers[(givers.find(null) + 2) % givers.size()]


func _off(q: Person, from: Vector3, least: float, most: float) -> float:
	var d := q.global_position.distance_to(from)
	return maxf(least - d, 0.0) + maxf(d - most, 0.0) + randf() * 0.01


func _stay(q: Person) -> Person:
	q.post = q.global_position
	q.facing = q.body.rotation.y
	_held.append(q)
	return q


func _by(q: Person, far := 2.6) -> bool:
	return game.player.car == null and game.player.global_position.distance_to(q.global_position) < far


## Three doors, and every door adds time.
func _run(q: Person) -> int:
	var at := q.global_position
	left = 9.0
	for i in 3:
		var who := _stay(_somebody(at, 40.0, 95.0))
		left += 7.0 + at.distance_to(who.global_position) / 3.9
		if not await _go("Get it to %s  %d / 3" % [who.face_name, i + 1], func() -> Vector3: return who.global_position, _by.bind(who), func() -> bool: return who.down > 0.0):
			return 0
		who.say(THANKS.pick_random(), 3.0)
		Sound.play("take")
		game.note("%d / 3" % (i + 1), "face", "+%d seconds" % 7 if i < 2 else "")
		at = who.global_position
	return 100 + int(left) * 3


## Wear their face where somebody is expecting it.
func _be(q: Person) -> int:
	var t := game.player.thief
	var me := func() -> bool: return t.look() == q.look()
	if not await _go("Copy %s's face" % q.face_name, func() -> Vector3: return q.global_position, me, func() -> bool: return q.down > 0.0):
		return 0
	var boss := _stay(_somebody(q.global_position, 35.0, 90.0))
	left = 25.0 + q.global_position.distance_to(boss.global_position) / 3.2
	while true:
		if not await _go("Be %s. %s is waiting" % [q.face_name, boss.face_name], func() -> Vector3: return boss.global_position, _by.bind(boss, 2.8)):
			return 0
		if me.call():
			break
		boss.say("Who are YOU? I'm waiting for %s." % q.face_name, 3.0)
		if not await _go("You need %s's face" % q.face_name, func() -> Vector3: return q.global_position, func() -> bool: return me.call() or not _by(boss, 6.0)):
			return 0
	left = INF
	for line: String in BOSS.pick_random():
		boss.say(line, 3.0)
		var nod := [3.2]
		if not await _go("Stay %s. Just nod" % q.face_name, func() -> Vector3: return boss.global_position, func() -> bool: nod[0] -= get_physics_process_delta_time(); return nod[0] <= 0.0, func() -> bool: return not me.call() or not _by(boss, 6.0)):
			boss.say("What the... WHO ARE YOU?!", 3.0)
			return 0
	return 160


## Lift it back without being felt.
func _wallet(q: Person) -> int:
	var rat := _somebody(q.global_position, 18.0, 60.0)
	_held.append(rat)
	rat.wallet = maxi(rat.wallet, 30)
	var t := game.player.thief
	var had := t.bag.size()
	if not await _go("Pickpocket %s. Come up behind them" % rat.face_name, func() -> Vector3: return rat.global_position, func() -> bool: return rat.wallet == 0):
		return 0
	if t.bag.size() <= had:
		game.talk("wallet_no", true)
		return 0
	if not await _go("Take it back to %s" % q.face_name, func() -> Vector3: return q.global_position, _by.bind(q)):
		return 0
	q.say("My wallet! My stamps! My coupon for SOUP!", 3.5)
	return 110


## Bring a car, take the heat, drop them somewhere quieter.
func _drive(q: Person) -> int:
	var p := game.player
	left = 100.0
	if not await _go("Bring a car round for %s" % q.face_name if not p.car else "Pull up by %s" % q.face_name, func() -> Vector3: return q.global_position, func() -> bool: return p.car != null and p.car.global_position.distance_to(q.global_position) < 10.0 and absf(p.car.speed()) < 3.0):
		return 0
	var c := p.car
	Sound.play("door", -4.0)
	q.visible = false
	game.accuse(p.thief.look(), c.global_position, 2)
	game.talk("gig_drive", true)
	left = INF
	var gone := func() -> bool: return not is_instance_valid(c) or c.fit <= 0.0
	var back := func() -> Vector3: return Vector3.INF if gone.call() or p.car == c else c.global_position
	if not await _go("Lose them!", back, func() -> bool: return game.heat == 0 and p.car == c, gone):
		return 0
	var far := Array(game.traffic.cross).filter(func(v: Vector3) -> bool: return v.distance_to(c.global_position) > 60.0)
	var to: Vector3 = far.pick_random() if far else City.at("kerb")
	left = 30.0 + c.global_position.distance_to(to) / 6.0
	if not await _go("Drop %s off" % q.face_name, func() -> Vector3: return to if not gone.call() and p.car == c else back.call(), func() -> bool: return p.car == c and c.global_position.distance_to(to) < 11.0 and absf(c.speed()) < 4.0, gone):
		return 0
	Sound.play("door", -4.0)
	return 180 + int(c.fit) * 2
