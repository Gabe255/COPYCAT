extends "res://tests/shop.gd"
## The playtest reports, as things that must not happen again. Real touch events, an empty street, nobody chasing anybody.
## PART=1 running, 2 cutscenes, 3 jobs that ask first, 4 every way of being held up lets go, 5 one bump is one bump, 7 playing with two thumbs.

const START := Vector3(-62, 0.2, 0.0)
var pad: TouchPad
var lost := 0                      # frames he was pushing and had stopped running
var slowest := 99.0
var first := 0                     # what this browser calls finger number nought


func _ready() -> void:
	seed(4)
	get_window().size = Vector2i(1280, 720)      # without a screen it is 64 pixels wide, and every finger lands somewhere else
	Game.intro = false
	Game.alive = false
	City.go("westbrook")
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	pad = p.touch
	await wait(0.5)
	game.hud.hush()
	game.hud._queue.clear()
	await call(["", "running", "scenes", "jobs", "held_up", "bumps", "checkpoint", "thumbs"][int(OS.get_environment("PART")) if OS.get_environment("PART") else 1])
	print("RESULT ", bad, " bad")
	get_tree().quit(1 if bad else 0)


func empty() -> void:
	for c in game.traffic.cars.duplicate():
		game.traffic.remove(c)
	for q in game.people:
		if not q.crew:
			q.set_physics_process(false)
			q.global_position.y -= 60.0


func finger(n: int, at: Vector2, down := true, off := false) -> void:
	var e := InputEventScreenTouch.new()
	e.index = n + first
	e.position = at
	e.pressed = down
	e.canceled = off
	Input.parse_input_event(e)


func slide(n: int, from: Vector2, to: Vector2, frames := 6) -> void:
	for i in frames:
		var e := InputEventScreenDrag.new()
		e.index = n + first
		e.position = from.lerp(to, (i + 1.0) / frames)
		e.relative = (to - from) / frames
		Input.parse_input_event(e)
		await get_tree().physics_frame


## Keep pushing for a while and write down every frame in which he was not running.
func push(secs: float) -> void:
	lost = 0
	slowest = 99.0
	for i in roundi(secs * 60):
		await get_tree().physics_frame
		if pad.stick.length() > 0.9:
			lost += int(not p._run_on)
			slowest = minf(slowest, Vector2(p.velocity.x, p.velocity.z).length())


func place(at := START, yaw := -PI / 2.0) -> void:
	p.global_position = at
	p.velocity = Vector3.ZERO
	p._over = {}
	p.face(yaw)
	p.pitch = -0.15
	p._pitch_to = -0.15
	p.reset_physics_interpolation()


func running() -> void:
	empty()
	await _runs()
	print("     and again, with the finger numbers an iPad uses")
	first = -1431655765
	await _runs()


func _runs() -> void:
	pad.active = true
	place()
	await wait(0.3)
	var home := Vector2(200, 540)
	finger(1, home)
	await slide(1, home, home + Vector2(0, -170), 8)
	await wait(1.0)
	ok("pushed past the ring, he runs", p._run_on)
	await push(5.0)
	ok("five seconds down an empty street: %d frames lost, never under %.1f m/s" % [lost, slowest], lost == 0 and slowest > Player.RUN * 0.9)
	# looking about with the other thumb
	finger(2, Vector2(900, 300))
	slide(2, Vector2(900, 300), Vector2(1010, 330), 20)
	await push(1.0)
	finger(2, Vector2(1010, 330), false)
	ok("looking round does not stop him (%d)" % lost, lost == 0)
	# the thumb straight across to the other side: he turns round, he does not give up running
	place()
	await wait(0.6)
	await slide(1, home + Vector2(0, -170), home + Vector2(0, 150), 5)
	await push(0.8)
	ok("turning right round (%d)" % lost, lost == 0)
	await slide(1, home + Vector2(0, 150), home + Vector2(170, -20), 5)
	await push(0.8)
	ok("and to the side (%d)" % lost, lost == 0)
	await slide(1, home + Vector2(170, -20), home + Vector2(0, -170), 5)
	place()
	await wait(0.6)
	# buttons that have nothing to do with his legs
	for b: String in ["jump", "act", "copy"]:
		var at: Vector2 = pad.size - TouchPad.FOOT[b][0]
		finger(3, at)
		await wait(0.08)
		finger(3, at, false)
		await push(1.2)
		ok("%s does not stop him (%d)" % [b, lost], lost == 0)
	place()
	await wait(0.4)
	p.gun.give("pistol", 12)
	var aim_at: Vector2 = pad.size - TouchPad.FOOT.aim[0]
	finger(3, aim_at)
	await wait(0.6)
	ok("raising his arm slows him down", Vector2(p.velocity.x, p.velocity.z).length() < Player.RUN * 0.8)
	finger(3, aim_at, false)
	p.gun.draw("")
	await wait(0.5)
	await push(0.6)
	ok("and putting it down lets him go again (%d)" % lost, lost == 0)
	# a door, a scene, a menu: the thumb never left the glass
	place()
	game.scene = true
	await wait(0.6)
	game.scene = false
	await wait(0.5)
	await slide(1, home + Vector2(0, -170), home + Vector2(2, -172), 2)
	await push(0.6)
	ok("a cut in the middle, and the same thumb still steers (stick %.1f, %d)" % [pad.stick.length(), lost], pad.stick.length() > 0.9 and lost == 0)
	finger(1, home, false)
	await wait(0.4)
	ok("thumb up: he stops", pad.stick == Vector2.ZERO and not p._run_on)
	await wait(0.4)
	ok("and stays stopped", Vector2(p.velocity.x, p.velocity.z).length() < 0.2)
	# the other way round: looking first, then walking
	finger(2, Vector2(900, 300))
	await slide(2, Vector2(900, 300), Vector2(940, 300), 3)
	finger(1, home)
	await slide(1, home, home + Vector2(0, -170), 4)
	var yaw := p._yaw_to
	await slide(2, Vector2(940, 300), Vector2(1040, 300), 6)
	await wait(0.2)
	ok("camera finger first, then the stick: both work", pad.stick.length() > 0.9 and p._run_on and absf(p._yaw_to - yaw) > 0.05)
	finger(2, Vector2(1040, 300), false)
	await push(0.4)
	ok("lifting the camera finger leaves the stick alone (%d)" % lost, lost == 0)
	finger(1, home, false)
	await wait(0.4)
	# onto a controller and back
	var b := InputEventJoypadButton.new()
	b.button_index = JOY_BUTTON_DPAD_UP
	b.pressed = true
	Input.parse_input_event(b)
	await wait(0.1)
	ok("a controller puts the touch buttons away", not pad.active and pad.pad)
	b = b.duplicate()
	b.pressed = false
	Input.parse_input_event(b)
	await wait(0.1)
	finger(1, home)
	await slide(1, home, home + Vector2(0, -170), 4)
	ok("and a finger brings them back, already steering", pad.active and not pad.pad and pad.stick.length() > 0.9)
	finger(1, home, false)
	await wait(0.4)
	# a finger that opened a menu never becomes the stick
	finger(4, Hud.PAUSE)
	await get_tree().process_frame
	await get_tree().process_frame
	ok("the pause button opens the menu", game.menu.page == "pause")
	await game.menu.close()
	await slide(4, Hud.PAUSE, Hud.PAUSE + Vector2(30, 60), 4)
	ok("and does not turn into a stick", pad.stick == Vector2.ZERO)
	finger(4, Hud.PAUSE, false)
	# the system takes the finger away
	finger(5, home)
	await slide(5, home, home + Vector2(0, -170), 4)
	finger(5, home, false, true)
	await wait(0.4)
	ok("a cancelled finger leaves nothing behind", pad.stick == Vector2.ZERO and pad._move_id == -1 and not p._run_on)


## A scene that lasts this long if nobody skips it. Returns how long it did last.
func scene(secs: float) -> float:
	game.story._quiet()
	game.story.shot(Vector3(20, 3, 6), Vector3(20, 1, 13))
	var from := Engine.get_physics_frames()
	await game.story._wait(secs)
	game.story.cut()
	return (Engine.get_physics_frames() - from) / 60.0


func key(code: int, down: bool, shift := false) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.keycode = code
	e.pressed = down
	e.shift_pressed = shift
	Input.parse_input_event(e)


func scenes() -> void:
	empty()
	pad.active = true
	place()
	await wait(0.2)
	finger(1, Vector2(200, 540))
	await slide(1, Vector2(200, 540), Vector2(200, 380), 4)
	await wait(0.5)
	var t := await scene(3.0)
	ok("a thumb still on the stick from running does not skip a scene (%.1f of 3 s)" % t, t > 2.9)
	finger(1, Vector2(200, 380), false)
	await wait(0.1)
	var m := InputEventMouseButton.new()                          # what a double tap looks like to the engine
	m.button_index = MOUSE_BUTTON_LEFT
	m.pressed = true
	m.double_click = true
	m.position = Vector2(500, 300)
	Input.parse_input_event(m)
	await wait(0.05)
	m = m.duplicate()
	m.pressed = false
	m.double_click = false
	Input.parse_input_event(m)
	await wait(0.1)
	t = await scene(3.0)
	ok("nor does a double tap from a while ago (%.1f)" % t, t > 2.9)
	key(KEY_SHIFT, true)
	key(KEY_W, true, true)
	await wait(0.1)
	key(KEY_SHIFT, false)
	key(KEY_W, false)
	await wait(0.1)
	t = await scene(3.0)
	ok("nor letting go of shift before W (%.1f)" % t, t > 2.9)
	key(KEY_SPACE, true)
	await wait(0.3)
	t = await scene(3.0)
	ok("nor a jump he was already holding (%.1f)" % t, t > 2.9)
	key(KEY_SPACE, false)
	await wait(0.1)
	# tapping about while watching
	get_tree().create_timer(0.3).timeout.connect(func() -> void:
		for i in 5:
			finger(2, Vector2(640, 400))
			await wait(0.12)
			finger(2, Vector2(640, 400), false)
			await wait(0.12))
	t = await scene(3.0)
	ok("nor tapping the picture (%.1f)" % t, t > 2.9)
	# and on purpose
	pad.active = true
	var skip: Vector2 = game.hud.skip_at().get_center()
	get_tree().create_timer(0.5).timeout.connect(func() -> void: finger(2, skip))
	t = await scene(6.0)
	ok("holding the skip button does (%.1f of 6 s)" % t, t > 1.2 and t < 2.6)
	t = await scene(3.0)
	ok("but the same hold does not skip the next one (%.1f)" % t, t > 2.9)
	finger(2, skip, false)
	await wait(0.1)
	get_tree().create_timer(0.3).timeout.connect(func() -> void:
		finger(2, skip)
		await wait(0.6)
		finger(2, skip, false))
	t = await scene(3.0)
	ok("letting go early changes nothing (%.1f)" % t, t > 2.9 and game.hud._held_for == 0.0)
	pad.active = false
	get_tree().create_timer(0.5).timeout.connect(func() -> void: key(KEY_SPACE, true))
	t = await scene(6.0)
	key(KEY_SPACE, false)
	ok("holding the key does too (%.1f of 6 s)" % t, t > 1.2 and t < 2.6)
	# words and voice end together
	var short := []
	for id: String in game.hud._voices:
		if game.hud._voices[id] and Hud.CREW.has(Lines.ALL[id][0]):
			game.hud._start(id, true)
			if game.hud._talk_for < game.hud._voices[id].get_length():
				short.append(id)
	game.hud.hush()
	ok("no caption leaves before its voice does (%d lines)" % game.hud._voices.size(), short.is_empty())


func jobs() -> void:
	empty()
	game.story.rest = 0.0
	game.story.begin(2)
	await wait(0.4)
	var at: Vector3 = Story.JOBS[2][3]
	var starts := [0]
	var out := at + Vector3(0, 0, -9)
	place(out, PI)
	await wait(0.4)
	ok("a job is waiting, and nothing has started", not game.story.on and game.hud.mark.distance_to(at) < 0.5)
	for i in 3:
		place(at + Vector3(0.6, 0, -0.9), PI)
		await wait(1.2)
		ok("walking up to Jade does not start it (%s)" % p.thief.target.get("verb", "nothing"), not game.story.on and p.thief.target.get("verb", "") == "START")
		place(out, PI)
		await wait(0.4)
		ok("walking off takes the question away", not game.story.on and p.thief.target.get("verb", "") != "START")
	place(at + Vector3(0.6, 0, -0.9), PI)
	await wait(0.3)
	await tap("act", 0.05)
	await wait(0.4)
	ok("a stray tap is not a yes", not game.story.on)
	Input.action_press("act")
	await until(3.0, func() -> bool: return game.story.on)
	ok("holding it is", game.story.on and game.story.step == 2)
	await wait(1.0)
	Input.action_release("act")
	var scenes_open := game.scene
	ok("the job opens with its scene, and the held button does not skip it", scenes_open)
	ok("the question is gone while he is on it", not game.uses.any(func(u: Dictionary) -> bool: return u.verb == "START"))
	game.hud.skip_all = true
	await until(8.0, func() -> bool: return not game.scene)
	# it goes wrong: he is told, and asked again, wherever he is standing
	game.story.fell = true
	await until(6.0, func() -> bool: return not game.story.on)
	place(at + Vector3(0.6, 0, -0.9), PI)
	await wait(3.0)
	ok("a job that went wrong is offered again, not forced", not game.story.on and p.thief.target.get("verb", "") == "START")
	ok("one question, not two", game.uses.filter(func(u: Dictionary) -> bool: return u.verb == "START").size() == 1)


func bumps() -> void:
	empty()
	var c := game.traffic.make("sedan", Vector3(-40, 0, 0), 0.0)
	await wait(0.2)
	game.drive_off(c)
	await wait(1.0)
	var hits := []
	var was := c.fit
	c.global_position = Vector3(-40, 0, 0)
	c.rotation.y = 0.0
	var o := game.traffic.make("van", Vector3(-20, 0, 0), PI / 2.0)
	await wait(0.2)
	c.velocity = Vector3(12, 0, 0)
	var ofit := o.fit
	var oh := 0
	var ch := 0
	for i in 150:
		await get_tree().physics_frame
		if c.fit < was:
			ch += 1
			hits.append(snappedf(was - c.fit, 0.1))
			was = c.fit
		if o.fit < ofit:
			oh += 1
			ofit = o.fit
	ok("into the side of a van: his car is hurt %d time(s) %s, the van %d time(s)" % [ch, hits, oh], ch == 1 and oh == 1)
	# rammed from behind while he sits still, and pushed along
	c.fit = 100.0
	c.velocity = Vector3.ZERO
	c.global_position = Vector3(-30, 0, 30.0)
	o.global_position = Vector3(-60, 0, 60)
	var b := game.traffic.make("police", Vector3(-37, 0, 0), 0.0)
	c.global_position = Vector3(-30, 0, 0)
	c.rotation.y = 0.0
	b.mode = Car.LOOSE
	b.velocity = Vector3(13, 0, 0)
	was = c.fit
	hits.clear()
	for i in 120:
		await get_tree().physics_frame
		if c.fit < was:
			hits.append(snappedf(was - c.fit, 0.1))
			was = c.fit
	ok("hit once from behind: %d time(s) %s" % [hits.size(), hits], hits.size() == 1)
	# two real knocks are still two
	b.global_position = Vector3(-37, 0, 0)
	b.velocity = Vector3(13, 0, 0)
	c.global_position = Vector3(-30, 0, 0)
	c.velocity = Vector3.ZERO
	await wait(1.5)
	was = c.fit
	hits.clear()
	for go in 2:
		b.mode = Car.LOOSE
		b.global_position = c.global_position - Vector3(7, 0, 0)
		b.rotation.y = 0.0
		c.rotation.y = 0.0
		c.velocity = Vector3.ZERO
		b.velocity = Vector3(13, 0, 0)
		for i in 90:
			await get_tree().physics_frame
			if c.fit < was:
				hits.append(snappedf(was - c.fit, 0.1))
				was = c.fit
	ok("hit twice: %d time(s) %s" % [hits.size(), hits], hits.size() == 2)
	# along a wall with the pedal down
	c.fit = 100.0
	game.traffic.remove(b)
	c.global_position = Vector3(-60, 0, -7.0)
	c.rotation.y = 0.25
	c.velocity = c.fwd() * 14.0
	was = c.fit
	hits.clear()
	Input.action_press("gas")
	for i in 180:
		await get_tree().physics_frame
		if c.fit < was:
			hits.append(snappedf(was - c.fit, 0.1))
			was = c.fit
	Input.action_release("gas")
	print("     scraping along a wall for 3 s: %s, %.0f left" % [hits, c.fit])


## Can he walk, and does the menu open and shut? That is what being let go means.
func loose(what: String, secs := 6.0) -> void:
	var back := await until(secs, func() -> bool: return not game.out_of_play() and not p.slow and not p.body.down and p.thief.held == null)
	pad.active = true
	var best := 0.0
	for way: Vector2 in [Vector2(0, -170), Vector2(0, 170), Vector2(170, 0), Vector2(-170, 0)]:       # there may be a wall one way
		var from := p.global_position
		finger(1, Vector2(200, 540))
		await slide(1, Vector2(200, 540), Vector2(200, 540) + way, 3)
		await wait(0.7)
		finger(1, Vector2(200, 540) + way, false)
		await wait(0.05)
		best = maxf(best, Vector2(p.global_position.x - from.x, p.global_position.z - from.z).length())
	game.menu.open("pause")
	var opened := get_tree().paused
	await game.menu.close()
	ok("%s: he can move (%.1f m), touch things, and the menu works" % [what, best], back and best > 1.0 and not p._box.disabled and opened and not get_tree().paused)


func cop(at: Vector3) -> Person:
	for q in game.people:
		if q.cop and q.down <= 0.0:
			q.global_position = at
			q.body.down = false
			return q
	return null


func tap_on(n: int, gap := 0.1) -> void:
	for i in n:
		finger(7, Vector2(900, 300))
		await wait(gap * 0.5)
		finger(7, Vector2(900, 300), false)
		await wait(gap * 0.5)


func held_up() -> void:
	empty()
	pad.active = true
	var at := Vector3(-62, 0.2, 0.0)
	var t := p.thief
	await loose("before anything")
	# a hand on his shoulder: won, lost, called off, and left hanging
	place(at)
	var q := cop(at + Vector3(0.9, 0, 0))
	t.grabbed(q)
	await tap_on(12)
	ok("tapping breaks it", t.held == null and not game.out_of_play())
	await loose("after breaking free")
	place(at)
	q._dazed = 0.0
	q.down = 0.0
	q.global_position = at + Vector3(0.9, 0, 0)
	t.grabbed(q)
	await until(5.0, func() -> bool: return t.held == null)
	ok("doing nothing ends it too", t.held == null and game.out_of_play())
	await loose("after an arrest")
	place(at)
	q.global_position = at + Vector3(0.9, 0, 0)
	t.grabbed(q)
	await wait(0.3)
	q.global_position = at + Vector3(20, 0, 0)
	await loose("somebody who is not there any more")
	place(at)
	q.global_position = at + Vector3(0.9, 0, 0)
	t.grabbed(q)
	var secs := 0.0
	while t.held and secs < 20.0:                                # as evenly matched as it gets
		if t.loose < 0.42:
			await tap_on(1, 0.05)
			secs += 0.05
		await wait(1.0 / 60.0)
		secs += 1.0 / 60.0
	ok("an even match is over in %.1f s" % secs, secs < 9.0)
	await loose("after a draw")
	# the menu in the middle of it
	place(at)
	q.down = 0.0
	q.global_position = at + Vector3(0.9, 0, 0)
	t.grabbed(q)
	await wait(0.2)
	var was := t.loose
	game.menu.open("pause")
	for i in 60:
		await get_tree().process_frame
	ok("the menu opens while he is held, and the clock stops", get_tree().paused and absf(t.loose - was) < 0.02)
	await game.menu.close()
	await loose("after a pause in the middle")
	# a job calls a scene in the middle
	place(at)
	q.down = 0.0
	q.global_position = at + Vector3(0.9, 0, 0)
	t.grabbed(q)
	await wait(0.1)
	await scene(1.0)
	await loose("after a scene in the middle")
	# locks, and leaving them
	for how: String in ["finish", "walk off", "arrest", "scene"]:
		place(at)
		game.picks.begin("a lock", 2, func() -> void: pass)
		await wait(0.4)
		ok("at a lock he stands still", p.slow)
		match how:
			"finish":
				for i in 2:
					await until(6.0, func() -> bool: return absf(game.picks.at - game.picks.goal) < 0.05)
					await tap("act", 0.05)
			"walk off":
				await tap("jump", 0.05)
			"arrest":
				game.caught(q)
			"scene":
				await scene(0.5)
		await loose("lock, " + how)
	# hiding, and carrying somebody
	for how: String in ["get out", "arrest", "knocked out"]:
		var d: Dictionary = game.shadows._dens[0]
		place(d.at + Vector3(1.4, 0.2, 0))
		await wait(0.2)
		game.shadows.hide_in(d)
		await wait(0.4)
		match how:
			"get out":
				game.shadows.leave()
			"arrest":
				game.caught(q)
			"knocked out":
				p.hurt(500.0, Vector3.ZERO)
		await until(6.0, func() -> bool: return not game.out_of_play())
		ok("hiding, %s: he is not still in there" % how, game.shadows.den.is_empty())
		await loose("hiding, " + how)
	for how: String in ["let go", "arrest"]:
		place(at)
		q.global_position = at + Vector3(0.9, 0, 0)
		q.struck(200.0, Vector3.ZERO, p)
		game.shadows.grab(q)
		await wait(0.4)
		if how == "arrest":
			game.caught(cop(at) if cop(at) else q)
		else:
			game.shadows.let_go()
		await until(6.0, func() -> bool: return not game.out_of_play())
		ok("carrying somebody, %s: his hands are empty" % how, game.shadows.dragging == null)
		await loose("carrying somebody, " + how)
	# in the seat of a car
	for how: String in ["get out", "arrest", "knocked out"]:
		place(at)
		var c := game.traffic.make("sedan", at + Vector3(0, 0, 2.5), 0.0)
		await wait(0.1)
		game.drive_off(c)
		await wait(0.25)
		match how:
			"get out":
				await wait(1.0)
				p.get_out()
			"arrest":
				game.caught(q)
			"knocked out":
				p.hurt(500.0, Vector3.ZERO)
		await until(6.0, func() -> bool: return p.car == null)
		await loose("getting into a car, " + how)
		game.traffic.remove(c)
	# a game of hoops: walk off in the middle
	game.money = 200
	game.street.hoops()
	await wait(1.5)
	ok("he is at the line", game.street.still and p.slow)
	finger(1, Vector2(200, 540))
	await slide(1, Vector2(200, 540), Vector2(200, 370), 3)
	await wait(0.4)
	finger(1, Vector2(200, 370), false)
	await loose("walking off the court")
	game.money = 200
	game.street.hoops()
	await wait(1.5)
	game.caught(q)
	await loose("arrested on the court")
	# the worst case: something took the controls and never gave them back
	place(at)
	var lost_was: int = pad.diagnostic_events.get("stuck_state", 0)
	ok("none of that was mistaken for being stuck", lost_was == 0)
	game.doors.moving = true
	game.doors._veil(1.0)
	await loose("a door that never opened", 20.0)
	ok("and it is written down", pad.diagnostic_events.get("stuck_state", 0) == lost_was + 1)


## Back to the last save: asks first, never writes, and copes with a file that is broken or not there.
func checkpoint() -> void:
	for f: String in [Save.AT, Save.AT + ".bak"]:
		if FileAccess.file_exists(f):
			DirAccess.rename_absolute(f, f + ".mine")
	Game.intro = true                                              # only now does the game write anything
	game.story.step = 3
	game.money = 640
	Save.store(game)
	Save.store(game)
	var kept := FileAccess.get_file_as_string(Save.AT)
	game.money = 5
	game.menu.open("pause")
	var row := game.menu.rows.find_custom(func(r: Dictionary) -> bool: return r.text == "Back to last save")
	ok("the pause menu offers it, and it has to be held", row >= 0 and game.menu.rows[row].get("hold", false) and not game.menu.rows[row].off)
	game.menu.at = row
	game.menu._pick()
	ok("a tap does nothing", game.money == 5 and game.menu.page == "pause")
	game.menu._down = false
	await get_tree().process_frame
	await get_tree().process_frame
	ok("looking at it writes nothing", FileAccess.get_file_as_string(Save.AT) == kept)
	await _again()
	ok("back at the save: $%d, job %d" % [game.money, game.story.step], game.money == 640 and game.story.step == 3 and not game.title and not get_tree().paused)
	ok("and the file is as it was", FileAccess.get_file_as_string(Save.AT) == kept)
	await wait(0.5)
	ok("the job is offered once, and has not started", not game.story.on and game.uses.filter(func(u: Dictionary) -> bool: return u.verb == "START").size() == 1)
	ok("saving that works is not counted as failing", pad.diagnostic_events.get("save_failed", 0) == 0)
	await loose("after going back")
	FileAccess.open(Save.AT, FileAccess.WRITE).store_string("{ broken")
	await _again()
	ok("a broken save falls back to the one before it ($%d)" % game.money, game.money == 640 and game.story.step == 3)
	DirAccess.remove_absolute(Save.AT)
	DirAccess.remove_absolute(Save.AT + ".bak")
	game.money = 77
	game.menu.open("pause")
	ok("with nothing saved it says so and cannot be chosen", game.menu.rows[row].off and "Nothing saved" in game.menu.rows[row].note)
	game.menu.restore()
	await wait(0.3)
	ok("and he keeps what he has", game.money == 77)
	await game.menu.close()
	for f: String in [Save.AT, Save.AT + ".bak"]:
		if FileAccess.file_exists(f + ".mine"):
			DirAccess.rename_absolute(f + ".mine", f)


## "Mobile controls are hard": one thumb is enough to get about, and shooting finds somebody to shoot at.
func thumbs() -> void:
	empty()
	pad.active = true
	var home := Vector2(200, 540)
	var set_now := TouchPad.FOOT
	for a: String in set_now:
		for b: String in set_now:
			if a < b:
				ok("%s and %s do not touch" % [a, b], set_now[a][0].distance_to(set_now[b][0]) > set_now[a][1] + set_now[b][1] + 6.0)
	place()
	await wait(0.4)
	finger(1, home)
	await slide(1, home, home + Vector2(0, -TouchPad.R * 1.08))
	await wait(0.8)
	ok("a thumb at the edge of the ring is running", p._run_on)
	await wait(1.5)
	ok("straight on, the camera stays put (%.2f)" % wrapf(p.yaw + PI / 2.0, -PI, PI), absf(wrapf(p.yaw + PI / 2.0, -PI, PI)) < 0.08)
	place()
	await slide(1, home + Vector2(0, -84), home + Vector2(84, 0))
	await wait(1.8)
	var turned := absf(wrapf(p.yaw + PI / 2.0, -PI, PI))
	ok("to the side, the camera comes round after him (%.2f)" % turned, turned > 0.5)
	place()
	await slide(1, home + Vector2(84, 0), home + Vector2(0, 84))
	await wait(1.8)
	turned = absf(wrapf(p.yaw + PI / 2.0, -PI, PI))
	ok("towards us, it does not spin (%.2f)" % turned, turned < 0.15)
	Save.prefs.follow = false
	Save.settle()
	place()
	await slide(1, home + Vector2(0, 84), home + Vector2(84, 0))
	await wait(1.5)
	turned = absf(wrapf(p.yaw + PI / 2.0, -PI, PI))
	ok("and not at all with it switched off (%.2f)" % turned, turned < 0.05)
	Save.prefs.follow = true
	Save.settle()
	finger(1, home, false)
	# the thumb on the trigger can still look round
	place()
	await wait(0.4)
	p.gun.give("pistol", 12)
	p.gun.draw("pistol")
	await wait(0.4)
	var fire: Vector2 = pad.size - set_now.fire[0]
	var before := p.yaw
	finger(2, fire)
	await slide(2, fire, fire + Vector2(-120, 0), 12)
	await wait(0.2)
	ok("dragging off the trigger turns him (%.2f)" % wrapf(p.yaw - before, -PI, PI), wrapf(p.yaw - before, -PI, PI) > 0.25)
	finger(2, fire + Vector2(-120, 0), false)
	await wait(0.5)
	p.gun.draw("")
	await _listens()
	await _no_leaps()
	p.gun.draw("pistol")
	# a cop well off to the side: the trigger alone is enough
	for side: float in [-0.7, 0.7]:
		place()
		await wait(0.5)
		var q: Person = game.people.filter(func(x: Person) -> bool: return x.law())[0]
		q.down = 0.0
		var way := Vector3(sin(p.yaw + side), 0, cos(p.yaw + side)) * -1.0
		q.global_position = p.global_position + way * 7.0
		q.reset_physics_interpolation()
		var clip: int = p.gun.clip.pistol
		finger(2, fire)
		await wait(0.9)
		finger(2, fire, false)
		var to := p.global_position.direction_to(q.global_position)
		var off := absf(wrapf(atan2(-to.x, -to.z) - p.yaw, -PI, PI))
		ok("%.1f to the side: he turns and shoots (%.2f off, %d shots, down %.1f)" % [side, off, clip - p.gun.clip.pistol, q.down], off < 0.12 and p.gun.clip.pistol < clip)
		q.global_position.y -= 60.0
		await wait(0.6)


## How far one drag of the right thumb turns the camera.
func _turned(n: int) -> float:
	var was := p.yaw
	await slide(n, Vector2(900, 300), Vector2(1020, 300), 10)
	await wait(0.2)
	return absf(wrapf(p.yaw - was, -PI, PI))


## "Camera problem is back": it must answer whatever happened to the finger before.
func _listens() -> void:
	Player.follows = false
	place()
	await wait(0.4)
	finger(3, Vector2(900, 300))
	finger(4, Vector2(900, 300))
	ok("a finger the browser never let go of does not lock the camera", await _turned(4) > 0.2)
	finger(4, Vector2(1020, 300), false)
	for how: String in ["scene", "menu"]:
		finger(5, Vector2(900, 300))
		await wait(0.1)
		if how == "scene":
			game.scene = true
			await wait(0.6)
			game.scene = false
		else:
			game.menu.open("pause")
			for i in 30:
				await get_tree().process_frame
			await game.menu.close()
		await wait(0.6)
		ok("a thumb held through a %s still turns the camera" % how, await _turned(5) > 0.2)
		finger(5, Vector2(1020, 300), false)
		await wait(0.1)
	finger(6, Vector2(200, 540))
	await slide(6, Vector2(200, 540), Vector2(200, 440))
	finger(7, Vector2(200, 540))
	var was := p.yaw
	await slide(7, Vector2(200, 540), Vector2(320, 540), 10)
	await wait(0.2)
	ok("a new left thumb walks, whatever became of the last one", absf(wrapf(p.yaw - was, -PI, PI)) < 0.05 and pad.stick.x > 0.8)
	finger(7, Vector2(320, 540), false)
	finger(6, Vector2(200, 440), false)
	pad.drop()
	Player.follows = true


## All the way round on nine pavements: past posts, trees and corners it glides.
func _no_leaps() -> void:
	var leaps := 0
	var looked := 0
	for at: Vector3 in City.at("cross"):
		place(at + Vector3(12, 0.3, 6.6))
		await wait(1.0)
		if p.global_position.distance_to(at + Vector3(12, 0.3, 6.6)) > 2.0:      # there is a building on that corner
			continue
		looked += 1
		var last := 0.0
		for i in 180:
			p._yaw_to = wrapf(p._yaw_to + TAU / 180.0, -PI, PI)
			await get_tree().process_frame
			var d := p.cam.global_position.distance_to(p.global_position + Vector3(0, 1.5, 0))
			leaps += int(last and last - d > 0.9)
			last = d
	ok("turning on the spot in %d places, the camera never leaps (%d)" % [looked, leaps], leaps == 0 and looked > 5)


## What the button does, with this test standing in for the scene tree.
func _again() -> void:
	game.menu.restore(false)
	get_tree().paused = false
	game.queue_free()
	await wait(0.2)
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	p = game.player
	pad = p.touch
	await wait(1.0)
