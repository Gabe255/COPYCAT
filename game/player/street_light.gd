class_name StreetLight extends Node3D
## The city's light is baked in, so characters borrow it: real lights sit on the lamps nearest to them.

const COUNT := 4
static var spots: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/westbrook/lights.json"))
static var _grid := {}
var _lamps: Array[OmniLight3D] = []
var _at: Array[int] = []
var _next: Array[int] = []
var _wait := 0.0
var _blob := blob()


func _ready() -> void:
	for i in COUNT:
		var l := OmniLight3D.new()
		l.top_level = true
		l.omni_range = 16.0
		l.omni_attenuation = 1.2
		l.light_energy = 0.0
		l.light_cull_mask = 2          # only Miles; everyone else is lit by lamp_at()
		add_child(l)
		_lamps.append(l)
		_at.append(-1)
		_next.append(-1)
	_blob.top_level = true
	add_child(_blob)


## The soft shadow under someone's feet.
static func blob() -> MeshInstance3D:
	var b := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(1.15, 1.15)
	q.orientation = PlaneMesh.FACE_Y
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color(0, 0, 0, 0.62))
	g.gradient.set_color(1, Color(0, 0, 0, 0))
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = g
	q.material = m
	b.mesh = q
	return b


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
	return [dir.normalized(), col.limit_length(1.5)]


func _physics_process(dt: float) -> void:
	var chest := global_position + Vector3(0.0, 1.2, 0.0)
	var space := get_world_3d().direct_space_state
	var down := PhysicsRayQueryParameters3D.create(chest, chest + Vector3.DOWN * 6.0)
	down.collision_mask = 1
	var hit := space.intersect_ray(down)
	_blob.visible = not hit.is_empty()
	if hit:
		_blob.global_position = hit.position + hit.normal * 0.02
		_blob.global_basis = Basis(Quaternion(Vector3.UP, hit.normal))
	_wait -= dt
	if _wait <= 0.0:
		_wait = 0.25
		_choose(chest, space)
	for i in COUNT:
		var l := _lamps[i]
		if _at[i] != _next[i]:
			l.light_energy = move_toward(l.light_energy, 0.0, dt * 8.0)
			if l.light_energy < 0.01:
				_at[i] = _next[i]
				if _at[i] >= 0:
					var s: Array = spots[_at[i]]
					l.global_position = Vector3(s[0], s[1], s[2])
					var c := Color(s[3], s[4], s[5])
					l.light_color = c.linear_to_srgb()
		elif _at[i] >= 0:
			l.light_energy = move_toward(l.light_energy, clampf(sqrt(spots[_at[i]][6]) * 0.17, 0.5, 3.2), dt * 5.0)


func _choose(p: Vector3, space: PhysicsDirectSpaceState3D) -> void:
	var best: Array = []
	for i in spots.size():
		var s: Array = spots[i]
		var d := p.distance_to(Vector3(s[0], s[1], s[2]))
		if d < 15.0:
			best.append([s[6] / (d * d + 2.0), i])
	best.sort_custom(func(a, b): return a[0] > b[0])
	var pick: Array[int] = []
	for b: Array in best.slice(0, 10):
		var s: Array = spots[b[1]]
		var ray := PhysicsRayQueryParameters3D.create(p, p.lerp(Vector3(s[0], s[1], s[2]), 0.9))
		ray.collision_mask = 1
		if space.intersect_ray(ray).is_empty():
			pick.append(b[1])
			if pick.size() == COUNT:
				break
	for i in COUNT:                       # lamps already in use stay where they are
		if _next[i] not in pick:
			_next[i] = -1
	for want in pick:
		if want not in _next:
			_next[_next.find(-1)] = want
