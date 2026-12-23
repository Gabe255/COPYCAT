class_name Rides extends Node3D
## Things in the city that never stop: the big wheel and the train in Westbrook; in Miami, boats on the bay and a small plane with something to say; in Los Angeles the plane has a film to sell, and the Palisade sweeps the sky for stars.

const AXLE := Vector3(0.0, 15.2, 112.0)
const CABINS := 10
const RAILS := Vector3(-175.0, 6.95, -65.0)
const RUN := 380.0
const EVERY := 46.0

var game: Game
var _ring: MeshInstance3D
var _cabins: Array[MeshInstance3D] = []
var _train: Array[MeshInstance3D] = []
var _t := 20.0
var _tick := 0
var _plane: Node3D
var _lights: Array[Node3D] = []
var _boats: Array[MeshInstance3D] = []
var _wakes: Array[CPUParticles3D] = []


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	if City.now != "westbrook":
		_tow(["EVERYBODY HAS A FACE", "YOU LOOK FAMILIAR"] if City.now == "miami" else ["TWO OF ME  TONIGHT", "REX IS WATCHING"])
		if City.now == "miami":
			_over_the_bay()
		else:
			_premiere()
		return
	_ring = Motor.piece("wheel_ring")
	_ring.position = AXLE
	Motor.paint(_ring, "lights", 1.0)
	add_child(_ring)
	for i in CABINS:
		var c := Motor.piece("wheel_cabin", Color.from_hsv(i / float(CABINS), 0.62, 0.55))
		Motor.paint(c, "lights", 1.0)
		add_child(c)
		_cabins.append(c)
	for i in 4:
		var m := Motor.piece("train", Color(0.34, 0.36, 0.44))
		Motor.paint(m, "lights", 1.0)
		m.position = Vector3(-999, 0, 0)
		add_child(m)
		_train.append(m)


func train_near(at: Vector3) -> float:
	return _train.reduce(func(best: float, m: MeshInstance3D) -> float: return minf(best, m.global_position.distance_to(at)), 999.0)


func _process(dt: float) -> void:
	_t += dt
	_tick += 1
	if _plane:
		_fly()
		return
	_ring.rotation.z = _t * 0.09
	for i in CABINS:
		var a := _t * 0.09 + TAU * i / CABINS
		_cabins[i].position = AXLE + Vector3(cos(a), sin(a), 0.0) * 12.6
		_cabins[i].rotation.z = sin(_t * 0.9 + i) * 0.05
	var along := fposmod(_t, EVERY) * 15.0
	for i in 4:
		var x := along - i * 15.6
		_train[i].visible = x > 0.0 and x < RUN
		_train[i].position = RAILS + Vector3(x, 0, 0) if _train[i].visible else Vector3(-999, 0, 0)
		if _tick % 10 == i:
			Motor.light(_train[i], _train[i].position + Vector3(0, 1, 0))


func _tow(says: Array[String]) -> void:
	_plane = Node3D.new()
	var body := Motor.piece("plane", Color(0.85, 0.30, 0.22))
	Motor.paint(body, "lights", 1.0)
	_plane.add_child(body)
	var sheet := MeshInstance3D.new()                          # what it tows
	var cloth := PlaneMesh.new()
	cloth.size = Vector2(27.0, 3.4)
	cloth.orientation = PlaneMesh.FACE_Z
	var white := StandardMaterial3D.new()
	white.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	white.cull_mode = BaseMaterial3D.CULL_DISABLED
	white.albedo_color = Color(0.92, 0.80, 0.78)
	cloth.material = white
	sheet.mesh = cloth
	sheet.position = Vector3(-24.0, -0.4, 0.0)
	_plane.add_child(sheet)
	for side: float in [1.0, -1.0]:
		var words := Label3D.new()
		words.text = says[0 if side > 0.0 else 1]
		words.font = Hud.FONT
		words.font_size = 256
		words.pixel_size = 0.0118
		words.outline_size = 0
		words.modulate = Color(0.62, 0.05, 0.20)
		words.position = Vector3(-24.0, -0.4, 0.06 * side)
		words.rotation.y = 0.0 if side > 0.0 else PI
		_plane.add_child(words)
	add_child(_plane)


func _over_the_bay() -> void:
	for i in 3:
		var m := Motor.piece("boat", [Color(0.90, 0.88, 0.92), Color(0.16, 0.42, 0.50), Color(0.70, 0.16, 0.24)][i])
		Motor.paint(m, "lights", 1.0)
		add_child(m)
		_boats.append(m)
		var w := CPUParticles3D.new()                          # white water
		w.amount = 26
		w.lifetime = 2.6
		w.local_coords = false
		w.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		w.emission_box_extents = Vector3(0.2, 0.05, 0.9)
		w.position = Vector3(-3.2, 0.1, 0.0)
		w.direction = Vector3(0, 1, 0)
		w.gravity = Vector3(0, -0.6, 0)
		w.initial_velocity_max = 0.7
		w.scale_amount_min = 1.0
		w.scale_amount_max = 2.6
		w.mesh = QuadMesh.new()
		var foam := StandardMaterial3D.new()
		foam.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		foam.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		foam.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		foam.albedo_color = Color(0.95, 0.80, 0.86, 0.28)
		foam.albedo_texture = Westbrook.puff()
		w.mesh.material = foam
		m.add_child(w)
		_wakes.append(w)


## Two big lights on the pavement, looking for somebody famous.
func _premiere() -> void:
	var cone := CylinderMesh.new()
	cone.top_radius = 7.0
	cone.bottom_radius = 0.7
	cone.height = 120.0
	cone.cap_top = false
	cone.cap_bottom = false
	cone.radial_segments = 20
	for i in 2:
		var hub := Node3D.new()
		hub.position = Vector3([13.0, 27.0][i], 0.9, 11.4)
		var m := MeshInstance3D.new()
		var mat := ShaderMaterial.new()
		mat.shader = load("res://world/beam.gdshader")
		mat.set_shader_parameter("colour", Vector3(1.0, 0.86, 0.62))
		mat.set_shader_parameter("rising", 1.0)
		mat.set_shader_parameter("power", 1.5)
		m.mesh = cone
		m.material_override = mat
		m.position.y = 60.0
		hub.add_child(m)
		add_child(hub)
		_lights.append(hub)


func _fly() -> void:
	var a := _t * 0.045                                        # up the beach, round over the sea, down it again
	var mid_air := 150.0 if City.now == "miami" else -40.0      # in Los Angeles it goes round downtown and back over the boulevard
	_plane.position = Vector3(mid_air + cos(a) * 62.0, (34.0 if City.now == "miami" else 52.0) + sin(a * 3.0) * 2.0, sin(a) * 190.0)
	var to := Vector3(-sin(a) * 62.0, 0.0, cos(a) * 190.0).normalized()
	_plane.rotation = Vector3(0.0, atan2(-to.z, to.x), 0.0)
	for i in _lights.size():
		_lights[i].rotation = Vector3(0.42 * sin(_t * 0.31 + i * 2.4), 0.0, 0.46 * cos(_t * 0.23 + i * 1.7))
	for i in _boats.size():
		var go_round: float = [0.05, -0.036, 0.042][i]
		var b := _t * go_round + i * 2.1
		var wide: Vector2 = [Vector2(46, 120), Vector2(64, 90), Vector2(38, 130)][i]
		var mid: Vector3 = [Vector3(-186, 0, 10), Vector3(-196, 0, -20), Vector3(210, 0, 0)][i]
		_boats[i].position = mid + Vector3(cos(b) * wide.x, City.at("low") + 0.15 + 0.08 * sin(_t * 2.2 + i), sin(b) * wide.y)
		var go := Vector3(-sin(b) * wide.x, 0.0, cos(b) * wide.y) * signf(go_round)
		_boats[i].rotation = Vector3(0.0, atan2(-go.z, go.x), 0.05 + 0.03 * sin(_t * 2.6 + i))
