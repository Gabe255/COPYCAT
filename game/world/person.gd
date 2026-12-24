class_name Person extends CharacterBody3D
## Anyone on the block who is not Miles. Citizens stroll, mind their stall or dance; officers patrol, chase and search.

enum { CALM, LOOK, CHASE, SEARCH }
const SPOTS: Array[Vector2] = [Vector2(-60, -7), Vector2(-44, -7), Vector2(-30, -7), Vector2(-14, -7), Vector2(12, -6.6), Vector2(24, -7), Vector2(35, -6.6), Vector2(47, -7), Vector2(60, -7), Vector2(-58, 7), Vector2(-42, 7), Vector2(-28, 7), Vector2(-12, 7), Vector2(14, 7.2), Vector2(24, 7.4), Vector2(40, 7), Vector2(56, 7), Vector2(6, -20), Vector2(6, -32), Vector2(-6, -22), Vector2(-6, -36), Vector2(6, 20), Vector2(-6, 22), Vector2(6, 36), Vector2(-6, 34), Vector2(40, 13), Vector2(46, 20), Vector2(-60, -58), Vector2(-36, -58), Vector2(-14, -58), Vector2(16, -58), Vector2(38, -58), Vector2(62, -58), Vector2(-50, -72), Vector2(-20, -72), Vector2(28, -72), Vector2(60, -72), Vector2(-60, 58), Vector2(-34, 58), Vector2(-12, 58), Vector2(18, 58), Vector2(42, 58), Vector2(66, 58), Vector2(-72, -40), Vector2(-72, -18), Vector2(-72, 22), Vector2(-72, 44), Vector2(72, -40), Vector2(72, -20), Vector2(72, 20), Vector2(72, 46), Vector2(-86, -30), Vector2(-86, 4), Vector2(-86, 30), Vector2(86, -40), Vector2(86, 46), Vector2(-70, 76), Vector2(-50, 75), Vector2(-30, 76), Vector2(-12, 75), Vector2(14, 75), Vector2(34, 76), Vector2(56, 75), Vector2(80, 76), Vector2(0, 84), Vector2(3, 92), Vector2(-3, 99), Vector2(4, 105), Vector2(0, 119), Vector2(-32, -34), Vector2(36, -32), Vector2(-40, 33), Vector2(34, 34), Vector2(48.5, -46), Vector2(-48.5, 47), Vector2(90, -18), Vector2(99, -16), Vector2(90, 18), Vector2(99, 16), Vector2(104, -6), Vector2(104, 6), Vector2(88, 0), Vector2(94, -8),
	Vector2(-60, -118), Vector2(-44, -118), Vector2(-28, -118), Vector2(-14, -118), Vector2(16, -118), Vector2(32, -118), Vector2(48, -118), Vector2(62, -118), Vector2(-60, -132), Vector2(-36, -132), Vector2(-20, -132), Vector2(20, -132),
	Vector2(46, -132), Vector2(62, -132), Vector2(-72, -92), Vector2(-72, -104), Vector2(-72, -150), Vector2(-72, -172), Vector2(-72, -194), Vector2(-86, -96), Vector2(-86, -140), Vector2(-86, -165), Vector2(-86, -190), Vector2(72, -86),
	Vector2(72, -104), Vector2(72, -142), Vector2(72, -160), Vector2(72, -180), Vector2(72, -198), Vector2(86, -90), Vector2(86, -108), Vector2(86, -150), Vector2(86, -176), Vector2(86, -198), Vector2(-6, -84), Vector2(6, -94),
	Vector2(-6, -106), Vector2(100, -118), Vector2(118, -118), Vector2(136, -118), Vector2(98, -132), Vector2(120, -132), Vector2(133, -150), Vector2(133, -176), Vector2(133, -198), Vector2(147, -140), Vector2(147, -164), Vector2(147, -190),
	Vector2(-56, -207), Vector2(-30, -207), Vector2(8, -207), Vector2(36, -207), Vector2(60, -207), Vector2(-50, -221), Vector2(-26, -221), Vector2(-10, -220), Vector2(22, -221), Vector2(56, -221), Vector2(96, -221), Vector2(118, -221),
	Vector2(136, -221), Vector2(100, -207), Vector2(122, -207), Vector2(-49, -140), Vector2(-49, -156), Vector2(-49, -198), Vector2(-33, -176), Vector2(-65, -176), Vector2(-38, -146), Vector2(-40, -190), Vector2(-22, -150), Vector2(-14, -172),
	Vector2(-4, -162), Vector2(6, -178), Vector2(-18, -192), Vector2(2, -198), Vector2(10, -150), Vector2(8, -168), Vector2(42, -158), Vector2(46, -174), Vector2(24, -146), Vector2(24, -158), Vector2(-40, -94), Vector2(-22, -94),
	Vector2(24, -94), Vector2(48, -94), Vector2(109.5, -150), Vector2(109.5, -172), Vector2(109.5, -194), Vector2(30, -222)]

var game: Game
var cop := false
var face_name := ""
var gloves := false                # nothing of him to touch
var post := Vector3.INF            # stall keepers and party guests stay here
var guest := false                 # at the party: stays put, watches nobody's stall
var facing := 0.0                  # which way the post looks
var wallet := 0
var crew := false                  # on his side: never scared, never robbed
var guard := false                 # keeps a place, not the peace: chases like an officer, but never far from home
var home := Vector3.INF
var leash := 40.0
var role := ""                     # staff, guard or boss of the Lantern House
var round: Array = []              # where they go all night: [place, facing, seconds]
var sharp := false                 # sees through a borrowed face up close
var _leg := 0
var temp := false                  # stepped out of a car; goes home when nobody is looking
var hp := 100.0
var asleep := false                # in their own bed
var down := 0.0                    # knocked out: seconds until they get up again
var fear := 0.0                    # seconds of running left
var hands := 0.0                   # hands up
var mood := CALM
var alert := 0.0                   # 0 has not noticed, 1 is sure
var body := Avatar.new()
var says := ""
var said := 0.0                    # how long ago they started saying it
var last_seen := Vector3.ZERO
var _say_for := 0.0
var _way := PackedVector3Array()
var run := 0.0                      # somebody else says where, this fast (street.gd)
var halt := false                  # and somebody else says stay
var _at := 0
var _goal := Vector3.INF
var _wait := 0.0
var _plan := 0.0
var _lost := 0.0
var _hold := 0.0
var _dazed := 0.0
var _looks := 0
var _vel := Vector3.ZERO
var _tick := randi() % 60
var _late := 0.0
var _glance := 0.0
var _robbed := -1.0
var _hush := 0.0
var _blob := StreetLight.blob()
var _habit := 0                    # what the body does when nothing is wrong
var _shove := Vector3.ZERO
var _tell := -1.0                  # about to call the police
var _found: Person                 # who they have already seen on the floor
var _told := ""                    # on whom
var _fled := false
var _huddle := false
var _lure := Vector3.ZERO          # something over there made a sound
var _lured := 0.0
var _ears := 0.0
var _calmly := false               # going to look, not running
var _leapt := 0.0
var _aimed := 0.0
var _fire_in := 1.0
var _drag := 0.0
var _seen_by_camera := VisibleOnScreenNotifier3D.new()


func _ready() -> void:
	collision_layer = 2
	collision_mask = 0
	var col := CollisionShape3D.new()
	col.shape = CapsuleShape3D.new()
	col.shape.radius = 0.26
	col.shape.height = 1.75
	col.position.y = 0.9
	add_child(col)
	add_child(body)
	body.set_process(false)
	body.rotation.y = facing
	_habit = body.act
	body.manner = {"crew/dre": Avatar.CROSSED, "crew/kai": Avatar.ONE_POCKET, "crew/lex": Avatar.ONE_POCKET, "crew/elena": Avatar.CROSSED, "people/vincent": Avatar.BELT, "people/rex": Avatar.CROSSED,
		"people/officer": [Avatar.BELT, Avatar.LOOSE].pick_random(), "people/suit": [Avatar.BELT, Avatar.CROSSED, Avatar.LOOSE].pick_random()}.get(body.who, Avatar.LOOSE if crew else randi() % 5)
	_blob.position.y = 0.03
	add_child(_blob)
	_seen_by_camera.aabb = AABB(Vector3(-0.8, -0.1, -0.8), Vector3(1.6, 2.2, 1.6))
	add_child(_seen_by_camera)
	_wait = randf() * 4.0


func say(line: String, secs := 2.4) -> void:
	says = line
	said = 0.0
	_say_for = secs
	body.chat = secs * 0.8


func law() -> bool:
	return cop or guard


## Would they stop for a word?
func hears_out(p: Player) -> bool:
	return down <= 0.0 and not asleep and hands <= 0.0 and fear <= 0.0 and mood == CALM and alert < 0.5 and not crew and p.car == null


func listen(at: Vector3, secs: float) -> void:
	_lure = at
	_lured = secs


func look() -> String:
	return body.who + body.skin


func chest() -> Vector3:
	return global_position + Vector3(0, 1.28, 0)


## How far off they would notice him.
func eyesight(p: Player) -> float:
	if mood == CHASE:
		return 30.0
	return (17.0 if law() else 11.0) * ((0.35 if game.own.has("soles") else 0.55) if p.sneaking else 1.0) * (0.4 if role and game.house.dark > 0.0 else 1.0)


## A noise. Officers go and look; everybody else just turns round.
func hears(at: Vector3, what: String) -> void:
	if asleep or down > 0.0 or hands > 0.0 or fear > 0.0 or mood == CHASE or guest and what == "step":
		return
	if what == "step":
		if not law() or _ears > 0.0 or (at - global_position).dot(body.global_basis.z) > 0.0:
			return
		_ears = 3.5
		if mood != CALM or role and not game.house.allowed(game.player.thief.look(), at):
			look_into(at)
			return
		_lure = at
		_lured = 1.3
		return
	if law():
		look_into(at)
		_calmly = what == "coin"
	else:
		_lure = at
		_lured = randf_range(4.0, 5.5)
	if _say_for <= 0.0 and randf() < (1.0 if law() else 0.35):
		say(["Huh?", "What was that?", "Hello?", "Is that a quarter?", "Who's there?"].pick_random(), 1.8)


## Can this person see Miles right now? Eyes, not radar: distance, direction and walls all count, and crouching helps him.
func sees(p: Player, reach := 0.0) -> bool:
	if down > 0.0 or asleep:
		return false
	if not game.shadows.den.is_empty():
		return game.shadows.burned and mood == CHASE and global_position.distance_to(p.global_position) < 14.0
	var to := p.global_position - global_position
	if to.length() > 1.3 and (game.shadows.smoky(p.global_position) or game.shadows.smoky(global_position)):
		return false
	var far := maxf(eyesight(p), reach)
	if to.length() > far or absf(to.y) > 5.0:
		return false
	var flat := Vector3(to.x, 0.0, to.z)
	if flat.length() > 0.9 and body.global_basis.z.normalized().dot(flat.normalized()) < (0.1 if mood == CHASE else 0.42):
		return false
	var space := get_world_3d().direct_space_state
	for h: float in ([0.8] if p.sneaking else [1.5, 0.9]):
		var ray := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 1.6, 0), p.global_position + Vector3(0, h, 0), 1)
		if space.intersect_ray(ray).is_empty():
			return true
	return false


func _physics_process(dt: float) -> void:
	_tick += 1
	_say_for -= dt
	said += dt
	_hush -= dt
	if _say_for <= 0.0:
		says = ""
	var p := game.player
	var near := global_position.distance_to(p.global_position)
	if down > 0.0:
		down -= dt
		if down <= 0.0:
			_wake()
		_walk(0.0, dt)
		return
	body.snug = asleep
	if asleep:
		body.down = true
		return
	if _tell > 0.0 and hands <= 0.0:
		_tell -= dt
		if _tell <= 0.0:
			say(["Police! POLICE!", "Yeah, 911? He's got a GUN!", "Somebody call the cops!"].pick_random(), 3.0)
			game.accuse(_told, global_position, 2)
	if _tick % 6 == get_index() % 6 and not p.car == null or _tick % 12 == 0:
		_dodge()
	_leapt -= dt
	body.act = Avatar.HANDS if hands > 0.0 else Avatar.COWER if fear > 0.0 and _huddle else _habit
	if hands > 0.0:
		hands -= dt
		_turn(p.global_position - global_position, dt)
		if hands <= 0.0 and role == "":
			panic(p.global_position)
		_walk(0.0, dt)
		return
	if run > 0.0 or halt:
		_walk(run, dt)
		return
	if fear > 0.0:
		fear -= dt
		if fear <= 0.0:
			_goal = Vector3.INF
			_way.clear()
		elif _done() and not _huddle:
			_run_from(p.global_position)
		_walk(0.0 if _huddle else 4.9, dt)
		return
	if _tick % 3 == 0 and (near < 27.0 or mood != CALM):
		_notice(p, near, dt * 3.0)
	if _robbed > 0.0:
		_robbed -= dt
		if _robbed <= 0.0:
			say("My wallet! Somebody got my wallet!", 3.5)
			game.trouble_at(global_position)
	if law() and mood == CALM and _tick % 24 == 0:
		for q in game.people:
			if q.down > 0.0 and (q.law() or q.role) and q.visible and q != _found and q.global_position.distance_to(global_position) < 11.0 and (q.global_position - global_position).dot(body.global_basis.z) > 0.0 and game.player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 1.6, 0), q.global_position + Vector3(0, 0.4, 0), 1)).is_empty():
				_found = q
				say(["Man down! MAN DOWN!", "Hey. HEY! Wake up!", "Who did this?!"].pick_random(), 3.0)
				look_into(q.global_position)
				q.down = minf(q.down, 9.0)               # and shakes them awake
	_ears -= dt
	if _lured > 0.0 and mood == CALM:
		_lured -= dt
		_turn(_lure - global_position, dt * 0.7)
		_walk(0.0, dt)
		return
	var pace := 0.0
	if law():
		pace = _police(p, near, dt)
	elif post == Vector3.INF or round:
		pace = _stroll(dt)
	elif _fled:                                    # back to the stall, looking over their shoulder
		if _goal != post:
			_go(post)
		if _done():
			_fled = false
			_goal = Vector3.INF
		pace = 1.5
	else:
		_glance -= dt
		if _glance <= 0.0:                        # looks out at the street most of the time, then fusses with the stall
			_looks += 1
			_glance = randf_range(4.0, 6.5) if _looks % 2 else randf_range(2.6, 4.0)
		if alert > 0.25:
			_turn(p.global_position - global_position, dt)
		elif guest:
			_turn(Vector3(sin(facing), 0.0, cos(facing)), dt * 0.4)
		else:
			_turn(Basis(Vector3.UP, facing + (0.0 if _looks % 2 else PI * 0.9)) * Vector3(0, 0, 1), dt * 0.4)
	_walk(pace, dt)


func _notice(p: Player, near: float, dt: float) -> void:
	if crew:
		return
	var t := p.thief
	var wrong := ""
	if game.out_of_play():
		alert = 0.0
	elif t.stealing() and not (game.doors.now and game.house.roles.get(t.look(), "") == "boss"):      # it is their own shop
		wrong = "steal"
	elif law() and (game.known() or sharp and game.heat > 0 and near < 9.0) and not p.blended():
		wrong = "hot"
	elif role and not game.house.allowed(t.look(), p.global_position):
		wrong = "place"
	elif cop and p.gun.aiming and "officer" not in t.look():
		wrong = "gun"
	elif not law() and t.now > 0 and near < 5.0 and t.look() == look():
		wrong = "double"
	if wrong != "" and sees(p):
		var keen: float = 1.0 / (0.30 + near * 0.075) * {"double": 0.35, "place": 0.30}.get(wrong, 1.0) * (0.45 if wrong == "steal" and "officer" in t.look() else 1.0)
		alert = minf(alert + keen * dt, 1.0)
		if wrong == "place" and alert > 0.25 and alert < 0.8 and _say_for <= 0.0:
			say(["Sorry, this part's staff only.", "Are you lost, friend?", "You can't be back here."].pick_random())
		if alert >= 1.0 and _may_shout(wrong):
			if wrong == "double":
				say(["Is that... ME?!", "Hold on. That's MY face.", "Mom only had ONE of me."].pick_random(), 3.0)
			elif law():
				_chase(p)
				if sharp and not game.is_hot(t.look()):
					game.talk("sharp")
				game.accuse(t.look(), p.global_position, 2 if wrong == "gun" else 0)
			elif wrong == "place":
				say(["SECURITY!", "Hey! That's NOT one of ours!"].pick_random(), 3.0)
				game.accuse(t.look(), p.global_position)
			else:
				say(["HEY! Put that back!", "THIEF! Somebody!", "I SAW that!", "Yo! He's stealing!"].pick_random(), 3.0)
				game.accuse(t.look(), p.global_position)
	elif mood != CHASE:
		alert = maxf(alert - dt * 0.45, 0.0)


func _may_shout(wrong: String) -> bool:            # one shout at a time
	if law() and mood == CHASE or _hush > 0.0:
		return false
	_hush = 9.0 if wrong == "double" else 4.0
	return true


## Something hit them: a rubber round, a car, a bad night.
func struck(by: float, push: Vector3, p: Player = null) -> void:
	if down > 0.0 or crew:
		return
	hp -= by
	_shove = push
	if hp <= 0.0:
		down = 45.0 if law() else 26.0
		body.down = true
		body.aiming = false
		body.on_back = push.dot(body.global_basis.z) < 0.0
		collision_layer = 0
		hands = 0.0
		fear = 0.0
		_tell = -1.0
		alert = 0.0
		mood = CALM
		says = ""
		if law():
			var had := body._gun_kind if body._gun_kind else "pistol"
			body.hold("")
			game.drop_rounds(global_position + push.normalized() * 0.6, had)
	elif law() and p:
		body.play("stagger", 0.55)
		_chase(p)
		_dazed = maxf(_dazed, 0.85)        # seeing stars: no grabbing, no shooting
		_fire_in = maxf(_fire_in, 0.8)
	elif p:
		panic(p.global_position)


func _wake() -> void:
	visible = true
	body.down = false
	hp = 100.0
	collision_layer = 2
	stand_down()
	_wait = 3.0
	_habit = Avatar.STAND if not guest else _habit
	say(["Ohh... what year is it?", "My head. My HAT. Where's my hat?", "I'm telling my mom.", "Did anybody get his face?"].pick_random(), 3.0)


## Bang. Most people run; some just get very small.
func panic(from: Vector3) -> void:
	if law() or crew or down > 0.0 or hands > 0.0:
		return
	if fear <= 0.0:
		_huddle = guest or game.doors.now != null or randf() < 0.22
		if randf() < 0.5:
			say(["RUN!", "Oh no no no!", "He's got a GUN!", "I'm too pretty for this!", "Not tonight!"].pick_random(), 1.8)
		if not _huddle:
			_run_from(from)
	fear = randf_range(7.0, 11.0)
	_fled = post != Vector3.INF and not guest
	alert = 0.0


func _run_from(from: Vector3) -> void:
	var best := Vector3.ZERO
	var most := -999.0
	for i in 5:
		var s: Vector2 = City.at("spots").pick_random()
		var at := Vector3(s.x, 0.15, s.y)
		var good := minf(at.distance_to(from), 60.0) - at.distance_to(global_position) * 0.6
		if good > most:
			most = good
			best = at
	_go(best)


## Somebody is pointing something at them.
func stick_up(p: Player) -> void:
	if crew or law() or down > 0.0 or global_position.distance_to(p.global_position) > 11.0:
		return
	if hands <= 0.0:
		say(["Whoa whoa WHOA!", "Take it! Take whatever!", "Okay! Okay! Hands are up!"].pick_random(), 2.2)
		fear = 0.0
		_told = p.thief.look()
		_tell = randf_range(4.0, 7.0)
	hands = 1.3


## A car is coming, fast, right at them.
func _dodge() -> void:
	if _leapt > 0.0:
		return
	for c in game.traffic.cars:
		if c.mode == Car.PARKED or c.mode == Car.TRAFFIC:
			continue
		var go := Vector3(c.velocity.x, 0, c.velocity.z)
		var off := global_position - c.global_position
		if go.length() < 5.0 or off.length() > 16.0 or absf(off.y) > 1.5:
			continue
		var way := go.normalized()
		var side := off.dot(Vector3(-way.z, 0, way.x))
		if off.dot(way) > 0.0 and off.dot(way) < go.length() * 0.75 and absf(side) < 1.8:
			_leapt = 1.6
			_shove = Vector3(-way.z, 0, way.x) * (5.4 if side > 0.0 else -5.4)
			say(["WATCH IT!", "Are you CRAZY?!", "I'm WALKING here!", "Learn to drive!"].pick_random(), 1.8)
			return


func rob() -> int:
	var w := wallet
	wallet = 0
	_robbed = 13.0
	return w


func _chase(p: Player) -> void:
	if mood != CHASE:
		say(["Stop right there!", "Hey! You! Freeze!", "I got eyes on him!"].pick_random(), 2.0)
	mood = CHASE
	alert = 1.0
	last_seen = p.global_position
	_lost = 0.0


func look_into(at: Vector3) -> void:
	if mood != CHASE:
		mood = LOOK
		_calmly = false
		_wait = 1.6
		last_seen = at
		_looks = 0
		_go(at)


## Miles changed face where nobody could see it: this officer is chasing a man who no longer exists.
func baffled() -> void:
	if mood == CHASE:
		mood = SEARCH
		_looks = 0
		alert = 0.0
		_go(last_seen)
		say(["Where'd he go?!", "He was RIGHT here!", "Lost him... how'd I lose him?"].pick_random(), 3.0)


func stand_down() -> void:
	_lured = 0.0
	mood = CALM
	alert = 0.0
	_hush = 0.0
	body.aiming = false
	if law():
		body.hold("")
	_goal = Vector3.INF
	_way.clear()


## Weapons out: stands his ground, takes aim, and is not a very good shot at somebody who keeps moving.
func _shoot(p: Player, near: float, dt: float) -> bool:
	var ready := game.heat >= 3 and _lost < 0.4 and near < 26.0 and near > 2.6 and fposmod(_tick / 60.0 + get_index() * 0.7, 4.4) < 2.7
	if ready and body.gun == null:                        # the more they want him, the bigger the case they open
		body.hold("shotgun" if game.heat >= 5 and get_index() % 3 == 0 else "smg" if game.heat >= 4 and get_index() % 2 else "pistol")
	body.aiming = ready
	if not ready:
		_aimed = 0.0
		return false
	var at := p.global_position + Vector3(0, 1.0 if p.car or p.sneaking else 1.25, 0)
	_turn(at - global_position, dt * 1.6)
	body.aim_pitch = atan2(at.y - chest().y - 0.1, Vector2(at.x - global_position.x, at.z - global_position.z).length())
	_aimed += dt
	if _aimed > 0.75 and _aimed > _fire_in:
		var auto := body._gun_kind == "smg"
		_fire_in = _aimed + (randf_range(0.10, 0.16) if randf() < 0.75 else 0.9) * 1.0 if auto else _aimed + randf_range(0.65, 1.15)
		body.kick = 1.0
		Sound.play("shot", clampf(-8.0 - near * 0.25, -18.0, -8.0), randf_range(0.86, 0.95) * Gun.KINDS[body._gun_kind].get("pitch", 1.0))
		var good := (0.45 if auto else 1.0) * clampf(0.62 - near * 0.012 - Vector2(p.velocity.x, p.velocity.z).length() * 0.055, 0.08, 0.6)
		var hit := randf() < good
		var end := at if hit else at + Vector3(randf_range(-0.9, 0.9), randf_range(-0.3, 0.9), randf_range(-0.9, 0.9))
		if not hit:
			end += body.muzzle().direction_to(end) * 9.0
		Fx.shot(game, body.muzzle(), end, Color(1.0, 0.72, 0.34))
		if hit and p.car:
			p.car.hurt(6.0)
			Fx.sparks(game, end, Color(1.0, 0.75, 0.4), 8)
			if randf() < 0.3:
				p.hurt(7.0)
		elif hit:
			p.hurt((8.0 + 1.5 * game.heat) * (0.45 if auto else 1.0), body.muzzle().direction_to(end) * 0.8)
	if _aimed < 0.1:
		_fire_in = randf_range(0.8, 1.2)
	return true


func _police(p: Player, near: float, dt: float) -> float:
	if guard and mood != CALM and home.distance_to(last_seen) > leash:
		stand_down()
		say(["Not my problem out there.", "And STAY out!"].pick_random())
	match mood:
		CHASE:
			if (game.known() or sharp and near < 9.0) and sees(p):
				_lost = 0.0
				game.in_sight()
			else:
				_lost += dt
			if _lost < 1.3:                           # he can guess where a man went for a second or so
				last_seen = p.global_position
			else:
				last_seen = game.last_known             # it goes out over the radio
			if _shoot(p, near, dt):
				return 0.0
			_plan -= dt
			if _plan <= 0.0:
				_plan = 0.25
				_go(last_seen)
			var grab := near < (2.8 if game.shadows.burned else 1.15) or p.car and near < 2.7 and absf(p.car.speed()) < 2.5
			_dazed -= dt
			_hold = _hold + dt * (0.10 if p.car else 1.0) if grab and _dazed <= 0.0 and _lost < 0.3 else 0.0
			if game.player.thief.held == self:                      # he has him; hold on tight
				body.reach = maxf(body.reach, 0.55)
				_turn(p.global_position - global_position, dt)
				return 0.0
			if _hold > (0.22 if p.car else 0.32):
				_hold = 0.0
				body.reach = 1.0
				if p.car:
					game.caught(self)
				else:
					p.thief.grabbed(self)
			if _lost > 1.3 and _done():
				mood = SEARCH
				_looks = 0
				say(["He's around here somewhere.", "Check the corners!"].pick_random())
			return 5.15 + 0.32 * game.heat
		LOOK, SEARCH:
			if _done():
				_wait -= dt
				body.rotation.y += sin(_tick * 0.035) * 1.5 * dt
				if _wait <= 0.0:
					_looks += 1
					_wait = 1.6
					var a := randf() * TAU
					if _looks > ((1 if _calmly else 3) if mood == LOOK else 99):
						stand_down()
						if _calmly:
							say(["Must be the wind.", "Rats. Big ones.", "Hey, a quarter!", "I need a vacation."].pick_random())
					else:
						_go(last_seen + Vector3(cos(a), 0, sin(a)) * (randf_range(2.0, 5.0) if _calmly else randf_range(4.0, 11.0)))
			return (1.9 if _calmly else 4.2) if _looks < 1 else 1.5 if _calmly else 2.6
	return _stroll(dt)


func _stroll(dt: float) -> float:
	if round:
		_leg %= round.size()                              # a job may have given him a shorter one
		if _goal == Vector3.INF:
			_go(round[_leg][0])
			_wait = round[_leg][2]
		elif _done():
			_turn(Vector3(sin(round[_leg][1]), 0.0, cos(round[_leg][1])), dt * 0.5)
			_wait -= dt
			if _wait <= 0.0 and round.size() > 1:
				_leg = (_leg + 1) % round.size()
				_goal = Vector3.INF
		return 1.35
	if _goal == Vector3.INF or _done():
		_wait -= dt
		if _wait <= 0.0:
			_wait = randf_range(1.5, 6.0)
			var s: Vector2 = City.at("spots").pick_random()
			for i in maxi(3, City.at("spots").size() / 28):      # mostly somewhere nearby; nobody crosses town every five minutes
				var o: Vector2 = City.at("spots").pick_random()
				if o.distance_squared_to(Vector2(global_position.x, global_position.z)) < s.distance_squared_to(Vector2(global_position.x, global_position.z)):
					s = o
			_go(Vector3(s.x + randf_range(-1.5, 1.5), 0.15, s.y + randf_range(-0.8, 0.8)))
	return 1.35


func _go(to: Vector3) -> void:
	_goal = to
	_way = NavigationServer3D.map_get_path(get_world_3d().navigation_map, global_position, to, true)
	_at = 1


func _done() -> bool:
	return _at >= _way.size()


func _turn(to: Vector3, dt: float) -> void:
	if Vector2(to.x, to.z).length() > 0.05:
		body.rotation.y += wrapf(atan2(to.x, to.z) - body.rotation.y, -PI, PI) * (1.0 - exp(-9.0 * dt))


func _walk(pace: float, dt: float) -> void:
	var to := Vector3.ZERO
	while _at < _way.size():
		to = _way[_at] - global_position
		to.y = 0.0
		if to.length() > 0.3:
			break
		_at += 1
	var want := to.normalized() * pace if _at < _way.size() else Vector3.ZERO
	_vel = _vel.move_toward(want, 12.0 * dt)
	var moved := _vel * dt
	if _shove.length_squared() > 0.05:
		var stop := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 0.6, 0), global_position + Vector3(0, 0.6, 0) + _shove * dt + _shove.normalized() * 0.4, 1)
		if get_world_3d().direct_space_state.intersect_ray(stop):
			_shove = Vector3.ZERO
		moved += _shove * dt
		_shove = _shove.move_toward(Vector3.ZERO, 9.0 * dt)
	if pace > 0.0 and _tick % 2 == 0:                    # keep out of each other's way
		for o in game.people:
			var off := global_position - o.global_position
			if o != self and off.length_squared() < 0.6 and off.length_squared() > 0.0001:
				moved += Vector3(off.x, 0, off.z).normalized() * dt * 1.6
	if moved.length_squared() > 0.0:
		var next := global_position + moved
		var ray := PhysicsRayQueryParameters3D.create(next + Vector3(0, 0.75, 0), next - Vector3(0, 0.9, 0), 1)
		var hit := get_world_3d().direct_space_state.intersect_ray(ray)
		next.y = lerpf(global_position.y, hit.position.y, 1.0 - exp(-18.0 * dt)) if hit else next.y
		global_position = next
		if _vel.length() > 0.2:
			_turn(_vel, dt)
	body.velocity = _vel


func _process(dt: float) -> void:                       # far away or off screen, the body moves less often
	_late += dt
	var him := game.player.body
	body.watch = him.head() if him.visible and him.global_position.distance_to(global_position) < (12.0 if mood != CALM or hands > 0.0 else 3.2) else Vector3.INF
	var far := global_position.distance_squared_to(game.player.cam.global_position)
	if not _seen_by_camera.is_on_screen() or (_tick + get_index()) % (3 if far > (110.0 if guest else 700.0) else 2 if guest and far > 25.0 else 1) != 0:
		_late = minf(_late, 0.2)
		return
	body._process(_late)
	_late = 0.0
	if _tick % 20 == 0 or body.fresh:
		body.fresh = false
		var l := StreetLight.lamp_at(global_position + Vector3(0, 1.2, 0))
		body.paint("lamp_dir", l[0])
		body.paint("lamp_col", l[1])
