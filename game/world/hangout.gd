class_name Hangout extends Inside
## Somewhere to be when nobody needs robbing. Last Token: a cabinet with Lex's name at the top of it, and a claw.
## Loose Change Laundry: clean clothes make people forget, other people's pockets, and Miss Pearl, who buys things.

const TABLE := [["LEX", 4200], ["JADE", 3000], ["KAI", 1600], ["DRE", 90]]
const DUMMIES := [["Fuzzy Duck", 20, Color(1.0, 0.82, 0.25)], ["Purple Cat", 30, Color(0.70, 0.45, 1.0)], ["Pink Bear", 25, Color(1.0, 0.45, 0.65)], ["Somebody's Watch", 110, Color(0.95, 0.90, 0.60)], ["Blue Frog", 25, Color(0.35, 0.75, 1.0)]]
const POCKETS := ["a crumpled five", "bus money", "somebody's lunch money", "a lucky dollar", "a very wet twenty"]
const NEWS := ["Channel 9: police still have no idea who robbed Lantern House", "Channel 9: 'He looked exactly like me,' says ninth man this week", "Channel 9: MIRR opens a new tower. Nobody asks what they make", "Channel 9: a pigeon has been elected to the school board"]

var _at := Vector3.ZERO            # where he stands while he plays
var _spin := AudioStreamPlayer.new()


func _open_up() -> void:
	super()
	_spin.stream = load("res://assets/sound/%s.ogg" % ("blips" if place[1] == "arcade" else "washer"))
	_spin.stream.loop = true
	_spin.bus = "Sound"
	_spin.volume_db = -17.0
	add_child(_spin)
	_spin.play()
	if place[1] == "arcade":
		use("PLAY", "Getaway  $2", spot(marks.play, 1.0), 1.5, 0.15, _drive, func() -> bool: return dial.is_empty())
		use("PLAY", "the claw  $5", spot(marks.claw, 1.0), 1.4, 0.15, _claw, func() -> bool: return dial.is_empty())
		use("KICK", "the change machine", spot(marks.change, 1.0), 1.3, 0.4, _kick, func() -> bool: return not game.doors.gone(place[0], "change"), true)
		return
	clerk.face_name = "Miss Pearl"
	use("WASH", "everything he's wearing", spot(marks.washer, 0.9), 1.5, 0.6, _wash)
	for i in marks.dryers.size():
		use("CHECK", "the pockets", spot(marks.dryers[i], 1.0), 1.3, 0.9, _pockets.bind(i), func() -> bool: return not game.doors.gone(place[0], "dryer%d" % i))
	use("BUY", "a snack  $3", spot(marks.snacks, 1.0), 1.3, 0.3, _snack)
	use("WATCH", "the news", spot(marks.tv, 1.0), 1.2, 0.2, func() -> void: game.note(NEWS.pick_random() if game.hot.is_empty() else "Channel 9: have you seen this face?", "face", "" if game.hot.is_empty() else "it's one of yours. Change it, or wash it"))
	use("CASH IN", "with Miss Pearl. She keeps a fifth", spot(marks.ask, 1.0), 1.5, 0.7, _fence, func() -> bool: return not game.player.thief.bag.is_empty() and not rung and not held)


# ---- the laundromat -------------------------------------------------------------------------------------------

func fee() -> int:
	return 10 + 40 * game.heat


## An hour in his socks, and nobody can describe him any more.
func _wash() -> void:
	if game.money < fee():
		game.note("$%d" % fee(), "low", "that's what it takes to get this out")
		return
	game.money -= fee()
	game.doors.moving = true
	Sound.play("door", -10.0, 1.3)
	await game.doors._veil(1.0)
	game.hot.clear()
	for who: String in game.doors.grudge:
		game.doors.grudge[who].clear()
	game._calm()
	game.life.advance(45.0)
	game.player.health = 100.0
	Save.store(game)
	await get_tree().create_timer(0.7).timeout
	game.doors.moving = false
	await game.doors._veil(0.0)
	game.note("Spotless", "gold", "nobody remembers a thing you did")


func _pockets(i: int) -> void:
	game.doors.mark_gone(place[0], "dryer%d" % i)
	var n := randi_range(1, 8) * 5
	game.money += n
	Sound.play("coin", -6.0)
	game.note("+$%d" % n, "gold", POCKETS.pick_random())


func _snack() -> void:
	if game.money < 3:
		game.note("Not even three dollars", "low")
		return
	game.money -= 3
	game.player.health = minf(game.player.health + 50.0, 100.0)
	game.player.thief.stamina = 100.0
	Sound.play("thud", -10.0, 1.4)
	game.note(["Cheese Bricks", "Volcano Chips", "Gummy Lawyers", "Two Sad Cookies"].pick_random(), "face", "-$3. Tastes like Tuesday")


func _fence() -> void:
	var t := game.player.thief
	game.cash_in(int(t.worth() * 0.8 / 5) * 5)
	t.bag.clear()
	haul = 0
	clerk.say(["I didn't see that. I never see anything.", "Mm-hm. Fell off a truck. They always do.", "Tell your mother I said hello."].pick_random(), 3.0)


# ---- the arcade -----------------------------------------------------------------------------------------------

func _pay(n: int) -> bool:
	if game.money < n:
		game.note("$%d a go" % n, "low", "check the change machine")
		return false
	game.money -= n
	_at = game.player.global_position
	Sound.play("coin", -4.0)
	return true


func _kick() -> void:
	game.doors.mark_gone(place[0], "change")
	Sound.play("crash", -14.0, 1.3)
	game.player.shake(0.04)
	var n := randi_range(2, 9) * 5
	game.money += n
	game.note("+$%d" % n, "gold", "in quarters")


## Five lanes, too many cars, and three honks.
func _drive() -> void:
	if _pay(2):
		dial = {"play": "drive", "lane": 2, "x": 2.0, "far": 0.0, "v": 0.55, "cars": [], "cash": 0, "honks": 3, "over": false, "next": 0.0, "wait": 0.35, "turn": 0.0, "hit": 0.0}


func _claw() -> void:
	if _pay(5):
		var out := []
		for i in 6:
			out.append([-0.80 + i * 0.32 + randf_range(-0.05, 0.05), DUMMIES.pick_random()])
		dial = {"play": "claw", "t": randf() * TAU, "x": 0.0, "down": 0.0, "way": 0, "toys": out, "got": -1, "over": false, "wait": 0.35, "hit": 0.0}


func score() -> int:
	return int(dial.far * 100.0) + dial.cash * 100


## Same buttons as the safe: steer with the stick, press for whatever the big button says.
func _listen(dt: float) -> void:
	var p := game.player
	p.global_position = _at
	p.velocity = Vector3.ZERO
	dial.wait -= dt
	dial.hit = maxf(dial.hit - dt * 2.5, 0.0)
	var press: bool = dial.wait <= 0.0 and Input.is_action_just_pressed("act")
	if dial.wait <= 0.0 and (Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("sneak")):
		dial = {}
		return
	if dial.over:
		ask = "AGAIN"
		if press:
			Callable(self, "_" + dial.play).call()
		return
	if dial.play == "claw":
		_grab(dt, press)
		return
	ask = "HONK" if dial.honks > 0 else "..."
	var side := Input.get_axis("left", "right") + p.touch.stick.x
	dial.turn -= dt
	if absf(side) < 0.35:
		dial.turn = 0.0
	elif dial.turn <= 0.0:
		dial.turn = 0.20
		dial.lane = clampi(dial.lane + int(signf(side)), 0, 4)
		Sound.play("tick", -16.0, 1.5)
	dial.x = move_toward(dial.x, dial.lane, dt * 9.0)
	dial.v = minf(dial.v + dt * 0.013, 1.25)
	dial.far += dial.v * dt
	if press and dial.honks > 0:
		dial.honks -= 1
		Sound.play("horn", -12.0, 1.5)
		for c: Array in dial.cars:
			if c[2] >= 0 and c[1] < 0.84:
				c[3] = 1 if c[0] < 2 or c[0] == 2 and randf() < 0.5 else -1      # everybody finds somewhere else to be
	if dial.far > dial.next:
		dial.next = dial.far + 0.46
		var lanes := range(5)
		lanes.shuffle()
		for i in randi_range(1, 2 if dial.far < 6.0 else 3):
			dial.cars.append([float(lanes[i]), -0.12, randi() % 4, 0])
		if randf() < 0.55:
			dial.cars.append([float(lanes[4]), -0.12, -1, 0])
	for c: Array in dial.cars.duplicate():
		c[1] += dial.v * dt * (0.72 if c[2] >= 0 else 1.0)
		if c[3]:
			c[0] = clampf(c[0] + c[3] * dt * 5.0, -1.2, 5.2)
		if c[1] > 1.15:
			dial.cars.erase(c)
		elif absf(c[0] - dial.x) < 0.62 and absf(c[1] - 0.84) < 0.085:
			dial.cars.erase(c)
			if c[2] < 0:
				dial.cash += 1
				Sound.play("coin", -10.0, 1.3)
			else:
				_crash()
				return


func _crash() -> void:
	dial.over = true
	dial.hit = 1.0
	dial.wait = 0.8
	Sound.play("crash", -10.0, 1.2)
	game.player.shake(0.05)
	var n := score()
	if n > int(game.own.get("best", 0)):
		game.own["best"] = n
		if n > TABLE[0][1] and not game.own.has("champ"):
			game.own["champ"] = true
			game.money += 250
			Sound.play("win")
			game.note("+$250", "gold", "you beat Lex. She can never know")
			game.talk("champ", true)
		Save.store(game)


func _grab(dt: float, press: bool) -> void:
	ask = "DROP" if dial.way == 0 else "..."
	if dial.way == 0:
		dial.t += dt * 1.7
		dial.x = sin(dial.t) * 0.92
		if press:
			dial.way = 1
			Sound.play("tick", -6.0, 0.7)
	else:
		dial.down = clampf(dial.down + dt * 1.5 * dial.way, 0.0, 1.0)
		if dial.way == 1 and dial.down >= 1.0:
			dial.way = -1
			for i in dial.toys.size():
				if absf(dial.toys[i][0] - dial.x) < 0.075:
					dial.got = i
			Sound.play("thud", -14.0, 1.6)
		elif dial.way == -1 and dial.down <= 0.0:
			dial.over = true
			dial.wait = 0.4
			if dial.got >= 0:
				var toy: Array = dial.toys[dial.got][1]
				game.player.thief.bag.append({"name": toy[0], "worth": toy[1]})
				game.note(toy[0], "gold", "worth $%d to somebody" % toy[1])
				Sound.play("win", -6.0)
			else:
				Sound.play("empty", -6.0)
	var m := piece("claw")
	if m:
		m.position.x = marks.claw[0] + dial.x * 0.36
		m.position.y = 1.92 - 0.34 * dial.down


# ---- on the glass ---------------------------------------------------------------------------------------------

func paint(h: Hud, w: float) -> void:
	var tall := h.size.y * 0.74
	var r := Rect2(w * 0.5 - tall * 0.36, h.size.y * 0.09, tall * 0.72, tall)
	r.position += Vector2(randf_range(-6, 6), randf_range(-6, 6)) * dial.hit
	h.draw_rect(r.grow(20), Color(0.09, 0.06, 0.15))
	h.draw_rect(r.grow(20), Color(1.0, 0.25, 0.60), false, 4.0)
	h.draw_rect(r, Color(0.05, 0.03, 0.11))
	if dial.play == "drive":
		_paint_road(h, r)
	else:
		_paint_claw(h, r)
	for i in int(r.size.y / 4.0):                                     # an old screen
		h.draw_rect(Rect2(r.position.x, r.position.y + i * 4.0, r.size.x, 1.0), Color(0, 0, 0, 0.22))
	var touch := game.player.touch.active
	var pad: bool = game.player.touch.pad
	var say := "%s: %s     JUMP: leave" if touch else "[%s]  %s     [%s]  leave"
	h._text(Vector2(r.position.x - 60, r.end.y + 50), say % ([ask, {"HONK": "%d left" % dial.get("honks", 0), "DROP": "now!", "AGAIN": "$%d" % (2 if dial.play == "drive" else 5)}.get(ask, "")] if touch else [Player.called("act", pad), ask, Player.called("jump", pad)]), 26, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, r.size.x + 120)


func _block(h: Hud, c: Vector2, s: Vector2, tone: Color) -> void:
	h.draw_rect(Rect2(c - s * 0.5, s), tone)


func _paint_road(h: Hud, r: Rect2) -> void:
	var lane := r.size.x / 6.0
	var x := func(l: float) -> float: return r.position.x + lane * (l + 1.0)
	h.draw_rect(Rect2(r.position.x + lane * 0.45, r.position.y, lane * 5.1, r.size.y), Color(0.13, 0.11, 0.22))
	for i in 7:
		var y: float = fposmod(i / 7.0 + dial.far, 1.0)
		for l in 4:
			_block(h, Vector2(x.call(l + 0.5), r.position.y + y * r.size.y), Vector2(4, 26), Color(1, 1, 1, 0.35))
		for s in 2:
			_block(h, Vector2(r.position.x + (0.2 if s == 0 else 5.8) * lane, r.position.y + y * r.size.y), Vector2(lane * 0.26, 44), Color(0.30, 0.95, 0.60) if i % 2 else Color(1.0, 0.30, 0.65))
	for c: Array in dial.cars:
		var at := Vector2(x.call(c[0]), r.position.y + c[1] * r.size.y)
		if at.y < r.position.y + 20 or at.y > r.end.y - 20:
			continue
		if c[2] < 0:
			h.draw_circle(at, 13.0, Color(1.0, 0.80, 0.25))
			h.draw_string(Hud.FONT, at + Vector2(-5, 8), "$", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(0.3, 0.15, 0.0))
		else:
			_car(h, at, lane, [Color(1.0, 0.35, 0.30), Color(0.30, 0.65, 1.0), Color(0.85, 0.85, 0.92), Color(1.0, 0.62, 0.20)][c[2]], false)
	_car(h, Vector2(x.call(dial.x), r.position.y + 0.84 * r.size.y), lane, Color(0.68, 0.35, 1.0), true)
	h._text(r.position + Vector2(14, 34), "%05d" % score(), 34, Color(0.4, 1.0, 0.85), HORIZONTAL_ALIGNMENT_LEFT, -1.0, Hud.FONT)
	h._text(r.position + Vector2(0, 34), "TOP %05d" % maxi(TABLE[0][1], int(game.own.get("best", 0))), 26, Color(1, 0.8, 0.3), HORIZONTAL_ALIGNMENT_RIGHT, r.size.x - 14, Hud.FONT)
	if not dial.over:
		return
	h.draw_rect(Rect2(r.position + Vector2(20, r.size.y * 0.18), Vector2(r.size.x - 40, r.size.y * 0.56)), Color(0.04, 0.02, 0.09, 0.93))
	h._text(r.position + Vector2(0, r.size.y * 0.28), "GAME OVER", 52, Color(1.0, 0.3, 0.55), HORIZONTAL_ALIGNMENT_CENTER, r.size.x, Hud.FONT)
	var all := TABLE + [["YOU", int(game.own.get("best", 0))]]
	all.sort_custom(func(a: Array, b: Array) -> bool: return a[1] > b[1])
	for i in all.size():
		var tone := Color(0.4, 1.0, 0.85) if all[i][0] == "YOU" else Color.WHITE
		h._text(r.position + Vector2(54, r.size.y * 0.38 + i * 38), "%d  %s" % [i + 1, all[i][0]], 32, tone, HORIZONTAL_ALIGNMENT_LEFT, -1.0, Hud.FONT)
		h._text(r.position + Vector2(0, r.size.y * 0.38 + i * 38), "%05d" % all[i][1], 32, tone, HORIZONTAL_ALIGNMENT_RIGHT, r.size.x - 54, Hud.FONT)


func _car(h: Hud, at: Vector2, lane: float, tone: Color, mine: bool) -> void:
	_block(h, at, Vector2(lane * 0.62, 62), tone)
	_block(h, at + Vector2(0, -8 if mine else 8), Vector2(lane * 0.46, 15), Color(0.06, 0.08, 0.18))
	for s: float in [-1.0, 1.0]:
		_block(h, at + Vector2(s * lane * 0.20, -29 if mine else 29), Vector2(9, 5), Color(1.0, 0.95, 0.7))
		_block(h, at + Vector2(s * lane * 0.20, 29 if mine else -29), Vector2(9, 5), Color(1.0, 0.2, 0.2))
	if mine:
		_block(h, at + Vector2(0, 12), Vector2(5, 26), Color(0.2, 0.95, 1.0))


func _paint_claw(h: Hud, r: Rect2) -> void:
	var mid := r.get_center().x
	var wide := r.size.x * 0.46
	h.draw_rect(Rect2(r.position + Vector2(0, r.size.y * 0.80), Vector2(r.size.x, r.size.y * 0.20)), Color(0.55, 0.12, 0.30))
	h._text(r.position + Vector2(0, 46), "THE CLAW", 44, Color(1.0, 0.8, 0.3), HORIZONTAL_ALIGNMENT_CENTER, r.size.x, Hud.FONT)
	var y: float = r.position.y + r.size.y * (0.20 + 0.50 * dial.down)
	var x: float = mid + dial.x * wide
	for i in dial.toys.size():
		var toy: Array = dial.toys[i]
		var held_up: bool = i == dial.got and dial.way == -1
		var at := Vector2(x if held_up else mid + toy[0] * wide, y + 44 if held_up else r.position.y + r.size.y * 0.765)
		h.draw_circle(at, 25.0, toy[1][2])
		h.draw_circle(at + Vector2(0, -27), 17.0, toy[1][2].lightened(0.12))
		for s: float in [-1.0, 1.0]:
			h.draw_circle(at + Vector2(s * 11, -41), 7.0, toy[1][2].darkened(0.15))
			h.draw_circle(at + Vector2(s * 6, -29), 2.6, Color(0.08, 0.05, 0.12))
	var steel := Color(0.80, 0.82, 0.90)
	h.draw_line(Vector2(x, r.position.y + 62), Vector2(x, y), steel.darkened(0.3), 5.0)
	h.draw_rect(Rect2(x - 15, y - 10, 30, 16), steel)
	var open := 0.35 if dial.way == -1 else 0.75
	for s: float in [-1.0, 0.0, 1.0]:
		var elbow := Vector2(x + s * 34 * open, y + 20)
		h.draw_polyline(PackedVector2Array([Vector2(x + s * 10, y + 6), elbow, elbow + Vector2(-s * 12, 18)]), steel, 5.0, true)
	if dial.over:
		h._text(r.position + Vector2(0, r.size.y * 0.45), "WINNER!" if dial.got >= 0 else "SO CLOSE", 60, Color(1.0, 0.85, 0.35) if dial.got >= 0 else Color(0.8, 0.85, 1.0), HORIZONTAL_ALIGNMENT_CENTER, r.size.x, Hud.FONT)
