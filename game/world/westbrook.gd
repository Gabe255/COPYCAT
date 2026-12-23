extends Node3D
## Westbrook block. The geometry and its light come from art/westbrook; this dresses it and makes it solid.

const DIR := "res://assets/westbrook/"
const WET := {"asphalt": 1.0, "sidewalk": 0.62}                         # how much each kind of ground holds after rain
const SIGNS := ["signs", "neon"]
const PARTY := AABB(Vector3(-12, 0, -30), Vector3(44, 30, 26))       # the only roof he can reach
const CUTOUT := ["leaves", "fence"]
const NOT_SOLID := ["leaves", "glow", "windows", "signs", "marks", "neon", "towers"]


func _ready() -> void:
	var block: Node3D = load(DIR + "block.glb").instantiate()
	add_child(block)
	var made := {}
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
					if low < 5.5 or PARTY.has_point(v[n[k]]):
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


func _water() -> void:
	var sea := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(900, 330)
	var m := ShaderMaterial.new()
	m.shader = load("res://world/water.gdshader")
	m.set_shader_parameter("env", load(DIR + "env.png"))
	m.render_priority = -21
	plane.material = m
	sea.mesh = plane
	sea.position = Vector3(28, -1.5, 80.05 + 165.0)
	add_child(sea)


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
	m.shader = load("res://world/%s.gdshader" % ("neon" if kind == "neon" else "cutout" if kind in CUTOUT else "road" if WET.has(kind) else "baked"))
	if WET.has(kind):
		m.set_shader_parameter("wet", WET[kind])
		m.set_shader_parameter("env", load(DIR + "env.png"))
		m.render_priority = -20                       # drawn after everything solid, before anything see-through lying on it
	m.set_shader_parameter("tex", load(DIR + ("signs" if kind in SIGNS else "plain" if kind == "glow" else kind) + ".png"))
	return m
