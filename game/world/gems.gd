class_name Gems extends Inside
## The jeweler: five cases, one vault, one guard who takes his job personally.
## A case opens slowly with patience, at once with the right face, and instantly with a fist and an alarm.

var shut: Array[bool] = []
var near_glass := -1
var _bolt: CollisionShape3D            # the vault door, for as long as it is one


func _open_up() -> void:
	super()
	roles["people/officer_1"] = "guard"
	shut.resize(marks.get("glass", []).size())
	shut.fill(true)
	var stops: Array = marks.browse
	var g := hire("people/officer", 1, "Security", [[spot(marks.guard), PI, 9.0], [spot(stops[0]), 0.5, 5.0], [spot(marks.guard), PI, 10.0], [spot(stops[1]), -0.6, 5.0]])
	g.guard = true
	if game.heist.done > 0 and place[1] == "gems":                                  # they have learned something
		roles["people/officer_2"] = "guard"
		hire("people/officer", 2, "New guy", [[spot(stops[2]), 1.4, 7.0], [spot([-1.6, 5.4]), 0.0, 9.0], [spot(stops[3]), -1.4, 6.0]]).guard = true
	if game.heist.on and game.heist.way == "switch":
		use("SWAP", "in the fake", spot(marks.glass[4], marks.glass[4][2] - 0.1), 1.75, 2.2, _swap, func() -> bool: return shut[4], true)
	for i in shut.size():
		var name: String = marks.take[i][0]
		var l: Array = stock.filter(func(s: Dictionary) -> bool: return s.name == name)
		if l.is_empty():
			piece("glass%d" % i).visible = false
			shut[i] = false
			continue
		game.loot.erase(l[0])                                # not while there is glass over it
		var at := spot(marks.glass[i], marks.glass[i][2] - 0.1)
		use("UNLOCK", "the case", at, 1.75, 0.7, _open.bind(i), func() -> bool: return shut[i] and _trusted())
		use("EASE OPEN", "the case", at, 1.75, 3.4, _open.bind(i), func() -> bool: return shut[i] and not _trusted(), true)
	# the vault door is a wall until it is not
	_bolt = _walls.filter(func(w: CollisionShape3D) -> bool: return Vector2(w.position.x, w.position.z).distance_to(Vector2(marks.get("bolt", [2.3, 0.0, -7.7])[0], marks.get("bolt", [2.3, 0.0, -7.7])[2])) < 0.05 and w.position.y < 1.6)[0]
	use("OPEN", "the vault", spot([marks.safe[0], marks.safe[1] + 0.65], 1.0), 1.5, 0.6, _safe, func() -> bool: return dial.is_empty() and not _safe_open, true)
	if game.doors.gone(place[0], "safe"):
		_swing()


func _trusted() -> bool:
	return roles.get(game.player.thief.look(), "") in ["boss", "clerk"]


func _open(i: int) -> void:
	shut[i] = false
	var g := piece("glass%d" % i)
	Sound.play("tick", -4.0, 1.4)
	_slide(g, "position", g.position + Vector3(0, 0.02, -0.5 if i < 4 else 0.0) + Vector3(0, 0.5 if i == 4 else 0.0, 0), 0.4)
	_free(i)


func _free(i: int) -> void:
	for l in stock:
		if l.name == marks.take[i][0]:
			game.loot.append(l)


## Out with the real one, in with the gummy bear. The glass never knew.
func _swap() -> void:
	shut[4] = false
	game.heist.swapped = true
	haul += marks.take[4][1]
	game.doors.mark_gone(place[0], marks.take[4][0])
	game.player.thief.bag.append({"name": marks.take[4][0], "worth": int(marks.take[4][1])})
	game.note("+$%d" % marks.take[4][1], "gold", "The Encore")
	Sound.play("take")


## Kai, with a lot of questions about watches.
func phone() -> void:
	game.talk("wall_phone", false, true)
	Sound.play("tick", 0.0, 2.0)
	for q in game.people:
		if not q.role or q.down > 0.0:
			continue
		q.round = [[q.global_position, 0.0, 26.0]] if q == clerk else [[spot([-4.4, 1.0]), -2.2, 26.0], [spot(marks.guard), PI, 9.0]]
		q.post = Vector3.INF if q != clerk else q.post
		q.facing = PI if q == clerk else q.facing


## The other way.
func smash(i: int) -> void:
	shut[i] = false
	var g := piece("glass%d" % i)
	g.visible = false
	Sound.play("glass", -3.0, randf_range(0.9, 1.1))
	game.player.shake(0.05)
	Fx.sparks(game, spot(marks.glass[i], marks.glass[i][2]), Color(0.75, 0.95, 1.0), 46)
	_free(i)
	held = true
	game.bang(spot(marks.glass[i]), true)


## The case he could put his fist through from here.
func reachable() -> int:
	var p := game.player
	if p.sneaking or p.body.down or game.out_of_play() or p.gun.aiming or p.gun.now != "":
		return -1
	for i in shut.size():
		var to := spot(marks.glass[i]) - p.global_position
		to.y = 0.0
		if shut[i] and to.length() < 1.7 and p.body.global_basis.z.dot(to.normalized()) > (0.8 if p.thief.in_reach() else 0.35):
			return i
	return -1


func _physics_process(dt: float) -> void:
	super(dt)
	near_glass = reachable()
	if near_glass >= 0 and Input.is_action_just_pressed("fire"):
		game.player.thief.swing(null)
		game.player.thief._foe = null                        # the glass, not whoever is next to it
		smash(near_glass)


func _safe() -> void:
	if knows or roles.get(game.player.thief.look(), "") == "boss":
		_safe_opens()
	else:
		game.talk("shop_safe", true)
		dial = {"n": 0, "of": 5 if place[1] == "gems" else 6, "a": 0.0, "v": 2.4, "goal": randf_range(1.6, 4.6), "bad": 0.0, "wait": 0.35}


func _safe_opens() -> void:
	dial = {}
	game.doors.mark_gone(place[0], "safe")
	Sound.play("thud", -2.0, 0.6)
	game.note("The vault", "gold", "help yourself")
	_swing()


func _swing() -> void:
	_safe_open = true
	_bolt.disabled = true
	_slide(piece("safe_door"), "rotation:y", marks.get("swing", 1.9), 1.1 if place[1] == "gems" else 2.4)
