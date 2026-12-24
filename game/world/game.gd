class_name Game extends Node3D
## A night in Westbrook: who is out, what there is to take, and how badly the police want whom.
## The police look for a face, not for Miles. Change it where nobody can see and they are chasing a man who no longer exists.

const LivingCity := preload("res://research/living_city_state.gd")
const GUYS := ["Marcus", "Theo", "Big Lou", "Andre", "Sal", "Petey", "Dez", "Winston", "Rico", "Omar", "Jules", "Hank"]
const LADIES := ["Nina", "Rosa", "Dee", "Imani", "Trish", "Coral", "Kiki", "June", "Maya", "Tasha", "Vic", "Priya"]
const COPS := ["Officer Pruitt", "Officer Dale", "Officer Okafor"]
## name in loot.glb, what it is called, worth, seconds to lift, where (x, height, z), which way it faces, where its keeper stands
const LOOT := [
	["shoes", "Star 72s", 140, 1.1, Vector3(31.0, 0.15, -8.1), PI, Vector3(33.0, 0.15, -8.2)], ["token", "Jackpot Token", 220, 1.6, Vector3(42.0, 0.15, -8.1), PI, Vector3(44.2, 0.15, -8.2)],
	["records", "Gold Record", 110, 1.0, Vector3(-17.5, 0.15, 8.1), 0.0, Vector3(-19.7, 0.15, 8.2)], ["tips", "Tip Jar", 45, 0.6, Vector3(-16.0, 0.15, -8.2), PI, Vector3(-18.0, 0.15, -8.2)],
	["boombox", "Boombox", 95, 1.0, Vector3(43.5, 0.15, 21.6), PI, Vector3(41.0, 0.15, 21.4)], ["chain", "DJ's Gold Chain", 80, 0.9, Vector3(15.5, 17.4, -20.2), PI, Vector3(18.0, 17.4, -20.4)],
	["tips", "Market Tip Jar", 60, 0.7, Vector3(26.9, 1.0, -148.2), PI / 2, Vector3(30.4, 0.15, -150.2)], ["records", "Lost Pressing", 150, 1.0, Vector3(20.6, 0.15, -132.8), PI, Vector3(22.8, 0.15, -133.0)], ["boombox", "Court Boombox", 120, 1.0, Vector3(28.6, 0.15, -224.8), 0.0, Vector3(26.4, 0.15, -225.4)]]
const DROP := Vector3(23.3, 0.58, 16.6)

static var intro := true           # tests skip the opening shots
var title := false                 # the first screen: the party goes on without him
var scene := false                 # a story moment has the camera
var own := {}                      # what he has bought
static var alive := true           # tests keep everybody where they were put

signal flew                        # landed somewhere else, when a test is running the show

var player := Player.new()
var party := Party.new()
var traffic := Traffic.new()
var rides := Rides.new()
var film := 1.0                    # above zero until the opening is over; nobody plays before that
var _crane := Camera3D.new()
var _deck: Array = []              # everyone who might be out tonight, shuffled
var _dealt := 0
var people: Array[Person] = []
var loot: Array[Dictionary] = []
var drop: Node3D
var money := 0
var heat := 0
var hot := {}                      # look -> seconds the police keep looking for it
var cool := 0.0                    # seconds since an officer last had him in sight
var last_known := Vector3.ZERO     # where the police last saw him, wherever he really is
var pickups: Array[Dictionary] = []
var hud := Hud.new()
var shadows := Shadows.new()
var doors := Doors.new()
var heist := Heist.new()
var banter := Banter.new()
var life := LivingCity.new()              # the clock, the weather, who remembers him, what is in the garage
var day := Day.new()
var friends := Friends.new()
var garage := Garage.new()
var house: House = {"westbrook": Lantern, "miami": Mirage, "losangeles": Halfmoon}[City.now].new()
var story := Story.new()
var side := Side.new()
var gigs := Gigs.new()
var street := Street.new()
var menu := Menu.new()
var uses: Array[Dictionary] = []   # things his hands can do besides stealing: {verb, name, node, near, secs, do, when}
var _watch := 0.0
var _out := 0.0                    # caught: the screen is dark and nobody moves
var _said := {}
var _more := 0.0
var picks := Picks.new()
var _hush := 0.0
var _stuck := 0.0
var _loot_scene: Node3D = load("res://assets/loot/loot.glb").instantiate()


func _ready() -> void:
	Save.load_prefs()
	life.absolute_minute = 22 * 60
	add_child(load(City.at("scene")).instantiate())
	var map := get_world_3d().navigation_map
	NavigationServer3D.map_set_cell_size(map, 0.15)
	NavigationServer3D.map_set_cell_height(map, 0.1)
	var ways := NavigationRegion3D.new()
	ways.navigation_mesh = load(City.file("nav.res"))
	add_child(ways)
	Sound.ready(self)
	Fx.ready(self)
	player.position = Vector3(15.5, 17.5, -11.6) if City.now == "westbrook" else City.at("home")
	player.game = self
	add_child(player)
	player.add_child(StreetLight.new())
	player.body.rotation.y = PI
	for l: Array in City.at("loot"):
		loot.append(_put(l))
	drop = _piece("duffel_item")
	drop.position = City.at("drop")
	drop.rotation.y = 0.5
	_people()
	traffic.game = self
	add_child(traffic)
	rides.game = self
	add_child(rides)
	party.game = self
	add_child(party)
	house.game = self
	add_child(house)
	shadows.game = self
	add_child(shadows)
	picks.game = self
	add_child(picks)
	story.game = self
	add_child(story)
	side.game = self
	add_child(side)
	doors.game = self
	add_child(doors)
	gigs.game = self
	add_child(gigs)
	street.game = self
	add_child(street)
	heist.game = self
	add_child(heist)
	banter.game = self
	add_child(banter)
	day.game = self
	add_child(day)
	garage.game = self
	add_child(garage)
	friends.game = self
	add_child(friends)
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
	menu.game = self
	layer.add_child(menu)
	get_window().size_changed.connect(_fit)
	Smooth.reset()
	_fit()
	if City.landed:
		start(false)
		if City.bags:                                                 # straight off the plane, in the middle of a story
			player.thief.faces.assign(City.bags.faces)
			City.bags = {}
	elif intro:
		title = true
		menu.open("title")


## From the first screen into the night: the opening film for a new one, straight to Dre's for the old one.
func start(fresh: bool) -> void:
	title = false
	if fresh:
		player.gun.give("pistol", 6)
		await story.opening()
		film = 0.0
		_crane.queue_free()
		story.begin(0)
		return
	var there := Save.city()
	if there != City.now and not City.landed:                                             # he was somewhere else when he stopped
		City.go(there)
		City.landed = true
		get_tree().reload_current_scene.call_deferred()
		return
	City.landed = false
	film = 0.0
	_crane.queue_free()
	player.global_position = City.at("home")
	player.reset_physics_interpolation()
	player.face(0.0)
	player.cam.make_current()
	Save.fetch(self)


## Bags packed, faces kept, and the whole crew in the cheap seats.
func fly(to: String) -> void:
	scene = true
	player.thief.become(0, true)
	hud.flight = 0.0
	hud.bound = to
	Sound.play("clear")
	Save.store(self, to)
	await get_tree().create_timer(4.4).timeout
	City.bags = {"faces": player.thief.faces.duplicate(true)}
	City.go(to)
	City.landed = true
	if get_tree().current_scene == self:
		get_tree().reload_current_scene()
	else:                                                             # a test is holding the ticket
		flew.emit()


var _second := 0.0


func _fit() -> void:          # very sharp screens draw the 3D a little smaller to stay smooth
	get_viewport().scaling_3d_scale = clampf(1700.0 / get_window().size.x, 0.5, 1.0) * (Smooth.share if Save.prefs.smooth else 1.0)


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


func put(l: Array) -> void:
	loot.append(_put(l))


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
	var sorts: Array = City.at("deck")
	var order := sorts.map(func(d: Array) -> Array: return range(d[1].size()))
	for o: Array in order:
		o.shuffle()
	for i in sorts[0][1].size():
		for k in 2:
			_deck.append([sorts[k][0], order[k][i], sorts[k][1][order[k][i]]])
	for i in 9 + City.at("loot").size():                                                    # nobody on the street shares a face; the party up top repeats some
		var keeper: Array = City.at("loot")[i] if i < City.at("loot").size() else []
		var q := stranger()
		if keeper:
			q.post = keeper[6]
			q.facing = keeper[5]
			q.position = q.post
		else:
			var s: Vector2 = City.at("spots")[(i * 5 + 1) % City.at("spots").size()]
			q.position = Vector3(s.x, 0.15, s.y)
		add_child(q)
	for i in 3:
		_officer(City.at("spots")[[7, 11, 18][i]], i)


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


## What the big button means right now, instead of whatever is in reach.
func ask() -> String:
	return "CLICK" if picks.pins else {"hoops": "SHOOT", "cups": "PICK"}.get(street.on, "") if street.still else doors.now.ask if doors.now else ""


func out_of_play() -> bool:
	return _out > 0.0 or film > 0.0 or title or scene or doors.moving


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
	return people.any(func(q: Person) -> bool: return (q.mood == Person.CHASE or q.role and house.room(player.global_position)) and q.sees(player)) or heat > 0 and traffic.eyes()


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
			talk("made")
		elif was < 3 and heat >= 3:
			talk("heat")
	var near := _awake()
	near.sort_custom(func(a: Person, b: Person) -> bool: return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
	for q in near.slice(0, heat + 1):
		q.look_into(at)
	for q in people:
		if q.guard and q.down <= 0.0 and q.home.distance_to(at) < q.leash:
			q.look_into(at)
	house.trouble(at)


func _awake() -> Array[Person]:
	return _cops().filter(func(q: Person) -> bool: return q.down <= 0.0)


## Did anybody see that?
func witness(reach := 14.0) -> bool:
	return people.any(func(q: Person) -> bool: return not q.crew and q.global_position.distance_to(player.global_position) < reach + 6.0 and q.sees(player, reach))


## A shot. Everybody who heard it does something about it.
func bang(at: Vector3, loud: bool) -> void:
	var seen := witness(26.0 if loud else 12.0)
	if doors.now and loud:
		doors.now.bang()
	if loud:
		var ran := 0
		for q in people:
			var far := q.global_position.distance_to(at)
			if q.down > 0.0 or q.crew:
				continue
			if q.law():
				if far < 70.0 and (q.cop or q.home.distance_to(at) < q.leash) and q.mood != Person.CHASE:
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
	var seen: bool = (c.driver != "" or witness()) and not (c.fine.is_valid() and c.fine.call())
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


func drop_rounds(at: Vector3, kind := "pistol") -> void:
	var m := Motor.piece("crate" if kind == "pistol" or player.gun.spare.has(kind) else kind)
	m.scale = Vector3.ONE * (0.32 if kind == "pistol" or player.gun.spare.has(kind) else 1.25)
	add_child(m)
	m.global_position = at + Vector3(0, 0.02 if m.scale.x < 1.0 else 0.35, 0)
	Motor.light(m, at)
	Motor.paint(m, "want", 1.0)
	pickups.append({"node": m, "kind": kind, "rounds": randi_range(4, 9) * (3 if kind == "smg" else 1), "left": 60.0})


func trouble_at(at: Vector3) -> void:                                  # no face to look for, just a place
	var near := _awake()
	near.sort_custom(func(a: Person, b: Person) -> bool: return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
	if near:
		near[0].look_into(at)


func changed_face(old: String, seen: bool, first: bool) -> void:
	if scene:                                                         # the story changed it for him
		return
	hud.became(player.thief.faces[player.thief.now], first)
	if seen and heat == 0:
		accuse(player.thief.look(), player.global_position)
		return
	if heat == 0:
		if player.thief.now > 0:
			talk("first", true)
		return
	if seen:
		hot[player.thief.look()] = 45.0
		for q in people:
			if q.mood == Person.CHASE:
				q.say(["His FACE just changed!", "What the... that's still him!"].pick_random(), 3.0)
				break
		talk("watched")
	elif old != player.thief.look() and not hot.has(player.thief.look()):
		for q in people:
			if not (q.sharp and q.sees(player)):
				q.baffled()
		talk("lost")


func take(l: Dictionary) -> void:
	l.there = false
	l.back = l.get("again", 100.0)
	l.node.visible = false
	if l.has("then"):
		l.then.call()
	else:
		talk("bag", true)


func cash_in(worth: int) -> void:
	money += worth
	note("$%d" % worth, "gold", "on the table")
	Sound.play("cash")
	if story.step == 1 and money < 500:
		talk("more")
	Save.store(self)


func caught(by: Person) -> void:
	if _out > 0.0:
		return
	_out = 2.6
	story.fell = true
	by.say("Got you!", 2.0)
	Sound.play("caught")
	hud.busted(player.thief.worth(), "CAUGHT")


func knocked_out() -> void:
	if _out > 0.0:
		return
	_out = 3.6
	story.fell = true
	Sound.play("caught")
	hud.busted(player.thief.worth(), "LIGHTS OUT")


## The way through a door takes about a second. If it never ends, give him the controls back and write it down.
func _unstick(dt: float) -> void:
	_stuck = _stuck + dt if doors.moving else 0.0
	if _stuck > 10.0:
		_stuck = 0.0
		doors.moving = false
		doors._veil(0.0)
		player.touch._count_anomaly("stuck_state")


func _free() -> void:                                                    # Kai talks him out of it; the bag stays behind
	if player.car:
		player.get_out()
	doors.close()
	shadows.forget()
	player.health = 100.0
	player.body.down = false
	player.thief.reset()
	player.global_position = City.at("home")
	player.velocity = Vector3.ZERO
	player.reset_physics_interpolation()
	player.face(0.0)
	hot.clear()
	_calm()
	_clear_law()
	talk("freed")


## Kai sees to it that nobody in uniform is standing outside when he gets back.
func _clear_law() -> void:
	for q in people.duplicate():
		if q.temp:
			people.erase(q)
			q.queue_free()
		elif q.cop and q.global_position.distance_to(player.global_position) < 80.0:
			var far: Array = Array(City.at("spots")).filter(func(s: Vector2) -> bool: return Vector3(s.x, 0.15, s.y).distance_to(player.global_position) > 80.0)
			if far:
				var s: Vector2 = far.pick_random()
				q.global_position = Vector3(s.x, 0.15, s.y)
				q.reset_physics_interpolation()
				q.stand_down()
	for c in traffic.cars.duplicate():
		if c.kind == "police" and c.tag == "" and c != player.car and c.mode != Car.TRAFFIC:
			traffic.remove(c)


func _calm() -> void:
	heat = 0
	for q in people:
		if q.law():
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
		if q.post == Vector3.INF and not q.temp and not q.crew and q.round.is_empty() and q.mood == Person.CALM and q.down <= 0.0 and q.global_position.distance_to(me) > 78.0 and not q._seen_by_camera.is_on_screen():
			var at := _nook(me, 32.0, 74.0)
			if at != Vector3.INF:
				q.global_position = at
				q.reset_physics_interpolation()
				q.stand_down()
			return


## Somewhere on the pavement this far from a place, out of his sight.
func _nook(from: Vector3, least: float, most: float) -> Vector3:
	for i in maxi(14, City.at("spots").size() / 5):
		var s: Vector2 = City.at("spots").pick_random()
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
			var fresh: bool = p.kind != "pistol" and not player.gun.spare.has(p.kind)
			player.gun.give(p.kind, p.rounds)
			note(Gun.KINDS[p.kind].name if fresh else "+%d rounds" % p.rounds, "gold" if fresh else "low", "finders keepers" if fresh else "")
			Sound.play("reload", -8.0)
			p.left = 0.0
		if p.left <= 0.0:
			p.node.queue_free()
			pickups.erase(p)
	_unstick(dt)
	if _out > 0.0:
		_out -= dt
		if _out <= 0.0:
			_free()
		return
	_backup(dt)
	if heat > 0:
		cool += dt * (1.0 if known() else 2.2) * (1.0 if searched() else 1.6)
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


func _process(dt: float) -> void:
	Sound.mix(heat > 0, party.closeness(player.global_position), player.car, traffic.siren_near(player.cam.global_position) if heat > 0 and not scene else 999.0, rides.train_near(player.cam.global_position), dt / Engine.time_scale)
	Fx.pour(dt, player.cam.global_position)
	_second += dt / Engine.time_scale
	if _second >= 1.0:
		_second = 0.0
		if Save.prefs.smooth and Smooth.second(Engine.get_frames_per_second()):
			_fit()
	if film <= 0.0:
		return
	if title:                                                             # round the roof, slowly
		var a := Time.get_ticks_msec() * 0.00007 + 0.9
		_crane.global_position = Vector3(17.0 + sin(a) * 25.0, 25.5, -17.0 + cos(a) * 25.0)
		_crane.look_at(Vector3(17.0, 17.0, -17.0) + _crane.global_basis.x * -7.0)
		return


func cool_for() -> float:
	return 12.0 + 5.0 * heat


## How far out they are looking for him, round where he was last seen. It widens while they find nothing.
func ring() -> float:
	return lerpf(14.0, 24.0 + 5.0 * heat, clampf(cool / cool_for(), 0.0, 1.0))


func searched() -> bool:
	return player.global_position.distance_to(last_known) < ring()


## Chatter gives way to whatever is happening; a story line waits its turn and is always heard.
func talk(line: String, once := false, story := false) -> void:
	if once and _said.has(line):
		return
	_said[line] = true
	hud.talk(line, story)


func note(line: String, kind: String, under := "") -> void:
	hud.note(line, kind, under)
