class_name Player extends CharacterBody3D
## Miles on foot: keys, controller or touch; the camera follows over his shoulder.

const WALK := 1.6
const JOG := 3.5
const RUN := 6.4
const JUMP := 5.4
const GRAVITY := 15.0
const STEP := 0.32        # tallest curb or ledge he walks straight up
const KEYS := {"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "forward": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "run": [KEY_SHIFT], "jump": [KEY_SPACE],
	"sneak": [KEY_C, KEY_CTRL], "act": [KEY_E], "copy": [KEY_F], "face1": [KEY_1], "face2": [KEY_2], "face3": [KEY_3], "face4": [KEY_4]}
const STICK := {"left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0], "forward": [JOY_AXIS_LEFT_Y, -1.0], "back": [JOY_AXIS_LEFT_Y, 1.0]}
const PAD := {"run": [JOY_BUTTON_LEFT_STICK, JOY_BUTTON_RIGHT_SHOULDER], "jump": [JOY_BUTTON_A], "sneak": [JOY_BUTTON_B], "act": [JOY_BUTTON_X], "copy": [JOY_BUTTON_Y],
	"face1": [JOY_BUTTON_DPAD_UP], "face2": [JOY_BUTTON_DPAD_LEFT], "face3": [JOY_BUTTON_DPAD_DOWN], "face4": [JOY_BUTTON_DPAD_RIGHT]}

var yaw := 0.0
var pitch := -0.12
var spawn := Vector3.ZERO
var touch: TouchPad
var body := Avatar.new()
var game: Game
var thief := Thief.new()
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


func _ready() -> void:
	bind_keys()
	spawn = global_position
	floor_max_angle = deg_to_rad(50.0)
	floor_snap_length = 0.35
	var shape := CapsuleShape3D.new()
	shape.radius = 0.28
	shape.height = 1.8
	var col := CollisionShape3D.new()
	col.shape = shape
	col.position.y = 0.9
	add_child(col)
	collision_layer = 4              # so he does not block the view of himself
	collision_mask = 3               # walls and people
	body.layer = 3
	add_child(body)
	thief.player = self
	thief.game = game
	add_child(thief)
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
	if e is InputEventMouseMotion and (e.button_mask & MOUSE_BUTTON_MASK_LEFT or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED) and not touch.active:
		_aim(e.relative * 0.0030)


func _process(dt: float) -> void:
	_aim(touch.take_look() * 0.0050)
	var s := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if s.length() > 0.12:
		_aim(s.normalized() * pow((s.length() - 0.12) / 0.88, 1.8) * dt * Vector2(3.4, 2.3))
	_idle_look += dt
	var here := get_global_transform_interpolated().origin
	var going := Vector2(velocity.x, velocity.z).length()
	# hands off the camera for a moment while moving: it swings round behind him by itself
	if _idle_look > 0.9 and going > 1.0:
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
	_low = lerpf(_low, 0.42 if sneaking else 0.0, 1.0 - exp(-7.0 * dt))
	var head := _follow + Vector3(0.0, 1.50 - 0.10 * _fast - _low, 0.0)
	var pivot := head + Basis(Vector3.UP, yaw) * Vector3(lerpf(0.46, 0.34, _fast), 0.0, 0.0)
	var space := get_world_3d().direct_space_state
	pivot = head + (pivot - head) * _clear(space, head, pivot - head)
	var back := turn * Vector3(0.0, 0.0, lerpf(2.9, 3.9, _fast))
	var room := _clear(space, pivot, back)
	_room = room if room < _room else lerpf(_room, room, 1.0 - exp(-4.5 * dt))         # in at once, out gently
	# a person is holding this camera
	var hand := Vector3(sin(_time * 0.83) + 0.5 * sin(_time * 1.71), sin(_time * 1.07) + 0.5 * sin(_time * 2.03), 0.0) * 0.0022
	var beat := sin(body.stride_phase * TAU * 2.0) * _fast * 0.0035
	cam.global_transform = Transform3D(turn * Basis.from_euler(Vector3(hand.y + beat, hand.x, hand.x * 0.6 - _swing * 0.02)), pivot + back * _room)
	_swing = lerpf(_swing, clampf(wrapf(_yaw_to - yaw, -PI, PI) * 6.0, -1.0, 1.0), 1.0 - exp(-5.0 * dt))
	cam.fov = lerpf(58.0, 70.0, _fast)
	body.visible = (back * _room).length() > 0.75


## How much of this move the camera can make before touching something (0..1).
func _clear(space: PhysicsDirectSpaceState3D, from: Vector3, by: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _ball
	q.transform.origin = from
	q.motion = by
	q.exclude = [get_rid()]
	q.collision_mask = 1
	return space.cast_motion(q)[0]


func _aim(by: Vector2) -> void:
	if by == Vector2.ZERO:
		return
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
	var want := Input.get_vector("left", "right", "forward", "back")
	if touch.stick.length() > 0.05:
		want = touch.stick
	if slow or game.out_of_play():
		want = Vector2.ZERO
	if Input.is_action_just_pressed("sneak"):
		sneaking = not sneaking
		_run_on = false
	if Input.is_action_just_pressed("run"):
		sneaking = false
		_run_on = not _run_on if not Input.is_key_pressed(KEY_SHIFT) else true
	if want.length() < 0.1 or Input.is_action_just_released("run") and not Input.is_key_pressed(KEY_SHIFT) and Input.get_connected_joypads().is_empty() and not touch.active:
		_run_on = false
	body.sneaking = sneaking
	# stand still on the dance floor and he dances: one more face in the crowd
	_still = _still + dt if want.length() < 0.1 and not slow and not sneaking and game.party.on_floor(global_position) and thief.torn == 0.0 else 0.0
	body.act = Avatar.GROOVE if _still > 0.7 else Avatar.STAND
	var top := RUN if _run_on else WALK * 1.15 if sneaking else lerpf(WALK, JOG, smoothstep(0.55, 0.95, want.length()))
	var dir := (Basis(Vector3.UP, yaw) * Vector3(want.x, 0.0, want.y)).normalized() * minf(want.length() / 0.55, 1.0)
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	var grip := (13.0 if want.length() > 0.1 else 17.0) if is_on_floor() else 5.0         # metres per second, per second: he has weight
	flat = flat.move_toward(dir * top, grip * dt)
	_coyote = 0.12 if is_on_floor() else _coyote - dt
	_early = 0.14 if Input.is_action_just_pressed("jump") and not slow else _early - dt
	velocity = Vector3(flat.x, velocity.y - GRAVITY * dt, flat.z)
	if _early > 0.0 and _coyote > 0.0:
		velocity.y = JUMP
		_early = 0.0
		_coyote = 0.0
	_fall = minf(_fall, velocity.y) if not is_on_floor() else 0.0
	var was := is_on_floor()
	_step_up(flat, dt)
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
	if want.length() > 0.1:
		var off := wrapf(atan2(dir.x, dir.z) - body.rotation.y, -PI, PI)
		body.rotation.y += clampf(off * (1.0 - exp(-9.0 * dt)), -9.0 * dt, 9.0 * dt)
	if global_position.y < -8.0:
		global_position = spawn
		velocity = Vector3.ZERO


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
