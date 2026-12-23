class_name Motor
## Hands out the hard, shiny things from art/miles/motors.py: car bodies, wheels, the cat; the guns and hiding places from guns.py.

static var _all: Node3D
static var _worn: Array[Node3D] = []           # the ones with a picture for a surface
const WORN := ["guns", "props", "street", "den", "bank"]


static func piece(named: String, coat := Color.WHITE) -> MeshInstance3D:
	if not is_instance_valid(_all):
		_all = load("res://assets/motors/motors.glb").instantiate()
	if _worn.is_empty() or not is_instance_valid(_worn[0]):
		_worn.assign(WORN.map(func(w: String) -> Node3D: return load("res://assets/motors/%s.glb" % w).instantiate()))
	var set_in := _worn.find_custom(func(n: Node3D) -> bool: return n.has_node(named))
	var m: MeshInstance3D = (_worn[set_in] if set_in >= 0 else _all).find_child(named, true, false).duplicate()
	m.transform = Transform3D.IDENTITY
	var mat := ShaderMaterial.new()
	mat.shader = load("res://player/%s.gdshader" % ("arms" if set_in >= 0 else "shiny"))
	if set_in >= 0:
		mat.set_shader_parameter("tex", load("res://assets/motors/%s.png" % WORN[set_in]))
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
