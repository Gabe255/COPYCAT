class_name Player extends CharacterBody3D
## Miles on foot: keys, controller or touch; the camera follows over his shoulder.

const WALK := 2.3
const RUN := 6.2
const JUMP := 5.4
const GRAVITY := 15.0
const STEP := 0.32        # tallest curb or ledge he walks straight up
const KEYS := {"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "forward": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "run": [KEY_SHIFT], "jump": [KEY_SPACE]}
const STICK := {"left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0], "forward": [JOY_AXIS_LEFT_Y, -1.0], "back": [JOY_AXIS_LEFT_Y, 1.0]}
const PAD := {"run": [JOY_BUTTON_LEFT_STICK, JOY_BUTTON_B], "jump": [JOY_BUTTON_A]}

var yaw := 0.0
var pitch := -0.12
var spawn := Vector3.ZERO
var touch: TouchPad
var body := Avatar.new()
var arm := SpringArm3D.new()
var cam := Camera3D.new()
var _coyote := 0.0
var _early := 0.0
var _fall := 0.0
var _run_on := false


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
	add_child(body)
	arm.top_level = true
	arm.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF      # moved every drawn frame
	arm.spring_length = 3.3
	arm.margin = 0.15
	var ball := SphereShape3D.new()
	ball.radius = 0.16
	arm.shape = ball
	arm.add_excluded_object(get_rid())
	add_child(arm)
	cam.fov = 62.0
	cam.near = 0.08
	cam.far = 600.0
	cam.position.x = 0.0
	arm.add_child(cam)
	cam.make_current()
	touch = TouchPad.new()
	var layer := CanvasLayer.new()
	layer.add_child(touch)
	add_child(layer)
	arm.global_position = _eye()


func _eye() -> Vector3:
	return get_global_transform_interpolated().origin + Vector3(0.0, 1.52, 0.0) + Basis(Vector3.UP, yaw) * Vector3(0.38, 0.0, 0.0)


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and (e.button_mask & MOUSE_BUTTON_MASK_LEFT or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED) and not touch.active:
		look(e.relative * 0.0032)


func look(by: Vector2) -> void:
	yaw = wrapf(yaw - by.x, -PI, PI)
	pitch = clampf(pitch - by.y, -1.1, 0.75)


func _process(dt: float) -> void:
	look(touch.take_look() * 0.0052)
	var s := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if s.length() > 0.15:
		look(s * s.length() * dt * 2.9)
	var eye := _eye()
	arm.global_position = Vector3(eye.x, lerpf(arm.global_position.y, eye.y, 1.0 - exp(-14.0 * dt)), eye.z)      # stairs do not shake the picture
	if absf(arm.global_position.y - eye.y) > 1.2:
		arm.global_position.y = eye.y
	arm.global_rotation = Vector3(pitch, yaw, 0.0)
	cam.fov = lerpf(cam.fov, 62.0 + 6.0 * smoothstep(WALK, RUN, body.speed), 1.0 - exp(-4.0 * dt))


func _physics_process(dt: float) -> void:
	var want := Input.get_vector("left", "right", "forward", "back")
	if touch.stick.length() > 0.05:
		want = touch.stick
	if touch.take_run() or Input.is_action_just_pressed("run"):
		_run_on = not _run_on if not Input.is_key_pressed(KEY_SHIFT) else true
	if want.length() < 0.1 or Input.is_action_just_released("run") and not Input.is_key_pressed(KEY_SHIFT) and Input.get_connected_joypads().is_empty() and not touch.active:
		_run_on = false
	var top := RUN if _run_on else WALK * (1.0 if want.length() < 0.75 else 1.35)
	var dir := Basis(Vector3.UP, yaw) * Vector3(want.x, 0.0, want.y)
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	var grip := 11.0 if is_on_floor() else 3.0
	flat = flat.lerp(dir * top, 1.0 - exp(-grip * dt))
	_coyote = 0.12 if is_on_floor() else _coyote - dt
	_early = 0.14 if Input.is_action_just_pressed("jump") or touch.take_jump() else _early - dt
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
	var real := get_real_velocity()
	body.speed = Vector2(real.x, real.z).length()
	body.grounded = is_on_floor() or _coyote > 0.04
	if want.length() > 0.1:
		var aim := atan2(dir.x, dir.z)
		var off := wrapf(aim - body.rotation.y, -PI, PI)
		body.turn = clampf(off * 1.6, -1.0, 1.0)
		body.rotation.y += off * (1.0 - exp(-11.0 * dt))
	else:
		body.turn = 0.0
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
