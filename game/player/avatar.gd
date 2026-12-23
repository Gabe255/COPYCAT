class_name Avatar extends Node3D
## A person's body: looks, and motion worked out from how they are really moving.
## Legs follow measured human gait (hip, knee, foot angles over one step cycle) and the standing foot is
## locked to the ground, so feet never skate at any speed.

## One value every 5% of the cycle, starting as the heel lands. Degrees; pitch is the sole's angle, toes down positive.
const HIP := [
	[28, 27, 23, 18, 12, 6, 1, -4, -8, -11, -11, -8, -1, 9, 18, 25, 30, 32, 31, 29],
	[34, 33, 28, 20, 11, 2, -5, -10, -11, -7, 2, 13, 25, 34, 41, 45, 46, 44, 41, 37],
	[38, 32, 20, 6, -8, -18, -21, -17, -5, 12, 31, 48, 61, 69, 72, 71, 66, 58, 50, 43]]
const KNEE := [
	[4, 10, 16, 18, 16, 12, 9, 6, 5, 7, 12, 22, 37, 51, 60, 61, 52, 36, 18, 6],
	[16, 27, 37, 40, 36, 28, 20, 17, 24, 42, 64, 83, 95, 98, 92, 78, 58, 38, 22, 14],
	[20, 30, 34, 29, 21, 17, 27, 52, 80, 103, 118, 124, 120, 108, 90, 68, 47, 29, 19, 16]]
const PITCH := [
	[-18, -8, 0, 0, 0, 0, 0, 0, 2, 8, 18, 32, 50, 55, 45, 28, 12, 0, -10, -16],
	[-4, 0, 0, 0, 6, 18, 36, 54, 68, 78, 82, 78, 66, 52, 38, 26, 15, 7, 0, -4],
	[6, 2, 6, 20, 40, 60, 76, 88, 96, 98, 92, 80, 66, 52, 40, 30, 22, 16, 12, 9]]
## walk, jog, sprint: speed, share of the cycle on the ground, where the ball of the foot lands and leaves (metres ahead of the hip)
const PACE := [1.5, 3.4, 6.4]
const DUTY := [0.61, 0.36, 0.26]
const LANDS := [0.49, 0.36, 0.36]
const LEAVES := [-0.31, -0.46, -0.52]
const SINK := [-0.030, -0.070, -0.080]     # hip height, how much it bobs, and when it is lowest
const BOB := [0.017, 0.042, 0.036]
const LOWEST := [0.05, 0.17, 0.12]
const HIP_YAW := [5.0, 7.0, 10.0]
const CHEST_YAW := [6.0, 11.0, 15.0]
const HIP_ROLL := [3.5, 3.0, 2.5]
const LEAN := [2.0, 6.0, 12.0]
const ARM_MID := [3.0, -10.0, -10.0]
const ARM_SWING := [20.0, 32.0, 50.0]
const ELBOW := [16.0, 86.0, 92.0]
const ELBOW_SWING := [8.0, 12.0, 20.0]
const ARM_OUT := [15.0, 16.0, 14.0]
const THIGH := 0.390
const SHIN := 0.431
const KNUCKLE := Vector3(0.0497, -0.1154, -0.9921)      # the line across the left knuckles

var who := "miles/miles"          # which body, under assets/
var young := false                # the same body, sixteen years ago
var skin := "_body"               # which of its looks
var fresh := true                # newly dressed
var velocity := Vector3.ZERO     # real movement, world space
var grounded := true
var skel: Skeleton3D
var stride_phase := 0.0
var steps := 0                   # counts footfalls, for sounds
var sneaking := false
enum { STAND, GROOVE, SWAY, BOUNCE, DECKS, TALK, CUP, HANDS, COWER, SIT }
var act := STAND                 # what he does when he is not going anywhere
var _dance := 0.0
enum { LOOSE, POCKETS, ONE_POCKET, BELT, CROSSED }
var manner := LOOSE              # what his arms do while he stands about
const MANNERS := [Vector4(0.02, 0.34, 0.34, 0.10), Vector4(-0.20, 0.86, 0.26, 0.26), Vector4(-0.20, 0.86, 0.26, 0.26), Vector4(-0.20, 1.28, 0.08, 0.74), Vector4(0.16, 1.50, 0.16, 0.92)]      # arm forward, elbow, arm in, turned across
var reach := 0.0                 # set to 1 to put a hand out and take it back
var aiming := false              # both hands on a gun, pointing it
var aim_pitch := 0.0             # up is positive
var twist := 0.0                 # how far his chest is turned from his hips
var backward := false            # walking backwards
var down := false                # knocked off his feet
var held := false                 # somebody has them under the arms
var tow := 0.0                     # and this one is doing the pulling
var on_back := true
var snug := false                # tucked in
var _held := 0.0
var kick := 0.0                  # recoil, set to 1 by a shot
var punch := 0.0                 # set to 1 to swing, with the arm below
var left := false
var big := false                 # and this one is a boot
var vault := 0.0                 # how far over a wall he is, 0 to 1
## Things done in one go, laid over the walk. Each row: when; hips up (cm), pitch, roll, turn; spine, head;
## left thigh, knee; right thigh, knee; left arm forward, elbow, out; right arm. Degrees, against the hips and chest.
const MOVES := {
	"kong": [[0.0, 0, 18, 0, 0, 5, 0, 40, 60, -20, 50, -35, 30, 10, -35, 30, 10], [0.24, 4, 58, 0, 0, 10, -35, -18, 45, -10, 35, 128, 8, 4, 128, 8, 4], [0.50, 14, 66, 0, 0, 22, -40, 118, 122, 112, 116, 82, 6, 6, 82, 6, 6],
		[0.74, 8, 26, 0, 0, 12, -10, 104, 78, 98, 70, -28, 14, 16, -28, 14, 16], [1.0, 0, 10, 0, 0, 5, 0, 48, 40, -12, 30, 20, 60, 10, -20, 60, 10]],
	"slide": [[0.0, 0, 6, 0, 0, 5, 0, 60, 70, -15, 30, 20, 50, 15, -20, 50, 15], [0.26, 4, -40, 12, 10, 18, 22, 62, 22, 48, 62, -44, 12, 34, 62, 48, 46], [0.72, 2, -46, 14, 12, 22, 26, 58, 10, 40, 70, -52, 8, 38, 70, 30, 52],
		[0.90, 0, -12, 4, 0, 10, 8, 52, 40, 20, 40, -10, 30, 20, 40, 50, 24], [1.0, 0, 8, 0, 0, 5, 0, 30, 40, -10, 25, 10, 60, 10, -10, 60, 10]],
	"climb": [[0.0, 0, 2, 0, 0, -4, -18, 24, 50, -4, 24, 150, 30, 6, 150, 30, 6], [0.20, 0, -4, 0, 0, -8, -26, 10, 26, -6, 34, 176, 6, 4, 176, 6, 4], [0.46, 0, 10, 0, 0, 6, -12, 88, 112, 6, 40, 112, 104, 14, 112, 104, 14],
		[0.68, 0, 46, 0, 0, 18, -30, 122, 128, 18, 46, 46, 30, 12, 46, 30, 12], [0.86, -30, 38, 0, 0, 16, -22, 96, 112, 70, 98, 30, 34, 16, 34, 40, 16], [1.0, 0, 8, 0, 0, 4, 0, 20, 26, 4, 14, 10, 30, 8, 10, 30, 8]],
	"roll": [[0.0, -16, 26, 0, 0, 10, 10, 66, 82, 40, 70, 74, 60, 10, 74, 60, 10], [0.16, -46, 74, 0, 0, 34, 44, 106, 118, 96, 112, 108, 46, 6, 108, 46, 6], [0.42, -56, 176, 0, 0, 44, 52, 128, 134, 124, 130, 66, 92, 6, 66, 92, 6],
		[0.66, -60, 276, 0, 0, 40, 46, 126, 134, 118, 128, 60, 92, 6, 60, 92, 6], [0.84, -44, 342, 0, 0, 22, 16, 104, 116, 76, 104, 40, 60, 14, 50, 50, 14], [1.0, 0, 372, 0, 0, 5, 0, 40, 46, -8, 30, 20, 60, 10, -20, 60, 10]],
	"glide": [[0.0, -20, 0, 0, 0, 8, 0, 60, 60, 20, 70, 10, 40, 14, 20, 50, 14], [0.16, -70, -42, -8, 0, 24, 26, 46, 6, 30, 116, -46, 14, 30, 58, 44, 40], [0.80, -70, -40, -8, 0, 24, 26, 48, 8, 34, 116, -44, 16, 30, 52, 50, 36], [1.0, -30, 14, 0, 0, 12, 0, 84, 96, 46, 92, 30, 50, 12, 30, 50, 12]],
	"shoot": [[0.0, 0, 4, 0, 0, 4, 0, 10, 14, 4, 12, 40, 92, 8, 40, 92, 8], [0.28, -15, 14, 0, 0, 10, -8, 46, 74, 38, 70, 62, 112, 8, 62, 112, 8], [0.52, 3, -4, 0, 0, -6, -22, 4, 4, 0, 4, 142, 64, 8, 142, 72, 8], [0.63, 16, -4, 0, 0, -8, -24, 0, 0, -8, 6, 150, 30, 12, 172, 8, 4], [0.84, 3, 0, 0, 0, -4, -18, 10, 16, 0, 12, 104, 40, 16, 164, 14, 4], [1.0, 0, 2, 0, 0, 2, -6, 10, 14, 4, 12, 20, 40, 10, 60, 44, 8]],
	"draw": [[0.0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 8, 20, 6, 10, 30, 8], [0.36, 0, 0, 0, 0, 3, 8, 0, 0, 0, 0, 14, 30, 8, -44, 84, 20], [0.52, 0, 0, 0, 0, 3, 6, 0, 0, 0, 0, 16, 34, 8, -38, 88, 18], [1.0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 20, 40, 8, 48, 74, 8]],
	"unsling": [[0.0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 8, 20, 6, 10, 30, 8], [0.38, 0, 0, 0, 0, 5, 4, 0, 0, 0, 0, 24, 60, 8, 158, 128, 16], [0.52, 0, 0, 0, 0, 5, 4, 0, 0, 0, 0, 34, 70, 6, 150, 126, 14], [1.0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 50, 74, 2, 44, 70, 10]],
	"enter": [[0.0, 0, 4, 0, 0, 2, 0, 10, 14, -6, 12, 10, 20, 8, 30, 40, 10], [0.30, -10, 30, 0, 10, 20, 14, 78, 92, -4, 26, 20, 50, 14, 72, 40, 22], [0.62, -38, 22, 0, 26, 18, 18, 96, 88, 40, 84, 54, 50, 12, 60, 66, 18], [1.0, -48, 4, 0, 0, 6, 0, 92, 84, 90, 86, 66, 40, 8, 66, 40, 8]],
	"leave": [[0.0, -48, 4, 0, 0, 6, 0, 92, 84, 90, 86, 40, 60, 10, 40, 60, 10], [0.36, -28, 34, 0, 0, 22, -8, 74, 60, 34, 84, -16, 34, 24, 30, 70, 20], [0.70, -6, 20, 0, 0, 12, -4, 16, 24, 26, 44, 4, 30, 16, 12, 36, 14], [1.0, 0, 2, 0, 0, 2, 0, 6, 8, 0, 6, 8, 18, 7, 8, 18, 7]],
	"touch": [[0.0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 8, 16, 6, 30, 60, 6], [0.30, 0, 0, 0, 0, 5, 2, 0, 0, 0, 0, 4, 18, 8, 84, 24, 4], [0.72, 0, 0, 0, 0, 6, 4, 0, 0, 0, 0, 4, 18, 8, 86, 20, 4], [1.0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 8, 16, 6, 20, 30, 6]],
	"stagger": [[0.0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 30, 60, 20, 30, 60, 20], [0.22, 0, 0, 0, 0, -26, -24, 0, 0, 0, 0, 52, 70, 44, 38, 84, 40], [0.60, 0, 0, 0, 0, 14, 16, 0, 0, 0, 0, 40, 96, 16, 60, 108, 10], [1.0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 24, 6, 10, 24, 6]]}
const ABOVE := ["touch", "stagger", "draw", "unsling"]                # only from the waist up: the legs have their own business
var _move := ""
var _move_at := 1.0
var _move_secs := 1.0
var gun: MeshInstance3D
var _gun_kind := ""
var one := false                  # holding it out in one hand
var loading := 0.0                # how far through a reload
var loot := 0.0                   # how full the bag in his left hand is
var bag: MeshInstance3D
var _one := 0.0
var _slung := 0.0                 # the bag goes on his back when the gun needs both hands
var _aim := 0.0
var _down := 0.0
var _turn := 0.0
var _spin := 0.0                  # how fast he is turning, and which way he faced a moment ago
var _faced := 0.0
var _low := 0.0
static var speaker: Avatar       # whoever is talking in a scene; everyone near turns to them
static var spoke: Avatar         # and who it was before
var watch := Vector3.INF         # what his eyes are on
static var loud := -1.0            # how loud the recording is right now, 0 to 1; below 0 when nothing is playing
var chat := 0.0                  # seconds of talking left
var _look := Vector2.ZERO
var _saw := Vector2.ZERO
var _glance_in := 1.0
var _blink := randf() * 4.0
var _jaw := 0.0
const MOODS := [[Vector4.ZERO, 0.0, 0.0], [Vector4(1.0, 0.75, 0.0, 1.0), 0.16, 0.0], [Vector4(1.0, 0.45, 0.1, 0.0), 0.36, 0.30], [Vector4(-0.35, 0.8, -0.2, 0.8), 0.10, 0.0],
	[Vector4(-0.35, 1.0, 0.45, 0.0), 0.0, 0.42], [Vector4(-0.45, -0.55, -0.9, 0.0), 0.20, 0.0]]      # calm, smirk, laugh, think, shock, focus: the face, the lids, the jaw
var mood := 0                    # one of those, for as long as this lasts
var feels := 0.0
var _mood := Vector4.ZERO
var _lids := 0.0
var _hang := 0.0
var _hair := Vector3.ZERO
var _hair_v := Vector3.ZERO
var _head_was := Vector3.INF
var _part := {}
var _mats: Array[ShaderMaterial] = []
var _bone := {}
var _rest := {}
var _t := randf() * 40.0
var _go := 0.0
var _pace := 0.0
var _air := 0.0
var _land := 0.0
var _push := Vector2.ZERO        # sideways and forward acceleration, smoothed
var _was := Vector3.ZERO
var _smooth := 0.0


const FACE := Vector3(0, 1.70, 0.018)
const CUP_AT := Vector3(-0.09, -0.06, 0.05)


func _ready() -> void:
	wear(who, skin)
	_dance = 0.0 if act == STAND else 1.0
	add_to_group("avatars")


## Become this body, in the middle of whatever he was doing.
func wear(new_who: String, new_skin: String) -> void:
	who = new_who
	skin = new_skin
	for old in get_children():
		old.queue_free()
	_mats.clear()
	_part.clear()
	_head_was = Vector3.INF
	fresh = true
	gun = null
	bag = null
	scale = Vector3.ONE * {"jade/jade": 0.92, "crew/lex": 0.92, "crew/elena": 0.95, "crew/dre": 1.05, "people/lady": 0.93, "people/sun": 0.93, "people/mom": 0.93}.get(who, 1.0) * (0.62 if young else 1.0)
	var body: Node3D = load("res://assets/%s.glb" % who).instantiate()
	add_child(body)
	skel = body.find_children("*", "Skeleton3D", true, false)[0]
	for i in skel.get_bone_count():
		_bone[skel.get_bone_name(i)] = i
		_rest[skel.get_bone_name(i)] = skel.get_bone_rest(i).origin
	if young or who == "crew/dre":                             # a child's head, and one that has to match those shoulders
		skel.set_bone_pose_scale(_bone.Head, Vector3.ONE * (1.48 if young else 1.07))
	var mesh: MeshInstance3D = skel.find_children("*", "MeshInstance3D", true, false)[0]
	if young:
		mesh.mesh = _younger(mesh.mesh)
	dress(mesh)
	if _gun_kind:
		hold(_gun_kind)


## The same face before it grew: big eyes, a button nose, round cheeks and hardly any chin.
func _younger(was: Mesh) -> ArrayMesh:
	var out := ArrayMesh.new()
	for i in was.get_surface_count():
		var a := was.surface_get_arrays(i)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		for k in v.size():
			var q := (v[k] - FACE) * 100.0                              # centimetres from between the ears; +z is where he looks
			if q.y < -14.0 or q.y > 14.0 or absf(q.x) > 12.0:
				continue
			var front := smoothstep(-2.0, 5.0, q.z)
			q.x *= 1.0 + 0.11 * exp(-pow((q.y + 4.5) / 3.6, 2.0)) * front
			for side: Vector3 in [Vector3(3.7, 0.1, 7.4), Vector3(-3.7, 0.1, 7.4)]:
				var off := q - side
				q += off * 0.34 * exp(-off.length_squared() / 11.0)
			var nose := q - Vector3(0.0, -3.1, 8.6)
			q -= nose * Vector3(0.34, 0.30, 0.42) * exp(-nose.length_squared() / 7.0)
			q.y -= minf(q.y + 1.5, 0.0) * 0.20 * smoothstep(-13.0, -9.5, q.y)
			v[k] = FACE + q * 0.01
		a[Mesh.ARRAY_VERTEX] = v
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, was.surface_get_format(i) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)
		out.surface_set_material(i, was.surface_get_material(i))
	return out


## Put this gun in the right hand; nothing for empty hands.
func hold(kind: String) -> void:
	_gun_kind = kind
	if gun:
		gun.queue_free()
	gun = null
	if kind:
		gun = Motor.piece(kind)
		add_child(gun)


func muzzle() -> Vector3:
	return gun.global_transform * Vector3(Gun.KINDS[_gun_kind].get("long", 0.35 if _gun_kind == "magnum" else 0.24), 0.065, 0.0) if gun else global_position + Vector3(0, 1.4, 0)


## Aiming, the arms are put where the gun needs them: butt in the shoulder, off hand under the barrel.
func _grip() -> void:
	if _aim < 0.02:
		return
	var k: Dictionary = Gun.KINDS[_gun_kind]
	var fore: Vector2 = k.get("fore", Vector2(0.015, -0.035))
	var ahead := (Basis(Vector3.UP, _turn) * Vector3(0.0, sin(aim_pitch + 0.10 * kick), cos(aim_pitch + 0.10 * kick))).normalized()
	var across := ahead.cross(Vector3.UP).normalized()
	var up := across.cross(ahead)
	var home := skel.get_bone_global_pose(_bone.ArmR).origin
	var eye := skel.get_bone_global_pose(_bone.Head).origin
	var busy := sin(PI * loading)                        # bringing it in to load
	var alone := home + ahead * (0.36 if k.has("butt") else 0.47 - 0.07 * kick) + up * (0.03 + 0.05 * kick)
	alone = alone.lerp(home + ahead * 0.27 - up * 0.06 - across * 0.10, busy)
	var hand: Vector3 = home + ahead * (k.butt - 0.02 - 0.05 * kick) + up * 0.05 - across * 0.03 if k.has("butt") else home.lerp(eye, 0.45) + ahead * (0.50 - 0.05 * kick) + up * 0.02
	hand = (hand - ahead * 0.07 * busy).lerp(alone, _one)
	_reach("R", hand, home - Vector3.UP * 0.6 + across * 0.35, _aim)
	var left_home := skel.get_bone_global_pose(_bone.ArmL).origin
	var hold_at := (hand + ahead * (fore.x + 0.03) + up * fore.y - across * 0.02).lerp(left_home - Vector3.UP * 0.42 + ahead * 0.16, busy)
	_reach("L", hold_at, left_home - Vector3.UP * 0.8 - across * 0.15, _aim * (1.0 - _one))


## Shoulder and elbow bend so the wrist lands on a spot; the elbow leans towards the pole.
func _reach(n: String, to: Vector3, pole: Vector3, much: float) -> void:
	var a := skel.get_bone_global_pose(_bone["Arm" + n])
	var b := skel.get_bone_global_pose(_bone["ForeArm" + n])
	var c := skel.get_bone_global_pose(_bone["Hand" + n]).origin
	var one := a.origin.distance_to(b.origin)
	var two := b.origin.distance_to(c)
	var way := a.origin.direction_to(to)
	var far := clampf(a.origin.distance_to(to), absf(one - two) + 0.01, one + two - 0.004)
	var side := (pole - a.origin).slide(way).normalized()
	var x := (one * one - two * two + far * far) / (2.0 * far)
	var elbow := a.origin + way * x + side * sqrt(maxf(one * one - x * x, 0.0))
	var up := Quaternion(a.origin.direction_to(b.origin), a.origin.direction_to(elbow))
	var low := Quaternion((up * (c - b.origin)).normalized(), elbow.direction_to(a.origin + way * far))
	var root := skel.get_bone_global_pose(skel.get_bone_parent(_bone["Arm" + n])).basis.get_rotation_quaternion()
	var q := up * a.basis.get_rotation_quaternion()
	var r := low * up * b.basis.get_rotation_quaternion()
	skel.set_bone_pose_rotation(_bone["Arm" + n], skel.get_bone_pose_rotation(_bone["Arm" + n]).slerp(root.inverse() * q, much))
	skel.set_bone_pose_rotation(_bone["ForeArm" + n], skel.get_bone_pose_rotation(_bone["ForeArm" + n]).slerp(q.inverse() * r, much))


func steady() -> bool:                # the gun is up and pointing where he looks
	return _aim > 0.75



func dress(mesh: MeshInstance3D) -> void:
	for i in mesh.mesh.get_surface_count():
		var kind := mesh.mesh.surface_get_material(i).resource_name
		var m := ShaderMaterial.new()
		m.shader = load("res://player/toon.gdshader")
		m.set_shader_parameter("tex", load({"body": "res://assets/%s%s.png" % [who, skin], "hair": "res://assets/%s_loc.png" % who, "eye": "res://assets/miles/miles_eye.png"}.get(kind, "res://assets/westbrook/plain.png")))
		m.set_shader_parameter("body", 1.0 if kind == "body" else 0.0)
		m.set_shader_parameter("grain", load("res://assets/grain.png"))
		m.set_shader_parameter("gloss", 0.55 if kind == "metal" else 0.0)
		m.set_shader_parameter("is_hair", kind == "hair")
		if kind == "eye":
			m.set_shader_parameter("eye", 1.0)
			m.set_shader_parameter("skin", load("res://assets/%s%s.png" % [who, skin]))
		mesh.set_surface_override_material(i, m)
		_part[kind] = m
		_mats.append(m)


func paint(param: String, value: Variant) -> void:
	for m in _mats:
		m.set_shader_parameter(param, value)


func play(what: String, secs: float) -> void:
	_move = what
	_move_at = 0.0
	_move_secs = secs


func playing(what: String) -> bool:
	return _move == what and _move_at < 1.0


## The move he is in the middle of, over whatever the walk made of him.
func _perform() -> void:
	if _move == "" or _move_at >= 1.0:
		return
	var rows: Array = MOVES[_move]
	var i := 0
	while i < rows.size() - 2 and rows[i + 1][0] <= _move_at:
		i += 1
	var u: float = smoothstep(rows[i][0], rows[i + 1][0], _move_at)
	var v := PackedFloat32Array()
	for k in 17:
		v.append(lerpf(rows[i][k], rows[i + 1][k], u) * (0.01 if k == 1 else 1.0 if k == 0 else PI / 180.0))
	var w := smoothstep(0.0, 0.14, _move_at) * (1.0 - smoothstep(0.86, 1.0, _move_at))
	if _move not in ABOVE:
		skel.set_bone_pose_position(_bone.Hips, skel.get_bone_pose_position(_bone.Hips).lerp(_rest.Hips + Vector3(0, v[1], 0), w))
		_ease("Hips", Vector3(v[2], v[4], v[3]), w)
		for side in 2:
			var n := "LR"[side]
			_ease("Leg" + n, Vector3(-v[7 + side * 2], 0, 0.05 - 0.10 * side), w)
			_ease("Shin" + n, Vector3(v[8 + side * 2] - 0.082, 0, 0), w)
			_ease("Foot" + n, Vector3(0.25, 0, 0), w)
	_ease("Spine", Vector3(v[5] * 0.5, 0, 0), w)
	_ease("Chest", Vector3(v[5] * 0.5, 0, 0), w)
	_ease("Neck", Vector3(v[6] * 0.4, 0, 0), w)
	_ease("Head", Vector3(v[6] * 0.6, 0, 0), w)
	for side in 2:
		if _aim > 0.5 and _move in ABOVE:
			break
		var n := "LR"[side]
		var s := 1.0 - 2.0 * side
		_ease("Arm" + n, Vector3(-v[11 + side * 3], 0, -s * v[13 + side * 3]), w)
		var b: int = _bone["ForeArm" + n]
		skel.set_bone_pose_rotation(b, skel.get_bone_pose_rotation(b).slerp(Quaternion(Vector3(0.454 * s, -0.891, 0.0), 0.12 * s) * Quaternion(Vector3(0.891, 0.454 * s, 0.0), -v[12 + side * 3]), w))


func _ease(bone: String, to: Vector3, w: float) -> void:
	var b: int = _bone[bone]
	skel.set_bone_pose_rotation(b, skel.get_bone_pose_rotation(b).slerp(Quaternion.from_euler(to), w))


func land(hard: float) -> void:
	_land = clampf(hard, 0.25, 1.0)


func _bend(bone: String, x: float, y := 0.0, z := 0.0) -> void:
	skel.set_bone_pose_rotation(_bone[bone], Quaternion.from_euler(Vector3(x, y, z)))


func _sip() -> float:
	return smoothstep(0.86, 0.97, sin(_t * 0.55))


func hold_cup(tone: Color) -> void:
	var on := BoneAttachment3D.new()
	on.bone_name = "HandR"
	skel.add_child(on)
	var m := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.042
	c.bottom_radius = 0.030
	c.height = 0.11
	c.radial_segments = 12
	c.rings = 1
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = tone * 0.7
	m.mesh = c
	m.material_override = mat
	m.position = CUP_AT
	on.add_child(m)


func _mix(a: Array) -> float:
	return lerpf(a[0], a[1], _pace) if _pace < 1.0 else lerpf(a[1], a[2], _pace - 1.0)


func _curve(t: Array, p: float) -> float:
	var x := fposmod(p, 1.0) * 20.0
	var i := int(x)
	var k: Array = t[mini(int(_pace), 1)]
	var l: Array = t[mini(int(_pace), 1) + 1]
	var a := cubic_interpolate(k[i % 20], k[(i + 1) % 20], k[(i + 19) % 20], k[(i + 2) % 20], x - i)
	var b := cubic_interpolate(l[i % 20], l[(i + 1) % 20], l[(i + 19) % 20], l[(i + 2) % 20], x - i)
	return deg_to_rad(lerpf(a, b, _pace - mini(int(_pace), 1)))


## Ankle (forward, height) while the sole is on the ground: rolls over the heel, then over the ball of the foot.
func _planted(ball: float, pitch: float) -> Vector2:
	if pitch > 0.0:
		return Vector2(ball - 0.145 * cos(pitch) + 0.08 * sin(pitch), 0.03 + 0.145 * sin(pitch) + 0.08 * cos(pitch))
	return Vector2(ball - 0.145, 0.11 - 0.05 * pitch)


## Ankle for one foot at moment p of its cycle, with the hip joint at height hip.
func _ankle(p: float, hip: float, amp: float) -> Vector2:
	var duty := _mix(DUTY)
	var lands := _mix(LANDS) * amp
	var leaves := _mix(LEAVES) * amp
	if p < duty:
		return _planted(lerpf(lands, leaves, p / duty), _curve(PITCH, p) * amp)
	var u := (p - duty) / (1.0 - duty)
	var off := _planted(leaves, _curve(PITCH, duty) * amp) - _free(duty, hip, amp)
	var on := _planted(lands, _curve(PITCH, 0.0) * amp) - _free(1.0, hip, amp)
	return _free(p, hip, amp) + off.lerp(on, smoothstep(0.0, 1.0, u))


func _free(p: float, hip: float, amp: float) -> Vector2:
	var a := _curve(HIP, p) * amp
	var b := a - _curve(KNEE, p) * lerpf(0.4, 1.0, amp)
	return Vector2(THIGH * sin(a) + SHIN * sin(b), hip - THIGH * cos(a) - SHIN * cos(b))


func _process(dt: float) -> void:
	_t += dt
	_move_at = minf(_move_at + dt / _move_secs, 1.0)
	var flat := Vector3(velocity.x, 0.0, velocity.z) / scale.x
	var speed := flat.length()
	if dt > 0.0:
		_spin = lerpf(_spin, absf(wrapf(global_rotation.y - _faced, -PI, PI)) / dt, 1.0 - exp(-10.0 * dt))
		_faced = global_rotation.y
		if grounded and speed < 0.6 and _spin > 0.8 and act == STAND and not down:
			speed = minf(_spin * 0.24, 0.95)            # small steps on the spot, or his feet would slide round
		var acc := (flat - _was) / dt
		acc = acc.limit_length(14.0)
		var here := global_basis.inverse() * acc
		_push = _push.lerp(Vector2(here.x, here.z), 1.0 - exp(-7.0 * dt))
	_was = flat
	_smooth = lerpf(_smooth, speed, 1.0 - exp(-14.0 * dt))
	_go = lerpf(_go, clampf(_smooth / 0.7, 0.0, 1.0), 1.0 - exp(-12.0 * dt))
	_pace = clampf((_smooth - PACE[0]) / (PACE[1] - PACE[0]), 0.0, 1.0) + clampf((_smooth - PACE[1]) / (PACE[2] - PACE[1]), 0.0, 0.999)
	_air = lerpf(_air, 0.0 if grounded else 1.0, 1.0 - exp(-(18.0 if grounded else 12.0) * dt))
	_land = move_toward(_land, 0.0, dt * 2.6)
	_low = lerpf(_low, 1.0 if sneaking and grounded and tow <= 0.0 else 0.0, 1.0 - exp(-10.0 * dt))
	reach = move_toward(reach, 0.0, dt * 1.9)
	kick = move_toward(kick, 0.0, dt * 6.0)
	punch = move_toward(punch, 0.0, dt * 2.7)
	_aim = move_toward(_aim, 1.0 if aiming and gun else 0.0, dt * (7.0 if aiming else 3.5))
	_one = lerpf(_one, 1.0 if one else 0.0, 1.0 - exp(-11.0 * dt))
	_slung = lerpf(_slung, 1.0 if act != STAND or aiming and gun and not one else 0.0, 1.0 - exp(-8.0 * dt))
	if (loot > 0.0) != (bag != null):
		if bag:
			bag.queue_free()
			bag = null
		else:
			bag = Motor.piece("duffel")
			add_child(bag)
	_down = move_toward(_down, 1.0 if down else 0.0, dt * (2.4 if down else 0.8))
	_held = move_toward(_held, 1.0 if held and down else 0.0, dt * 3.0)
	_turn = lerpf(_turn, twist, 1.0 - exp(-16.0 * dt))
	_dance = lerpf(_dance, 0.0 if act == STAND else 1.0, 1.0 - exp(-6.0 * dt))
	var amp := clampf(sqrt(_smooth / PACE[0]), 0.35, 1.0)
	var stride := (_mix(LANDS) - _mix(LEAVES)) * amp / _mix(DUTY)
	var before := stride_phase
	stride_phase = fposmod(stride_phase + speed * dt / stride * (-1.0 if backward else 1.0), 1.0)
	if grounded and _go > 0.5 and int(before * 2.0) != int(stride_phase * 2.0):
		steps += 1
	_notice(dt)
	pose(amp)
	_live(dt)


func head() -> Vector3:
	return global_position + Vector3(0, 1.68 * scale.y, 0)


## Where the head turns: to the one who is talking, to whatever the owner points out, or nowhere.
func _notice(dt: float) -> void:
	var at := watch
	if is_instance_valid(speaker) and speaker.chat > 0.0 and speaker.head().distance_to(head()) < 7.0:
		at = speaker.head() if speaker != self else spoke.head() if is_instance_valid(spoke) and spoke != self else watch
	var aim := Vector2.ZERO
	if at != Vector3.INF and _down == 0.0 and act != COWER:
		var to := global_basis.inverse() * (at - head())
		aim = Vector2(wrapf(atan2(to.x, to.z) - _turn, -PI, PI), atan2(to.y, Vector2(to.x, to.z).length()))
		aim = Vector2.ZERO if absf(aim.x) > 1.9 else Vector2(clampf(aim.x, -1.05, 1.05), clampf(aim.y, -0.5, 0.5)) * (1.0 - 0.4 * minf(_pace, 1.0))
	_look = _look.lerp(aim, 1.0 - exp(-5.5 * dt))
	_glance_in -= dt
	if _glance_in < 0.0:                             # eyes never rest
		_glance_in = randf_range(0.4, 2.6)
		_saw = Vector2(randf_range(-0.05, 0.05), randf_range(-0.025, 0.025)) if randf() < 0.75 else Vector2(randf_range(-0.12, 0.12), 0.0)
		if absf(_saw.x) > 0.08:
			_blink = minf(_blink, 0.13)
	var ahead := aim - _look                         # and they get there before the head does
	if _part.has("eye"):
		_part.eye.set_shader_parameter("gaze", -Vector2(clampf(_saw.x + ahead.x * 0.30, -0.15, 0.15), -clampf(_saw.y + ahead.y * 0.2, -0.08, 0.08)))


## The small things: lids, lips and hair.
func _live(dt: float) -> void:
	chat = maxf(chat - dt, 0.0)
	_blink -= dt
	if _blink < 0.0:
		_blink = randf_range(1.8, 5.5) if randf() < 0.85 else 0.30
	var shut := 1.0 if down else smoothstep(0.0, 0.05, _blink) * (1.0 - smoothstep(0.08, 0.15, _blink))
	feels = maxf(feels - dt, 0.0)
	var m: Array = MOODS[mood if feels > 0.0 else {HANDS: 4, COWER: 4, GROOVE: 1, SWAY: 1, BOUNCE: 2}.get(act, 5 if aiming else 0)]
	var ease_in := 1.0 - exp(-9.0 * dt)
	_mood = _mood.lerp(m[0], ease_in)
	_lids = lerpf(_lids, m[1], ease_in)
	_hang = lerpf(_hang, m[2], ease_in)
	if _part.has("eye"):
		_part.eye.set_shader_parameter("lid", maxf(shut, _lids))
	var word := (0.25 + 0.75 * absf(sin(_t * 10.7))) * clampf(0.62 + 0.55 * sin(_t * 3.9) + 0.2 * sin(_t * 17.0), 0.0, 1.0) if chat > 0.0 else 0.0
	if self == speaker and chat > 0.0 and loud >= 0.0:
		word = loud
	_jaw = lerpf(_jaw, word, 1.0 - exp(-26.0 * dt))
	var skull := skel.get_bone_global_pose(_bone.Head)
	var face := _mood if _mood.length_squared() > 0.0004 else Vector4.ZERO
	for k: String in ["body", "dark"]:
		if _part.has(k):
			_part[k].set_shader_parameter("mood", face)
			if face:
				_part[k].set_shader_parameter("skull", Projection(skel.get_bone_global_rest(_bone.Head) * skull.affine_inverse()))
	_part.body.set_shader_parameter("loose", (skull.basis.y * -1.0 - skull.basis.z * 0.25) * maxf(_jaw, _hang * (1.0 if chat <= 0.0 else 0.5)) * 0.0095)
	if _part.has("hair") and dt > 0.0:
		var at := skel.global_transform * (skull * Vector3(0, 0.04, -0.05))
		if _head_was == Vector3.INF or at.distance_to(_head_was) > 1.0:
			_head_was = at
		var moved := at - _head_was
		_head_was = at
		var h := minf(dt, 0.033)                     # a soft spring hanging off the head
		_hair_v += (moved / dt * Vector3(-0.18, -0.5, -0.18) - _hair * 26.0) * h * 6.0
		_hair_v *= exp(-11.0 * h)
		_hair = (_hair + _hair_v * h).limit_length(0.05)
		_part.hair.set_shader_parameter("loose", global_basis.inverse() * _hair)


func pose(amp: float) -> void:
	var p := stride_phase
	var go := _go * (1.0 - _air)
	var idle := (1.0 - _go) * (1.0 - _air)
	var wave := TAU * p
	var breath := sin(_t * 1.6)
	var shift := tanh(2.6 * sin(_t * 0.31)) * idle      # all his weight on one leg, then after a while on the other
	var squat := sin(minf(1.0 - _land, 1.0) * PI) * 0.26 * _land + 0.10 * _land if _land > 0.0 else 0.0
	var sink := lerpf(-0.014 - 0.006 * absf(shift), _mix(SINK) - _mix(BOB) * cos(2.0 * TAU * (p - _mix(LOWEST))), go) - squat * (1.0 - _air) - 0.24 * _low
	var d := idle * _dance
	var moving := d if act in [GROOVE, SWAY, BOUNCE] else 0.0
	var groove := sin(Sound.beat * PI) * moving             # side to side, one side a beat
	var dip := (0.5 + 0.5 * cos(Sound.beat * TAU)) * d      # knees give on the beat
	sink -= dip * [0.0, 0.05, 0.035, 0.075, 0.018, 0.0, 0.0, 0.0, 0.0, 0.0][act]
	var lie := _down * _down if down else smoothstep(0.35, 1.0, _down)       # flat out, or on the way back up
	var rise_up := 0.0 if down else sin(clampf(_down * 1.25, 0.0, 1.0) * PI)
	if act == COWER:
		sink -= 0.34 * d
	elif act == SIT:
		sink -= 0.45 * d
	sink -= 0.36 * rise_up * (1.0 - lie)
	sink -= 0.17 * tow
	var hip := 0.93 + sink
	var yaw := -deg_to_rad(_mix(HIP_YAW)) * cos(wave) * go * amp + (0.16 if act == GROOVE else 0.08) * groove
	var roll := deg_to_rad(_mix(HIP_ROLL)) * cos(wave - 1.25) * go * amp + 0.062 * shift + (0.10 if act == SWAY else 0.03) * groove
	var push := _push * (1.0 - _air)
	var tilt := deg_to_rad(_mix(LEAN)) * go + clampf(push.y * 0.016, -0.16, 0.16) + 0.62 * _low + (0.75 * d if act == COWER else 0.12 * d if act == SIT else 0.0) + 0.5 * rise_up * (1.0 - lie)
	var bank := clampf(push.x * -0.020, -0.24, 0.24)
	var rise := clampf(velocity.y / 5.0, -1.0, 1.0)
	var over := clampf(minf(vault * 6.0, (1.0 - vault) * 4.5), 0.0, 1.0)              # one hand on the wall, knees up
	var jab := smoothstep(0.0, 0.32, 1.0 - punch) * (1.0 - smoothstep(0.42, 1.0, 1.0 - punch)) if punch > 0.0 else 0.0
	var guard := minf(punch * 4.0, 1.0) * minf((1.0 - punch) * 9.0, 1.0)
	tilt += 0.62 * sin(PI * vault) + (-0.42 if big else 0.16) * jab + 0.62 * tow

	for side: float in [1.0, -1.0]:
		var n := "L" if side > 0.0 else "R"
		var q := fposmod(p + (0.0 if side > 0.0 else 0.5), 1.0)
		var easy := maxf(shift * side, 0.0) * (1.0 - _dance)            # the leg that is only resting
		var stand := Vector2(-0.027 + 0.025 * side * idle + 0.075 * easy, 0.11)
		stand.y += 0.05 * maxf(groove * side, 0.0)
		if act == SIT:
			stand = stand.lerp(Vector2(0.46 if side > 0.0 else 0.38, 0.11), d)
		var foot := stand.lerp(_ankle(q, hip, amp), go)
		var sole := _curve(PITCH, q) * amp * go
		# solve hip and knee so the ankle is exactly there
		var to := Vector2(foot.x, hip - foot.y - 0.030 * easy)
		var leg := clampf(to.length(), 0.25, (THIGH + SHIN) * 0.9985)
		var a := atan2(to.x, to.y) + acos(clampf((THIGH * THIGH + leg * leg - SHIN * SHIN) / (2.0 * THIGH * leg), -1.0, 1.0))
		var k := PI - acos(clampf((THIGH * THIGH + SHIN * SHIN - leg * leg) / (2.0 * THIGH * SHIN), -1.0, 1.0))
		# off the ground: lead knee drives up while rising, both legs reach down while falling
		var lead := side > 0.0
		var up := deg_to_rad(68.0 if lead else -8.0)
		var down := deg_to_rad(34.0 if lead else 12.0)
		a = lerpf(a, lerpf(down, up, rise * 0.5 + 0.5), _air)
		k = lerpf(k, deg_to_rad(lerpf(40.0 if lead else 32.0, 92.0 if lead else 48.0, rise * 0.5 + 0.5)), _air)
		sole = lerpf(sole, deg_to_rad(lerpf(8.0, 34.0, rise * 0.5 + 0.5)), _air)
		a = lerpf(a, 0.03 if snug else (0.42 if lead else 0.05) * (1.0 if on_back else 0.3), lie)
		k = lerpf(k, 0.05 if snug else 0.85 if lead else 0.12, lie)
		a = lerpf(a, -0.02 if lead else 0.06, _held)
		k = lerpf(k, 0.10, _held)
		sole = lerpf(sole, a - k + 0.5, lie)
		a = lerpf(a, 1.75 if lead else lerpf(0.2, 1.45, vault), over)
		k = lerpf(k, 1.95 if lead else 1.60, over)
		sole = lerpf(sole, a - k + 0.3, over)
		if big and guard > 0.0 and lead != left:          # knee up, then the heel goes out
			a = lerpf(a, lerpf(1.35, 1.62, jab), guard)
			k = lerpf(k, lerpf(2.0, 0.10, jab), guard)
			sole = lerpf(sole, a - k - 0.35, guard)
		var thigh := -(a - 0.010)
		var shin := k - 0.082
		var width := side * lerpf(0.035, -0.062 - 0.02 * _pace, go) * (1.0 - _air * 0.6) - 0.02 * shift
		_bend("Leg" + n, thigh - tilt * 0.45, -yaw, width - roll - bank * 0.5)
		_bend("Shin" + n, shin)
		_bend("Foot" + n, sole - thigh - shin, side * 0.07, -width * 0.8)
		_bend("Toe" + n, -clampf(sole, 0.0, 0.75) * (1.0 - _air) if q < _mix(DUTY) + 0.06 else 0.0)
		# arm: swings against its own leg, elbow closing as it comes forward
		var swing := -cos(TAU * (q - 0.03))
		var rest: Vector4 = MANNERS[LOOSE if manner == ONE_POCKET and side > 0.0 or _aim > 0.0 else manner]
		var flex := deg_to_rad(_mix(ARM_MID) + _mix(ARM_SWING) * swing * amp) * go + rest.x * idle
		var bend := deg_to_rad(_mix(ELBOW) + _mix(ELBOW_SWING) * sin(TAU * (q - 0.03) - PI * 0.42)) * go + (rest.y + 0.03 * breath) * idle
		var out := deg_to_rad(27.0 - _mix(ARM_OUT)) * go + rest.z * idle
		flex = lerpf(flex, deg_to_rad(lerpf(35.0, 10.0 if lead else 55.0, rise * 0.5 + 0.5)), _air)
		bend = lerpf(bend, 0.95, _air)
		if d > 0.01:
			var arm := Vector3(flex, bend, out)
			var say := sin(_t * 2.3) * sin(_t * 0.9 + 1.0)
			var hail := side < 0.0 and fposmod(Sound.beat, 16.0) > 11.0
			match act:
				GROOVE: arm = Vector3(0.75 + 0.35 * groove * side, 1.35 + 0.30 * groove * side, 0.22)
				SWAY: arm = Vector3(0.30 + 0.30 * groove * side, 0.95 + 0.25 * groove * side, 0.05)
				BOUNCE: arm = Vector3(2.55 - 0.22 * dip, 0.55 + 0.35 * dip, 0.05)
				DECKS: arm = Vector3(2.5 - 0.2 * dip, 0.5, 0.1) if hail else Vector3(0.62 + 0.05 * say, 0.80 + 0.10 * say * side, 0.20)
				TALK: arm = Vector3(0.40 + 0.28 * say, 1.35 + 0.35 * say, 0.12) if side < 0.0 else arm
				HANDS: arm = Vector3(2.62 + 0.03 * sin(_t * 19.0), 0.75, 0.02)
				COWER: arm = Vector3(2.30, 2.05, 0.30)
				SIT: arm = Vector3(0.50 + 0.10 * say, 0.75 + 0.22 * say, 0.10)
				CUP: arm = Vector3(lerpf(0.45, 1.05, _sip()), lerpf(1.35, 2.05, _sip()), 0.20) if side < 0.0 else arm
			flex = lerpf(flex, arm.x, d)
			bend = lerpf(bend, arm.y, d)
			out = lerpf(out, arm.z, d)
		flex += 0.42 * _low
		bend += 0.55 * _low * (1.0 - go * 0.5)
		if reach > 0.0 and side < 0.0:
			var out_there := sin(reach * PI)
			flex = lerpf(flex, 1.30 + 0.5 * _low, out_there)
			bend = lerpf(bend, 0.22, out_there)
		out = lerpf(out, lerpf(-0.34, 0.0, rise * 0.5 + 0.5), _air)
		var across_body := -side * rest.w * idle * (1.0 - _dance) * (1.0 - maxf(maxf(guard, over), lie)) * (1.0 - sin(reach * PI))
		if _aim > 0.0:                                 # the right hand holds it, the left one steadies it
			var long: bool = Gun.KINDS[_gun_kind].has("long") if _gun_kind else false
			var arm := Vector3(0.95 if long else 1.50 + 0.16 * kick, 1.30 + 0.25 * kick if long else 0.16 + 0.20 * kick, 0.42) if side < 0.0 else Vector3(1.22 if long else 1.36, 0.42 if long else 0.52, 0.47)
			var busy := _aim * (1.0 if side < 0.0 else 1.0 - _one)
			flex = lerpf(flex, arm.x + aim_pitch * 0.75, busy)
			bend = lerpf(bend, arm.y, busy)
			out = lerpf(out, arm.z, busy)
			across_body = lerpf(across_body, 0.20 if side < 0.0 else -0.62, busy)
		if bag and side > 0.0:                         # a full bag keeps that arm quiet
			var tote := (1.0 - _slung) * (1.0 - over)
			flex = lerpf(flex, flex * 0.30, tote)
			bend = lerpf(bend, 0.16, tote)
			out = lerpf(out, 0.30, tote)
			across_body *= 1.0 - tote
		if over > 0.0:
			flex = lerpf(flex, 0.75 if lead else lerpf(1.35, -0.75, vault), over)
			bend = lerpf(bend, 0.9 if lead else 0.10, over)
			out = lerpf(out, -0.55 if lead else 0.10, over)
		if guard > 0.0:
			var mine := lead == left                    # this arm throws it, the other keeps his chin safe
			flex = lerpf(flex, lerpf(0.35, 1.52, jab) if mine and not big else 0.95, guard)
			bend = lerpf(bend, lerpf(2.05, 0.10, jab) if mine and not big else 2.10, guard)
			out = lerpf(out, 0.30, guard)
		if lie > 0.0:
			flex = lerpf(flex, 0.05 if snug else 0.35 if lead else 1.9, lie)
			bend = lerpf(bend, 0.15 if snug else 0.5 if lead else 0.9, lie)
			out = lerpf(out, -0.04 if snug else -0.55, lie)
			flex = lerpf(flex, 0.42 if lead else 0.25, _held)
			bend = lerpf(bend, 0.55, _held)
			out = lerpf(out, 0.05, _held)
		if tow > 0.0:
			flex = lerpf(flex, 1.12, tow)
			bend = lerpf(bend, 0.42, tow)
			out = lerpf(out, 0.16, tow)
		_bend("Arm" + n, -flex, across_body, -side * (out + 0.010 * breath))
		var along := Vector3(0.454 * side, -0.891, 0.0)
		var hinge := Vector3(0.891, 0.454 * side, 0.0)
		var across := side * (0.12 + 0.30 * _pace * 0.5 * (1.0 + swing) * go)
		skel.set_bone_pose_rotation(_bone["ForeArm" + n], Quaternion(along, across) * Quaternion(hinge, -bend))
		_bend("Hand" + n, 0.08 * swing * go - 0.05, 0.0, side * 0.05)
		var curl := lerpf(0.40, 1.12, clampf(_pace, 0.0, 1.0) * go) * (1.0 - 0.5 * _air)
		curl = lerpf(curl, 1.45, guard)
		if gun and side < 0.0:
			curl = 1.15
		var knuckle := Vector3(KNUCKLE.x, KNUCKLE.y * side, KNUCKLE.z * side)
		skel.set_bone_pose_rotation(_bone["Fingers" + n], Quaternion(knuckle, curl))
		skel.set_bone_pose_rotation(_bone["Tips" + n], Quaternion(knuckle, curl * 1.15 + 0.1))
		var shrug := 0.010 * swing * go
		skel.set_bone_pose_position(_bone["Arm" + n], _rest["Arm" + n] + Vector3(0.028 * side, 0.014 - 0.020 * idle + 0.004 * breath + shrug - 0.010 * shift * side, 0.02 * swing * go))

	var sway := deg_to_rad(_mix(CHEST_YAW)) * cos(wave - 0.15) * go * amp
	var jolt := deg_to_rad(1.6) * cos(2.0 * TAU * (p - 0.12)) * go * minf(_pace + 0.4, 1.0)      # the torso gives a little as each foot lands
	skel.set_bone_pose_position(_bone.Hips, _rest.Hips + Vector3((0.020 * cos(wave - 1.4) * go * (1.0 - _pace * 0.4) + 0.022 * shift), sink, 0.0))
	skel.position.y = lerpf(0.0, lerpf(-0.80, -0.57, _held) - sink, lie)
	_bend("Hips", lerpf(tilt * 0.45, lerpf(-1.50, -0.92, _held) if on_back else 1.50, lie), yaw * (1.0 - lie), (roll + bank * 0.5) * (1.0 - lie))
	var blade := -0.62 * _aim if _gun_kind and Gun.KINDS[_gun_kind].has("butt") else 0.0      # left shoulder forward behind a long one
	blade = lerpf(blade, 0.50 * _aim, _one)           # the right one, when that arm is out there alone
	_bend("Spine", (tilt * 0.30 + squat * 0.9 + 0.012 * breath) * (1.0 - lie), (sway - yaw) * 0.45 + _turn * 0.45 + blade * 0.5 + jab * (-0.35 if left else 0.35), -roll * 0.9 + bank * 0.25)
	_bend("Chest", (tilt * 0.25 + squat * 0.6 + jolt) * (1.0 - lie) + 0.014 * breath - aim_pitch * 0.25 * _aim - 0.06 * kick, (sway - yaw) * 0.55 + _turn * 0.55 + blade * 0.5 + jab * (-0.35 if left else 0.35), -roll * 0.75 + bank * 0.25)
	var nod := dip * (0.16 if act in [DECKS, BOUNCE] else 0.07) * (1.0 if act < TALK else 0.0)
	var gaze := 0.22 * sin(_t * 0.31) * sin(_t * 0.17) * idle
	_bend("Neck", -_look.y * 0.35 - tilt * 0.40 - squat * 0.5 - jolt * 0.5, -sway * 0.45 + gaze * 0.4 + _look.x * 0.40 - blade * 0.5 + jab * (0.6 if left else -0.6), -bank * 0.35)
	_bend("Head", nod - _look.y * 0.65 - tilt * 0.45 - squat * 0.7 - jolt * 0.5 - 0.02 - 0.010 * breath - (aim_pitch * 0.35 * _aim) + (0.35 * lie if on_back else -0.2 * lie) + (0.35 * d if act == COWER else 0.0), -sway * 0.45 + gaze * 0.6 + _look.x * 0.60 - blade * 0.5 + clampf(_push.x * 0.012, -0.2, 0.2), -bank * 0.35 - 0.03 * shift)
	_perform()
	if gun:
		_grip()
		var wrist := skel.transform * skel.get_bone_global_pose(_bone.HandR).origin
		var elbow := skel.transform * skel.get_bone_global_pose(_bone.ForeArmR).origin
		var along := elbow.direction_to(wrist)
		var ahead := Basis(Vector3.UP, _turn) * Vector3(0.0, sin(aim_pitch + 0.10 * kick), cos(aim_pitch + 0.10 * kick))
		var point := along.slerp(ahead, smoothstep(0.0, 1.0, _aim)).normalized() if along.dot(ahead) > -0.98 else ahead
		var across := point.cross(Vector3.UP if absf(point.y) < 0.9 else Basis(Vector3.UP, _turn) * Vector3(0, 0, 1)).normalized()
		var tip := 0.75 * sin(PI * loading) * _aim
		if _one > 0.5 and Gun.KINDS[_gun_kind].has("butt"):
			tip = TAU * smoothstep(0.25, 0.8, loading) * _aim            # one wrist, all the way round
		gun.transform = Transform3D(Basis(point, across.cross(point), across) * Basis(Vector3.BACK, tip) * Basis(Vector3.RIGHT, -0.16 * _one * _aim), wrist + along * 0.085)
	if bag:
		var wrist := skel.transform * skel.get_bone_global_pose(_bone.HandL).origin
		var along := (skel.transform * skel.get_bone_global_pose(_bone.ForeArmL).origin).direction_to(wrist)
		var swing_by := 0.20 * sin(TAU * stride_phase) * minf(_pace + 0.3, 1.0) * _go - _push.y * 0.022
		var in_hand := Transform3D(Basis(Vector3.RIGHT, swing_by) * Basis(Vector3.BACK, 0.06 + _push.x * 0.015) * Basis(Vector3.UP, -PI / 2.0), wrist + along * 0.075 + Vector3(0.02, 0.0, 0.0))
		var chest := skel.transform * skel.get_bone_global_pose(_bone.Chest)
		var lean := (chest.basis * skel.get_bone_global_rest(_bone.Chest).basis.inverse()).orthonormalized()
		var strapped := Vector3(0.45, 0.89, 0.0)
		var on_him := Transform3D(lean * Basis(strapped, Vector3.BACK, strapped.cross(Vector3.BACK)), chest.origin + lean * Vector3(0.0, 0.08, -0.05))
		bag.transform = in_hand.interpolate_with(on_him, smoothstep(0.0, 1.0, _slung)).scaled_local(Vector3.ONE * lerpf(0.72, 1.0, loot))
