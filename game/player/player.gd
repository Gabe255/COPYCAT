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
	"throw": [KEY_G], "dance": [KEY_B], "swap": [KEY_Q], "reload": [KEY_R], "gas": [KEY_W, KEY_UP], "brake": [KEY_S, KEY_DOWN], "drift": [KEY_SPACE], "horn": [KEY_H], "fire": [], "aim": [], "pause": [KEY_ESCAPE, KEY_P], "map": [KEY_M, KEY_TAB]}
const MOUSE := {"fire": MOUSE_BUTTON_LEFT, "aim": MOUSE_BUTTON_RIGHT}
const STICK := {"left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0], "forward": [JOY_AXIS_LEFT_Y, -1.0], "back": [JOY_AXIS_LEFT_Y, 1.0], "fire": [JOY_AXIS_TRIGGER_RIGHT, 1.0], "aim": [JOY_AXIS_TRIGGER_LEFT, 1.0], "gas": [JOY_AXIS_TRIGGER_RIGHT, 1.0], "brake": [JOY_AXIS_TRIGGER_LEFT, 1.0]}
const PAD := {"run": [JOY_BUTTON_LEFT_STICK, JOY_BUTTON_RIGHT_SHOULDER], "jump": [JOY_BUTTON_A], "sneak": [JOY_BUTTON_B], "act": [JOY_BUTTON_X], "copy": [JOY_BUTTON_Y],
	"face1": [JOY_BUTTON_DPAD_UP], "face2": [JOY_BUTTON_DPAD_LEFT], "face3": [JOY_BUTTON_DPAD_DOWN], "face4": [JOY_BUTTON_DPAD_RIGHT],
	"swap": [JOY_BUTTON_LEFT_SHOULDER], "throw": [JOY_BUTTON_RIGHT_SHOULDER], "drift": [JOY_BUTTON_A], "horn": [JOY_BUTTON_B], "dance": [JOY_BUTTON_RIGHT_STICK], "pause": [JOY_BUTTON_START], "map": [JOY_BUTTON_BACK]}

const DANCES := [Avatar.GROOVE, Avatar.BOUNCE, Avatar.SWAY]
var dancing := -1                  # which of those, because he felt like it
var _boarding: Tween               # on his way into a car
var pose := Avatar.STAND           # what a story scene has him doing
var yaw := 0.0
var pitch := -0.19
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
var _eased := 0.0                  # how long nobody has been pushing him anywhere
var _rushed := false
var _yaw_to := 0.0
var _pitch_to := -0.19
var _idle_look := 0.0
var _follow := Vector3.ZERO
var _fast := 0.0
var _low := 0.0
var _time := 0.0
var _room := 1.0
var _brawl := 0.0
var _ball := SphereShape3D.new()
var _steps := 0
var _over := {}                   # the wall he is going over: from, end, top, secs, out
var _over_for := 0.0
var _tuck := 0.0                   # seconds of rolling or sliding left, and which way
var _tuck_way := Vector3.ZERO
var ahead := ""                    # what jumping would do right now, for the button
var _shake := 0.0
var _sights := 0.0                # 1 with the camera drawn in for a shot
var _hurt := 9.0                  # seconds since something last hit him
var _box := CollisionShape3D.new()
static var look_speed := 1.0       # settings
static var look_flip := false
static var shaky := true
static var follows := true         # with thumbs, the camera comes round after him by itself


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
	for a: Array in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]:           # the engine leaves these two to us
		var p := InputEventJoypadButton.new()
		p.button_index = a[1]
		p.device = -1
		if not InputMap.action_has_event(a[0], p):
			InputMap.action_add_event(a[0], p)


## The buttons he may move about, and which of them can never share: on foot, at the wheel.
const MOVABLE := [{"act": "Take, open, drive", "copy": "Copy a face", "run": "Run", "jump": "Jump", "sneak": "Sneak", "throw": "Toss a coin", "swap": "Guns", "reload": "Reload", "dance": "Dance"}, {"drift": "Handbrake", "horn": "Horn"}]
const PAD_NAMES := ["A", "B", "X", "Y", "Back", "Home", "Start", "L3", "R3", "L1", "R1", "Up", "Down", "Left", "Right"]
const SONY := ["Cross", "Circle", "Square", "Triangle", "Share", "PS", "Options"]
## Buttons in the order every browser lists them. A handheld's own pad is one no browser has a name for, so the engine takes
## the numbers as they come: L2 paused the game and the d-pad pointed the wrong way.
const PLAIN := ",Browser pad,a:b0,b:b1,x:b2,y:b3,leftshoulder:b4,rightshoulder:b5,lefttrigger:b6,righttrigger:b7,back:b8,start:b9,leftstick:b10,rightstick:b11,dpup:b12,dpdown:b13,dpleft:b14,dpright:b15,leftx:a0,lefty:a1,rightx:a2,righty:a3,platform:Web,"


static func plug(device: int, on := true) -> void:
	if on and OS.has_feature("web") and not Input.is_joy_known(device):
		Input.add_joy_mapping(Input.get_joy_guid(device) + PLAIN, true)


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
	if pad and STICK.has(a) and STICK[a][0] in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		return "L2" if STICK[a][0] == JOY_AXIS_TRIGGER_LEFT else "R2"
	var b := button(a, pad)
	if pad and b >= 0 and b < SONY.size() and RegEx.create_from_string("(?i)dual|playstation|ps[345]|wireless controller|sony").search(Input.get_joy_name(0)):
		return SONY[b]
	if b < 0 and not pad and MOUSE.has(a):
		return "Left mouse" if MOUSE[a] == MOUSE_BUTTON_LEFT else "Right mouse"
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
	for i in Input.get_connected_joypads():
		plug(i)
	if not Input.joy_connection_changed.is_connected(plug):
		Input.joy_connection_changed.connect(plug)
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
	_aim(touch.take_look() * (Vector2(0.0032, 0.0028) if gun.aiming else Vector2(0.0052, 0.0038)))
	var s := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if s.length() > 0.12:
		_aim(s * (0.45 + 0.55 * s.length()) * dt * Vector2(2.9, 2.1) * (0.5 if gun.aiming else 1.0))
	_idle_look += dt
	_shake = move_toward(_shake, 0.0, dt * (0.25 + _shake * 3.0))
	if car:
		_ride(dt)
		return
	var here := get_global_transform_interpolated().origin
	var going := Vector2(velocity.x, velocity.z).length()
	if follows and touch.active and _idle_look > 0.6 and going > 2.0 and touch.stick.length() > 0.3 and not gun.aiming and not game.out_of_play():
		var off := wrapf(atan2(-velocity.x, -velocity.z) - _yaw_to, -PI, PI)
		if absf(off) < 2.4:                               # coming towards us he means to: leave it
			_yaw_to = wrapf(_yaw_to + clampf(off, -1.2, 1.2) * (1.0 - exp(-0.9 * dt)), -PI, PI)
	yaw += wrapf(_yaw_to - yaw, -PI, PI) * (1.0 - exp(-42.0 * dt))
	pitch = lerpf(pitch, _pitch_to, 1.0 - exp(-42.0 * dt))
	# tied to him, as in Just Another Hero: nobody moves it but the player. Only steps and stairs are smoothed.
	_follow = Vector3(here.x, lerpf(_follow.y, here.y, 1.0 - exp(-(11.0 if is_on_floor() else 22.0) * dt)) if absf(here.y - _follow.y) < 2.5 else here.y, here.z)
	_fast = lerpf(_fast, smoothstep(JOG, RUN, going), 1.0 - exp(-4.0 * dt))
	_time += dt
	var turn := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
	body.watch = body.head() + turn * Vector3(0, 0, -20.0) if not game.scene else Vector3.INF      # he looks where you look
	_low = lerpf(_low, 0.42 if sneaking else 0.0, 1.0 - exp(-7.0 * dt))
	_sights = lerpf(_sights, (0.65 if body.one else 1.0) if gun.aiming else 0.0, 1.0 - exp(-13.0 * dt))
	_brawl = lerpf(_brawl, 1.0 if thief.fighting > 0.0 else 0.0, 1.0 - exp(-3.5 * dt))
	var head := _follow + Vector3(0.0, 1.55 - _low, 0.0)
	var pivot := head + Basis(Vector3.UP, yaw) * Vector3(lerpf(0.70 * _brawl, 0.78, _sights), 0.12 * _sights, 0.0)      # over the shoulder only to aim or to fight
	var space := get_world_3d().direct_space_state
	pivot = head + (pivot - head) * _clear(space, head, pivot - head)
	var back := turn * Vector3(0.0, 0.0, lerpf((3.2 if game.doors.now else 4.35) + 0.45 * _fast, 2.35, _sights))
	var room := _behind(space, pivot, back)
	_come(room, 7.0, dt)
	var eye := pivot + back * _room
	var tight := smoothstep(2.2, 0.7, back.length() * _room) if game.doors.now else 0.0     # a wall behind him: look past his ear instead of at his neck
	if tight > 0.0:
		var aside := Basis(Vector3.UP, yaw) * Vector3(0.34, 0.16, 0.0) * tight
		eye += aside * _clear(space, eye, aside)
	cam.global_transform = Transform3D(turn * Basis.from_euler(_jolt()), eye)
	cam.fov = lerpf(lerpf(60.0 if game.doors.now else 66.0, 72.0, _fast), Gun.KINDS[gun.now].get("zoom", 50.0) if gun.now else 50.0, _sights) + 10.0 * tight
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


## The same, for the long way back. A lamp post or a tree is no wall: with room on both sides of it the camera stays where it is.
func _behind(space: PhysicsDirectSpaceState3D, from: Vector3, by: Vector3) -> float:
	var room := _clear(space, from, by)
	if room < 1.0:
		var side := by.cross(Vector3.UP).normalized() * 0.55
		if _clear(space, from, side) == 1.0 and _clear(space, from, -side) == 1.0 and _clear(space, from + side, by) == 1.0 and _clear(space, from - side, by) == 1.0:
			return 1.0
	return room


## In quickly, out gently, never a leap.
func _come(room: float, out: float, dt: float) -> void:
	_room = maxf(lerpf(_room, room, 1.0 - exp(-(16.0 if room < _room else out) * dt)), _room - 9.0 * dt)


## The camera behind the car: lags in the corners, drops back and opens up with speed.
func _ride(dt: float) -> void:
	var at := car.get_global_transform_interpolated()
	var go := car.speed()
	var fast := clampf(absf(go) / 30.0, 0.0, 1.0)
	if _idle_look > 1.4:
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
	var room := _behind(get_world_3d().direct_space_state, pivot, back)
	_come(room, 4.5, dt)
	_time += dt
	cam.global_transform = Transform3D(turn * Basis.from_euler(_jolt() + Vector3(sin(_time * 31.0), cos(_time * 27.0), 0.0) * 0.0016 * _fast), pivot + back * _room)
	cam.fov = lerpf(62.0, 82.0, _fast)
	body.visible = _boarding != null and _boarding.is_running()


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


## Because the night is good. Again for a different one; walking stops it.
func dance() -> void:
	gun.draw("")
	sneaking = false
	dancing = (dancing + 1) % DANCES.size()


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
	dancing = -1
	var from := global_position - c.global_position
	if game.scene or from.length() > 4.5:
		body.visible = false
	else:                                                 # round to the door and down into the seat; the pedals wait for him
		var at := c.door(1.0) - c.global_position
		if from.distance_squared_to(c.door(-1.0) - c.global_position) < from.distance_squared_to(at):
			at = c.door(-1.0) - c.global_position
		body.rotation.y = atan2(-at.x, -at.z)
		body.play("enter", 0.62)
		_boarding = create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
		_boarding.tween_property(body, "position", at * 0.92, 0.18).from(from)
		_boarding.tween_property(body, "position", at * 0.22 + Vector3(0, 0.12, 0), 0.34).set_trans(Tween.TRANS_SINE)
		_boarding.tween_callback(func() -> void: body.visible = false; body.position = Vector3.ZERO)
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
	if _boarding:
		_boarding.kill()
	body.visible = true
	body.position = Vector3.ZERO
	if not game.scene and c.velocity.length() < 4.0:
		body.play("leave", 0.5)
		create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS).tween_property(body, "position", Vector3.ZERO, 0.3).from((c.global_position - out) * Vector3(0.6, 0, 0.6))
	Fx.beams = Projection(Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO)
	Sound.play("door", -8.0)


func hurt(by: float, push := Vector3.ZERO) -> void:
	if game.out_of_play():
		return
	health -= by * (0.55 if game.own.has("vest") else 1.0)
	_hurt = 0.0
	shake(0.12)
	velocity += push
	dancing = -1
	if not body.playing("roll"):
		body.play("stagger", 0.42)
	Sound.play("thud", -4.0)
	if health <= 0.0:
		body.down = true
		gun.draw("")
		game.knocked_out()


func _drive(dt: float) -> void:
	var s := Input.get_axis("left", "right")
	if absf(touch.stick.x) > 0.06:
		s = signf(touch.stick.x) * pow(absf(touch.stick.x), 1.4)
	var busy := game.out_of_play() or _boarding and _boarding.is_running()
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
	_pitch_to = clampf(_pitch_to - by.y, -1.12, 0.75)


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
		touch.observe_run_state(false, false)
		_drive(dt)
		return
	var want := Input.get_vector("left", "right", "forward", "back")
	if touch.stick.length() > 0.05:
		want = touch.stick
	_eased = 0.0 if want.length() > 0.1 else _eased + dt
	if slow or game.out_of_play() or body.down:
		want = Vector2.ZERO
	if not game.shadows.den.is_empty():
		_run_on = false
		touch.observe_run_state(false, false)
		game.shadows.lurk(want, dt)
		return
	var towing := game.shadows.dragging != null
	if Input.is_action_just_pressed("sneak") and not towing:
		if _run_on and is_on_floor() and _tuck <= 0.0 and Vector2(velocity.x, velocity.z).length() > 4.8:      # at a run he goes down feet first
			_tuck = 0.72
			_tuck_way = Vector3(velocity.x, 0, velocity.z).normalized()
			body.play("glide", 0.72)
			Sound.play("whoosh", -9.0, 0.6)
		else:
			sneaking = not sneaking
		_run_on = false
	if Input.is_action_just_pressed("run") and not towing and not (sneaking and Input.is_action_pressed("throw")):
		sneaking = false
		_run_on = not _run_on if not Input.is_key_pressed(KEY_SHIFT) else true
		gun.casual = false                                 # nobody sprints with one arm held out
	if touch.rush and not towing:                          # the thumb at the edge of the ring
		sneaking = false
		_run_on = true
		if not _rushed:
			gun.casual = false
	_rushed = touch.rush
	# only letting go stops him: a stick on its way across the middle, a raised arm or full hands do not
	if _eased > 0.25 or Input.is_action_just_released("run") and not Input.is_key_pressed(KEY_SHIFT) and Input.get_connected_joypads().is_empty() and not touch.active:
		_run_on = false
	body.sneaking = sneaking
	# stand still on the dance floor and he dances: one more face in the crowd
	_still = _still + dt if want.length() < 0.1 and not slow and not sneaking and game.party.on_floor(global_position) and thief.torn == 0.0 else 0.0
	if Input.is_action_just_pressed("dance") and not game.out_of_play():
		dance()
	if want.length() > 0.1 or not is_on_floor() or sneaking or gun.now or thief.fighting > 0.0 or game.out_of_play():
		dancing = -1
	if dancing >= 0:
		game.gigs.busk(dt)
	body.act = pose if game.scene else DANCES[dancing] if dancing >= 0 else Avatar.GROOVE if _still > 0.7 else Avatar.STAND
	# Observe ordinary locomotion without altering gameplay.
	touch.observe_run_state(_run_on, not slow and not game.out_of_play() and not body.down and not towing and not gun.aiming and not sneaking and _tuck <= 0.0 and not Input.is_action_just_pressed("run") and not Input.is_action_just_pressed("sneak"))
	var top := 1.5 if towing else (lerpf(WALK, JOG, smoothstep(0.55, 0.95, want.length())) if gun.light() and not Input.is_action_pressed("aim") else 2.5) if gun.aiming else RUN if _run_on else WALK * 1.15 if sneaking else lerpf(WALK, JOG, smoothstep(0.55, 0.95, want.length()))
	if game.own.has("pulse") and not gun.aiming and not towing:
		top *= 1.12
	var dir := (Basis(Vector3.UP, yaw) * Vector3(want.x, 0.0, want.y)).normalized() * minf(want.length() / 0.55, 1.0)
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	var grip := (13.0 if want.length() > 0.1 else 17.0) if is_on_floor() else 5.0         # metres per second, per second: he has weight
	flat = flat.move_toward(dir * top, grip * dt)
	_coyote = 0.12 if is_on_floor() else _coyote - dt
	_early = 0.14 if Input.is_action_just_pressed("jump") and not slow else _early - dt
	if _tuck > 0.0:
		_tuck -= dt
		var glide := body.playing("glide")
		flat = _tuck_way * lerpf(3.4 if glide else 4.6, 8.6 if glide else 6.4, clampf(_tuck / 0.72, 0.0, 1.0))
		if _tuck <= 0.0 and glide:
			sneaking = want.length() < 0.6
			_run_on = not sneaking
	elif gun.aiming and _early > 0.0 and want.length() > 0.3 and is_on_floor():
		_early = 0.0
		_tumble(dir)
	var free := _over.is_empty() and _tuck <= 0.0 and not towing and not slow and not gun.aiming
	if free and want.length() > 0.3:
		var way := {}
		if is_on_floor():
			if _early > 0.0 or _run_on and flat.length() > 4.5:
				way = _ledge(dir.normalized(), _early > 0.0)
		elif velocity.y < 2.6 and Input.is_action_pressed("jump") or _early > 0.0:      # in the air: he grabs what he can reach
			way = _ledge(dir.normalized(), true)
		if way:
			_go_over(way)
	if free and Engine.get_physics_frames() % 9 == 0:
		ahead = {"climb": "CLIMB", "slide": "SLIDE", "vault": "VAULT", "kong": "VAULT"}.get(_ledge(body.global_basis.z.normalized(), true).get("how", ""), "") if is_on_floor() else ""
	if _over:
		_climb(dt)
		return
	velocity = Vector3(flat.x, velocity.y - GRAVITY * dt, flat.z)
	if _early > 0.0 and _coyote > 0.0 and not towing:
		velocity.y = JUMP * (1.14 if game.own.has("pulse") else 1.0)
		_early = 0.0
		_coyote = 0.0
	_fall = minf(_fall, velocity.y) if not is_on_floor() else 0.0
	var was := is_on_floor()
	_step_up(flat, dt)
	if body.act != Avatar.SIT:                 # a seat would push him off itself
		move_and_slide()
	body.position.y = lerpf(body.position.y, 0.0, 1.0 - exp(-14.0 * dt))
	if is_on_floor() and not was and _fall < -3.0:
		if _fall < -9.0 and flat.length() > 2.0 and not towing:
			_tumble(flat)
		else:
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
func _ray(a: Vector3, b: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 9, [get_rid()]))


## What is in front of him that he could get over, and how. Low things he takes at a run; anything he could get his hands on
## top of when the player asks for it; and a car is there to be slid across.
func _ledge(dir: Vector3, asked: bool) -> Dictionary:
	var wall := {}
	for h: float in [0.44, 0.85, 1.20]:                     # a railing may have nothing down there
		wall = _ray(global_position + Vector3(0, h, 0), global_position + Vector3(0, h, 0) + dir * (1.05 if asked else 0.85))
		if wall:
			break
	if not wall or absf(wall.normal.y) > 0.5 or wall.normal.dot(-dir) < (0.5 if asked else 0.75):
		return {}
	var fast := maxf(Vector2(velocity.x, velocity.z).length(), 2.6)
	if wall.collider is Car:
		return _across(wall.collider, wall, fast)
	var tall := 1.42 if not asked or game.doors.now else 2.5 if is_on_floor() else 2.2
	var edge: Vector3 = wall.position
	var feet := global_position.y
	var into := (Vector2(edge.x, edge.z) - Vector2(global_position.x, global_position.z)).length() + 0.3
	var clear := func(y: float) -> bool: return _ray(Vector3(global_position.x, y, global_position.z), Vector3(global_position.x, y, global_position.z) + dir * into).is_empty()
	var up := Vector3(edge.x, feet + tall + 0.08, edge.z) + dir * 0.10
	var top: Dictionary = _ray(up, Vector3(up.x, edge.y, up.z))
	var height: float = top.position.y if top and top.normal.y > 0.7 else 0.0
	if height == 0.0:                                       # as thin as paper: feel for the top of it
		if not clear.call(feet + tall):
			return {}
		var a := edge.y
		height = feet + tall
		for i in 5:
			var mid := (a + height) * 0.5
			if clear.call(mid):
				height = mid
			else:
				a = mid
	if height - feet > tall or not clear.call(height + 0.12):
		return {}
	var end: Vector3 = edge + dir * 0.45
	end.y = height + 0.02
	var over := false
	for far: float in [0.12, 0.35, 0.65, 0.95]:                  # thin enough to go right over?
		if not _ray(Vector3(edge.x, height + 0.3, edge.z) + dir * far, Vector3(edge.x, height - 0.4, edge.z) + dir * far):
			end = edge + dir * (far + 0.36)
			end.y = maxf(height - 0.45, feet)
			over = true
			break
	if over and not asked and not _ray(end + Vector3(0, 0.4, 0), end - Vector3(0, 3.0, 0)):
		return {}                                           # nobody runs off a roof by accident
	var room := PhysicsShapeQueryParameters3D.new()
	room.shape = SphereShape3D.new()
	room.shape.radius = 0.27
	room.collision_mask = 11
	room.exclude = [get_rid()]
	for at: Vector3 in [Vector3(edge.x, height + 0.55, edge.z), Vector3(end.x, height + 0.55, end.z), Vector3(end.x, height + 1.35, end.z)]:
		room.transform.origin = at
		if get_world_3d().direct_space_state.intersect_shape(room, 1):
			return {}
	var how := "climb" if height - feet > 1.42 else "kong" if fast > 5.0 and height - feet > 0.62 else "vault"
	return {"from": global_position, "end": end, "top": height, "how": how, "face": edge - dir * 0.32, "out": dir * (1.6 if how == "climb" else maxf(fast * 0.9, 2.8)),
		"secs": 0.62 + 0.22 * (height - feet - 1.42) if how == "climb" else clampf(global_position.distance_to(end) / fast, 0.40 if how == "kong" else 0.34, 0.60)}


## Over the hood on one hip. From the side only, and only when it is standing still.
func _across(c: Car, wall: Dictionary, fast: float) -> Dictionary:
	var out: Vector3 = wall.normal * Vector3(1, 0, 1)
	if absf(c.speed()) > 1.5 or absf(out.normalized().dot(c.global_basis.z.normalized())) < 0.8:
		return {}
	var at := c.to_local(wall.position)
	var top: float = 0.98 if absf(at.x) > c._of.half.x * 0.36 and c._of.tall < 1.75 else c._of.tall
	if top > 1.75:
		return {}
	var dir := -out.normalized()
	var end: Vector3 = wall.position + dir * (c._of.half.y * 2.0 + 0.50)
	end.y = global_position.y
	var room := PhysicsShapeQueryParameters3D.new()
	room.shape = SphereShape3D.new()
	room.shape.radius = 0.27
	room.collision_mask = 9
	room.exclude = [get_rid(), c.get_rid()]
	for h: float in [0.6, 1.3]:
		room.transform.origin = end + Vector3(0, h, 0)
		if get_world_3d().direct_space_state.intersect_shape(room, 1):
			return {}
	return {"from": global_position, "end": end, "top": c.global_position.y + top, "how": "slide", "face": wall.position, "out": dir * maxf(fast * 0.85, 3.4), "secs": clampf(global_position.distance_to(end) / maxf(fast, 5.4), 0.46, 0.70)}


## Off he goes.
func _go_over(way: Dictionary) -> void:
	_over = way
	_over_for = 0.0
	body.vault = 0.0
	if way.how != "vault":
		body.play(way.how, way.secs)
	Sound.play("whoosh", -10.0, 0.8)


func _climb(dt: float) -> void:
	_over_for = minf(_over_for + dt / _over.secs, 1.0)
	_early = 0.0
	var u := _over_for
	var at: Vector3 = _over.from.lerp(_over.end, u)
	match _over.how:
		"climb":                                                    # hands on it, chest up to it, a knee over
			var hang := maxf(_over.from.y, _over.top - 2.02)
			at = _over.from.lerp(_over.face, smoothstep(0.0, 0.18, u)).lerp(_over.end, smoothstep(0.52, 1.0, u))
			at.y = lerpf(lerpf(_over.from.y, hang, smoothstep(0.0, 0.20, u)), _over.top - 0.42, smoothstep(0.24, 0.66, u))
			at.y = lerpf(at.y, _over.end.y, smoothstep(0.68, 0.96, u))
		"slide":
			at.y = lerpf(lerpf(_over.from.y, _over.top - 0.80, smoothstep(0.0, 0.28, u)), _over.end.y, smoothstep(0.74, 1.0, u))
		_:                                                           # his knees clear it, no more
			var clears := 0.52 if _over.how == "kong" else 0.40
			at.y = lerpf(_over.from.y, _over.top - clears, smoothstep(0.0, 0.45, u)) if u < 0.45 else lerpf(_over.top - clears, _over.end.y, smoothstep(0.5, 1.0, u))
	global_position = at
	velocity = _over.out
	body.velocity = velocity
	body.grounded = true
	body.vault = u if _over.how == "vault" else 0.0
	body.rotation.y = lerp_angle(body.rotation.y, atan2(velocity.x, velocity.z), 1.0 - exp(-14.0 * dt))
	if u >= 1.0:
		_over = {}
		body.vault = 0.0
		_coyote = 0.0


## Head over heels in the direction he is going: off a high roof, or out of somebody's sights.
func _tumble(dir: Vector3) -> void:
	_tuck = 0.62
	_tuck_way = dir.normalized()
	body.play("roll", 0.62)
	Sound.play("fall", -9.0, 1.2)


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
