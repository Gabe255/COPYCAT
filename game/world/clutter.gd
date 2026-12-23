class_name Clutter extends Node3D
## What makes a pavement somebody's: art on the shutters, and things left standing in front of them. Same city every time.

## how much room each thing takes: half its width along the wall, half its depth, how tall
const ROOM := {"vender": Vector3(0.48, 0.40, 1.84), "bags": Vector3(0.95, 0.45, 0.6), "boxes": Vector3(0.62, 0.35, 0.75), "crates": Vector3(0.38, 0.26, 0.55), "newsbox": Vector3(0.50, 0.22, 1.15), "couch": Vector3(1.02, 0.46, 0.8),
	"table": Vector3(0.85, 0.35, 0.8), "planter": Vector3(0.38, 0.38, 0.8), "board": Vector3(0.30, 0.24, 1.0), "barrier": Vector3(1.15, 0.30, 0.95)}
const BY_SHUTTERS := ["bags", "boxes", "vender", "couch", "newsbox", "crates", "bags", "vender", "barrier", "boxes", "planter"]
const BY_SHOPS := {"deli": ["crates", "newsbox", "board"], "florist": ["planter", "planter", "crates"], "diner": ["table", "table", "board"], "noodle": ["table", "table", "planter"], "pizza": ["table", "board", "table"], "laundry": ["vender", "planter"],
	"barber": ["planter", "board"], "records": ["crates", "board"], "kicks": ["planter", "newsbox"], "arcade": ["vender", "newsbox"], "pawn": ["boxes", "newsbox"]}

## Dre's garage, each over the plain box the city was built with: what, where, which way it faces, and what is new and has to stop people
const DEN := [["bench", Vector2(9.2, 16.0), 1.571], ["chest", Vector2(18.6, 11.0), 3.142], ["tires", Vector2(10.6, 11.0), 0.0], ["tires", Vector2(17.9, 12.3), 2.0], ["settee", Vector2(20.9, 16.6), 1.571], ["sofa", Vector2(23.3, 14.6), 0.0],
	["low", Vector2(23.3, 16.6), 0.0], ["desk", Vector2(12.4, 24.0), 3.142], ["cab_a", Vector2(26.9, 10.1), 0.0], ["cab_b", Vector2(25.9, 10.1), 0.0], ["rail", Vector2(26.4, 23.9), 1.571], ["fridge", Vector2(22.0, 24.1), 3.142], ["kitchen", Vector2(19.4, 24.2), 3.142], ["stand", Vector2(23.3, 18.95), 3.142],
	["post", Vector2(12.55, 15.6), 0.0], ["post", Vector2(15.45, 15.6), 3.142], ["pegs", Vector2(8.42, 16.0), 1.571, Vector3.ZERO, 1.5], ["engine", Vector2(17.9, 14.6), 0.5, Vector3(0.55, 0.40, 1.1)], ["seat", Vector2(13.7, 22.7), -0.5, Vector3(0.32, 0.32, 1.2)]]

var spots: Array = []              # {kind, at, yaw}, for tests and the curious


func _ready() -> void:
	await get_tree().physics_frame                                            # the walls have to be there before anything leans on them
	await get_tree().physics_frame
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(City.file("fronts.json")))
	var dice := RandomNumberGenerator.new()
	dice.seed = 10
	var art := SurfaceTool.new()
	art.begin(Mesh.PRIMITIVE_TRIANGLES)
	var piece := 0
	var turn := 0
	for w: Array in d.shutter:
		if City.at("doors").any(func(q: Array) -> bool: return q[1] == "bank" and Vector2(q[3].x - w[0], q[3].z - w[1]).dot(Vector2(w[2], w[3])) > 0.0 and Vector2(q[3].x - w[0], q[3].z - w[1]).length() < w[4]):
			continue                                                             # it is not a shutter any more
		var o := Vector3(w[0], 0.0, w[1])
		var along := Vector3(w[2], 0.0, w[3])
		var out := along.cross(Vector3.UP)
		var on: float = 4.3 if w[4] > 13.0 else 3.4                          # past the posters
		while on + 5.4 < w[4] - 0.6:
			var wide := minf(7.6, w[4] - 0.7 - on)
			_art(art, o + along * on + out * -0.07, along, out, wide, piece)
			piece = (piece + 3) % 10
			on += wide + dice.randf_range(1.5, 5.0)
		on = dice.randf_range(1.2, 3.0)
		while on < w[4] - 1.4:
			var kind: String = BY_SHUTTERS[turn % BY_SHUTTERS.size()]
			turn += 1
			if ROOM[kind].z > 1.5:                                             # nothing tall in front of the posters
				on = maxf(on, 5.0)
			_stand(kind, o + along * (on + ROOM[kind].x), out, dice)
			on += ROOM[kind].x * 2.0 + dice.randf_range(3.5, 9.0)
	for w: Array in d.shop:
		var o := Vector3(w[0], 0.0, w[1])
		var along := Vector3(w[2], 0.0, w[3])
		var out := along.cross(Vector3.UP)
		var set_out: Array = BY_SHOPS.get(w[5], [])
		for i in set_out.size():                                                 # either side of the door, never in front of it
			var t: float = [0.16, 0.84, 0.33][i]
			_stand(set_out[i], o + along * (w[4] * t), out, dice)
	art.generate_tangents()
	var m := MeshInstance3D.new()
	m.mesh = art.commit()
	var mat := ShaderMaterial.new()
	mat.shader = load("res://world/paint.gdshader")
	mat.set_shader_parameter("tex", load(City.file("graffiti.png")))
	mat.set_shader_parameter("ribs", load(City.file("shutter.png")))
	m.material_override = mat
	add_child(m)
	for q: Array in DEN:
		_put(q[0], Vector3(q[1].x, q[4] if q.size() > 4 else 0.15, q[1].y), q[2], q[3] if q.size() > 3 else Vector3.ZERO, 40.0)


func _art(s: SurfaceTool, o: Vector3, along: Vector3, out: Vector3, wide: float, n: int) -> void:
	var tall := wide * 0.39
	var low := maxf(3.15 - tall, 0.1) * 0.6
	var cell := Vector2(0.5, 0.2)
	var from := Vector2(n % 2, n / 2) * cell
	var corners := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
	for i: int in [0, 2, 1, 0, 3, 2]:
		var c: Vector2 = corners[i]
		s.set_normal(out)
		s.set_uv(from + Vector2(c.x, 1.0 - c.y) * cell)
		s.set_uv2(Vector2(c.x * wide, low + c.y * tall))
		s.add_vertex(o + along * c.x * wide + Vector3(0, low + c.y * tall, 0))


func _stand(kind: String, at: Vector3, out: Vector3, dice: RandomNumberGenerator) -> void:
	var room: Vector3 = ROOM[kind]
	var p := at + out * (room.y + 0.16 + dice.randf_range(0.0, 0.12)) + Vector3(0, 0.15, 0)
	var space := get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()                              # something is standing there already?
	var shape := BoxShape3D.new()
	shape.size = Vector3(room.x * 2.0 + 0.5, room.z * 0.8, room.y * 2.0)
	q.shape = shape
	q.collision_mask = 1
	var yaw := atan2(out.x, out.z)
	q.transform = Transform3D(Basis(Vector3.UP, yaw), p + Vector3(0, room.z * 0.5 + 0.12, 0))
	if space.intersect_shape(q, 1):
		return
	yaw += dice.randf_range(-0.10, 0.10)
	_put(kind, p, yaw, room, 62.0)
	spots.append({"kind": kind, "at": p, "yaw": yaw})


func _put(kind: String, p: Vector3, yaw: float, room: Vector3, far: float) -> void:
	var m := Motor.piece(kind)
	m.transform = Transform3D(Basis(Vector3.UP, yaw), p)
	m.visibility_range_end = far
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	if room == Vector3.ZERO:
		return
	var body := StaticBody3D.new()
	var box := CollisionShape3D.new()
	box.shape = BoxShape3D.new()
	box.shape.size = Vector3(room.x * 2.0, room.z, room.y * 2.0)
	box.position.y = room.z * 0.5
	body.add_child(box)
	body.transform = m.transform
	add_child(body)
