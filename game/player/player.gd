class_name Player extends CharacterBody3D
## Miles on foot and at the wheel: keys, controller or touch; the camera follows over his shoulder.

const WALK := 1.6
const JOG := 3.5
const RUN := 6.4
const JUMP := 5.4
const GRAVITY := 15.0
const STEP := 0.32        # tallest curb or ledge he walks straight up
const KEYS := {"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "forward": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "run": [KEY_SHIFT], "jump": [KEY_SPACE],
	"sneak": [KEY_C, KEY_CTRL], "act": [KEY_E], "copy": [KEY_F], "face1": [KEY_1], "face2": [KEY_2], "face3": [KEY_3], "face4": [KEY_4],
	"throw": [KEY_G], "swap": [KEY_Q], "reload": [KEY_R], "gas": [KEY_W, KEY_UP], "brake": [KEY_S, KEY_DOWN], "drift": [KEY_SPACE], "horn": [KEY_H], "fire": [], "aim": [], "pause": [KEY_ESCAPE, KEY_P], "map": [KEY_M, KEY_TAB]}
const MOUSE := {"fire": MOUSE_BUTTON_LEFT, "aim": MOUSE_BUTTON_RIGHT}
const STICK := {"left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0], "forward": [JOY_AXIS_LEFT_Y, -1.0], "back": [JOY_AXIS_LEFT_Y, 1.0], "fire": [JOY_AXIS_TRIGGER_RIGHT, 1.0], "aim": [JOY_AXIS_TRIGGER_LEFT, 1.0], "gas": [JOY_AXIS_TRIGGER_RIGHT, 1.0], "brake": [JOY_AXIS_TRIGGER_LEFT, 1.0]}
const PAD := {"run": [JOY_BUTTON_LEFT_STICK, JOY_BUTTON_RIGHT_SHOULDER], "jump": [JOY_BUTTON_A], "sneak": [JOY_BUTTON_B], "act": [JOY_BUTTON_X], "copy": [JOY_BUTTON_Y],
	"face1": [JOY_BUTTON_DPAD_UP], "face2": [JOY_BUTTON_DPAD_LEFT], "face3": [JOY_BUTTON_DPAD_DOWN], "face4": [JOY_BUTTON_DPAD_RIGHT],
	"swap": [JOY_BUTTON_LEFT_SHOULDER], "throw": [JOY_BUTTON_RIGHT_SHOULDER], "drift": [JOY_BUTTON_A], "horn": [JOY_BUTTON_B], "pause": [JOY_BUTTON_START], "map": [JOY_BUTTON_BACK]}

var pose := Avatar.STAND           # what a story scene has him doing
var yaw := 0.0
var pitch := -0.12
var spawn := Vector3.ZERO
var touch: TouchPad
var body := Avatar.new()
var game: Game
var thief := Thief.new()
var gun := Gun.new()
var car: Car                      # what he is driving
var health := 100.0
var sneaking := false
var slow := false                 # hands are busy
var cam := Camera3D.new()
var _still := 0.0
var _coyote := 0.0
var _early := 0.0
var _fall := 0.0
var _run_on := false
var _yaw_to := 0.0
var _pitch_to := -0.12
var _idle_look := 0.0
var _follow := Vector3.ZERO
var _fast := 0.0
var _low := 0.0
var _time := 0.0
var _room := 1.0
var _swing := 0.0
var _ball := SphereShape3D.new()
var _steps := 0
var _over := {}                   # the wall he is going over: from, end, top, secs, out
var _over_for := 0.0
var _shake := 0.0
var _sights := 0.0                # 1 with the camera drawn in for a shot
var _hurt := 9.0                  # seconds since something last hit him
var _box := CollisionShape3D.new()
static var look_speed := 1.0       # settings
static var look_flip := false
static var shaky := true


static func bind_keys() -> void:
	for a: String in KEYS:
		if InputMap.has_action(a):
			continue
		InputMap.add_action(a, 0.2)
		for k: int in KEYS[a]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(a, e)
		if STICK.has(a):
			var j := InputEventJoypadMotion.new()
			j.axis = STICK[a][0]
			j.axis_value = STICK[a][1]
			InputMap.action_add_event(a, j)
		for b: int in PAD.get(a, []):
			var p := InputEventJoypadButton.new()
			p.button_index = b
			InputMap.action_add_event(a, p)
		if MOUSE.has(a):
			var m := InputEventMouseButton.new()
			m.button_index = MOUSE[a]
			InputMap.action_add_event(a, m)


## The buttons he may move about, and which of them can never share: on foot, at the wheel.
const MOVABLE := [{"act": "Take, open, drive", "copy": "Copy a face", "run": "Run", "jump": "Jump", "sneak": "Sneak", "throw": "Toss a coin", "swap": "Guns", "reload": "Reload"}, {"drift": "Handbrake", "horn": "Horn"}]
const PAD_NAMES := ["A", "B", "X", "Y", "Back", "Home", "Start", "L3", "R3", "LB", "RB", "Up", "Down", "Left", "Right"]


## The key or pad button an action is on now; -1 for none.
static func button(a: String, pad: bool) -> int:
	bind_keys()
	for e in InputMap.action_get_events(a):
		if pad and e is InputEventJoypadButton:
			return e.button_index
		if not pad and e is InputEventKey:
			return e.physical_keycode
	return -1


static func called(a: String, pad: bool) -> String:
	var b := button(a, pad)
	return "none" if b < 0 else OS.get_keycode_string(b) if not pad else PAD_NAMES[b] if b < PAD_NAMES.size() else "Button %d" % b


## Put an action on a button. Whatever was there before gets the old one.
static func rebind(a: String, pad: bool, to: int) -> void:
	var old := button(a, pad)
	for group: Dictionary in MOVABLE:
		if group.has(a):
			for b: String in group:
				if b != a and button(b, pad) == to:
					_put(b, pad, old)
	_put(a, pad, to)


static func _put(a: String, pad: bool, to: int) -> void:
	bind_keys()
	for e in InputMap.action_get_events(a):
		if e is InputEventJoypadButton and pad or e is InputEventKey and not pad:
			InputMap.action_erase_event(a, e)
	if to >= 0:
		var e: InputEvent = InputEventJoypadButton.new() if pad else InputEventKey.new()
		e.set("button_index" if pad else "physical_keycode", to)
		InputMap.action_add_event(a, e)
	Save.prefs.keys[a + (".pad" if pad else ".key")] = to


func _ready() -> void:
	bind_keys()
	spawn = global_position
	floor_max_angle = deg_to_rad(50.0)
	floor_snap_length = 0.35
	var shape := CapsuleShape3D.new()
	shape.radius = 0.28
	shape.height = 1.8
	_box.shape = shape
	_box.position.y = 0.9
	add_child(_box)
	collision_layer = 4              # so he does not block the view of himself
	collision_mask = 11              # walls, people and cars
	add_child(body)
	thief.player = self
	thief.game = game
	add_child(thief)
	gun.player = self
	gun.game = game
	add_child(gun)
	cam.near = 0.08
	cam.far = 600.0
	cam.top_level = true
	cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF      # moved every drawn frame
	_ball.radius = 0.17
	add_child(cam)
	cam.make_current()
	touch = TouchPad.new()
	var layer := CanvasLayer.new()
	layer.add_child(touch)
	add_child(layer)
	_follow = global_position


func _unhandled_input(e: InputEvent) -> void:
	if touch.active:
		return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_aim(e.relative * (0.0016 if gun.aiming else 0.0030))
	elif e is InputEventMouseButton and e.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and not game.out_of_play():      # the first click takes hold of the mouse
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		Input.action_release("fire")


func _process(dt: float) -> void:
	_aim(touch.take_look() * (0.0034 if gun.aiming else 0.0050))
	var s := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if s.length() > 0.12:
		_aim(s.normalized() * pow((s.length() - 0.12) / 0.88, 1.8) * dt * Vector2(3.4, 2.3) * (0.5 if gun.aiming else 1.0))
	_idle_look += dt
	_shake = move_toward(_shake, 0.0, dt * (0.25 + _shake * 3.0))
	if car:
		_ride(dt)
		return
	var here := get_global_transform_interpolated().origin
	var going := Vector2(velocity.x, velocity.z).length()
	# hands off the camera for a moment while moving: it swings round behind him by itself
	if _idle_look > 0.9 and going > 1.0 and not gun.aiming:
		var ease := smoothstep(0.9, 2.4, _idle_look) * clampf(going / RUN, 0.25, 1.0)
		var off := wrapf(atan2(-velocity.x, -velocity.z) - _yaw_to, -PI, PI)
		if absf(off) < 2.4:                       # running straight at the camera does not spin it
			_yaw_to += off * (1.0 - exp(-1.9 * ease * dt))
		_pitch_to = lerpf(_pitch_to, -0.13, 1.0 - exp(-0.9 * ease * dt))
	yaw += wrapf(_yaw_to - yaw, -PI, PI) * (1.0 - exp(-24.0 * dt))
	pitch = lerpf(pitch, _pitch_to, 1.0 - exp(-24.0 * dt))
	# the camera follows on a soft lead: quick sideways, slower up and down, so stairs and steps do not shake it
	if here.distance_to(_follow) > 4.0:
		_follow = here
	var soft := 1.0 - exp(-11.0 * dt)
	_follow = Vector3(lerpf(_follow.x, here.x, soft), lerpf(_follow.y, here.y, 1.0 - exp(-(6.0 if is_on_floor() else 9.0) * dt)), lerpf(_follow.z, here.z, soft))
	var fast := smoothstep(WALK, RUN, going)
	_fast = lerpf(_fast, fast, 1.0 - exp(-3.0 * dt))
	_time += dt
	var turn := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
	body.watch = body.head() + turn * Vector3(0, 0, -20.0) if not game.scene else Vector3.INF      # he looks where you look
	_low = lerpf(_low, 0.42 if sneaking else 0.0, 1.0 - exp(-7.0 * dt))
	_sights = lerpf(_sights, (0.65 if body.one else 1.0) if gun.aiming else 0.0, 1.0 - exp(-13.0 * dt))
	var head := _follow + Vector3(0.0, 1.50 - 0.10 * _fast - _low, 0.0)
	var pivot := head + Basis(Vector3.UP, yaw) * Vector3(lerpf(lerpf(0.46, 0.34, _fast), 0.78, _sights), 0.12 * _sights, 0.0)
	var space := get_world_3d().direct_space_state
	pivot = head + (pivot - head) * _clear(space, head, pivot - head)
	var back := turn * Vector3(0.0, 0.0, lerpf(lerpf(2.9, 3.9, _fast), 2.35, _sights))
	var room := _clear(space, pivot, back)
	_room = room if room < _room else lerpf(_room, room, 1.0 - exp(-4.5 * dt))         # in at once, out gently
	# a person is holding this camera
	var hand := Vector3(sin(_time * 0.83) + 0.5 * sin(_time * 1.71), sin(_time * 1.07) + 0.5 * sin(_time * 2.03), 0.0) * 0.0022
	var beat := sin(body.stride_phase * TAU * 2.0) * _fast * 0.0035
	var eye := pivot + back * _room
	var tight := smoothstep(2.2, 0.7, back.length() * _room) if game.doors.now else 0.0     # a wall behind him: look past his ear instead of at his neck
	if tight > 0.0:
		var aside := Basis(Vector3.UP, yaw) * Vector3(0.34, 0.16, 0.0) * tight
		eye += aside * _clear(space, eye, aside)
	cam.global_transform = Transform3D(turn * Basis.from_euler(Vector3(hand.y + beat, hand.x, hand.x * 0.6 - _swing * 0.02) + _jolt()), eye)
	_swing = lerpf(_swing, clampf(wrapf(_yaw_to - yaw, -PI, PI) * 6.0, -1.0, 1.0), 1.0 - exp(-5.0 * dt))
	cam.fov = lerpf(lerpf(58.0, 70.0, _fast), Gun.KINDS[gun.now].get("zoom", 50.0) if gun.now else 50.0, _sights) + 10.0 * tight
	(touch.get_parent() as CanvasLayer).layer = 2 if scoped() else 1      # the glass goes dark all round it; the buttons do not
	body.visible = (back * _room).length() > 0.75 and not scoped() and game.shadows.den.is_empty() or game.scene


## Looking down the scope: everything else goes dark.
func scoped() -> bool:
	return gun.now != "" and Gun.KINDS[gun.now].has("zoom") and _sights > 0.7


## How much of this move the camera can make before touching something (0..1).
func _clear(space: PhysicsDirectSpaceState3D, from: Vector3, by: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _ball
	q.transform.origin = from
	q.motion = by
	q.exclude = [get_rid()]
	q.collision_mask = 1
	return space.cast_motion(q)[0]


## The camera behind the car: lags in the corners, drops back and opens up with speed.
func _ride(dt: float) -> void:
	var at := car.get_global_transform_interpolated()
	var go := car.speed()
	var fast := clampf(absf(go) / 30.0, 0.0, 1.0)
	if _idle_look > 0.7:
		var behind := atan2(-at.basis.x.x, -at.basis.x.z)
		_yaw_to = lerp_angle(_yaw_to, behind + (PI if go < -2.5 else 0.0), 1.0 - exp(-(1.6 + 3.4 * fast) * dt))
		_pitch_to = lerpf(_pitch_to, -0.15, 1.0 - exp(-2.0 * dt))
	yaw += wrapf(_yaw_to - yaw, -PI, PI) * (1.0 - exp(-14.0 * dt))
	pitch = lerpf(pitch, _pitch_to, 1.0 - exp(-14.0 * dt))
	_fast = lerpf(_fast, fast, 1.0 - exp(-2.2 * dt))
	_follow = Vector3(at.origin.x, lerpf(_follow.y, at.origin.y, 1.0 - exp(-7.0 * dt)), at.origin.z)
	var pivot := _follow + Vector3(0.0, 1.20, 0.0)
	var turn := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, minf(pitch, 0.10))
	var back := turn * Vector3(0.0, 0.42, 5.3 + 1.5 * _fast)
	var room := _clear(get_world_3d().direct_space_state, pivot, back)
	_room = room if room < _room else lerpf(_room, room, 1.0 - exp(-4.5 * dt))
	_time += dt
	cam.global_transform = Transform3D(turn * Basis.from_euler(_jolt() + Vector3(sin(_time * 31.0), cos(_time * 27.0), 0.0) * 0.0016 * _fast), pivot + back * _room)
	cam.fov = lerpf(62.0, 82.0, _fast)
	body.visible = false


func _jolt() -> Vector3:
	return Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * _shake * 0.25 if shaky else Vector3.ZERO


func shake(by: float) -> void:
	_shake = clampf(maxf(_shake, by), 0.0, 0.4)
	if shaky and touch.pad:
		Input.start_joy_vibration(0, clampf(by * 2.0, 0.0, 1.0), clampf(by * 3.0, 0.0, 1.0), 0.12 + by * 0.5)


## Recoil up, or a helping hand toward whoever is in the sights.
func nudge(side: float, up: float, much: float) -> void:
	_yaw_to = wrapf(_yaw_to + side * much, -PI, PI)
	_pitch_to = clampf(_pitch_to + up * much, -1.15, 0.7)


func can_see(at: Vector3) -> bool:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 1.5, 0), at, 1)).is_empty()


func get_in(c: Car) -> void:
	game.shadows.let_go()
	car = c
	c.mode = Car.MINE
	c.driver = ""
	c._stuck = 0.0
	c.lamps(c.fit > 0.0)
	gun.draw("")
	sneaking = false
	_run_on = false
	_box.disabled = true
	collision_layer = 0
	body.visible = false
	velocity = Vector3.ZERO
	_idle_look = 9.0
	Sound.play("door")


func get_out() -> void:
	var c := car
	car = null
	c.mode = Car.LOOSE
	c.siren = false
	c.gas = 0.0
	var out := c.global_position + Vector3(0, 1.9, 0)
	for side: float in [1.0, -1.0]:                       # whichever door opens
		var way := PhysicsShapeQueryParameters3D.new()
		way.shape = _box.shape
		way.transform.origin = c.door(side) + Vector3(0, 1.25, 0)
		way.collision_mask = 11
		if get_world_3d().direct_space_state.intersect_shape(way, 1).is_empty():
			out = c.door(side) + Vector3(0, 0.3, 0)
			break
	global_position = out
	velocity = c.velocity * 0.6
	reset_physics_interpolation()
	_follow = global_position
	_box.disabled = false
	collision_layer = 4
	body.rotation.y = c.rotation.y + PI / 2.0
	body.visible = true
	Fx.beams = Projection(Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO)
	Sound.play("door", -8.0)


func hurt(by: float, push := Vector3.ZERO) -> void:
	if game.out_of_play():
		return
	health -= by * (0.55 if game.own.has("vest") else 1.0)
	_hurt = 0.0
	shake(0.12)
	velocity += push
	Sound.play("thud", -4.0)
	if health <= 0.0:
		body.down = true
		gun.draw("")
		game.knocked_out()


func _drive(dt: float) -> void:
	var s := Input.get_axis("left", "right")
	if absf(touch.stick.x) > 0.06:
		s = signf(touch.stick.x) * pow(absf(touch.stick.x), 1.4)
	var busy := game.out_of_play()
	car.steer = 0.0 if busy else clampf(s, -1.0, 1.0)
	car.gas = 0.0 if busy else Input.get_action_strength("gas") - Input.get_action_strength("brake")
	car.brake = busy or Input.is_action_pressed("drift")
	if Input.is_action_just_pressed("horn"):
		car.honk()
	global_position = car.global_position + Vector3(0, 0.15, 0)
	velocity = car.velocity
	body.velocity = Vector3.ZERO
	var f := car.fwd()
	var nose := car.global_position + f * 2.2 + Vector3(0, 0.75, 0)
	Fx.beams = Projection(Vector4(nose.x, nose.y, nose.z, 4.0 if car.fit > 0.0 else 0.0), Vector4(f.x, -0.10, f.z, 0.0), Vector4.ZERO, Vector4.ZERO)


func _aim(by: Vector2) -> void:
	if by == Vector2.ZERO:
		return
	if gun.wheel:                                 # the same thumb chooses from the wheel
		gun.pick = (gun.pick + by * 9.0).limit_length(1.0)
		return
	by *= look_speed * Vector2(1.0, -1.0 if look_flip else 1.0) * (0.35 if scoped() else 1.0)
	_idle_look = 0.0
	_yaw_to = wrapf(_yaw_to - by.x, -PI, PI)
	_pitch_to = clampf(_pitch_to - by.y, -1.15, 0.7)


func face(to: float) -> void:
	yaw = to
	_yaw_to = to
	body.rotation.y = to + PI


## Dancing with everyone else: an officer looking for him sees a crowd.
func blended() -> bool:
	return body.act == Avatar.GROOVE


func turn_to(at: Vector3) -> void:
	body.rotation.y = lerp_angle(body.rotation.y, atan2(at.x - global_position.x, at.z - global_position.z), 0.25)


func _physics_process(dt: float) -> void:
	_hurt += dt
	if _hurt > 4.0 and not body.down:
		health = minf(health + 16.0 * dt, 100.0)
	if car:
		_drive(dt)
		return
	var want := Input.get_vector("left", "right", "forward", "back")
	if touch.stick.length() > 0.05:
		want = touch.stick
	if slow or game.out_of_play() or body.down:
		want = Vector2.ZERO
	if not game.shadows.den.is_empty():
		game.shadows.lurk(want, dt)
		return
	var towing := game.shadows.dragging != null
	if Input.is_action_just_pressed("sneak") and not towing:
		sneaking = not sneaking
		_run_on = false
	if Input.is_action_just_pressed("run") and not towing and not (sneaking and Input.is_action_pressed("throw")):
		sneaking = false
		_run_on = not _run_on if not Input.is_key_pressed(KEY_SHIFT) else true
	if want.length() < 0.1 or Input.is_action_just_released("run") and not Input.is_key_pressed(KEY_SHIFT) and Input.get_connected_joypads().is_empty() and not touch.active:
		_run_on = false
	body.sneaking = sneaking
	# stand still on the dance floor and he dances: one more face in the crowd
	_still = _still + dt if want.length() < 0.1 and not slow and not sneaking and game.party.on_floor(global_position) and thief.torn == 0.0 else 0.0
	body.act = pose if game.scene else Avatar.GROOVE if _still > 0.7 else Avatar.STAND
	if gun.aiming:
		_run_on = false
	var top := 1.5 if towing else (lerpf(WALK, JOG, smoothstep(0.55, 0.95, want.length())) if gun.light() and not Input.is_action_pressed("aim") else 2.5) if gun.aiming else RUN if _run_on else WALK * 1.15 if sneaking else lerpf(WALK, JOG, smoothstep(0.55, 0.95, want.length()))
	var dir := (Basis(Vector3.UP, yaw) * Vector3(want.x, 0.0, want.y)).normalized() * minf(want.length() / 0.55, 1.0)
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	var grip := (13.0 if want.length() > 0.1 else 17.0) if is_on_floor() else 5.0         # metres per second, per second: he has weight
	flat = flat.move_toward(dir * top, grip * dt)
	_coyote = 0.12 if is_on_floor() else _coyote - dt
	_early = 0.14 if Input.is_action_just_pressed("jump") and not slow else _early - dt
	if _over.is_empty() and want.length() > 0.3 and is_on_floor() and not towing and not gun.aiming and (_early > 0.0 or _run_on and flat.length() > 4.5):
		_over = _ledge(dir.normalized(), _early > 0.0)
		_over_for = 0.0
	if _over:
		_climb(dt)
		return
	velocity = Vector3(flat.x, velocity.y - GRAVITY * dt, flat.z)
	if _early > 0.0 and _coyote > 0.0 and not towing:
		velocity.y = JUMP
		_early = 0.0
		_coyote = 0.0
	_fall = minf(_fall, velocity.y) if not is_on_floor() else 0.0
	var was := is_on_floor()
	_step_up(flat, dt)
	if body.act != Avatar.SIT:                 # a seat would push him off itself
		move_and_slide()
	body.position.y = lerpf(body.position.y, 0.0, 1.0 - exp(-14.0 * dt))
	if is_on_floor() and not was and _fall < -3.0:
		body.land(-_fall / 14.0)
	body.velocity = get_real_velocity()
	body.grounded = is_on_floor() or _coyote > 0.04
	if body.steps != _steps:
		_steps = body.steps
		if not sneaking:
			Sound.play("step", lerpf(-26.0, -15.0, clampf(flat.length() / RUN, 0.0, 1.0)), randf_range(0.85, 1.15))
			game.shadows.step(flat.length())
	body.backward = false
	body.twist = 0.0
	body.tow = move_toward(body.tow, 1.0 if towing else 0.0, dt * 5.0)
	if gun.aiming:                                        # chest to the target, legs wherever they are going
		var ahead := yaw + PI
		var hips := ahead + 0.30
		if want.length() > 0.1:
			var going := wrapf(atan2(dir.x, dir.z) - ahead, -PI, PI)
			body.backward = absf(going) > 1.75
			hips = ahead + clampf(wrapf(going + (PI if body.backward else 0.0), -PI, PI), -1.25, 1.25)
		body.rotation.y = lerp_angle(body.rotation.y, hips, 1.0 - exp(-14.0 * dt))
		body.twist = wrapf(ahead - body.rotation.y, -PI, PI)
		body.aim_pitch = pitch + 0.04
	elif want.length() > 0.1:
		body.backward = towing                            # he pulls, walking backwards
		var off := wrapf(atan2(dir.x, dir.z) + (PI if towing else 0.0) - body.rotation.y, -PI, PI)
		body.rotation.y += clampf(off * (1.0 - exp(-9.0 * dt)), -9.0 * dt, 9.0 * dt)
	if global_position.y < -8.0:
		global_position = spawn
		velocity = Vector3.ZERO


## Something between his knees and his chest, with room on top or behind it.
func _ledge(dir: Vector3, asked: bool) -> Dictionary:
	var ray := func(a: Vector3, b: Vector3) -> Dictionary:
		return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 9, [get_rid()]))
	var low := global_position + Vector3(0, 0.44, 0)
	var wall: Dictionary = ray.call(low, low + dir * (1.05 if asked else 0.85))
	if not wall or absf(wall.normal.y) > 0.5 or wall.normal.dot(-dir) < (0.5 if asked else 0.75):
		return {}
	var edge: Vector3 = wall.position
	var top: Dictionary = ray.call(edge + dir * 0.10 + Vector3(0, 1.25, 0), edge + dir * 0.10)
	if not top or top.normal.y < 0.7 or top.position.y - global_position.y > 1.42:
		return {}
	var end: Vector3 = edge + dir * 0.45
	end.y = top.position.y + 0.02
	for far: float in [0.35, 0.65, 0.95]:                  # thin enough to go right over?
		var next: Dictionary = ray.call(Vector3(edge.x, top.position.y + 0.3, edge.z) + dir * far, Vector3(edge.x, top.position.y - 0.4, edge.z) + dir * far)
		if not next:
			end = edge + dir * (far + 0.32)
			end.y = maxf(top.position.y - 0.45, global_position.y)
			break
	var room := PhysicsShapeQueryParameters3D.new()
	room.shape = SphereShape3D.new()
	room.shape.radius = 0.27
	room.collision_mask = 11
	room.exclude = [get_rid()]
	for at: Vector3 in [Vector3(edge.x, top.position.y + 0.55, edge.z), Vector3(end.x, top.position.y + 0.55, end.z), Vector3(end.x, top.position.y + 1.35, end.z)]:
		room.transform.origin = at
		if get_world_3d().direct_space_state.intersect_shape(room, 1):
			return {}
	var fast := maxf(Vector2(velocity.x, velocity.z).length(), 2.6)
	Sound.play("step", -12.0, 0.7)
	return {"from": global_position, "end": end, "top": top.position.y, "secs": clampf(global_position.distance_to(end) / fast, 0.34, 0.60), "out": dir * maxf(fast * 0.9, 2.8)}


func _climb(dt: float) -> void:
	_over_for = minf(_over_for + dt / _over.secs, 1.0)
	_early = 0.0
	var at: Vector3 = _over.from.lerp(_over.end, _over_for)
	at.y = lerpf(_over.from.y, _over.top - 0.40, smoothstep(0.0, 0.45, _over_for)) if _over_for < 0.45 else lerpf(_over.top - 0.40, _over.end.y, smoothstep(0.5, 1.0, _over_for))      # his knees clear it, no more
	global_position = at
	velocity = _over.out
	body.velocity = velocity
	body.grounded = true
	body.vault = _over_for
	body.rotation.y = lerp_angle(body.rotation.y, atan2(velocity.x, velocity.z), 1.0 - exp(-14.0 * dt))
	if _over_for >= 1.0:
		_over = {}
		body.vault = 0.0
		_coyote = 0.0


func _step_up(flat: Vector3, dt: float) -> void:
	if not is_on_floor() or flat.length() < 0.3:
		return
	var hit := KinematicCollision3D.new()
	var dir := flat.normalized()
	if not test_move(global_transform, dir * maxf(flat.length() * dt, 0.05), hit) or hit.get_normal().y > cos(floor_max_angle):
		return
	var up := global_transform.translated(Vector3.UP * STEP)
	if test_move(global_transform, Vector3.UP * STEP) or test_move(up, dir * 0.32):
		return
	if test_move(up.translated(dir * 0.32), Vector3.DOWN * STEP, hit) and hit.get_normal().y > cos(floor_max_angle):
		var rise := STEP + hit.get_travel().y
		global_position += Vector3.UP * (rise + 0.005)
		body.position.y -= rise            # the body eases up instead of popping
