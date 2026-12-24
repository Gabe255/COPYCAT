class_name Car extends CharacterBody3D
## Anything on four wheels. Parked at the kerb, keeping to its lane, chasing him with the siren on, or his.

enum { PARKED, TRAFFIC, MINE, POLICE, LOOSE }
const KINDS := {
	"sedan": {"name": "Palomar", "axles": [-1.28, 1.34], "top": 25.0, "pull": 9.0, "grip": 7.5, "half": Vector2(2.12, 0.90), "tall": 1.42, "seams": Vector4(0.66, -0.36, 0.98, -1.42)},
	"sports": {"name": "Vesper GT", "axles": [-1.26, 1.32], "top": 34.0, "pull": 14.0, "grip": 9.5, "half": Vector2(2.10, 0.92), "tall": 1.18, "seams": Vector4(0.62, -0.62, 0.92, -1.42)},
	"van": {"name": "Bixby Van", "axles": [-1.38, 1.40], "top": 21.0, "pull": 6.5, "grip": 6.5, "half": Vector2(2.22, 0.94), "tall": 1.92, "seams": Vector4(1.10, 0.02, 1.48, 9.0)},
	"taxi": {"name": "City Cab", "axles": [-1.28, 1.34], "top": 26.0, "pull": 9.5, "grip": 7.5, "half": Vector2(2.12, 0.90), "tall": 1.42, "seams": Vector4(0.66, -0.36, 0.98, -1.42)},
	"police": {"name": "Cruiser", "axles": [-1.28, 1.34], "top": 30.0, "pull": 12.5, "grip": 8.5, "half": Vector2(2.12, 0.90), "tall": 1.42, "seams": Vector4(0.66, -0.36, 0.98, -1.42)}}
const COATS: Array[Color] = [Color(0.06, 0.22, 0.30), Color(0.42, 0.05, 0.07), Color(0.55, 0.52, 0.48), Color(0.05, 0.05, 0.07), Color(0.62, 0.30, 0.06), Color(0.12, 0.24, 0.12), Color(0.16, 0.10, 0.34), Color(0.60, 0.58, 0.62)]

var game: Game
var kind := "sedan"
var coat := COATS[0]
var mode := PARKED
var fit := 100.0                   # 0 and it is not going anywhere again
var hot := 0.0                     # reported stolen: police know this car whoever is in it
var tag := ""                      # the one a job is about
var fine := Callable()             # true when he is allowed to take it
var driver := ""                   # who gets out and shouts when he takes it
var siren := false
var locked := false                # a slim jim, or a fist
var alarm := 0.0
var gas := 0.0
var steer := 0.0
var brake := false                 # handbrake
var slip := 0.0                    # how sideways it is going, 0..1
var _of: Dictionary
var _shell := Node3D.new()
var _body: MeshInstance3D
var _wheels: Array[MeshInstance3D] = []
var _turned := 0.0
var _spin := 0.0
var _lean := Vector2.ZERO
var _was := Vector3.ZERO
var _tick := randi() % 60
var _pop := 0.0                    # suspension bounce
var _ground := 0.0
var _slope := 0.0
var _smoke: CPUParticles3D
var _shadow := StreetLight.blob(true)
var _seen := VisibleOnScreenNotifier3D.new()
# keeping to a lane
var leg := Vector2i(-1, -1)        # the two crossings it is between
var next := -1
var along := 0.0
var turning := false
var pace := 0.0
var _stuck := 0.0
var _honk := 0.0
var _back := 0.0
var _clear := 99.0
var _dent := 0.0
var _hardest := 0.0


func _ready() -> void:
	_of = KINDS[kind]
	collision_layer = 8
	collision_mask = 9
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	wall_min_slide_angle = 0.0
	var box := CollisionShape3D.new()
	box.shape = BoxShape3D.new()
	box.shape.size = Vector3(_of.half.x * 2.0, _of.tall - 0.34, _of.half.y * 2.0)
	box.position.y = 0.34 + box.shape.size.y * 0.5
	add_child(box)
	add_child(_shell)
	_body = Motor.piece(kind, coat)
	Motor.paint(_body, "seams", _of.seams)
	if kind in ["police", "taxi"]:
		Motor.paint(_body, "decal", load("res://assets/motors/%s_doors.png" % kind))
	_shell.add_child(_body)
	for x: float in _of.axles:
		for s: float in [-1.0, 1.0]:
			var w := Motor.piece("tyre")
			w.position = Vector3(x, 0.35, (_of.half.y - 0.10) * s)
			_shell.add_child(w)
			_wheels.append(w)
	_shadow.position.y = 0.035
	add_child(_shadow)
	for m: GeometryInstance3D in _wheels:
		m.visibility_range_end = 90.0
	_shadow.visibility_range_end = 60.0
	_body.visibility_range_end = 150.0
	_seen.aabb = AABB(Vector3(-2.3, 0, -1.1), Vector3(4.6, 2, 2.2))
	add_child(_seen)
	light()
	lamps(mode != PARKED)


func on_screen() -> bool:
	return _seen.is_on_screen()


func fwd() -> Vector3:
	return Vector3(cos(rotation.y), 0.0, -sin(rotation.y))


func right() -> Vector3:
	return Vector3(sin(rotation.y), 0.0, cos(rotation.y))


func speed() -> float:
	return pace if mode == TRAFFIC else velocity.dot(fwd())


func light() -> void:
	var l := StreetLight.lamp_at(global_position + Vector3(0, 1.0, 0))
	for m: MeshInstance3D in [_body] + _wheels:
		Motor.paint(m, "lamp_dir", l[0])
		Motor.paint(m, "lamp_col", l[1])


func lamps(on: bool) -> void:
	Motor.paint(_body, "lights", 1.0 if on else 0.0)


func door(side := 1.0) -> Vector3:
	return global_position - right() * (_of.half.y + 0.62) * side + fwd() * 0.15


## The other way in. The whole street knows about it for a while.
func smash() -> void:
	locked = false
	alarm = 11.0
	Sound.play("glass", -3.0, randf_range(0.9, 1.1))
	Fx.sparks(game, global_position + Vector3(0, 1.1, 0) + global_position.direction_to(game.player.global_position) * 0.9, Color(0.75, 0.95, 1.0), 40)
	game.shadows.noise(global_position, 20.0, "glass")
	game.talk("smash", true)


## Shunted by something heavier than good manners.
func shove(by: Vector3) -> void:
	if mode in [PARKED, TRAFFIC]:
		if mode == TRAFFIC:
			velocity = fwd() * pace
			leg = Vector2i(-1, -1)
		mode = LOOSE
	velocity += by
	if _bang(by.length()):
		hurt(by.length() * 0.8)


## Two cars touching for ten frames is one bang, not ten. It stays the same one until they come apart, or something hits harder.
func _bang(hard: float) -> bool:
	var fresh := _dent <= 0.0
	if fresh:
		_hardest = hard
	if hard <= _hardest:
		_dent = 0.35
	return fresh


func hurt(by: float) -> void:
	var was := fit
	fit = maxf(fit - by, 0.0)
	Motor.paint(_body, "hurt", smoothstep(80.0, 10.0, fit))
	if fit < 45.0 and not _smoke:
		_smoke = Fx.smoke(self, Vector3(1.5, 0.95, 0))
	if _smoke:
		_smoke.color = Color(0.5, 0.48, 0.52, 0.35).lerp(Color(0.08, 0.07, 0.09, 0.7), smoothstep(45.0, 0.0, fit))
	if was > 0.0 and fit <= 0.0:
		siren = false
		lamps(false)
		Sound.play("dead", -6.0)


func _physics_process(dt: float) -> void:
	_tick += 1
	_dent -= dt
	hot = maxf(hot - dt, 0.0)
	var far := global_position.distance_to(game.player.global_position)
	match mode:
		PARKED:
			return
		TRAFFIC:
			game.traffic.keep_lane(self, dt)
			_ground = 0.0
		POLICE:
			game.traffic.pursue(self, dt)
			_roll(dt)
		LOOSE:
			gas = 0.0
			steer = 0.0
			brake = true
			_roll(dt)
			if velocity.length() < 0.3:
				velocity = Vector3.ZERO
				if driver and fit > 0.0:
					game.traffic.rejoin(self, dt)
				else:
					mode = PARKED
		MINE:
			_roll(dt)
	if _tick % 12 == 0 and far < 90.0:
		light()


## The whole feel of driving is in here: pull, grip, how fast the nose comes round, and what a wall does.
func _roll(dt: float) -> void:
	var f := fwd()
	var r := right()
	var go := velocity.dot(f)
	var side := velocity.dot(r)
	var alive := fit > 0.0
	var power: float = _of.pull * (0.55 if fit < 30.0 else 1.0)
	if gas > 0.0 and alive:
		go += power * gas * (1.0 - clampf(go / _of.top, 0.0, 1.0)) * dt * (1.6 if go < 0.0 else 1.0)
	elif gas < 0.0:
		if go > 0.6:
			go = maxf(go + gas * 21.0 * dt, 0.0)
		elif alive:
			go = maxf(go + gas * 7.0 * dt, -8.0)
	else:
		go = move_toward(go, 0.0, 1.8 * dt)
	if brake:
		go = move_toward(go, 0.0, (5.5 if mode == MINE else 9.0) * dt)
	go -= go * absf(go) * 0.0022 * dt
	var hold: float = (2.0 if brake else _of.grip) * (1.0 if absf(side) < 6.0 else 0.6)
	side *= exp(-hold * dt)
	slip = clampf(absf(side) / 6.0, 0.0, 1.0)
	_turned = lerpf(_turned, steer, 1.0 - exp(-9.0 * dt))
	var bite := clampf(go / 6.5, -1.0, 1.0)
	rotation.y -= _turned * lerpf(2.35, 1.12, clampf(absf(go) / 28.0, 0.0, 1.0)) * bite * (1.35 if brake else 1.0) * dt
	velocity = fwd() * go + right() * side
	velocity.y = 0.0
	var before := velocity
	move_and_slide()
	for i in get_slide_collision_count():
		var hit := get_slide_collision(i)
		var n := hit.get_normal()
		if n.y > 0.6:                                             # a ramp is not a wall
			continue
		n.y = 0.0
		var hard := -before.dot(n.normalized())
		if hard < 1.5:
			continue
		var other := hit.get_collider() as Car
		if other:
			other.shove(before.normalized() * hard * 0.62)
			velocity = before * 0.55
		else:
			velocity = before.slide(n.normalized()) * 0.86 + n.normalized() * hard * 0.22
		if hard > 3.0:
			crash(hard, hit.get_position())
		break
	# the wheels find the ground: kerbs lift one end, then the other
	if _tick % 2 == 0:
		var ends: Array[float] = []
		for x: float in _of.axles:
			var at := global_position + fwd() * x
			var ray := PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.9, 0), at - Vector3(0, 1.6, 0), 1)
			var down := get_world_3d().direct_space_state.intersect_ray(ray)
			ends.append(down.position.y if down else 0.0)
		var want: float = (ends[0] + ends[1]) * 0.5
		if absf(want - _ground) > 0.05 and absf(go) > 3.0:
			_pop = minf(_pop + 0.05 * absf(go) * 0.12, 0.09)
		_ground = want
		_slope = lerpf(_slope, atan2(ends[1] - ends[0], _of.axles[1] - _of.axles[0]), 0.35)
	global_position.y = lerpf(global_position.y, _ground, 1.0 - exp(-14.0 * dt))
	if absf(go) > 3.0:
		_bump()


## Anyone who did not get out of the way in time.
func _bump() -> void:
	var here := global_position
	var v := Vector3(velocity.x, 0, velocity.z)
	for q in game.people:
		if q.down > 0.0 or q.crew or q.global_position.distance_squared_to(here) > 9.0:
			continue
		var off := to_local(q.global_position)
		if absf(off.x) < _of.half.x + 0.25 and absf(off.z) < _of.half.y + 0.2 and absf(off.y) < 1.3:
			q.struck(100.0, v * 0.42 + right() * signf(off.z) * 2.0)
			if mode == MINE:
				game.player.shake(0.10)
				if q.cop or game.witness(22.0):
					game.accuse(game.player.thief.look(), here, 2)
	var p := game.player
	if mode != MINE and not p.car and p.health > 0.0 and p._hurt > 0.8:
		var off := to_local(p.global_position)
		if absf(off.x) < _of.half.x + 0.35 and absf(off.z) < _of.half.y + 0.3 and absf(off.y) < 1.3:
			p.hurt(v.length() * 2.2, v * 0.5 + Vector3(0, 2.0, 0))


func crash(hard: float, at: Vector3) -> void:
	if not _bang(hard):
		return
	hurt(maxf(hard - 3.0, 0.0) * (1.1 if mode == MINE else 0.8))
	_lean.x += hard * 0.004
	Fx.sparks(game, at, Color(1.0, 0.7, 0.3), int(8 + hard))
	if mode == MINE:
		game.player.shake(hard * 0.018)
	if global_position.distance_to(game.player.global_position) < 45.0:
		Sound.play("crash", clampf(-18.0 + hard, -16.0, -3.0), randf_range(0.85, 1.1))


func honk() -> void:
	if _honk <= 0.0 and global_position.distance_to(game.player.global_position) < 40.0:
		var mine := self == game.player.car
		_honk = 0.45 if mine else 2.4
		Sound.play("horn" if mine or kind in ["taxi", "van"] else "horn2", -13.0 - global_position.distance_to(game.player.global_position) * 0.25, {"van": 0.8, "taxi": 1.1, "sports": 1.2}.get(kind, 1.0))


func _process(dt: float) -> void:
	_honk -= dt
	if alarm > 0.0:                                                # everything it has, twice a second
		var was := alarm
		alarm -= dt
		if int(alarm * 2.0) != int(was * 2.0):
			lamps(int(alarm * 2.0) % 2 == 0 and alarm > 0.0)
			if int(alarm * 2.0) % 2 == 0:
				Sound.play("horn2", -15.0 - global_position.distance_to(game.player.global_position) * 0.3, 1.25)
	if siren:
		_flash()
	if mode == PARKED or not on_screen():
		return
	var go := speed()
	_spin += go * dt / 0.35
	var acc := (go - _was.x) / maxf(dt, 0.001)
	_was.x = lerpf(_was.x, go, 1.0 - exp(-8.0 * dt))
	_lean = _lean.lerp(Vector2(clampf(acc * 0.012, -0.05, 0.05), clampf(_turned * go * 0.0042, -0.085, 0.085)), 1.0 - exp(-6.0 * dt))
	_pop = move_toward(_pop, 0.0, dt * 0.25)
	_body.rotation = Vector3(_lean.y, 0.0, _lean.x)
	_body.position.y = sin(_pop * 60.0) * _pop * 0.5
	_shell.rotation.z = _slope
	for i in 4:
		var w := _wheels[i]
		w.rotation = Vector3(0.0, (PI if i % 2 else 0.0) - (_turned * 0.48 if i > 1 else 0.0), 0.0)
		w.rotate_object_local(Vector3.UP * 0.0 + Vector3(0, 0, 1), _spin * (1.0 if i % 2 else -1.0))
	if kind == "police" and not siren:
		Motor.paint(_body, "siren", Vector2.ZERO)


## Red, blue, red, blue: on the roof, on the street and in his mirror.
func _flash() -> void:
	var t := Time.get_ticks_msec() * 0.001 + get_index() * 0.13
	var red := fposmod(t * 2.2, 1.0) < 0.5
	var on := fposmod(t * 13.2, 1.0) < 0.62
	Motor.paint(_body, "siren", Vector2.ZERO if not on else Vector2(1, 0) if red else Vector2(0, 1))
	if on:
		Fx.shine(global_position + Vector3(0, 1.9, 0), Color(1.0, 0.08, 0.14) if red else Color(0.12, 0.28, 1.0), 2.6, 20.0)
