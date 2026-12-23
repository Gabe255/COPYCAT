class_name Fx
## Flashes, sparks, smoke, and light that moves. The city's light is baked; these four spare lights are poured on top of it.

const LIGHTS := 4
static var _on: Node3D
static var _asked: Array = []             # [where, colour, strength, reach] wanted this frame
static var _pops: Array = []              # [where, colour, strength, reach, seconds left, seconds in all]
static var beams := Projection(Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO)       # headlights of the car he is in


static func ready(on: Node3D) -> void:
	_on = on
	_asked.clear()
	_pops.clear()
	beams = Projection(Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO)


## A light for this frame only.
static func shine(at: Vector3, colour: Color, strength: float, reach: float) -> void:
	_asked.append([at, colour, strength, reach])


## A light that dies away.
static func pop(at: Vector3, colour: Color, strength: float, reach: float, secs: float) -> void:
	_pops.append([at, colour, strength, reach, secs, secs])


static var wet := 0.0              # how hard it is raining, 0 to 1


static func pour(dt: float, eye: Vector3) -> void:
	for p: Array in _pops:
		p[4] -= dt
	_pops = _pops.filter(func(p: Array) -> bool: return p[4] > 0.0)
	var all := _asked + _pops.map(func(p: Array) -> Array: return [p[0], p[1], p[2] * p[4] / p[5], p[3]])
	_asked = []
	all.sort_custom(func(a: Array, b: Array) -> bool: return a[0].distance_squared_to(eye) - a[2] * 60.0 < b[0].distance_squared_to(eye) - b[2] * 60.0)
	var where := Projection(Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO)
	var tone := Projection(Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO)
	for i in mini(all.size(), LIGHTS):
		var l: Array = all[i]
		var c: Color = (l[1] as Color).srgb_to_linear() * l[2]
		where[i] = Vector4(l[0].x, l[0].y, l[0].z, l[3])
		tone[i] = Vector4(c.r, c.g, c.b, 0.0)
	RenderingServer.global_shader_parameter_set("pops", where)
	RenderingServer.global_shader_parameter_set("pops_tone", tone)
	RenderingServer.global_shader_parameter_set("beams", beams)


static func _glow_mat() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m


static func _burst(on: Node3D, at: Vector3, n: int, secs: float, size: Vector2) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false                     # it starts by itself the moment it is added, before anybody has said where
	p.one_shot = true
	p.explosiveness = 0.9
	p.amount = n
	p.lifetime = secs
	p.mesh = QuadMesh.new()
	p.mesh.size = size
	p.mesh.material = _glow_mat()
	p.scale_amount_curve = Curve.new()
	p.scale_amount_curve.add_point(Vector2(0, 1))
	p.scale_amount_curve.add_point(Vector2(1, 0))
	on.add_child(p)
	p.global_position = at
	p.finished.connect(p.queue_free)
	return p


static func sparks(on: Node3D, at: Vector3, colour: Color, n: int, away := Vector3.UP) -> void:
	var p := _burst(on, at, n, 0.45, Vector2(0.025, 0.12))
	p.particle_flag_align_y = true
	(p.mesh.material as StandardMaterial3D).billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED
	(p.mesh.material as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
	p.direction = away
	p.spread = 60.0
	p.gravity = Vector3(0, -9, 0)
	p.initial_velocity_min = 2.0
	p.initial_velocity_max = 6.0
	p.color = colour * 2.0
	p.emitting = true


## Every colour at once, and it takes its time coming down.
static func confetti(on: Node3D, at: Vector3) -> void:
	var p := _burst(on, at, 260, 3.2, Vector2(0.10, 0.15))
	var m := p.mesh.material as StandardMaterial3D
	m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
	m.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	p.particle_flag_rotate_y = true
	p.explosiveness = 1.0
	p.particle_flag_align_y = true
	p.direction = Vector3.UP
	p.spread = 180.0
	p.gravity = Vector3(0, -2.6, 0)
	p.damping_min = 3.0
	p.damping_max = 6.0
	p.initial_velocity_min = 3.0
	p.initial_velocity_max = 11.0
	p.angular_velocity_max = 500.0
	p.scale_amount_curve = null
	p.color_initial_ramp = Gradient.new()
	p.color_initial_ramp.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	var tones: Array[Color] = [Color(1.0, 0.25, 0.50), Color(1.0, 0.80, 0.22), Color(0.22, 0.88, 1.0), Color(0.66, 0.40, 1.0), Color(0.40, 0.95, 0.55), Color(1, 1, 1)]
	p.color_initial_ramp.offsets = PackedFloat32Array(range(6).map(func(i: int) -> float: return i / 6.0))
	p.color_initial_ramp.colors = PackedColorArray(tones)
	p.emitting = true
	pop(at, Color(1.0, 0.45, 0.75), 4.0, 14.0, 0.5)


## A burst of torn light where he changes.
static func torn(on: Node3D, at: Vector3) -> void:
	var p := _burst(on, at + Vector3(0, 0.95, 0), 46, 0.8, Vector2(0.05, 0.16))
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(0.28, 0.85, 0.28)
	p.direction = Vector3.UP
	p.spread = 80.0
	p.gravity = Vector3(0, 0.6, 0)
	p.initial_velocity_min = 0.6
	p.initial_velocity_max = 2.4
	p.color_initial_ramp = Gradient.new()
	p.color_initial_ramp.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	p.color_initial_ramp.set_color(0, Color(0.62, 0.25, 1.0))
	p.color_initial_ramp.set_color(1, Color(0.62, 0.25, 1.0))
	p.color_initial_ramp.add_point(0.5, Color(0.15, 0.9, 1.0))
	p.emitting = true
	pop(at + Vector3(0, 1.2, 0), Color(0.55, 0.35, 1.0), 1.6, 6.0, 0.7)


## Enough to stand in the middle of.
static func cloud(on: Node3D, at: Vector3) -> void:
	var p := smoke(on, at + Vector3(0, 0.5, 0))
	p.emitting = false
	p.one_shot = true
	p.amount = 34
	p.lifetime = 8.0
	p.explosiveness = 0.92
	p.mesh.size = Vector2(1.9, 1.9)
	p.spread = 85.0
	p.gravity = Vector3.ZERO
	p.initial_velocity_min = 1.5
	p.initial_velocity_max = 6.5
	p.damping_min = 3.5
	p.damping_max = 5.0
	p.color_ramp.offsets = PackedFloat32Array([0.0, 0.7, 1.0])
	p.color_ramp.colors = PackedColorArray([Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)])
	p.color = Color(0.52, 0.44, 0.66, 0.62)
	p.finished.connect(p.queue_free)
	p.emitting = true
	pop(at + Vector3(0, 0.8, 0), Color(0.65, 0.45, 1.0), 2.0, 8.0, 0.5)


static func smoke(on: Node3D, at: Vector3) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = 18
	p.lifetime = 1.8
	p.mesh = QuadMesh.new()
	p.mesh.size = Vector2(0.9, 0.9)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = soft()
	p.mesh.material = m
	p.direction = Vector3.UP
	p.spread = 14.0
	p.gravity = Vector3(0.3, 1.0, 0)
	p.initial_velocity_min = 0.8
	p.initial_velocity_max = 1.8
	p.angle_max = 360.0
	p.scale_amount_curve = Curve.new()
	p.scale_amount_curve.max_value = 3.0
	p.scale_amount_curve.add_point(Vector2(0, 0.3))
	p.scale_amount_curve.add_point(Vector2(1, 2.0))
	p.color_ramp = Gradient.new()
	p.color_ramp.set_color(0, Color(1, 1, 1, 1))
	p.color_ramp.set_color(1, Color(1, 1, 1, 0))
	p.color = Color(0.5, 0.48, 0.52, 0.35)
	p.position = at
	on.add_child(p)
	return p


static var _soft: GradientTexture2D
static func soft() -> GradientTexture2D:
	if not _soft:
		_soft = GradientTexture2D.new()
		_soft.fill = GradientTexture2D.FILL_RADIAL
		_soft.fill_from = Vector2(0.5, 0.5)
		_soft.fill_to = Vector2(0.5, 0.0)
		_soft.gradient = Gradient.new()
		_soft.gradient.set_color(0, Color(1, 1, 1, 1))
		_soft.gradient.set_color(1, Color(1, 1, 1, 0))
	return _soft


## The streak a shot leaves, and the flash it came from.
static func shot(on: Node3D, from: Vector3, to: Vector3, colour: Color) -> void:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.018, 0.018, 1.0)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = colour * 2.5
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	b.material = mat
	m.mesh = b
	on.add_child(m)
	var long := from.distance_to(to)
	if long > 0.2:
		m.look_at_from_position(from.lerp(to, 0.5), to, Vector3.UP if absf(from.direction_to(to).y) < 0.98 else Vector3.RIGHT)
		m.scale.z = long
	var t := m.create_tween()
	t.tween_property(mat, "albedo_color:a", 0.0, 0.09)
	t.tween_callback(m.queue_free)
	var f := _burst(on, from, 3, 0.07, Vector2(0.34, 0.34))
	(f.mesh.material as StandardMaterial3D).albedo_texture = soft()
	f.angle_max = 360.0
	f.color = colour * 1.8
	f.emitting = true
	pop(from, colour, 3.2, 9.0, 0.09)
