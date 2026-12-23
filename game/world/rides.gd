class_name Rides extends Node3D
## Things in the city that never stop: the big wheel on the pier, and the train over Canal Street.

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


func _ready() -> void:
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
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


func train_near(at: Vector3) -> float:
	return _train.reduce(func(best: float, m: MeshInstance3D) -> float: return minf(best, m.global_position.distance_to(at)), 999.0)


func _process(dt: float) -> void:
	_t += dt
	_tick += 1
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
