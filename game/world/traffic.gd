class_name Traffic extends Node3D
## The roads and everyone on them. Nine crossings and twelve streets, more in Westbrook; traffic keeps right, police cut corners.

const ROADS := {0: [1, 3], 1: [0, 2, 4], 2: [1, 5], 3: [0, 4, 6], 4: [1, 3, 5, 7], 5: [2, 4, 8], 6: [3, 7], 7: [6, 4, 8], 8: [7, 5]}
const NORTH := {0: [1, 3, 9], 1: [0, 2, 4, 10], 2: [1, 5, 11], 9: [0, 10, 13], 10: [1, 9, 11], 11: [2, 10, 12, 14], 12: [11, 15], 13: [9, 14], 14: [13, 11, 15], 15: [12, 14]}      # Westbrook goes on past the tracks
const LANE := 2.2
const MOUTH := 9.0                 # how far from the middle of a crossing a turn starts
const CRUISE := 8.6
## along the kerb: where, which way it points (0 east, PI west, PI/2 north, -PI/2 south), what
const PARKED := [[-52.0, 4.0, 0.0, "sedan"], [-26.0, 4.0, 0.0, "van"], [34.0, 4.0, 0.0, "sedan"], [62.0, 4.0, 0.0, "sports"], [-38.0, -4.0, PI, "sedan"], [21.0, -4.0, PI, "taxi"], [50.0, -4.0, PI, "sedan"],
	[82.9, -40.0, PI / 2, "sedan"], [82.9, 32.0, PI / 2, "sports"], [-82.9, 26.0, -PI / 2, "sedan"], [-82.9, -36.0, -PI / 2, "van"], [30.0, 68.9, 0.0, "sedan"], [-34.0, 68.9, 0.0, "sports"], [58.0, 61.1, PI, "van"],
	[36.0, -27.4, 0.0, "van", 0.15], [-36.0, 30.0, PI / 2, "sedan", 0.15], [146.0, 11.0, PI / 2, "van", 0.15], [-60.0, 28.0, 0.0, "sedan", 0.15],
	[-52.0, -121.1, 0.0, "sedan"], [-24.0, -121.1, 0.0, "van"], [30.0, -121.1, 0.0, "sports"], [54.0, -128.9, PI, "taxi"], [-40.0, -128.9, PI, "sedan"], [-82.9, -98.0, -PI / 2, "sedan"], [-82.9, -172.0, -PI / 2, "van"],
	[82.9, -146.0, PI / 2, "sedan"], [82.9, -186.0, PI / 2, "sports"], [143.9, -150.0, PI / 2, "sedan"], [136.1, -184.0, -PI / 2, "van"], [104.0, -121.1, 0.0, "sedan"], [112.0, -217.9, PI, "sedan"], [-30.0, -210.1, 0.0, "sedan"], [36.0, -217.9, PI, "sports"], [109.6, -140.0, PI / 2, "van", 0.15]]

var game: Game
var cars: Array[Car] = []
var cross := PackedVector3Array(City.at("cross"))          # the crossings
var roads: Dictionary = ROADS.merged(NORTH, true) if cross.size() > 9 else ROADS      # which leads to which
var _hold := {}                    # crossing -> who is in it
var _way := AStar3D.new()
var _next_cop := 0.0
var chopper := Chopper.new()
var clock := 0.0                   # what the traffic lights go by
var _lamps: MultiMesh
var _shown := Vector2i(-1, -1)


func _ready() -> void:
	chopper.game = game
	add_child(chopper)
	for i in cross.size():
		_way.add_point(i, cross[i])
	for a: int in roads:
		for b: int in roads[a]:
			_way.connect_points(a, b)
	for p: Array in City.at("parked"):
		var c := make(p[3], Vector3(p[0], 0.0, p[1]), p[2])
		c.locked = cars.size() % 3 != 0                               # one in three people trust their neighbours
		c.global_position.y = p[4] if p.size() > 4 else 0.0
	if City.now == "westbrook":
		_signals()
	var n := 0
	for a: int in roads:
		for b: int in roads[a]:
			n += 1
			if n % (2 if cross.size() == 9 else 3) == 0:
				join(make(["sedan", "taxi", "sedan", "van", "sedan", "sports", "taxi"][n / 2 % 7], Vector3.ZERO, 0.0), a, b, 6.0 + (n * 13) % 30)


## The lights over the middle crossing. x is for the main street, y for the avenue: 0 go, 1 nearly, 2 stop.
func light() -> Vector2i:
	var t := fposmod(clock, 22.0)
	return Vector2i(0 if t < 8.0 else 1 if t < 10.0 else 2, 2 if t < 11.0 else 0 if t < 19.0 else 1 if t < 21.0 else 2)


## Working lenses in front of the painted ones.
func _signals() -> void:
	var disc := CylinderMesh.new()
	disc.top_radius = 0.125
	disc.bottom_radius = 0.125
	disc.height = 0.02
	disc.rings = 1
	disc.radial_segments = 14
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.vertex_color_use_as_albedo = true
	disc.material = glow
	_lamps = MultiMesh.new()
	_lamps.transform_format = MultiMesh.TRANSFORM_3D
	_lamps.use_colors = true
	_lamps.mesh = disc
	_lamps.instance_count = 24
	for i in 24:
		var x := 4.7 * (1.0 if i < 12 else -1.0)
		var z := 2.3 * (1.0 if i / 6 % 2 else -1.0)
		var face := 1.0 if i / 3 % 2 else -1.0
		_lamps.set_instance_transform(i, Transform3D(Basis(Vector3.BACK, PI / 2.0), Vector3(x + face * 0.195, 4.37 + 0.31 * (i % 3), z)))
	var m := MultiMeshInstance3D.new()
	m.multimesh = _lamps
	add_child(m)


func _blink(dt: float) -> void:
	clock += dt
	if _lamps and _shown != light():
		_shown = light()
		for i in 24:
			var on := i % 3 == _shown.x
			_lamps.set_instance_color(i, [Color(0.25, 1.0, 0.55), Color(1.0, 0.72, 0.15), Color(1.0, 0.18, 0.14)][i % 3] * (1.0 if on else 0.13))


func make(kind: String, at: Vector3, yaw: float) -> Car:
	var c := Car.new()
	c.game = game
	c.kind = kind
	c.coat = Car.COATS[cars.size() % Car.COATS.size()]
	c.position = at
	c.rotation.y = yaw
	add_child(c)
	cars.append(c)
	return c


func remove(c: Car) -> void:
	cars.erase(c)
	c.queue_free()


## Put a car into a lane, some metres after the crossing it came from.
func join(c: Car, a: int, b: int, on: float) -> void:
	c.leg = Vector2i(a, b)
	c.along = on
	c.next = _pick(a, b)
	c.turning = false
	c.mode = Car.TRAFFIC
	c.driver = "driver"
	c.pace = CRUISE * 0.6
	c.lamps(true)
	c.global_position = _lane(a, b, MOUTH + on)
	c.rotation.y = _yaw(cross[b] - cross[a])
	c.reset_physics_interpolation()


func _pick(a: int, b: int) -> int:
	var ways: Array = roads[b].filter(func(q: int) -> bool: return q != a)
	return ways.pick_random()


static func _yaw(d: Vector3) -> float:
	return atan2(-d.z, d.x)


func _lane(a: int, b: int, on: float) -> Vector3:
	var d := (cross[b] - cross[a]).normalized()
	return cross[a] + d * on + Vector3(-d.z, 0, d.x) * LANE


## How much open road is in front of this car.
func _open(c: Car, look: float) -> float:
	var f := c.fwd()
	var r := c.right()
	var best := look
	var spots: Array = []
	if game.player.car != c:
		spots.append([game.player.global_position, 0.5 if not game.player.car else 2.4])
	for o in cars:
		if o != c and o.global_position.distance_squared_to(c.global_position) < look * look * 1.6:
			spots.append([o.global_position, 2.4])
	for q in game.people:
		if absf(q.global_position.y - c.global_position.y) < 2.0 and q.global_position.distance_squared_to(c.global_position) < look * look:
			spots.append([q.global_position, 0.5])
	for s: Array in spots:
		var to: Vector3 = s[0] - c.global_position
		var ahead: float = to.dot(f) - 2.2 - s[1]
		if ahead > -1.0 and absf(to.dot(r)) < 1.0 + minf(s[1], 1.0) and ahead < best and absf(to.y) < 3.0:
			best = ahead
	return best


func keep_lane(c: Car, dt: float) -> void:
	var a := c.leg.x
	var b := c.leg.y
	var far := c.global_position.distance_to(game.player.global_position)
	if (c._tick + c.get_index()) % (3 if far < 60.0 else 10) == 0:
		c._clear = _open(c, 13.0)
	var long := cross[a].distance_to(cross[b]) - MOUTH * 2.0
	var want := CRUISE * (1.12 if c.kind == "taxi" else 1.0)
	if c.turning:
		want = 5.0
	else:
		var left := long - c.along
		want = minf(want, sqrt(25.0 + 2.0 * 5.0 * maxf(left, 0.0)))
		var owner: Variant = _hold.get(b)
		if b == 4 and _lamps and left > 0.4 and [light().x, light().y][0 if absf(cross[b].x - cross[a].x) > 1.0 else 1] == 2:
			want = minf(want, sqrt(10.0 * maxf(left - 1.0, 0.0)))
		if left < 7.0:
			if is_instance_valid(owner) and owner != c and (owner as Car).global_position.distance_to(cross[b]) < MOUTH + 2.0 and (owner as Car).mode == Car.TRAFFIC:
				want = minf(want, maxf(left - 0.5, 0.0) * 1.4)
			else:
				_hold[b] = c
	want = minf(want, maxf(c._clear - 1.6, 0.0) * 1.3)
	c.pace = move_toward(c.pace, want, (3.4 if want > c.pace else 11.0) * dt)
	if c.pace < 0.4 and c._clear < 3.0:
		c._stuck += dt
		if fposmod(c._stuck, 5.0) > 2.0 and fposmod(c._stuck, 5.0) < 2.0 + dt * 1.5:
			c.honk()
		if c._stuck > 14.0 and not c.on_screen() and far > 30.0:          # nobody is looking; try another street
			c._stuck = 0.0
			relocate(c)
			return
	else:
		c._stuck = 0.0
	c.along += c.pace * dt
	var at: Vector3
	var to: Vector3
	if not c.turning and c.along >= long:
		c.turning = true
		c.along -= long
	if c.turning:
		var p0 := _lane(a, b, MOUTH + long)
		var p2 := _lane(b, c.next, MOUTH)
		var d0 := (cross[b] - cross[a]).normalized()
		var d2 := (cross[c.next] - cross[b]).normalized()
		var p1 := (p0 + p2) * 0.5
		if absf(d0.dot(d2)) < 0.5:
			p1 = p0 + d0 * (p2 - p0).dot(d0)
		var size := (p0.distance_to(p1) + p1.distance_to(p2)) * 0.5 + p0.distance_to(p2) * 0.5
		var t := minf(c.along / size, 1.0)
		at = p0.lerp(p1, t).lerp(p1.lerp(p2, t), t)
		to = p0.lerp(p1, t).direction_to(p1.lerp(p2, t))
		if t >= 1.0:
			if _hold.get(b) == c:
				_hold.erase(b)
			c.leg = Vector2i(b, c.next)
			c.next = _pick(b, c.leg.y)
			c.turning = false
			c.along = 0.0
	else:
		at = _lane(a, b, MOUTH + c.along)
		to = cross[b] - cross[a]
	var yaw := _yaw(to)
	c.steer = clampf(-wrapf(yaw - c.rotation.y, -PI, PI) * 5.0, -1.0, 1.0)
	c._turned = lerpf(c._turned, c.steer, 0.2)
	c.rotation.y = yaw
	c.global_position = at


func relocate(c: Car) -> void:
	for i in 12:
		var a := randi() % cross.size()
		var b: int = roads[a].pick_random()
		var on := randf_range(2.0, 40.0)
		var at := _lane(a, b, MOUTH + on)
		var far := at.distance_to(game.player.global_position)
		if far > 55.0 and (far < 135.0 or i > 8) and not cars.any(func(o: Car) -> bool: return o != c and o.global_position.distance_to(at) < 9.0):
			join(c, a, b, on)
			return


## After a bump: steer back to the nearest lane, then carry on as if nothing happened.
func rejoin(c: Car, _dt: float) -> void:
	if c.on_screen() and c.global_position.distance_to(game.player.global_position) < 50.0:
		c._stuck += 1.0 / 60.0
		if c._stuck < 3.0:
			return
	var best := 999.0
	var pick := Vector3i(0, 1, 0)
	for a: int in roads:
		for b: int in roads[a]:
			var d := (cross[b] - cross[a]).normalized()
			var on := clampf((c.global_position - cross[a]).dot(d) - MOUTH, 0.0, cross[a].distance_to(cross[b]) - MOUTH * 2.0)
			var off := _lane(a, b, MOUTH + on).distance_to(c.global_position) + (3.0 if d.dot(c.fwd()) < 0.3 else 0.0)
			if off < best:
				best = off
				pick = Vector3i(a, b, int(on))
	c._stuck = 0.0
	if best < 1.2 or not c.on_screen():
		var fit := c.fit
		join(c, pick.x, pick.y, pick.z)
		c.fit = fit
		c.pace = 0.0
	else:                                                              # drive there
		c.mode = Car.LOOSE
		_aim(c, _lane(pick.x, pick.y, MOUTH + pick.z + 7.0), 5.0)
		c._roll(1.0 / 60.0)


func _aim(c: Car, at: Vector3, top: float) -> void:
	var off := wrapf(_yaw(at - c.global_position) - c.rotation.y, -PI, PI)
	c.brake = false
	if c._back > 0.0:
		c._back -= 1.0 / 60.0
		c.gas = -1.0
		c.steer = clampf(off * 2.0, -1.0, 1.0)
		return
	c.steer = clampf(-off * 1.9, -1.0, 1.0)
	var go := c.speed()
	var cap := top * clampf(1.15 - absf(off) * 0.8, 0.22, 1.0)
	c.gas = 1.0 if go < cap else -0.7 if go > cap + 4.0 else 0.0
	c.brake = absf(off) > 1.0 and go > 9.0
	c._stuck = c._stuck + 1.0 / 60.0 if absf(go) < 0.8 and c.gas > 0.0 else 0.0
	if c._stuck > 1.1:
		c._stuck = 0.0
		c._back = 1.2


## A patrol car on his tail: round the streets while he is far, straight at him when he is close.
func pursue(c: Car, _dt: float) -> void:
	var p := game.player
	var to: Vector3 = game.last_known
	var far := c.global_position.distance_to(to)
	c.siren = game.heat > 0
	if game.heat == 0:
		var home := 4 if c.global_position.x < 40.0 else 5
		_aim(c, cross[home], 9.0)
		if not c.on_screen() and c.global_position.distance_to(p.global_position) > 45.0:
			remove(c)
		return
	if not p.car and far < 13.0:                                      # he is on foot: stop, get out, chase
		c.gas = -1.0 if c.speed() > 0.5 else 0.0
		c.steer = 0.0
		c.brake = true
		if c.speed() < 1.0 and c.driver:
			c.driver = ""
			game.get_out(c)
			c.mode = Car.LOOSE
		return
	var at := to
	if far > 26.0 or _wall(c.global_position, to):
		var way := _way.get_id_path(_way.get_closest_point(c.global_position), _way.get_closest_point(to))
		if way.size() > 1 and c.global_position.distance_to(cross[way[1]]) < cross[way[0]].distance_to(cross[way[1]]) + 4.0:
			way.remove_at(0)
		if way.size() > 0:
			at = cross[way[0]]
			if c.global_position.distance_to(at) < 9.0:
				at = cross[way[1]] if way.size() > 1 else to
	elif p.car:
		at = to + p.car.velocity * clampf(far / 26.0, 0.0, 0.7)            # where he is about to be
	_aim(c, at, 24.0 if p.car else 17.0)


func _wall(a: Vector3, b: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(a + Vector3(0, 1.0, 0), b + Vector3(0, 1.0, 0), 1)
	return not get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


## Has a patrol car got him in front of it?
func eyes() -> bool:
	return chopper.sees() or patrol_cars().any(func(c: Car) -> bool: return c.driver != "" and c.global_position.distance_to(game.player.global_position) < 44.0 and not _wall(c.global_position, game.player.global_position))


func siren_near(at: Vector3) -> float:
	var best := 999.0
	for c in cars:
		if c.siren and c.driver:                                      # parked with the lights going, the noise is off
			best = minf(best, c.global_position.distance_to(at))
	return best


func patrol_cars() -> Array[Car]:
	return cars.filter(func(c: Car) -> bool: return c.mode == Car.POLICE)


func _physics_process(dt: float) -> void:
	_blink(dt)
	_next_cop -= dt
	if game.heat > 0 and Engine.get_physics_frames() % 10 == 0 and game.known() and eyes():
		game.in_sight()
	var want: int = [0, 0, 1, 2, 3, 4][game.heat]
	if _next_cop <= 0.0 and patrol_cars().size() < want:               # they come from out of sight, never out of thin air
		_next_cop = 5.0
		var best := -1
		var far := 999.0
		for i in cross.size():
			var d := cross[i].distance_to(game.player.global_position)
			if d > 48.0 and d < far and not game.player.cam.is_position_in_frustum(cross[i] + Vector3(0, 1, 0)):
				best = i
				far = d
		if best >= 0 and not cars.any(func(o: Car) -> bool: return o.global_position.distance_to(cross[best]) < 7.0):
			var c := make("police", cross[best], _yaw(game.player.global_position - cross[best]))
			c.driver = "officer"
			c.mode = Car.POLICE
			c.lamps(true)
			c.siren = true
	if game.heat == 0:                                                # nobody left to chase: lights off, sirens off
		for c in patrol_cars() + cars.filter(func(o: Car) -> bool: return o.siren):
			c.siren = false
	if Engine.get_physics_frames() % 60 == 0:                         # wrecks and leftovers get towed when nobody is looking
		for c in cars.duplicate():
			var gone: bool = c.global_position.distance_to(game.player.global_position) > 60.0 and not c.on_screen()
			if gone and c.kind == "police" and c.mode in [Car.PARKED, Car.LOOSE] and c.tag == "":
				remove(c)
			elif gone and c.fit <= 0.0 and c.tag == "" and c != game.player.car:
				remove(c)
			elif gone and c.mode == Car.TRAFFIC and c.global_position.distance_to(game.player.global_position) > 160.0:      # drive where he is, not where he was
				relocate(c)
