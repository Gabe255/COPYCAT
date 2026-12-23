class_name Heist extends Node3D
## The wall at Dre's: one diamond, three ways to get it, one friend to help, and what everybody is owed afterwards.

const WAYS := {
	"quiet": ["Be the owner", "Find the owner on the street and borrow the face. The keys and the vault come with it."],
	"loud": ["Smash and grab", "Leave a car out back. Five cases, one alarm, and drive."],
	"switch": ["The switch", "Pick up Lex's fake. Swap it while nobody looks, and nobody ever knows."]}
## name, what they keep of it, what they do for it
const HELP := {
	"none": ["Nobody", 0, "Just you. All of it is yours."],
	"kai": ["Kai", 10, "Rings the shop once you're in. The staff looks the other way for a while."],
	"dre": ["Dre", 15, "Slows their alarm down. The police need 25 seconds more."],
	"jade": ["Jade", 20, "Leaves something very fast out back."]}
const BUYER := {"quiet": 1200, "loud": 900, "switch": 2700}       # what Dre's man adds for the diamond, if there is no noise about it
const TONES := {"quiet": Color(0.10, 0.62, 0.58), "loud": Color(0.80, 0.14, 0.17), "switch": Color(0.50, 0.24, 0.92)}

var game: Game
var way := "quiet"
var who := "kai"
var on := false
var swapped := false
var done := 0                      # every time, they are a little more careful
var place: Array                   # the jeweler in this city
var owner_: Person                 # out for a walk
var ride: Car


func _ready() -> void:
	place = City.at("doors").filter(func(d: Array) -> bool: return d[1] == "gems")[0]
	var at: Array = City.at("wall")
	var b := _board()
	b.position = at[0]
	b.rotation.y = at[1]
	add_child(b)
	var knob := Node3D.new()
	knob.position = at[0] + Vector3(sin(at[1]), 0, cos(at[1])) * 0.5 + Vector3(0, 0.9, 0)
	add_child(knob)
	game.uses.append({"verb": "PLAN", "name": "a big one", "node": knob, "near": 1.9, "secs": 0.15, "do": func() -> void: game.menu.open("wall"),
		"when": func() -> bool: return open() and not game.story.on and not game.doors.gone(place[0], "wall") and game.heat == 0})


## Nobody plans anything until he has paid the rent and done a night's work.
func open() -> bool:
	return game.story.step > 3


func _process(_dt: float) -> void:                            # the first time he is home and could
	if open() and not on and not game.story.on and not game._said.has("dre_wall") and not game.out_of_play() and game.heat == 0 and game.player.global_position.distance_to(City.at("wall")[0]) < 9.0:
		game.talk("dre_wall", true)


## Cork, paper, string and wheels.
func _board() -> Node3D:
	var b := Node3D.new()
	for part: Array in [[Vector3(0, 1.45, -0.03), Vector3(1.98, 1.28, 0.04), Color(0.30, 0.19, 0.12)], [Vector3(-0.92, 0.62, -0.05), Vector3(0.05, 1.24, 0.05), Color(0.20, 0.20, 0.23)], [Vector3(0.92, 0.62, -0.05), Vector3(0.05, 1.24, 0.05), Color(0.20, 0.20, 0.23)],
			[Vector3(-0.92, 0.05, -0.05), Vector3(0.07, 0.07, 0.56), Color(0.16, 0.16, 0.19)], [Vector3(0.92, 0.05, -0.05), Vector3(0.07, 0.07, 0.56), Color(0.16, 0.16, 0.19)]]:
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		m.mesh.size = part[1]
		m.position = part[0]
		m.material_override = _paint(part[2])
		b.add_child(m)
	var face := MeshInstance3D.new()
	face.mesh = QuadMesh.new()
	face.mesh.size = Vector2(1.90, 1.20)
	face.position = Vector3(0, 1.45, -0.005)
	face.material_override = _paint(Color(0.86, 0.82, 0.80))
	face.material_override.albedo_texture = load("res://assets/ui/wall.png")
	b.add_child(face)
	var solid := StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	c.shape.size = Vector3(1.95, 2.1, 0.25)
	c.position.y = 1.05
	solid.add_child(c)
	b.add_child(solid)
	return b


func _paint(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = c
	return m


## The owner is not in the shop tonight.
func out(d: Array) -> bool:
	return on and way == "quiet" and d == place


## Two of the three ways need something first; then in, out, away, and everybody gets paid.
func go() -> void:
	on = true
	swapped = false
	owner_ = null
	ride = null
	var s := game.story
	s.fell = false
	game.doors.took.erase(place[0])
	game.hud.title("The Encore", WAYS[way][0].to_lower(), TONES[way])
	var ok: bool = await _do(s)
	on = false
	s._where = Callable()
	game.hud.goal = ""
	game.hud.mark = Vector3.INF
	for n in s._extras:
		if is_instance_valid(n):
			if n is Car:
				n.tag = ""
			else:
				game.people.erase(n)
				n.queue_free()
	s._extras.clear()
	if not ok:
		await s._wait(3.2)
		game.talk("wall_burned", false, true)


func _do(s: Story) -> bool:
	var back := Doors.behind(place)
	var tone: Color = TONES[way].lightened(0.25)
	s.say(["wall_" + way])
	if who == "jade":
		var slots: Array = City.at("parked").duplicate()
		slots.sort_custom(func(a: Array, b: Array) -> bool: return Vector3(a[0], 0, a[1]).distance_squared_to(back) < Vector3(b[0], 0, b[1]).distance_squared_to(back))
		ride = s._car("sports", Vector3(slots[0][0], slots[0][4] if slots[0].size() > 4 else 0.0, slots[0][1]), slots[0][2])
		s.say(["wall_car"])
	match way:
		"quiet":
			owner_ = _find(Inside.cast(place)[1])
			s.goal("Touch %s, who owns the shop" % owner_.face_name, func() -> Vector3: return owner_.global_position, tone)
			if not await s.until(func() -> bool: return game.player.thief.faces.any(func(f: Dictionary) -> bool: return f.look == owner_.look())):
				return false
		"switch":
			var box := _gift()
			var got := await s._hands_on("TAKE", "the fake", box, "Pick up Lex's fake", tone)
			box.queue_free()
			if not got:
				return false
			Sound.play("take")
		"loud":
			if ride == null:
				s.goal("Park a car behind the shop, and get out", func() -> Vector3: return back, tone)
				if not await s.until(func() -> bool: return _parked(back)):
					return false
	s.goal("Go in as the owner" if way == "quiet" else "Walk in like you're buying", func() -> Vector3: return place[3], tone)
	if not await s.until(func() -> bool: return game.doors.now != null and game.doors.now.place == place and not game.doors.moving):
		return false
	var r: Gems = game.doors.now
	s.say(["wall_in"])
	if who == "kai":
		get_tree().create_timer(9.0, false).timeout.connect(func() -> void: if is_instance_valid(r) and not r.rung: r.phone())
	if who == "dre":
		s.say(["wall_wire"])
	var rang := [false]
	var inside := func() -> bool:
		if game.doors.now == null or game.doors.now != r:
			return true
		rang[0] = r.rung
		var big := _has()
		if way == "loud":
			game.hud.goal = "Smash them all  %d / 5" % r.shut.count(false) if r.shut.has(true) else "Out the back!"
			var i := r.shut.find(true, 0) if r.shut[4] == false else 4
			game.hud.mark = r.spot(r.marks.glass[i], 1.2) if i >= 0 else r.spot(r.marks.back, 1.2)
		elif not big:
			game.hud.goal = {"quiet": "Unlock the glass in the middle", "switch": "Swap it for the fake"}[way]
			game.hud.mark = r.spot(r.marks.glass[4], 1.5)
		else:
			var more: bool = way == "quiet" and not r._safe_open
			game.hud.goal = "The vault is yours too. Or just walk out" if more else "Now walk out"
			game.hud.mark = r.spot([2.3, 7.4], 1.2) if more else r.spot(r.marks.door, 1.2)
		return false
	s._where = Callable()
	if not await s.until(inside) or game.out_of_play() and s.fell:
		return false
	await s.until(func() -> bool: return not game.doors.moving)
	if game.player.thief.bag.is_empty() or s.fell:
		game.note("Empty hands", "low", "that was not the plan")
		return false
	if ride and is_instance_valid(ride) and game.heat > 0:
		s.goal("Get to the car", func() -> Vector3: return ride.global_position if is_instance_valid(ride) else back, tone)
		if not await s.until(func() -> bool: return game.player.car != null or game.heat == 0):
			return false
	s.goal("Lose them", Callable(), Hud.RED)
	if not await s.until(func() -> bool: return game.heat == 0):
		return false
	s.goal("Back to Dre's with it", func() -> Vector3: return City.at("drop"), tone)
	if not await s.until(func() -> bool: return s._near(City.at("drop"), 3.2) and game.heat == 0):
		return false
	_pay(rang[0])
	return true


func _has() -> bool:
	return game.player.thief.bag.any(func(b: Dictionary) -> bool: return b.name == "The Encore")


## His man pays more for a diamond nobody is looking for.
func _pay(rang: bool) -> void:
	var t := game.player.thief
	var all: int = t.worth() + (BUYER[way] if _has() and (way == "loud" or not rang) else 0)
	var cut: int = int(all * HELP[who][1] / 500.0) * 5
	t.bag.clear()
	game.money += all - cut
	done += 1
	game.doors.mark_gone(place[0], "wall")
	Sound.play("win")
	Sound.play("cash")
	game.hud.title("Everybody eats", "$%d" % all + (", and %d%% of it is %s's.  +$%d" % [HELP[who][1], HELP[who][0], all - cut] if cut else "  and all of it yours"), Color(0.80, 0.55, 0.12))
	game.talk("wall_paid", false, true)
	Save.store(game)


func _find(c: Array) -> Person:
	var look: String = "%s_%d" % [c[0], c[1]]
	for q in game.people:
		if q.look() == look:
			return q
	var q := game._person(c[0], c[1], c[2])
	var spots: Array = City.at("spots").map(func(v: Vector2) -> Vector3: return Vector3(v.x, 0.15, v.y)).filter(func(v: Vector3) -> bool: return v.distance_to(place[3]) > 18.0)
	spots.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_squared_to(place[3]) < b.distance_squared_to(place[3]))
	q.position = spots[0]
	add_child(q)
	game.story._extras.append(q)
	return q


func _parked(back: Vector3) -> bool:
	if game.player.car:
		ride = game.player.car
		return false
	return ride != null and is_instance_valid(ride) and ride.global_position.distance_to(back) < 14.0


## A pink box with a bow, on the far side of town from the shop.
func _gift() -> Node3D:
	var n := Node3D.new()
	var spots: Array = City.at("spots").map(func(v: Vector2) -> Vector3: return Vector3(v.x, 0.15, v.y))
	spots.sort_custom(func(a: Vector3, b: Vector3) -> bool: return absf(a.distance_to(place[3]) - 45.0) < absf(b.distance_to(place[3]) - 45.0))
	n.position = spots[0]
	for part: Array in [[Vector3(0, 0.18, 0), Vector3(0.36, 0.34, 0.36), Color(1.0, 0.42, 0.68)], [Vector3(0, 0.18, 0), Vector3(0.08, 0.35, 0.37), Color(1, 1, 1)], [Vector3(0, 0.18, 0), Vector3(0.37, 0.35, 0.08), Color(1, 1, 1)], [Vector3(0, 0.39, 0), Vector3(0.20, 0.09, 0.07), Color(1, 1, 1)]]:
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		m.mesh.size = part[1]
		m.position = part[0]
		m.material_override = _paint(part[2])
		n.add_child(m)
	add_child(n)
	return n
