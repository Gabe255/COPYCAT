class_name Westbrook extends Node3D
## Westbrook block. The geometry and its light come from art/westbrook; this dresses it and makes it solid.

const DIR := "res://assets/westbrook/"                                 # paint is shared; light and shape belong to each city
const WET := {"asphalt": 1.0, "sidewalk": 0.62}                         # how much each kind of ground holds after rain
const SIGNS := ["signs", "neon"]
const UP := {"losangeles": AABB(Vector3(66, 0, -42), Vector3(40, 30, 84))}       # high ground he can reach: the hill in LA, elsewhere the party roof
const PARTY := AABB(Vector3(-12, 0, -30), Vector3(44, 30, 26))
const CUTOUT := ["leaves", "fence", "frond"]
const NOT_SOLID := ["leaves", "glow", "windows", "signs", "marks", "neon", "towers", "vice", "north", "frond", "lobby", "lot", "reel", "leds", "rooms"]

static var screens: ShaderMaterial          # the wall of them on Stage 9, for whoever wants to be on it
static var show: ShaderMaterial             # and the big one at the drive-in

var _pieces: Array[MeshInstance3D] = []
var _sight := {}                            # which of them can be seen from which square (tests/bake_sight.gd)
var _square := -2
var _beams: MultiMesh
var _lamps: Array = []                      # [where, colour, how much of its beam is showing]


func _ready() -> void:
	City.go(City.now)
	var block: Node3D = load(City.file("block.glb")).instantiate()
	add_child(block)
	var made := {}
	var up: AABB = UP.get(City.now, PARTY)
	for piece: MeshInstance3D in block.find_children("*", "MeshInstance3D", true, false):
		var solid := PackedVector3Array()
		for i in piece.mesh.get_surface_count():
			var kind := piece.mesh.surface_get_material(i).resource_name
			if not made.has(kind):
				made[kind] = _material(kind)
			piece.set_surface_override_material(i, made[kind])
			if piece.name != "far" and kind not in NOT_SOLID:
				var a := piece.mesh.surface_get_arrays(i)
				var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
				var n: PackedInt32Array = a[Mesh.ARRAY_INDEX]
				for k in range(0, n.size(), 3):                     # nothing up there can be bumped into, except around the party
					var low := minf(v[n[k]].y, minf(v[n[k + 1]].y, v[n[k + 2]].y))
					if low < 5.5 or up.has_point(v[n[k]]):
						solid.append_array([v[n[k]], v[n[k + 1]], v[n[k + 2]]])
		if solid.is_empty():
			continue
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(solid)
		var body := StaticBody3D.new()
		var col := CollisionShape3D.new()
		col.shape = shape
		body.add_child(col)
		piece.add_child(body)
	_water()
	_shafts()
	if FileAccess.file_exists(City.file("fronts.json")):
		add_child(Clutter.new())
	_steam()
	if City.now == "westbrook":
		_on_the_lift()
	else:
		_pools()
	if FileAccess.file_exists(City.file("sight.json")):
		_sight = JSON.parse_string(FileAccess.get_file_as_string(City.file("sight.json")))
		for n: String in _sight.names:
			_pieces.append(block.find_child(n, true, false))


func _process(_dt: float) -> void:
	var eye := get_viewport().get_camera_3d()
	if eye == null:
		return
	var at := eye.global_position
	for i in range(Engine.get_process_frames() % 4, _lamps.size(), 4):            # from far off a beam is a paper cone; it goes before that
		var l: Array = _lamps[i]
		var much := 1.0 - smoothstep(30.0, 70.0, at.distance_to(l[0]))
		if absf(much - l[2]) > 0.02 or much == 0.0 and l[2] > 0.0:
			l[2] = much
			_beams.set_instance_color(i, l[1] * much)
	if _sight.is_empty():
		return
	var map: Rect2 = City.at("map")
	var square := -1
	if at.y < 5.0 and map.has_point(Vector2(at.x, at.z)):                         # higher up he sees over the roofs
		square = int((at.z - map.position.y) / 8.0) * int(_sight.wide) + int((at.x - map.position.x) / 8.0)
	if square == _square:
		return
	_square = square
	var seen: Array = _sight.seen[square] if square >= 0 else []
	for piece in _pieces:
		piece.visible = seen.is_empty()
	for n: float in seen:
		_pieces[int(n)].visible = true


func _water() -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://world/water.gdshader")
	m.set_shader_parameter("env", load(City.file("env.png")))
	m.set_shader_parameter("body", Color(0.10, 0.14, 0.21) if City.now == "westbrook" else Color(0.13, 0.30, 0.38) if City.now == "miami" else Color(0.16, 0.22, 0.20))
	m.render_priority = -21
	for s: Vector4 in City.at("sea"):
		var sea := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(s.z, s.w)
		plane.material = m
		sea.mesh = plane
		sea.position = Vector3(s.x, City.at("low"), s.y)
		add_child(sea)
	if City.ALL[City.now].has("pond"):
		var r: Vector4 = City.at("pond")
		var pond := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(r.z, r.w)
		plane.material = m
		pond.mesh = plane
		pond.position = Vector3(r.x, -0.12, r.y)
		add_child(pond)


## Lit from underneath, never still.
func _pools() -> void:
	for r: Array in Hud.plan.pool:
		var m := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(r[2], r[3])
		var paint := ShaderMaterial.new()
		paint.shader = load("res://world/pool.gdshader")
		paint.set_shader_parameter("env", load(City.file("env.png")))
		plane.material = paint
		m.mesh = plane
		m.position = Vector3(r[0] + r[2] / 2.0, 0.02, r[1] + r[3] / 2.0)
		add_child(m)


## The street breathing out through its manholes.
func _steam() -> void:
	for at: Vector3 in City.at("steam"):
		var p := CPUParticles3D.new()
		p.amount = 14
		p.lifetime = 4.2
		p.preprocess = 4.0
		p.position = at + Vector3(0, 0.1, 0)
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		p.emission_sphere_radius = 0.25
		p.direction = Vector3(0.25, 1, 0.1)
		p.spread = 12.0
		p.gravity = Vector3(0.10, 0.05, 0.04)
		p.initial_velocity_min = 0.45
		p.initial_velocity_max = 0.80
		p.angle_max = 360.0
		p.angular_velocity_max = 18.0
		p.scale_amount_curve = Curve.new()
		p.scale_amount_curve.max_value = 3.0
		p.scale_amount_curve.add_point(Vector2(0, 0.5))
		p.scale_amount_curve.add_point(Vector2(1, 3.0))
		var l: Color = Color(0.50, 0.44, 0.62)
		p.color_ramp = Gradient.new()
		p.color_ramp.offsets = PackedFloat32Array([0.0, 0.18, 1.0])
		p.color_ramp.colors = PackedColorArray([Color(l, 0.0), Color(l, 0.17), Color(l, 0.0)])
		p.mesh = QuadMesh.new()
		p.mesh.size = Vector2(0.9, 0.9)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.vertex_color_use_as_albedo = true
		m.albedo_texture = puff()
		p.mesh.material = m
		p.visibility_range_end = 70.0
		add_child(p)


static func puff() -> GradientTexture2D:
	var g := GradientTexture2D.new()
	g.width = 64
	g.height = 64
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	g.gradient = Gradient.new()
	g.gradient.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	g.gradient.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CUBIC
	return g


## What Dre is meant to be working on.
func _on_the_lift() -> void:
	var car := Node3D.new()
	car.position = Vector3(14.0, 1.60, 15.6)
	car.rotation.y = PI / 2.0
	var parts: Array[MeshInstance3D] = [Motor.piece("sports", Color(0.50, 0.05, 0.16))]
	Motor.paint(parts[0], "seams", Car.KINDS.sports.seams)
	for x: float in Car.KINDS.sports.axles:
		for s: float in [-1.0, 1.0]:
			if x > 0.0 and s > 0.0:
				continue                                 # one wheel is always off
			var w := Motor.piece("tyre")
			w.position = Vector3(x, 0.28, 0.82 * s)
			parts.append(w)
	for m in parts:
		car.add_child(m)
		Motor.light(m, Vector3(14.0, 2.6, 14.5))
	add_child(car)


## Light you can see hanging in the damp air under every street lamp.
func _shafts() -> void:
	var lamps := StreetLight.spots.filter(func(s: Array) -> bool: return s[6] in [430.0, 520.0])
	var cone := CylinderMesh.new()
	cone.top_radius = 0.16
	cone.bottom_radius = 2.3
	cone.height = 1.0
	cone.cap_top = false
	cone.cap_bottom = false
	cone.radial_segments = 20
	cone.rings = 1
	var m := ShaderMaterial.new()
	m.shader = load("res://world/beam.gdshader")
	m.set_shader_parameter("power", 1.1)
	m.set_shader_parameter("near", 9.0)
	m.set_shader_parameter("outside", 1.0)
	cone.material = m
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = cone
	many.instance_count = lamps.size()
	for i in lamps.size():
		var s: Array = lamps[i]
		many.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(1.0, s[1], 1.0)), Vector3(s[0], s[1] * 0.5, s[2])))
		many.set_instance_color(i, Color(s[3], s[4], s[5]))
		_lamps.append([Vector3(s[0], s[1], s[2]), Color(s[3], s[4], s[5]), 1.0])
	_beams = many
	var all := MultiMeshInstance3D.new()
	all.multimesh = many
	add_child(all)


func _material(kind: String) -> Material:
	var m := ShaderMaterial.new()
	if kind == "col":
		var hidden := StandardMaterial3D.new()
		hidden.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		hidden.albedo_color = Color(0, 0, 0, 0)
		return hidden
	m.shader = load("res://world/%s.gdshader" % ("neon" if kind == "neon" else "cutout" if kind in CUTOUT else "road" if WET.has(kind) else "glass" if kind == "windows" else "baked"))
	if kind == "rooms":
		m.shader = load("res://world/rooms.gdshader")
		m.set_shader_parameter("env", load(City.file("env.png")))
	elif kind in ["reel", "leds"]:
		m.shader = load("res://world/%s.gdshader" % kind)
		m.set_shader_parameter("tex", load(DIR + "reel.png"))
		if kind == "leds":
			m.set_shader_parameter("face", load("res://assets/faces/miles_body.png"))
			screens = m
		else:
			show = m
		return m
	if WET.has(kind):
		m.set_shader_parameter("wet", WET[kind] * City.at("wet"))
		m.set_shader_parameter("env", load(City.file("env.png")))
		m.render_priority = -20                       # drawn after everything solid, before anything see-through lying on it
	if kind == "windows":
		m.set_shader_parameter("env", load(City.file("env.png")))
	m.set_shader_parameter("tex", load(DIR + ("signs" if kind in SIGNS else "plain" if kind == "glow" else kind) + ".png"))
	return m
