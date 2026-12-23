class_name Motor
## Hands out the hard, shiny things from art/miles/motors.py: car bodies, wheels, the cat; and the guns from guns.py.

static var _all: Node3D
static var _guns: Node3D


static func piece(named: String, coat := Color.WHITE) -> MeshInstance3D:
	if not is_instance_valid(_all):
		_all = load("res://assets/motors/motors.glb").instantiate()
	if not is_instance_valid(_guns):
		_guns = load("res://assets/motors/guns.glb").instantiate()
	var gun: bool = _guns.has_node(named)
	var m: MeshInstance3D = (_guns if gun else _all).find_child(named, true, false).duplicate()
	m.transform = Transform3D.IDENTITY
	var mat := ShaderMaterial.new()
	mat.shader = load("res://player/%s.gdshader" % ("arms" if gun else "shiny"))
	if gun:
		mat.set_shader_parameter("tex", load("res://assets/motors/guns.png"))
	mat.set_shader_parameter("env", load(City.file("env.png")))
	mat.set_shader_parameter("coat", coat)
	m.set_surface_override_material(0, mat)
	return m


static func paint(m: MeshInstance3D, what: String, value: Variant) -> void:
	(m.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter(what, value)


static func light(m: MeshInstance3D, at: Vector3) -> void:
	var l := StreetLight.lamp_at(at)
	paint(m, "lamp_dir", l[0])
	paint(m, "lamp_col", l[1])
