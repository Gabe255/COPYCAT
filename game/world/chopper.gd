class_name Chopper
extends Node3D
## The helicopter. Four eyes bring it out: it circles where he was last seen and sweeps a light about, and what the light finds, everybody knows.
## It cannot see through a roof, and it only knows the faces the street knows.

const UP := 36.0
const WIDE := 4.2                  # half the width of the light on the ground

var game: Game
var here := false
var at := Vector3.ZERO             # where the light is pointing
var _t := 0.0
var _call := 0.0
var _body: MeshInstance3D
var _rotor: MeshInstance3D
var _beam: MeshInstance3D
var _pool: MeshInstance3D


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	visible = false
	_body = Motor.piece("chopper", Color(0.80, 0.82, 0.88))
	Motor.paint(_body, "lights", 1.0)
	add_child(_body)
	_rotor = Motor.piece("rotor")
	_rotor.position = Vector3(-0.2, 1.95, 0)
	_body.add_child(_rotor)
	var cone := CylinderMesh.new()
	cone.top_radius = 0.05
	cone.bottom_radius = 1.0
	cone.height = 1.0
	cone.cap_top = false
	cone.cap_bottom = false
	cone.radial_segments = 28
	cone.rings = 6
	var m := ShaderMaterial.new()
	m.shader = load("res://world/beam.gdshader")
	m.set_shader_parameter("power", 1.5)
	m.set_shader_parameter("near", 14.0)
	m.set_shader_parameter("colour", Color(0.80, 0.90, 1.0))
	cone.material = m
	_beam = MeshInstance3D.new()
	_beam.mesh = cone
	_beam.top_level = true
	add_child(_beam)
	var disc := PlaneMesh.new()
	disc.size = Vector2(2, 2)
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var soft := GradientTexture2D.new()
	soft.fill = GradientTexture2D.FILL_RADIAL
	soft.fill_from = Vector2(0.5, 0.5)
	soft.fill_to = Vector2(1.0, 0.5)
	soft.gradient = Gradient.new()
	soft.gradient.offsets = PackedFloat32Array([0.0, 0.72, 0.9, 1.0])
	soft.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.62), Color(1, 1, 1, 0.44), Color(1, 1, 1, 0.12), Color(1, 1, 1, 0)])
	glow.albedo_texture = soft
	glow.albedo_color = Color(0.86, 0.94, 1.0, 0.75)
	disc.material = glow
	_pool = MeshInstance3D.new()
	_pool.mesh = disc
	_pool.top_level = true
	add_child(_pool)


## Is he standing in the light, with nothing over his head?
func sees() -> bool:
	var p := game.player.global_position
	return here and game.doors.now == null and Vector2(p.x - at.x, p.z - at.z).length() < WIDE and game.shadows.den.is_empty() and not _under(p + Vector3(0, 1.4, 0))


func _under(p: Vector3) -> bool:
	return not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(_lamp(), p, 1)).is_empty()


func _lamp() -> Vector3:
	return _body.global_transform * Vector3(1.78, -1.26, 0)


func _physics_process(dt: float) -> void:
	var on := game.heat >= 4 or here and game.heat > 0           # once it is up it stays until they give up
	if not here and not on and not visible:
		return
	_t += dt
	if on and not visible:                                       # over the roofs, from behind him
		var back := game.player.cam.global_basis.z
		global_position = game.player.global_position + Vector3(back.x, 0, back.z).normalized() * 130.0 + Vector3(0, UP + 14.0, 0)
		at = game.last_known
		visible = true
		game.talk("chopper", true)
	here = on
	var spot := sees()
	# round and round, a little lower when it has him
	var want := game.last_known + Vector3(cos(_t * 0.23), 0, sin(_t * 0.23)) * (20.0 if spot else 26.0)
	want.y = UP + sin(_t * 0.7) * 1.2
	if not on:
		want = global_position + Vector3(40, 26, 30)
	var go := (want - global_position).limit_length(30.0) * 0.8
	global_position += go * dt
	var flat := Vector2(go.x, go.z)
	if flat.length() > 1.0:
		_body.rotation.y = lerp_angle(_body.rotation.y, atan2(-go.z, go.x), 1.0 - exp(-1.6 * dt))
	_body.rotation.z = lerpf(_body.rotation.z, -0.014 * flat.length(), 1.0 - exp(-2.0 * dt))
	if not on and global_position.y > UP + 60.0:
		visible = false
	# the light runs after him when it has him, and noses about when it does not
	var look := game.player.global_position if spot and game.known() else game.last_known + Vector3(sin(_t * 0.9), 0, sin(_t * 1.35 + 1.0)) * game.ring() * 0.8
	at = at.move_toward(look, (6.4 if spot else 11.0) * dt)
	_call -= dt
	if spot and game.known() and _call <= 0.0:                   # and it tells the others
		_call = 3.0
		for q in game._awake().slice(0, 5):
			q.look_into(at)


func _process(dt: float) -> void:
	Sound.chop = game.player.cam.global_position.distance_to(global_position) if visible else 999.0
	if not visible:
		return
	_rotor.rotate_y(dt * 34.0)
	_beam.visible = here
	_pool.visible = here
	if not here:
		return
	var from := _lamp()
	var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + (at + Vector3(0, 0.1, 0) - from) * 1.2, 1))
	var to: Vector3 = hit.position if hit else at
	var up: Vector3 = hit.normal if hit else Vector3.UP
	var down := from - to
	var side := down.cross(Vector3.RIGHT).normalized()
	_beam.global_transform = Transform3D(Basis(side * WIDE, down, side.cross(down.normalized()) * WIDE), (from + to) * 0.5)
	side = up.cross(Vector3.FORWARD if absf(up.z) < 0.9 else Vector3.RIGHT).normalized()
	_pool.global_transform = Transform3D(Basis(side * WIDE, up, side.cross(up) * WIDE), to + up * 0.06)
	if Engine.get_process_frames() % 10 == 0:
		Motor.light(_body, at)
