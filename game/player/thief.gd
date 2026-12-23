class_name Thief extends Node
## What makes Miles a thief: quick hands, a bag, and other people's faces.

const CHANGE := 12.0          # what a change of face costs
const WEAR := 1.1             # what holding one costs, each second
const REST := 9.0
const SLOTS := 4              # himself and three others

var player: Player
var game: Game
var faces: Array[Dictionary] = [{"look": "miles/miles_body", "who": "miles/miles", "skin": "_body", "name": "Miles"}]
var now := 0
var stamina := 100.0
var bag: Array[Dictionary] = []
var target: Dictionary = {}       # what his hands could do here: {verb, name, node, secs, kind}
var touching: Person              # whose face he could copy
var hold := 0.0
var torn := 0.0                   # how far through a change of face
var _to := -1
var _worn := true
var _first := false             # never been this person before
var _reach := 0.0
var _again := 0.0                 # before he can swing again
var _lands := -1.0
var _foe: Person
var fighting := 0.0               # seconds since a fight that still count as one
var combo := 0                    # the third one in a row is the big one
var held: Person                  # an officer has him by the collar
const GRIP := 8.0                  # seconds before a struggle is settled one way or the other
var _held_for := 0.0
var loose := 0.0                  # how nearly he has wriggled free
var _pushes := 0


func look() -> String:
	return faces[now].look


func stealing() -> bool:
	return hold > 0.12 and (target.get("kind", "") in ["loot", "pocket"] or target.get("verb", "") == "PULL" or target.get("crime", false)) or game.shadows.dragging != null or game.picks.pins > 0


func worth() -> int:
	return bag.reduce(func(sum: int, b: Dictionary) -> int: return sum + b.worth, 0)


## Whoever he would hit: anybody in front of him, or an officer right on top of him wherever he is looking.
func in_reach() -> Person:
	var best := 2.6
	var foe: Person
	for q in game.people:
		var to := q.global_position - player.global_position
		var far := to.length() * (0.6 if q.law() else 1.0)
		if not q.crew and q.down <= 0.0 and absf(to.y) < 1.2 and to.length() < 2.6 and far < best and (q.mood == Person.CHASE or Vector3(to.x, 0, to.z).normalized().dot(player.body.global_basis.z.normalized()) > 0.1):
			best = far
			foe = q
	return foe


func swing(foe: Person) -> void:
	if _again > 0.0:
		return
	combo = combo % 3 + 1 if fighting > 1.1 else 1
	fighting = 2.0
	_again = 0.34 if combo < 3 else 0.62
	_lands = 0.13 if combo < 3 else 0.20
	_foe = foe
	player.body.left = not player.body.left
	player.body.big = combo == 3
	player.body.punch = 1.0
	if foe:                                                            # and a step into it
		var to := (foe.global_position - player.global_position) * Vector3(1, 0, 1)
		player.velocity += to.normalized() * clampf((to.length() - 0.95) * 6.0, 0.0, 7.0)
	Sound.play("whoosh", -9.0, 1.0 if combo < 3 else 0.75)


## The blow arrives. One from behind on somebody who never saw him is all it takes.
func _hit() -> void:
	if _foe == null:                                                   # nobody there, but a car door with a window in it
		for c in game.traffic.cars:
			if c.locked and c.door(1.0).distance_to(player.global_position) < 1.5 or c.locked and c.door(-1.0).distance_to(player.global_position) < 1.5:
				var seen := game.witness(16.0)
				c.smash()
				player.shake(0.07)
				if seen:
					game.accuse(look(), player.global_position, 1)
				return
	if not is_instance_valid(_foe) or _foe.down > 0.0 or _foe.global_position.distance_to(player.global_position) > 2.0:
		return
	var way := player.global_position.direction_to(_foe.global_position) * Vector3(1, 0, 1)
	var seen := game.witness(10.0)
	_foe.struck(200.0 if behind(_foe) else 60.0 if combo == 3 else 34.0, way * (4.6 if combo == 3 else 2.2), player)
	Sound.play("thud", -5.0 if combo < 3 else -2.0, randf_range(0.9, 1.15) if combo < 3 else 0.8)
	game.shadows.noise(player.global_position, 6.5, "thud")
	Fx.sparks(game, _foe.chest() + Vector3(0, 0.25, 0) - way * 0.2, Color(1.0, 0.9, 0.7), 6 if combo < 3 else 14, -way)
	player.shake(0.06 if combo < 3 else 0.12)
	if seen:
		game.accuse(look(), player.global_position, 1)


## A hand on his collar. He has a second or two to do something about it.
func grabbed(by: Person) -> void:
	if held:
		return
	held = by
	loose = 0.42
	_held_for = 0.0
	_pushes = player.touch.taps
	player.gun.wheel = false
	player.shake(0.10)
	Sound.play("whoosh", -5.0, 0.7)


func _struggle(dt: float) -> void:
	fighting = 2.0
	if not is_instance_valid(held) or held.down > 0.0 or game.out_of_play() or held.global_position.distance_to(player.global_position) > 2.4:
		held = null
		return
	player.turn_to(held.global_position)
	var push := player.touch.taps - _pushes
	_pushes = player.touch.taps
	for a: String in ["act", "fire", "jump", "copy", "sneak"]:
		push += 1 if push == 0 and Input.is_action_just_pressed(a) else 0
	if push:
		loose += 0.13 * push
		player.shake(0.03)
		player.body.reach = 1.0
	loose -= dt * (0.24 + 0.05 * game.heat)
	_held_for += dt
	if _held_for > GRIP:                                                 # an even match does not go on for ever
		loose = 1.0 if loose >= 0.42 else 0.0
	if loose >= 1.0:
		var by := held
		held = null
		var way := player.global_position.direction_to(by.global_position) * Vector3(1, 0, 1)
		by.struck(20.0, way * 5.0, player)
		by._dazed = 2.2
		player.body.punch = 1.0
		_again = 0.25
		Sound.play("thud", -3.0, 0.8)
		by.say(["Hey!", "Get BACK here!", "He's slippery!"].pick_random())
	elif loose <= 0.0:
		var by := held
		held = null
		game.caught(by)


func behind(q: Person) -> bool:
	return q.alert < 0.6 and q.mood != Person.CHASE and q.body.global_basis.z.dot(q.global_position.direction_to(player.global_position)) < -0.15


func _physics_process(dt: float) -> void:
	player.body.loot = clampf(worth() / 3500.0, 0.2, 1.0) if worth() >= 300 else 0.0      # past pocket money he needs the bag
	_again -= dt
	fighting -= dt
	if held:
		_struggle(dt)
	if _lands > 0.0:
		_lands -= dt
		if is_instance_valid(_foe):
			player.turn_to(_foe.global_position)
		if _lands <= 0.0:
			_hit()
	var before: Variant = target.get("node")
	var kind: String = target.get("kind", "")
	_find()
	_shadows()
	if game.ask():                                                       # the button means something else for a second
		target = {}
	if target.get("node") != before:
		hold = 0.0
	elif hold > 0.0 and target.get("kind", "") != kind:                  # he turned round: a knock-out does not become a chat
		hold = 0.0
		Input.action_release("act")
	var busy := game.out_of_play() or held != null
	var was := hold
	if not busy and not target.is_empty() and Input.is_action_pressed("act"):
		hold += dt / target.secs * (1.6 if game.own.has("hands") else 1.0)
		_reach -= dt
		if _reach <= 0.0:
			_reach = 0.62
			player.body.reach = 1.0
		player.turn_to(target.node.global_position)
		if hold >= 1.0:
			var did := target
			hold = 0.0
			target = {}
			_do(did)
	else:
		hold = 0.0
		_reach = 0.0
	if was > 0.0 and hold == 0.0:
		Input.action_release("act")            # one press, one thing taken
	player.slow = hold > 0.0 or held != null or game.picks.pins > 0 or game.street.still or game.doors.now != null and not game.doors.now.dial.is_empty()
	if not busy and Input.is_action_just_pressed("copy"):
		if touching:
			copy(touching)
		elif now > 0:                                                    # nobody to copy: be himself again
			become(0)
		else:
			game.note("Stand next to somebody first", "low", "then COPY gives you their face")
	for i in SLOTS:
		if not busy and Input.is_action_just_pressed("face%d" % (i + 1)):
			become(i)
	# holding someone else's shape takes it out of him
	if now > 0:
		if not game.scene:
			stamina = maxf(stamina - WEAR * (0.55 if game.own.has("long") else 1.0) * (0.88 if game.friends.met("kai") else 1.0) * dt, 0.0)
		if stamina <= 0.0 and _to < 0:
			game.talk("spent")
			become(0, true)
	else:
		stamina = minf(stamina + REST * dt, 100.0)


## An arm round the neck, a hand over the mouth, and down slowly. Nobody hears a thing.
func _hush(q: Person) -> void:
	var seen := game.witness(10.0)
	q.struck(200.0, Vector3.ZERO, player)
	q.body.on_back = true
	q.says = ""
	Sound.play("take", -16.0, 0.6)
	game.note("Night night", "face", q.face_name)
	if seen:
		accuse_me()


func accuse_me() -> void:
	game.accuse(look(), player.global_position, 1)


## What changes while he is hiding, or has somebody by the armpits.
func _shadows() -> void:
	var s := game.shadows
	if not s.den.is_empty():
		target = {"kind": "use", "verb": "GET OUT", "name": "", "worth": 0, "node": s.den.node, "secs": 0.12, "do": s.leave}
		if touching and touching.down <= 0.0 and touching.law() and touching.mood != Person.CHASE and s.den.who == null:
			target = {"kind": "in", "verb": "PULL IN", "name": touching.face_name, "worth": 0, "node": touching, "secs": 0.45}
	elif s.dragging:
		touching = null
		var d := s.near_den()
		target = {"kind": "use", "verb": "LET GO", "name": "", "worth": 0, "node": s.dragging, "secs": 0.05, "do": s.let_go} if d.is_empty() else {"kind": "use", "verb": "STASH", "name": s.dragging.face_name, "worth": 0, "node": d.node, "secs": 0.5, "do": s.stash.bind(s.dragging, d)}
	elif touching and touching.down > 1.0 and (touching.law() or touching.role) and touching.visible and touching.global_position.distance_to(player.global_position) < 1.5 and target.get("kind", "") not in ["loot"]:
		target = {"kind": "use", "verb": "DRAG", "name": touching.face_name, "worth": 0, "node": touching, "secs": 0.3, "do": s.grab.bind(touching)}


func _find() -> void:
	var at := player.global_position
	target = {}
	touching = null
	var best := 1.7
	for l in game.loot:
		var off: Vector3 = l.node.global_position - at
		off.y -= clampf(off.y, 0.0, 1.0)                                  # a shelf is as easy to reach as a table
		if l.there and off.length() < best:
			best = off.length()
			target = {"kind": "loot", "verb": "TAKE", "name": l.name, "worth": l.worth, "node": l.node, "secs": l.secs, "it": l}
	var close := INF if target.is_empty() else 0.0
	for u in game.uses:                                                 # switches, doors, people with something to say
		var d := at.distance_to(u.node.global_position)
		if d < close and d < u.near and (not u.has("when") or u.when.call()):
			target = {"kind": "use", "verb": u.verb, "name": u.name, "worth": 0, "node": u.node, "secs": u.secs, "do": u.do, "crime": u.get("crime", false)}
			close = d
	if target.is_empty() and not bag.is_empty() and at.distance_to(game.drop.global_position) < 2.3:
		target = {"kind": "drop", "verb": "CASH IN", "name": "at Dre's", "worth": worth(), "node": game.drop, "secs": 0.7}
	if player.car:
		if absf(player.car.speed()) < 5.0:
			target = game.side.offer(player.car)
			if target.is_empty():
				target = {"kind": "out", "verb": "GET OUT", "name": Car.KINDS[player.car.kind].name, "worth": 0, "node": player.car, "secs": 0.12}
		return
	best = 2.1
	for q in game.people:
		var d := at.distance_to(q.global_position)
		if d < best and q.look() != look() and not q.crew:
			best = d
			touching = q
	if touching and (touching.law() or touching.role and player.sneaking) and best < 1.6 and touching.down <= 0.0 and (target.is_empty() or target.kind == "use" and player.sneaking) and behind(touching):
		target = {"kind": "down", "verb": "TAKE DOWN" if player.sneaking else "KNOCK OUT", "name": touching.face_name, "worth": 0, "node": touching, "secs": 0.8 if player.sneaking else 0.35}
	if target.is_empty() and touching and best < 1.6 and touching.hears_out(player) and not player.sneaking and not behind(touching):
		target = {"kind": "talk", "verb": "TALK", "name": touching.face_name, "worth": 0, "node": touching, "secs": 0.05}
	if target.is_empty() and touching and best < 1.45 and touching.wallet > 0:
		target = {"kind": "pocket", "verb": "PICKPOCKET" if touching.hands <= 0.0 else "TAKE IT", "name": touching.face_name, "worth": 0, "node": touching, "secs": 0.8}
	if player.gun.aiming:                                               # his hands are full
		target = target if target.get("verb", "") == "TAKE IT" else {}
	elif target.is_empty() or target.kind in ["pocket", "talk"]:                     # a car door is easier to find than a pocket
		best = 1.55
		for c in game.traffic.cars:
			if c.fit <= 0.0 or c.global_position.distance_squared_to(at) > 16.0 or absf(c.speed()) > 6.0:
				continue
			var off := c.to_local(at)
			var d := Vector2(maxf(absf(off.x) - 1.2, 0.0), maxf(absf(off.z) - 0.9, 0.0)).length()
			if d < best and absf(off.y) < 1.6 and (target.is_empty() or d < 0.8):
				best = d
				target = {"kind": "car", "verb": "TAKE IT" if c.driver else "SLIM JIM" if c.locked else "DRIVE", "name": Car.KINDS[c.kind].name, "worth": 0, "node": c, "secs": 0.35 if c.driver else 0.55}


func _do(what: Dictionary) -> void:
	match what.kind:
		"loot":
			game.take(what.it)
			bag.append({"name": what.name, "worth": what.worth})
			game.note("+$%d" % what.worth, "gold", what.name)
			Sound.play("take")
		"pocket":
			var q: Person = what.node
			if q.hands <= 0.0 and q.down <= 0.0 and (q.sees(player) and not player.sneaking or q.alert > 0.6):
				q.wallet = 0
				q.say("Hey! Hands OFF!", 2.6)
				game.accuse(look(), player.global_position)
				return
			var w := q.rob()
			bag.append({"name": "Wallet", "worth": w})
			game.note("+$%d" % w, "gold", "%s's wallet" % q.face_name)
			Sound.play("take")
		"talk":
			SmallTalk.with(what.node, game)
		"down":
			if player.sneaking:
				_hush(what.node)
				return
			_again = 0.0
			swing(what.node)
		"in":
			_hush(what.node)
			game.shadows.stash(what.node, game.shadows.den)
		"car":
			var c: Car = what.node
			if c.locked:
				game.talk("slim", true)
				game.picks.begin(what.name, 2, func() -> void: c.locked = false; game.drive_off(c))
			else:
				game.drive_off(c)
		"out":
			player.get_out()
		"use":
			what.do.call()
		"drop":
			game.cash_in(worth())
			bag.clear()


## He only gets a face by touching the person who has it.
func copy(q: Person) -> void:
	if _to >= 0:
		return
	player.body.play("touch", 0.75)
	player.turn_to(q.global_position)
	if q.gloves:
		game.note("Gloves", "low", "there is nothing of him to touch")
		return
	var n := -1
	for i in faces.size():
		if faces[i].look == q.look():
			n = i
	if n < 0:
		if stamina < CHANGE:
			game.note("Too drained to copy", "low")
			return
		if faces.size() == SLOTS:
			var oldest := 2 if now == 1 else 1
			faces.remove_at(oldest)
			now -= 1 if oldest < now else 0
		faces.append({"look": q.look(), "who": q.body.who, "skin": q.body.skin, "name": q.face_name})
		n = faces.size() - 1
		_first = true
		if q.alert < 0.3 and q.down <= 0.0 and q.hands <= 0.0:
			q.say(["Ow! Static.", "Huh? Do I know you?", "Personal space, man.", "...Weird. Got chills."].pick_random() if not q.cop else ["Hands off the uniform.", "Did you just POKE me?"].pick_random())
	if game.house.room(player.global_position) != "" and not (game.doors.now and not game.watched()):      # not in here, with everybody looking
		game.note("Got %s" % q.face_name.get_slice(" ", 0), "face", "change where nobody can see")
		Sound.play("tick")
		_first = false
		game.house.copied(q)
		return
	become(n)


func become(n: int, spent := false) -> void:
	if n >= faces.size() or n == now or _to >= 0:
		return
	if n > 0 and stamina < CHANGE and not spent:
		game.note("Too drained to change", "low")
		return
	if n > 0:
		stamina -= CHANGE
	_to = n
	_worn = false
	torn = 0.001
	Sound.play("shift")
	Fx.torn(game, player.global_position)


func reset() -> void:
	held = null
	bag.clear()
	stamina = 100.0
	_to = -1
	torn = 0.0
	hold = 0.0
	if now > 0:
		now = 0
		player.body.wear(faces[0].who, faces[0].skin)


func _process(dt: float) -> void:
	if _to >= 0:
		torn += dt / 0.5
		if torn >= 0.5 and not _worn:
			_worn = true
			var seen := game.watched()
			var old := look()
			now = _to
			player.body.wear(faces[now].who, faces[now].skin)
			game.changed_face(old, seen, _first)
			_first = false
		if torn >= 1.0:
			torn = 0.0
			_to = -1
	var k := sin(torn * PI)
	if now > 0 and stamina < 22.0 and torn == 0.0:                     # the shape starts to slip
		k = maxf(0.0, sin(Time.get_ticks_msec() * 0.011) * sin(Time.get_ticks_msec() * 0.0037)) * (1.0 - stamina / 22.0) * 0.35
	player.body.paint("shift", k)
