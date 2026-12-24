class_name Side extends Node3D
## What there is to do between jobs: cars to sell to Dre, a list he is building, Jade's race, and Lex's stickers.

const PRICE := {"sedan": 120, "taxi": 170, "van": 240, "sports": 420, "police": 520}
const LIST: Array[String] = ["taxi", "van", "sports", "police"]
const STICKERS: Array[Vector3] = [Vector3(9.6, 18.4, -23.6), Vector3(-6.4, 1.2, 104.0), Vector3(94.0, 1.4, 5.6), Vector3(145.0, 1.3, -16.0), Vector3(-84.0, 1.2, 9.6), Vector3(40.0, 1.2, -30.0), Vector3(-38.0, 1.2, 31.0),
	Vector3(40.0, 1.2, 33.0), Vector3(-37.0, 1.2, -31.0), Vector3(-70.0, 1.2, 75.0), Vector3(66.0, 1.2, 75.0), Vector3(9.4, 1.3, 23.4),
	Vector3(-49.0, 2.5, -176.0), Vector3(-36.5, 1.9, -197.0), Vector3(41.0, 1.3, -189.0), Vector3(112.6, 1.3, -168.0)]
const GATES: Array[Vector3] = [Vector3(68, 0, 67.2), Vector3(81.2, 0, 44), Vector3(81.2, 0, 0), Vector3(81.2, 0, -46), Vector3(52, 0, -67.2), Vector3(0, 0, -67.2), Vector3(-56, 0, -67.2), Vector3(-81.2, 0, -44), Vector3(-81.2, 0, 0), Vector3(-81.2, 0, 46), Vector3(-52, 0, 67.2), Vector3(12, 0, 67.2)]
const START := Vector3(12, 0, 67.2)

var game: Game
var found := {}                    # which stickers
var listed := 0                    # how much of Dre's list is done
var best := 0.0
var wins := 0
var time := 0.0                    # on the clock, during a race
var gate := -1
var _stars: Array[MeshInstance3D] = []
var _rings: Array[MeshInstance3D] = []
var _open := false
var _all := {}                     # the same, for every city


func busy() -> bool:
	return gate >= 0 or game.heist.on or game.gigs.on != "" or game.street.on != ""


func keep() -> Dictionary:
	_all[City.now] = {"found": found, "best": best, "wins": wins}
	_all["listed"] = listed
	_all["heists"] = game.heist.done
	return _all


func restore(d: Dictionary) -> void:
	_all = {"westbrook": d.duplicate()} if d.has("found") else d      # from before there was a second city
	listed = int(d.get("listed", 0))
	game.heist.done = int(d.get("heists", 0))
	var here: Dictionary = _all.get(City.now, {})
	found = here.get("found", {})
	best = here.get("best", 0.0)
	wins = int(here.get("wins", 0))
	for i in _stars.size():
		_stars[i].visible = _open and not found.has(str(i))


func _ready() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 10:
		for v: Vector2 in [Vector2.ZERO, Vector2.from_angle(i * PI / 5.0 + PI / 2.0) * (0.26 if i % 2 == 0 else 0.11), Vector2.from_angle((i + 1) * PI / 5.0 + PI / 2.0) * (0.11 if i % 2 == 0 else 0.26)]:
			st.add_vertex(Vector3(v.x, v.y, 0.0))
	var star := st.commit()
	for i in City.at("stickers").size():
		var m := MeshInstance3D.new()
		m.mesh = star
		m.material_override = _glow(Color(1.0, 0.80, 0.22) if i % 2 else Color(0.78, 0.50, 1.0))
		m.position = City.at("stickers")[i]
		m.visible = false
		add_child(m)
		_stars.append(m)
		game.uses.append({"verb": "PEEL", "name": "Lex's sticker", "node": m, "near": 1.9, "secs": 0.3, "do": _peel.bind(i), "when": func() -> bool: return m.visible})
	var ring := TorusMesh.new()
	ring.inner_radius = 3.5
	ring.outer_radius = 3.8
	ring.ring_segments = 8
	for i in 2:
		var m := MeshInstance3D.new()
		m.mesh = ring
		m.material_override = _glow(Color(0.25, 0.95, 1.0) if i == 0 else Color(0.35, 0.25, 0.75))
		m.rotation.x = PI / 2.0
		m.rotation_order = EULER_ORDER_YXZ
		m.visible = false
		add_child(m)
		_rings.append(m)
	for away: String in City.ALL:
		if away == City.now:
			continue
		var cab := Node3D.new()
		cab.position = desk(away)
		add_child(cab)
		game.uses.append({"verb": "FLY", "name": "to %s" % City.ALL[away].name, "node": cab, "near": 1.7, "secs": 0.6, "do": game.fly.bind(away), "when": func() -> bool: return game.story.step > City.ALL[away].since and City.at("since") < game.story.step and not game.story.on and game.heat == 0 and game.player.thief.bag.is_empty()})
	game.uses.append({"verb": "SHOP", "name": "with Dre", "node": game.story.dre, "near": 2.4, "secs": 0.15, "do": func() -> void: game.menu.open("shop"), "when": func() -> bool: return not game.friends.around("dre") and _open and game.player.thief.bag.is_empty() and not game.story.on})


## Where to stand by the airport cabs for that city: they queue one behind the other.
static func desk(to: String) -> Vector3:
	var others: Array = City.ALL.keys().filter(func(k: String) -> bool: return k != City.now)
	return City.at("airport") + Vector3(3.4 * others.find(to), 0, 0)


static func _glow(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = c
	return m


## The city opens up once he has paid the rent.
func open() -> void:
	if _open:
		return
	_open = true
	for i in _stars.size():
		_stars[i].visible = not found.has(str(i))


func _peel(i: int) -> void:
	found[str(i)] = true
	_stars[i].visible = false
	Sound.play("sticker")
	game.note("Sticker %d / %d" % [found.size(), _stars.size()], "face", "Lex was here")
	if found.size() == _stars.size() / 2:
		game.money += 400
		game.talk("half", true, true)
	elif found.size() == _stars.size():
		game.own["long"] = true
		game.money += 1000
		game.talk("all", true, true)
		game.note("Lex's Lucky Star", "gold", "borrowed faces last nearly twice as long")
	Save.store(game)


## What he can do from the driver's seat here.
func offer(c: Car) -> Dictionary:
	if not _open or game.story.on or c.fit <= 0.0 or game.heat > 0:
		return {}
	var at := c.global_position
	if not busy() and at.distance_to(City.at("start")) < 7.0:
		return {"kind": "use", "verb": "RACE", "name": "Jade's lap", "worth": 0, "node": c, "secs": 0.3, "do": _race}
	if at.distance_to(City.at("kerb")) < 6.5 and c.tag == "":
		return {"kind": "use", "verb": "SELL", "name": Car.KINDS[c.kind].name + " to Dre", "worth": _price(c), "node": c, "secs": 0.7, "do": _sell.bind(c)}
	return {}


func wanted() -> String:
	return LIST[listed] if listed < LIST.size() else ""


func _price(c: Car) -> int:
	return int(PRICE[c.kind] * (0.35 + 0.65 * c.fit / 100.0) / 5.0) * 5 * (3 if c.kind == wanted() else 1)


func _sell(c: Car) -> void:
	var worth := _price(c)
	var on_list := c.kind == wanted()
	game.player.get_out()
	game.traffic.remove(c)
	game.money += worth
	Sound.play("cash")
	game.story.breathe()
	if on_list:
		listed += 1
		game.talk("wished", false, true)
		game.note("+$%d" % worth, "gold", "off the list. Next: a %s" % Car.KINDS[wanted()].name if wanted() else "that was the whole list")
	else:
		game.note("+$%d" % worth, "gold", "Dre never asks")
		if wanted():
			game.talk("wish", true)
	Save.store(game)


func par() -> float:
	return maxf(City.at("lap") - 3.0 * wins, City.at("lap") - 12.0)


func _race() -> void:
	gate = 0
	time = -3.0
	game.talk("race", true)
	game.hud.title("Jade's lap", "beat %d seconds" % par(), Color(0.80, 0.14, 0.17))
	_place()


func _place() -> void:
	for i in 2:
		var g := gate + i
		var gates: Array = City.at("gates")
		_rings[i].visible = g < gates.size()
		if g < gates.size():
			var before: Vector3 = gates[g - 1] if g > 0 else City.at("start")
			_rings[i].position = gates[g] + Vector3(0, 1.6, 0)
			_rings[i].rotation.y = atan2(gates[g].x - before.x, gates[g].z - before.z)
	game.hud.mark = City.at("gates")[gate]
	game.hud.tone_of_mark = Color(0.25, 0.95, 1.0)


func _end(won: bool, why := "") -> void:
	gate = -1
	for r in _rings:
		r.visible = false
	game.hud.mark = Vector3.INF
	game.hud.goal = ""
	if not won:
		if why == "":
			game.talk("beaten", false, true)
		game.note(why if why else "%.1f seconds" % time, "low", "Jade is laughing")
		return
	best = minf(best if best > 0.0 else 999.0, time)
	var prize := 500 if wins == 0 else 200
	wins += 1
	game.money += prize
	Sound.play("win")
	game.note("%.1f seconds" % time, "gold", "+$%d" % prize)
	game.story.breathe()
	game.talk("won", false, true)
	Save.store(game)


func _physics_process(dt: float) -> void:
	for m in _stars:
		m.rotation.y += dt * 1.8
	if gate < 0:
		return
	var p := game.player
	if p.car == null or p.car.fit <= 0.0 or game.out_of_play():
		_end(false, "You left the race")
		return
	var was := time
	time += dt
	if time < 0.0:                                                 # three, two, one
		p.car.velocity = Vector3.ZERO
		if ceilf(was) != ceilf(time) or was == -3.0:
			Sound.play("tick")
		game.hud.goal = "%d" % ceilf(-time)
		return
	if was < 0.0:
		Sound.play("horn", -8.0)
	game.hud.goal = "%.1f s   gate %d / %d   beat %d s" % [time, gate + 1, City.at("gates").size(), par()]
	var to: Vector3 = City.at("gates")[gate]
	if Vector2(p.global_position.x - to.x, p.global_position.z - to.z).length() < 6.5:
		gate += 1
		Sound.play("sticker", -6.0, 1.0 + 0.03 * gate)
		if gate >= City.at("gates").size():
			_end(time <= par())
		else:
			_place()
	elif time > par() + 20.0:
		_end(false)
