class_name Avatar extends Node3D
## Miles's body: looks, and motion worked out from how fast he is really going.

const DIR := "res://assets/miles/"
const STRIDE_WALK := 1.45    # metres covered by one full step cycle
const STRIDE_RUN := 3.1
const KNUCKLE := Vector3(0.0497, -0.1154, -0.9921)      # the line across his left knuckles

var speed := 0.0             # metres per second along the ground
var turn := 0.0              # how hard he is turning, -1..1
var climb := 0.0             # vertical speed
var grounded := true
var skel: Skeleton3D
var _bone := {}
var _phase := 0.0
var _t := 0.0
var _run := 0.0
var _move := 0.0
var _air := 0.0
var _land := 0.0
var _lean := 0.0


func _ready() -> void:
	var body: Node3D = load(DIR + "miles.glb").instantiate()
	add_child(body)
	skel = body.find_children("*", "Skeleton3D", true, false)[0]
	for i in skel.get_bone_count():
		_bone[skel.get_bone_name(i)] = i
	var mesh: MeshInstance3D = skel.find_children("*", "MeshInstance3D", true, false)[0]
	for i in mesh.mesh.get_surface_count():
		var kind := mesh.mesh.surface_get_material(i).resource_name
		var m := ShaderMaterial.new()
		m.shader = load("res://player/toon.gdshader")
		m.set_shader_parameter("tex", load({"body": DIR + "miles_body.png", "hair": DIR + "miles_loc.png", "eye": DIR + "miles_eye.png"}.get(kind, "res://assets/westbrook/plain.png")))
		m.set_shader_parameter("gloss", {"metal": 0.55, "eye": 0.0, "hair": 0.0}.get(kind, 0.0))
		mesh.set_surface_override_material(i, m)


func _turn(bone: String, x: float, y := 0.0, z := 0.0) -> void:
	skel.set_bone_pose_rotation(_bone[bone], Quaternion.from_euler(Vector3(x, y, z)))


func land(hard: float) -> void:
	_land = clampf(hard, 0.25, 1.0)


func _process(dt: float) -> void:
	_t += dt
	_move = lerpf(_move, clampf(speed / 1.6, 0.0, 1.0), 1.0 - exp(-10.0 * dt))
	_run = lerpf(_run, smoothstep(2.6, 5.2, speed), 1.0 - exp(-7.0 * dt))
	_air = lerpf(_air, 0.0 if grounded else 1.0, 1.0 - exp(-(16.0 if grounded else 11.0) * dt))
	_land = move_toward(_land, 0.0, dt * 3.2)
	_lean = lerpf(_lean, turn, 1.0 - exp(-6.0 * dt))
	_phase = fposmod(_phase + speed * dt / lerpf(STRIDE_WALK, STRIDE_RUN, _run) * TAU, TAU)
	var go := _move * (1.0 - _air)
	var breath := sin(_t * 1.7)
	var bounce := 0.0
	for side in [1.0, -1.0]:
		var n: String = "L" if side > 0.0 else "R"
		var p := _phase + (0.0 if side > 0.0 else PI)
		var s := sin(p)
		var c := cos(p)
		# leg: the thigh swings, the knee folds as the foot comes through, the ankle keeps the sole level and pushes off
		var thigh := lerpf(0.46 * s + 0.06, 0.82 * s + 0.30, _run) * go
		var knee := lerpf(0.10 + 0.92 * pow(maxf(c, 0.0), 1.6), 0.34 + 1.55 * pow(maxf(sin(p + 1.25), 0.0), 1.5), _run) * go
		var push := lerpf(0.42, 0.75, _run) * pow(maxf(-sin(p + 0.35), 0.0), 3.0) * go
		var squash := _land * 0.55 + 0.03 * (1.0 - go)
		thigh += squash * 0.95 + _air * (0.75 if side > 0.0 else 0.15)
		knee += squash * 1.9 + _air * (1.15 if side > 0.0 else 0.65)
		_turn("Leg" + n, -thigh, 0.0, side * (0.05 - 0.09 * go))
		_turn("Shin" + n, knee)
		_turn("Foot" + n, thigh - knee + push * 1.2 + _air * 0.55 - 0.20 * maxf(s, 0.0) * go, side * 0.05)
		_turn("Toe" + n, -push * 0.85)
		# arm: opposite the leg, hangs close, folds up for the run
		var swing := lerpf(0.42, 0.85, _run) * -s * go
		var elbow := lerpf(0.20 + 0.18 * maxf(-s, 0.0), 1.35 + 0.25 * -s, _run * go) + 0.10 * (1.0 - go)
		var out := lerpf(0.30, 0.17, _run * go) - 0.55 * _air
		_turn("Arm" + n, -swing + 0.05 + 0.10 * _run * go - _air * 0.35, 0.0, -side * (out + 0.012 * breath))
		_turn("ForeArm" + n, -elbow - _air * 0.35, side * -0.25 * _run * go, 0.0)
		_turn("Hand" + n, -0.06, 0.0, side * 0.05)
		var curl := lerpf(0.30, 1.15, _run * go)
		var knuckle := Vector3(KNUCKLE.x, KNUCKLE.y * side, KNUCKLE.z * side)
		skel.set_bone_pose_rotation(_bone["Fingers" + n], Quaternion(knuckle, curl))
		skel.set_bone_pose_rotation(_bone["Tips" + n], Quaternion(knuckle, curl * 1.15 + 0.1))
	for side in [1.0, -1.0]:                                      # shoulders carried wide and square
		var b: int = _bone["ArmL" if side > 0.0 else "ArmR"]
		skel.set_bone_pose_position(b, skel.get_bone_rest(b).origin + Vector3(0.028 * side, 0.014 + 0.003 * breath, 0.0))
	var sway := sin(_phase)
	var slow := sin(_t * 0.55)
	var tilt := (0.035 + 0.17 * _run) * go
	_turn("Hips", tilt * 0.4 + _land * 0.22, sway * 0.12 * go, 0.045 * cos(_phase) * go * (1.0 - _run) + 0.025 * slow * (1.0 - go) - _lean * 0.10 * go)
	_turn("Spine", tilt * 0.4 + 0.02 * breath * 0.4, -sway * 0.08 * go, -0.03 * cos(_phase) * go - 0.02 * slow * (1.0 - go))
	_turn("Chest", tilt * 0.35 + 0.018 * breath + _land * 0.18, -sway * (0.13 + 0.10 * _run) * go, -_lean * 0.06 * go)
	_turn("Neck", -tilt * 0.4 - _land * 0.1, sway * 0.06 * go)
	_turn("Head", -tilt * 0.6 - 0.02 * breath - 0.03, sway * 0.07 * go + _lean * 0.22 + 0.16 * sin(_t * 0.37) * (1.0 - go), 0.03 * slow * (1.0 - go))
	# put the lower foot on the floor, so he never floats or sinks; running leaves the ground a little
	bounce = 0.075 * _run * go * absf(sin(_phase + 0.5))
	var low := 1.0
	skel.set_bone_pose_position(_bone.Hips, skel.get_bone_rest(_bone.Hips).origin)
	for n in ["L", "R"]:
		low = minf(low, minf(skel.get_bone_global_pose(_bone["Foot" + n]).origin.y - 0.11, skel.get_bone_global_pose(_bone["Toe" + n]).origin.y - 0.03))
	skel.set_bone_pose_position(_bone.Hips, skel.get_bone_rest(_bone.Hips).origin + Vector3(0.022 * cos(_phase) * go * (1.0 - _run), -low * (1.0 - _air) + bounce, 0.0))
