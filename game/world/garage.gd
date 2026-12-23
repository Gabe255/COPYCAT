class_name Garage extends Node3D
## A car of his own: papers from Dre, any colour he likes, and somebody to bring it wherever he is standing.

const TINTS := ["Harbor blue", "Cherry", "Sand", "Midnight", "Copper", "Bottle green", "Grape", "Silver"]
const COAT := 60                   # a respray
const TOW := 150                   # and when he has killed it

var game: Game
var car: Car                       # it, if it is out there somewhere
var _due := -1.0


## What there is to know about it, or nothing if he has none.
func mine() -> Dictionary:
	return game.life.vehicles.get("own", {})


func _alive() -> bool:
	return is_instance_valid(car) and not car.is_queued_for_deletion()


## What stands outside Dre's that could be his.
func outside() -> Car:
	for c in game.traffic.cars:
		if c.tag == "" and c.fit > 0.0 and c.kind != "police" and c.driver == "" and c.global_position.distance_to(City.at("kerb")) < 9.0:
			return c
	return null


func price(c: Car) -> int:
	return int(Side.PRICE[c.kind]) * 2


func keep(c: Car) -> void:
	game.money -= price(c)
	if _alive():
		car.tag = ""
		car.fine = Callable()
	game.life.vehicles.erase("own")
	game.life.register_vehicle("own", c.kind, City.now)
	game.life.customize_vehicle("own", "paint", str(Car.COATS.find(c.coat)))
	_own(c)
	Save.store(game)


func paint(n: int) -> void:
	if game.friends.met("dre") == 0:
		game.money -= COAT
	game.life.customize_vehicle("own", "paint", str(n))
	if _alive():
		car.coat = Car.COATS[n]
		Motor.paint(car._body, "coat", car.coat)
	Save.store(game)


func fee() -> int:
	return TOW if _alive() and car.fit <= 0.0 else 0 if game.friends.met("jade") > 0 else 20


## A few seconds on the phone, and it is round the corner.
func bring() -> void:
	game.money -= fee()
	_due = 5.0
	game.note("On its way", "face", "give it a minute")


func _own(c: Car) -> void:
	car = c
	c.tag = "own"
	c.hot = 0.0
	c.driver = ""
	c.fine = func() -> bool: return true


func _process(dt: float) -> void:
	if _due < 0.0 or game.out_of_play() or game.doors.now:
		return
	_due -= dt
	if _due < 0.0:
		park(game.player.global_position)
		game.talk("car_dre" if game.life.vehicles.own.get("towed", false) else "car_jade", true)
		game.hud.mark = car.global_position + Vector3(0, 0.4, 0)
		game.hud.tone_of_mark = Hud.CYAN


## At the nearest bit of kerb where nobody sees it arrive.
func park(near: Vector3) -> void:
	if _alive():
		if car == game.player.car:
			return
		game.life.vehicles.own["towed"] = car.fit <= 0.0
		game.traffic.remove(car)
	var spot := _kerb(near)
	var c := game.traffic.make(mine().model, spot[0], spot[1])
	c.coat = Car.COATS[clampi(int(mine().paint), 0, Car.COATS.size() - 1)]
	Motor.paint(c._body, "coat", c.coat)
	_own(c)


func _kerb(near: Vector3) -> Array:
	var t := game.traffic
	var eye := get_viewport().get_camera_3d()
	var best := [City.at("kerb"), 0.0]
	var far := INF
	for a: int in Traffic.ROADS:
		for b: int in Traffic.ROADS[a]:
			var d := (t.cross[b] - t.cross[a]).normalized()
			var on := 15.0
			while on < t.cross[a].distance_to(t.cross[b]) - 15.0:
				var p := t.cross[a] + d * on + Vector3(-d.z, 0, d.x) * 4.0
				on += 3.0
				var off := p.distance_to(near) + (60.0 if eye and eye.is_position_in_frustum(p + Vector3.UP) and p.distance_to(near) < 60.0 else 0.0)
				if off < far and p.distance_to(near) > 7.0 and t.cars.all(func(c: Car) -> bool: return c.global_position.distance_to(p) > 6.5):
					far = off
					best = [p, Traffic._yaw(d)]
	return best
