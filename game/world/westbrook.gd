extends Node3D
## Westbrook block. The geometry and its light come from art/westbrook; this dresses it and makes it solid.

const DIR := "res://assets/westbrook/"
const SIGNS := ["signs", "neon"]
const CUTOUT := ["leaves", "fence"]
const NOT_SOLID := ["leaves", "glow", "windows", "signs", "neon", "towers"]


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
				for k: int in a[Mesh.ARRAY_INDEX]:
					solid.append(a[Mesh.ARRAY_VERTEX][k])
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


func _material(kind: String) -> Material:
	var m := ShaderMaterial.new()
	if kind == "col":
		var hidden := StandardMaterial3D.new()
		hidden.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		hidden.albedo_color = Color(0, 0, 0, 0)
		return hidden
	m.shader = load("res://world/%s.gdshader" % ("neon" if kind == "neon" else "cutout" if kind in CUTOUT else "baked"))
	m.set_shader_parameter("tex", load(DIR + ("signs" if kind in SIGNS else "plain" if kind == "glow" else kind) + ".png"))
	return m
