class_name Flat extends Inside
## Somebody's home, with somebody asleep in it. Every sound counts, and one of them wakes up the owner.

var stir := 0.0                    # 0 fast asleep, 1 sitting up in bed
var them: Person
var up := false
var _left := 0.0                   # how long they keep looking
var _on := {}                      # the squeaky things he is standing on
var _fooled := 0
var _breath := 1.0
var _moving: Tween


func _open_up() -> void:
	var deck: Array = City.at("deck")
	var d: Array = deck[absi(hash(place[0])) % deck.size()]
	var n := absi(hash(place[0] + "who")) % (d[1] as Array).size()
	them = game._person(d[0], n, d[1][n])
	them.position = spot([marks.bed[0], marks.bed[1]], marks.bed[2] - 0.13)
	them.body.rotation.y = 0.0
	them.asleep = true
	them.body.on_back = true
	add_child(them)
	rooms = [[Rect2(box.position.x, box.position.z, box.size.x, box.size.z), place[2], []]]
	marks.take = marks.take.filter(func(t: Array) -> bool: return absi(hash(place[0] + t[0])) % 7 > 1)      # not everybody plays the guitar
	_things()
	use("LEAVE", "by the front door", spot([marks.door[0], 0.1], 0.9), 1.25, 0.3, game.doors.leave)
	use("CLIMB OUT", "the window", spot([marks.back[0], marks.back[1] + 0.6], 1.0), 1.5, 0.3, game.doors.leave.bind(true))


func _bagged(t: Array) -> void:
	super(t)
	var much: float = {"Signed Guitar": 0.30, "Rainy Day Jar": 0.22, "Game Console": 0.12}.get(t[0], 0.03)      # strings, coins, cables
	_louder(much)
	if much > 0.2:
		Sound.play("cash" if t[0] == "Rainy Day Jar" else "creak", -9.0, 1.0 if t[0] == "Rainy Day Jar" else 2.4)


func heard(at: Vector3, loud: float, what: String) -> void:
	var near := remap(clampf(at.distance_to(them.global_position), 2.0, 9.0), 2.0, 9.0, 1.4, 0.7)
	_louder((loud * 0.0175 if what == "step" else loud * 0.05) * near)


func trouble(_at: Vector3) -> void:                       # a gunshot will do it
	_louder(1.0)


func _louder(much: float) -> void:
	if up or not them.asleep:
		return
	var was := stir
	stir = minf(stir + much, 1.0)
	if was < 0.5 and stir >= 0.5 and stir < 1.0:
		them.say(["Mmf... pancakes...", "...five more minutes...", "...no, YOU take the bus..."].pick_random(), 2.0)
	if stir >= 1.0:
		up = true
		_left = 26.0
		them.asleep = false
		them.body.down = false
		create_tween().tween_property(piece("blanket"), "scale", Vector3(1, 0.7, 0.62), 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		them.say(["Hello? Is somebody there?", "Who's in my kitchen?!", "I have a broom! I WILL use it!"].pick_random(), 3.0)
		game.talk("flat_wake", true)
		create_tween().tween_property(game.player.cam.environment, "tonemap_exposure", 2.3, 0.4)      # and there goes the lamp
		var beat: Array = marks.rounds.map(func(r: Array) -> Array: return [spot(r), randf() * TAU, 1.6])
		beat.push_front([spot(marks.wake), PI, 1.4])
		them.round = beat
		them._leg = 0
		them._goal = Vector3.INF
		_carry(spot(marks.wake), 0.7, 0.5)


## In and out of bed, one or the other.
func _carry(to: Vector3, secs: float, late := 0.0) -> void:
	if _moving:
		_moving.kill()
	_moving = create_tween()
	_moving.tween_property(them, "global_position", to, secs).set_delay(late)


func ring(late := 0.0) -> void:
	if rung:
		return
	rung = true
	robber = game.player.thief.look()
	coming = 26.0 + late
	game.doors.mark_gone(place[0], "shut")


func _bed() -> void:
	up = false
	stir = 0.3
	them.round = []
	them.post = spot(marks.wake)
	them._fled = true
	them._goal = Vector3.INF
	create_tween().tween_property(game.player.cam.environment, "tonemap_exposure", 1.5, 2.5)


func _physics_process(dt: float) -> void:
	if game.doors.moving:
		return
	var p := game.player
	if coming > 0.0:
		coming -= dt
		if coming <= 0.0:
			_storm()
	# the floor is against him
	for i in marks.noisy.size():
		var n: Array = marks.noisy[i]
		var there: bool = p.global_position.distance_to(spot([n[1], n[2]])) < n[3] and p.is_on_floor()
		if there and not _on.get(i, false):
			_tread(n[0])
		_on[i] = there
	if them.down > 0.0 or them.hands > 0.0 or them.fear > 0.0:
		return
	if them.asleep:
		stir = maxf(stir - dt * 0.045, 0.0)
		_breath -= dt
		if _breath <= 0.0:
			_breath = 3.4
			Sound.play("snore", -25.0 + 12.0 * clampf(1.0 - p.global_position.distance_to(them.global_position) / 8.0, 0.0, 1.0))
	elif up:
		_left -= dt
		if them.sees(p) and not rung:
			_caught_out(p)
		elif _left <= 0.0:
			them.say("...stupid pipes.", 2.5)
			_bed()
	elif not them._fled:                                      # back under the covers
		them.asleep = true
		them.body.rotation.y = 0.0
		them.body.down = true
		_carry(spot([marks.bed[0], marks.bed[1]], marks.bed[2] - 0.13), 0.6)
		create_tween().tween_property(piece("blanket"), "scale", Vector3.ONE, 0.6)


## Face to face in the dark. Unless it is their own face.
func _caught_out(p: Player) -> void:
	if p.thief.look() == them.look():
		_fooled += 1
		them.say(["That's... me. I'm dreaming. Goodnight, me.", "Oh, it's you again. Me. Whatever. Night."][mini(_fooled, 2) - 1], 4.0)
		game.note("Sweet dreams", "face", "they think you're a dream")
		_bed()
		return
	them.say(["AAAAH! There's a MAN in my HOUSE!", "BURGLAR! With a FUR COLLAR!", "GET OUT! GET OUT! I'm calling the cops!"].pick_random(), 3.5)
	ring()
	them.panic(p.global_position)
	them._huddle = true


func _tread(what: String) -> void:
	var soft := game.player.sneaking
	if what == "duck":
		Sound.play("squeak", -7.0, randf_range(0.95, 1.1))
		_louder(0.36)
		var duck := piece("duck")
		var t := create_tween()
		t.tween_property(duck, "scale", Vector3(1.25, 0.5, 1.25), 0.06)
		t.tween_property(duck, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	elif what == "board":
		Sound.play("creak", -14.0 if soft else -7.0, randf_range(0.85, 1.15))
		_louder(0.10 if soft else 0.28)
	elif not soft:
		Sound.play("meow", -9.0, randf_range(0.95, 1.1))
		_louder(0.24)
