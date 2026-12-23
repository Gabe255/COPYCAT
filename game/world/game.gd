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

var player := Player.new()
var party := Party.new()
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
var hud := Hud.new()
var _watch := 0.0
var _out := 0.0                    # caught: the screen is dark and nobody moves
var _said := {}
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


func _officer(at: Vector2, n: int) -> void:
	var q := _person("people/officer", n % 3, COPS[n % 3])
	q.cop = true
	q.wallet = 0
	q.position = Vector3(at.x, 0.15, at.y)
	add_child(q)


func out_of_play() -> bool:
	return _out > 0.0 or film > 0.0


func is_hot(look: String) -> bool:
	return hot.has(look)


func _cops() -> Array[Person]:
	return people.filter(func(q: Person) -> bool: return q.cop)


## Is an officer who is after him looking at him right now?
func watched() -> bool:
	return _cops().any(func(q: Person) -> bool: return q.mood == Person.CHASE and q.sees(player))


func in_sight() -> void:
	cool = 0.0


## Somebody saw this face steal.
func accuse(look: String, at: Vector3) -> void:
	var fresh := not hot.has(look) or heat == 0
	hot[look] = 45.0
	cool = 0.0
	if _watch <= 0.0 or fresh:
		heat = mini(heat + 1, 3)
		_watch = 6.0
		Sound.play("whistle")
		if heat == 1:
			kai("made")
		elif heat == 3:
			kai("heat")
	var near := _cops()
	near.sort_custom(func(a: Person, b: Person) -> bool: return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
	for q in near.slice(0, heat + 1):
		q.look_into(at)
	if heat >= 2 and near.size() < 3 + heat - 1:                      # backup walks in from the far end of the street
		_officer(Vector2(-60.0 if at.x > 0.0 else 60.0, -7.0), near.size())
		people[-1].look_into(at)


func trouble_at(at: Vector3) -> void:                                  # no face to look for, just a place
	var near := _cops()
	near.sort_custom(func(a: Person, b: Person) -> bool: return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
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
	hud.busted(player.thief.worth())


func _free() -> void:                                                    # Kai talks him out of it; the bag stays behind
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
	while _cops().size() > 3:                                             # backup goes home
		var extra: Person = _cops()[-1]
		people.erase(extra)
		extra.queue_free()


func _physics_process(dt: float) -> void:
	_watch -= dt
	if _out > 0.0:
		_out -= dt
		if _out <= 0.0:
			_free()
		return
	if heat > 0:
		cool += dt * (1.0 if is_hot(player.thief.look()) else 2.2)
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
	Sound.mix(heat > 0, party.closeness(player.global_position), dt / Engine.time_scale)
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


## A burst of torn light where he changes.
func sparks(at: Vector3) -> void:
	var p := CPUParticles3D.new()
	p.one_shot = true
	p.explosiveness = 0.85
	p.amount = 46
	p.lifetime = 0.8
	p.mesh = QuadMesh.new()
	p.mesh.size = Vector2(0.05, 0.16)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	p.mesh.material = m
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(0.28, 0.85, 0.28)
	p.direction = Vector3.UP
	p.spread = 80.0
	p.gravity = Vector3(0, 0.6, 0)
	p.initial_velocity_min = 0.6
	p.initial_velocity_max = 2.4
	p.scale_amount_curve = Curve.new()
	p.scale_amount_curve.add_point(Vector2(0, 1))
	p.scale_amount_curve.add_point(Vector2(1, 0))
	p.color_initial_ramp = Gradient.new()
	p.color_initial_ramp.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	p.color_initial_ramp.set_color(0, Color(0.62, 0.25, 1.0))
	p.color_initial_ramp.set_color(1, Color(0.62, 0.25, 1.0))
	p.color_initial_ramp.add_point(0.5, Color(0.15, 0.9, 1.0))
	add_child(p)
	p.global_position = at + Vector3(0, 0.95, 0)
	p.emitting = true
	p.finished.connect(p.queue_free)
