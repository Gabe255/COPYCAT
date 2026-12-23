class_name StreetLight extends Node3D
## The city's light is baked in. This keeps the shadow under his feet, and says where the lamps are for highlights.

static var spots: Array = []
static var _grid := {}
var _blob := blob()


func _ready() -> void:
	_blob.top_level = true
	add_child(_blob)


# Share one small texture and quad per footprint. Distances below are in metres.
static var _footprint: QuadMesh
static var _underbody: QuadMesh


static func blob(vehicle := false) -> MeshInstance3D:
	var b := MeshInstance3D.new()
	if vehicle:
		if not _underbody:
			_underbody = _contact_mesh(Vector2(5.4, 3.0), true)
		b.mesh = _underbody
	else:
		if not _footprint:
			_footprint = _contact_mesh(Vector2(1.15, 1.15), false)
		b.mesh = _footprint
	b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return b


static func _contact_mesh(size: Vector2, vehicle: bool) -> QuadMesh:
	var image := Image.create(96, 64, false, Image.FORMAT_RGBA8)
	for y in image.get_height():
		for x in image.get_width():
			var uv := Vector2((x + 0.5) / image.get_width(), (y + 0.5) / image.get_height())
			var p := (uv - Vector2.ONE * 0.5).abs() * size
			var opacity: float
			if vehicle:
				var edge := (p - Vector2(1.54, 0.45)).max(Vector2.ZERO).length()
				var wheel := (p - Vector2(1.32, 0.81)) * Vector2(0.76, 1.0)
				opacity = 0.68 * (1.0 - smoothstep(0.06, 1.03, edge))
				opacity += 0.38 * (1.0 - smoothstep(0.04, 0.31, wheel.length()))
			else:
				var radius := p.length()
				opacity = 0.46 * (1.0 - smoothstep(0.02, 0.56, radius))
				opacity += 0.33 * (1.0 - smoothstep(0.05, 0.24, radius))
			image.set_pixel(x, y, Color(0.034, 0.022, 0.065, opacity))
	image.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = ImageTexture.create_from_image(image)
	var q := QuadMesh.new()
	q.size = size
	q.orientation = PlaneMesh.FACE_Y
	q.material = m
	return q


## Direction and colour of the lamp light at a place, all lamps added up.
static func lamp_at(p: Vector3) -> Array:
	if _grid.is_empty():
		for s: Array in spots:
			for x in range(floori((s[0] - 16.0) / 16.0), floori((s[0] + 16.0) / 16.0) + 1):
				for z in range(floori((s[2] - 16.0) / 16.0), floori((s[2] + 16.0) / 16.0) + 1):
					_grid.get_or_add(Vector2i(x, z), []).append(s)
	var dir := Vector3.UP * 0.2
	var col := Vector3.ZERO
	for s: Array in _grid.get(Vector2i(floori(p.x / 16.0), floori(p.z / 16.0)), []):
		var to := Vector3(s[0], s[1], s[2]) - p
		var d := to.length()
		if d < 16.0:
			var near := pow(1.0 - pow(d / 16.0, 4.0), 2.0) * pow(maxf(d, 0.8), -1.2) * clampf(sqrt(s[6]) * 0.17, 0.5, 3.2)
			var c := Color(s[3], s[4], s[5]).linear_to_srgb()
			dir += to / d * near
			col += Vector3(c.r, c.g, c.b) * near
	var lit := Day.sun_at(p)
	if Day.lamps < 1.0:                                                   # by day there is one lamp, and it is a long way up
		dir = dir * Day.lamps + Vector3(0.38, 0.70, 0.60) * (lit + 0.05) * 3.0 * (1.0 - Day.lamps)
		col = col * Day.lamps + Vector3(Day.sun.r, Day.sun.g, Day.sun.b) * lit * 1.3 + Vector3(Day.sky.r, Day.sky.g, Day.sky.b) * 0.3
	return [dir.normalized(), col.limit_length(1.5)]


func _physics_process(_dt: float) -> void:
	var chest := global_position + Vector3(0.0, 1.2, 0.0)
	if Engine.get_physics_frames() % 12 == 0:
		var l := lamp_at(chest)
		(get_parent() as Player).body.paint("lamp_dir", l[0])
		(get_parent() as Player).body.paint("lamp_col", l[1])
	var space := get_world_3d().direct_space_state
	var down := PhysicsRayQueryParameters3D.create(chest, chest + Vector3.DOWN * 6.0)
	down.collision_mask = 1
	var hit := space.intersect_ray(down)
	_blob.visible = not hit.is_empty()
	if hit:
		_blob.global_position = hit.position + hit.normal * 0.02
		_blob.global_basis = Basis(Quaternion(Vector3.UP, hit.normal))
