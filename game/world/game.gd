class_name Game extends Node3D
## A night in Westbrook: who is out, what there is to take, and how badly the police want whom.
## The police look for a face, not for Miles. Change it where nobody can see and they are chasing a man who no longer exists.

const NAV := "res://assets/westbrook/nav.res"
const GUYS := ["Marcus", "Theo", "Big Lou", "Andre", "Sal", "Petey", "Dez", "Winston", "Rico", "Omar", "Jules", "Hank"]
const LADIES := ["Nina", "Rosa", "Dee", "Imani", "Trish", "Coral", "Kiki", "June", "Maya", "Tasha", "Vic", "Priya"]
const COPS := ["Officer Pruitt", "Officer Dale", "Officer Okafor"]
## name in loot.glb, what it is called, worth, seconds to lift, where (x, height, z), which way it faces, where its keeper stands
const LOOT := [
	["shoes", "Star 72s", 140, 1.1, Vector3(31.0, 0.15, -8.1), PI, Vector3(33.0, 0.15, -8.2)], ["token", "Jackpot Token", 220, 1.6, Vector3(42.0, 0.15, -8.1), PI, Vector3(44.2, 0.15, -8.2)],
	["records", "Gold Record", 110, 1.0, Vector3(-17.5, 0.15, 8.1), 0.0, Vector3(-19.7, 0.15, 8.2)], ["tips", "Tip Jar", 45, 0.6, Vector3(-16.0, 0.15, -8.2), PI, Vector3(-18.0, 0.15, -8.2)],
	["boombox", "Boombox", 95, 1.0, Vector3(43.5, 0.15, 21.6), PI, Vector3(41.0, 0.15, 21.4)], ["chain", "DJ's Gold Chain", 80, 0.9, Vector3(15.5, 17.4, -20.2), PI, Vector3(18.0, 17.4, -20.4)]]
## Everything Kai says over the earpiece. art/voice.py reads this list, so the words and the voice always match.
const KAI := {
	"party": ["Party's full of free faces. *Touch* somebody, and you're them.", Hud.SMIRK],
	"made": ["They made your face. So, *lose* the face.", Hud.SHOCK],
	"heat": ["That's the *whole precinct!* Get off the street!", Hud.SHOCK],
	"first": ["New face, clean record. Don't run into the *original.*", Hud.SMIRK],
	"watched": ["They *watched* you do that! Get out of sight first!", Hud.SHOCK],
	"lost": ["They're looking for *somebody else* now. Walk. Don't run.", Hud.SMIRK],
	"bag": ["It's in the bag. Get it to *Dre's garage* before you spend it.", Hud.FOCUS],
	"target": ["Ha! That's the *number!* Dre wants a bigger one next.", Hud.LAUGH],
	"more": ["Good start. Not enough. *Keep going.*", Hud.THINK],
	"freed": ["I told them you were with me. The bag's *gone,* though.", Hud.CALM],
	"spent": ["That's all you got! You're *you* again. Move!", Hud.SHOCK],
}
const DROP := Vector3(23.3, 0.58, 16.6)

static var intro := true           # tests skip the opening shots
static var alive := true           # tests keep everybody where they were put

var player := Player.new()
var party := Party.new()
var traffic := Traffic.new()
var rides := Rides.new()
var film := 4.8                    # seconds of opening left; nobody plays until it is over
var _crane := Camera3D.new()
var _deck: Array = []              # everyone who might be out tonight, shuffled
var _dealt := 0
var people: Array[Person] = []
var loot: Array[Dictionary] = []
var drop: Node3D
var money := 0
var target := 500
var heat := 0
var hot := {}                      # look -> seconds the police keep looking for it
var cool := 0.0                    # seconds since an officer last had him in sight
var last_known := Vector3.ZERO     # where the police last saw him, wherever he really is
var pickups: Array[Dictionary] = []
var hud := Hud.new()
var _watch := 0.0
var _out := 0.0                    # caught: the screen is dark and nobody moves
var _said := {}
var _more := 0.0
var _hush := 0.0
var _loot_scene: Node3D = load("res://assets/loot/loot.glb").instantiate()


func _ready() -> void:
	add_child(load("res://world/westbrook.tscn").instantiate())
	var map := get_world_3d().navigation_map
	NavigationServer3D.map_set_cell_size(map, 0.15)
	NavigationServer3D.map_set_cell_height(map, 0.1)
	var ways := NavigationRegion3D.new()
	ways.navigation_mesh = load(NAV)
	add_child(ways)
	Sound.ready(self)
	Fx.ready(self)
	player.position = Vector3(15.5, 17.5, -11.6)
	player.game = self
	add_child(player)
	player.add_child(StreetLight.new())
	player.body.rotation.y = PI
	for l: Array in LOOT:
		loot.append(_put(l))
	drop = _piece("duffel_item")
	drop.position = DROP
	drop.rotation.y = 0.5
	_people()
	traffic.game = self
	add_child(traffic)
	rides.game = self
	add_child(rides)
	party.game = self
	add_child(party)
	if intro:
		_crane.fov = 58.0
		_crane.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(_crane)
		_crane.make_current()
	else:
		film = 0.0
	var layer := CanvasLayer.new()
	hud.game = self
	layer.add_child(hud)
	add_child(layer)
	get_window().size_changed.connect(_fit)
	_fit()
	kai("party")


func _fit() -> void:          # very sharp screens draw the 3D a little smaller to stay smooth
	get_viewport().scaling_3d_scale = clampf(1700.0 / get_window().size.x, 0.5, 1.0)


func _piece(named: String) -> MeshInstance3D:
	var m: MeshInstance3D = _loot_scene.find_child(named, true, false).duplicate()
	m.transform = Transform3D.IDENTITY
	var mat := ShaderMaterial.new()
	mat.shader = load("res://player/toon.gdshader")
	mat.set_shader_parameter("tex", load("res://assets/westbrook/plain.png"))
	m.set_surface_override_material(0, mat)
	add_child(m)
	return m


func _light(m: MeshInstance3D) -> void:
	var l := StreetLight.lamp_at(m.global_position + Vector3(0, 0.8, 0))
	(m.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter("lamp_dir", l[0])
	(m.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter("lamp_col", l[1])


func _put(l: Array) -> Dictionary:
	var stand := _piece(l[0] + "_stand")
	var item := _piece(l[0] + "_item")
	for m: MeshInstance3D in [stand, item]:
		m.position = l[4]
		m.rotation.y = l[5]
		_light(m)
	(item.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter("want", 1.0)
	var solid := StaticBody3D.new()
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = Vector3(0.45, 1.0, 0.42)
	col.position.y = 0.5
	solid.add_child(col)
	stand.add_child(solid)
	return {"name": l[1], "worth": l[2], "secs": l[3], "node": item, "there": true, "back": 0.0}


func _people() -> void:
	var guys := range(GUYS.size())
	var ladies := range(LADIES.size())
	guys.shuffle()
	ladies.shuffle()
	for i in GUYS.size():
		_deck.append_array([["people/guy", guys[i], GUYS[guys[i]]], ["people/lady", ladies[i], LADIES[ladies[i]]]])
	for i in 15:                                                    # nobody on the street shares a face; the party up top repeats some
		var keeper: Array = LOOT[i] if i < LOOT.size() else []
		var q := stranger()
		if keeper:
			q.post = keeper[6]
			q.facing = keeper[5]
			q.position = q.post
		else:
			var s: Vector2 = Person.SPOTS[(i * 5 + 1) % Person.SPOTS.size()]
			q.position = Vector3(s.x, 0.15, s.y)
		add_child(q)
	for i in 3:
		_officer(Person.SPOTS[[7, 11, 18][i]], i)


func stranger() -> Person:
	var c: Array = _deck[_dealt % _deck.size()]
	_dealt += 1
	return _person(c[0], c[1], c[2])


func _person(who: String, n: int, named: String) -> Person:
	var q := Person.new()
	q.game = self
	q.body.who = who
	q.body.skin = "_%d" % n
	q.face_name = named
	q.wallet = randi_range(3, 12) * 5
	people.append(q)
	return q


func _officer(at: Vector2, n: int) -> Person:
	var q := _person("people/officer", n % 3, COPS[n % 3])
	q.cop = true
	q.wallet = 0
	q.position = Vector3(at.x, 0.15, at.y)
	add_child(q)
	return q


func out_of_play() -> bool:
	return _out > 0.0 or film > 0.0


func is_hot(look: String) -> bool:
	return hot.has(look)


## Would the police know him if they saw him right now? On foot by the face, at the wheel by the car.
func known() -> bool:
	if player.car:
		return player.car.hot > 0.0 or is_hot(player.thief.look()) and _cops().any(func(q: Person) -> bool: return q.down <= 0.0 and q.global_position.distance_to(player.global_position) < 9.0)
	return is_hot(player.thief.look())


func _cops() -> Array[Person]:
	return people.filter(func(q: Person) -> bool: return q.cop)


## Is an officer who is after him looking at him right now?
func watched() -> bool:
	return _cops().any(func(q: Person) -> bool: return q.mood == Person.CHASE and q.sees(player)) or heat > 0 and traffic.eyes()


func in_sight() -> void:
	cool = 0.0
	last_known = player.global_position


## Somebody saw this face do something. Stealing gets him to three eyes at most; guns go all the way up.
func accuse(look: String, at: Vector3, least := 0) -> void:
	var fresh := not hot.has(look) or heat == 0
	hot[look] = 45.0 + 8.0 * heat
	if player.car:
		player.car.hot = 80.0
	cool = 0.0
	last_known = at
	if _watch <= 0.0 or fresh or heat < least:
		var was := heat
		heat = maxi(heat, mini(maxi(heat + 1, least), 5 if least > 0 else 3))
		_watch = 6.0
		Sound.play("whistle")
		if was == 0:
			kai("made")
		elif was < 3 and heat >= 3:
			kai("heat")
	var near := _awake()
	near.sort_custom(func(a: Person, b: Person) -> bool: return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
	for q in near.slice(0, heat + 1):
		q.look_into(at)


func _awake() -> Array[Person]:
	return _cops().filter(func(q: Person) -> bool: return q.down <= 0.0)


## Did anybody see that?
func witness(reach := 14.0) -> bool:
	return people.any(func(q: Person) -> bool: return not q.crew and q.global_position.distance_to(player.global_position) < reach + 6.0 and q.sees(player, reach))


## A shot. Everybody who heard it does something about it.
func bang(at: Vector3, loud: bool) -> void:
	var seen := witness(26.0 if loud else 12.0)
	if loud:
		var ran := 0
		for q in people:
			var far := q.global_position.distance_to(at)
			if q.down > 0.0 or q.crew:
				continue
			if q.cop or q.hostile:
				if far < 70.0 and q.mood != Person.CHASE:
					q.look_into(at)
			elif far < 30.0:
				q.panic(at)
				ran += 1
		if ran > 1 and _hush <= 0.0:
			_hush = 9.0
			Sound.play("panic", -10.0)
	if seen:
		accuse(player.thief.look(), at, 2)


## He takes the wheel; if somebody was already sitting there, they are not any more.
func drive_off(c: Car) -> void:
	var seen := c.driver != "" or witness()
	if c.driver:
		var law := c.kind == "police"
		var q := _officer(Vector2.ZERO, randi()) if law else stranger()
		var at := c.door(-1.0)
		q.temp = true
		if not law:
			add_child(q)
		q.global_position = Vector3(at.x, 0.12, at.z)
		q.reset_physics_interpolation()
		q._shove = -c.right() * 2.5
		q.say(["MY CAR!", "Hey! HEY! That's a RENTAL!", "Are you kidding me?!", "There's a cat in the back seat!"].pick_random() if not law else "That's a POLICE car!", 3.0)
		if law:
			q._chase(player)
	player.get_in(c)
	note(Car.KINDS[c.kind].name, "face")
	if seen:
		accuse(player.thief.look(), player.global_position, 2 if c.kind == "police" else 0)


## Two feet out of a patrol car, already running.
func get_out(c: Car) -> void:
	for side: float in [1.0, -1.0]:
		if side < 0.0 and heat < 3:
			break
		var at := c.door(side)
		var q := _officer(Vector2(at.x, at.z), randi())
		q.temp = true
		q.look_into(last_known)
	Sound.play("door", -8.0)


func drop_rounds(at: Vector3) -> void:
	var m := Motor.piece("crate")
	m.scale = Vector3.ONE * 0.32
	add_child(m)
	m.global_position = at + Vector3(0, 0.02, 0)
	Motor.light(m, at)
	Motor.paint(m, "want", 1.0)
	pickups.append({"node": m, "rounds": randi_range(4, 9), "left": 60.0})


func trouble_at(at: Vector3) -> void:                                  # no face to look for, just a place
	var near := _awake()
	near.sort_custom(func(a: Person, b: Person) -> bool: return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
	if near:
		near[0].look_into(at)


func changed_face(old: String, seen: bool, first: bool) -> void:
	hud.became(player.thief.faces[player.thief.now], first)
	if heat == 0:
		if player.thief.now > 0:
			kai("first", true)
		return
	if seen:
		hot[player.thief.look()] = 45.0
		for q in _cops():
			if q.mood == Person.CHASE:
				q.say(["His FACE just changed!", "What the... that's still him!"].pick_random(), 3.0)
				break
		kai("watched")
	elif old != player.thief.look() and not hot.has(player.thief.look()):
		for q in _cops():
			q.baffled()
		kai("lost")


func take(l: Dictionary) -> void:
	l.there = false
	l.back = 100.0
	l.node.visible = false
	kai("bag", true)


func cash_in(worth: int) -> void:
	money += worth
	note("$%d" % worth, "gold", "on the table")
	Sound.play("cash")
	if money >= target:
		target += 500 if target < 1500 else 1000
		kai("target")
	else:
		kai("more")


func caught(by: Person) -> void:
	if _out > 0.0:
		return
	_out = 2.6
	by.say("Got you!", 2.0)
	Sound.play("caught")
	hud.busted(player.thief.worth(), "CAUGHT")


func knocked_out() -> void:
	if _out > 0.0:
		return
	_out = 3.6
	Sound.play("caught")
	hud.busted(player.thief.worth(), "LIGHTS OUT")


func _free() -> void:                                                    # Kai talks him out of it; the bag stays behind
	if player.car:
		player.get_out()
	player.health = 100.0
	player.body.down = false
	player.thief.reset()
	player.global_position = Vector3(19.2, 0.2, 13.4)
	player.velocity = Vector3.ZERO
	player.reset_physics_interpolation()
	player.face(0.0)
	hot.clear()
	_calm()
	kai("freed")


func _calm() -> void:
	heat = 0
	for q in _cops():
		q.stand_down()


## The crowd follows him round the city: whoever is far behind him turns up somewhere ahead. Backup arrives the same way.
func _bubble() -> void:
	var me := player.global_position
	var last := func(q: Person) -> bool: return not q._seen_by_camera.is_on_screen() and q.global_position.distance_to(me) > 45.0
	for q in people.duplicate():
		if q.temp and heat == 0 and last.call(q):
			people.erase(q)
			q.queue_free()
	if not alive:
		return
	for q in people:
		if q.post == Vector3.INF and not q.temp and not q.crew and q.mood == Person.CALM and q.down <= 0.0 and q.global_position.distance_to(me) > 78.0 and not q._seen_by_camera.is_on_screen():
			var at := _nook(me, 32.0, 74.0)
			if at != Vector3.INF:
				q.global_position = at
				q.reset_physics_interpolation()
				q.stand_down()
			return


## Somewhere on the pavement this far from a place, out of his sight.
func _nook(from: Vector3, least: float, most: float) -> Vector3:
	for i in 14:
		var s: Vector2 = Person.SPOTS.pick_random()
		var at := Vector3(s.x, 0.15, s.y)
		var far := at.distance_to(from)
		if far > least and far < most and at.distance_to(player.global_position) > 24.0 and not (player.cam.is_position_in_frustum(at + Vector3(0, 1, 0)) and player.can_see(at + Vector3(0, 1.4, 0))):
			return at
	return Vector3.INF


func _backup(dt: float) -> void:
	_more -= dt
	if heat < 2 or _more > 0.0:
		return
	_more = 4.0
	var here := _awake().filter(func(q: Person) -> bool: return q.global_position.distance_to(last_known) < 70.0).size()
	if here >= [0, 0, 3, 4, 5, 6][heat]:
		return
	var at := _nook(last_known, 24.0, 62.0)
	if at == Vector3.INF:
		return
	for q in _awake():
		if q.mood == Person.CALM and not q._seen_by_camera.is_on_screen() and q.global_position.distance_to(last_known) > 70.0:
			q.global_position = at
			q.reset_physics_interpolation()
			q.look_into(last_known)
			return
	if _cops().size() < 12:
		var q := _officer(Vector2(at.x, at.z), _cops().size())
		q.temp = true
		q.look_into(last_known)


func _physics_process(dt: float) -> void:
	_watch -= dt
	_hush -= dt
	if Engine.get_physics_frames() % 20 == 0:
		_bubble()
	for p: Dictionary in pickups.duplicate():
		p.left -= dt
		p.node.rotation.y += dt * 1.6
		if p.node.global_position.distance_to(player.global_position) < 1.3 and not player.car:
			player.gun.give("pistol", p.rounds)
			note("+%d rounds" % p.rounds, "low")
			Sound.play("reload", -8.0)
			p.left = 0.0
		if p.left <= 0.0:
			p.node.queue_free()
			pickups.erase(p)
	if _out > 0.0:
		_out -= dt
		if _out <= 0.0:
			_free()
		return
	_backup(dt)
	if heat > 0:
		cool += dt * (1.0 if known() else 2.2)
		if cool > cool_for():
			_calm()
			note("Lost them!", "face", "the street forgot that face... mostly")
			Sound.play("clear")
	else:
		for k: String in hot.keys():
			hot[k] -= dt
			if hot[k] <= 0.0:
				hot.erase(k)
	for l in loot:
		if not l.there:
			l.back -= dt
			if l.back <= 0.0 and player.global_position.distance_to(l.node.global_position) > 12.0:
				l.there = true
				l.node.visible = true


## The opening, like a film: over the DJ's shoulder into the crowd, then down from the sky to Miles.
func _process(dt: float) -> void:
	Sound.mix(heat > 0, party.closeness(player.global_position), player.car, traffic.siren_near(player.cam.global_position), rides.train_near(player.cam.global_position), dt / Engine.time_scale)
	Fx.pour(dt, player.cam.global_position)
	if film <= 0.0:
		return
	film -= dt
	var t := 4.8 - film
	if t < 2.3:
		_crane.global_position = Vector3(13.6, 19.35, -21.5).lerp(Vector3(16.6, 19.15, -21.2), t / 2.3)
		_crane.look_at(Vector3(15.6, 18.3, -16.0))
	else:
		var k := smoothstep(0.0, 1.0, (t - 2.3) / 2.5)
		_crane.global_position = Vector3(17.4, 23.4, -5.4)
		_crane.look_at(Vector3(15.5, 17.6, -16.5))
		_crane.global_transform = _crane.global_transform.interpolate_with(player.cam.global_transform, k)
	if film <= 0.0:
		player.cam.make_current()
		_crane.queue_free()


func cool_for() -> float:
	return 12.0 + 5.0 * heat


func kai(line: String, once := false) -> void:
	if once and _said.has(line):
		return
	_said[line] = true
	hud.kai(line)


func note(line: String, kind: String, under := "") -> void:
	hud.note(line, kind, under)
