extends Node3D
## Walks Miles from the rooftop, down the whole fire escape, over the street and into the garage, by pressing the real buttons.

var way: Array[Vector2] = [Vector2(15.5, 13.2), Vector2(14.2, 14.2), Vector2(10.4, 17.3), Vector2(7.4, 17.3), Vector2(6.28, 17.3)]
var shots := {0: "spawn", 4: "escape", 9: "stairs", 21: "street", 24: "door", 25: "garage"}
var fails := 0


func _ready() -> void:
	for k in 4:
		way.append(Vector2(6.28, 11.2))
		if k < 3:
			way.append_array([Vector2(7.4, 11.2), Vector2(7.4, 17.4), Vector2(6.28, 17.4)])
	way.append_array([Vector2(7.4, 11.2), Vector2(7.4, 17.6), Vector2(6.28, 17.7), Vector2(6.28, 10.8), Vector2(6.2, 7.4), Vector2(14.1, 7.0), Vector2(14.1, -6.5), Vector2(17.4, -11.0), Vector2(19.2, -14.2)])
	var game: Node3D = load("res://world/game.tscn").instantiate()
	add_child(game)
	var p: Player = game.player
	for i in 40:
		await get_tree().physics_frame
	_check(p.is_on_floor() and absf(p.position.y - 17.4) < 0.15, "stands on the roof deck (%.2f)" % p.position.y)
	var worst := 0.0
	for i in way.size():
		var to := Vector3(way[i].x, 0.0, -way[i].y)
		var frames := 0
		while Vector2(p.position.x - to.x, p.position.z - to.z).length() > 0.30 and frames < 900:
			p.yaw = atan2(p.position.x - to.x, p.position.z - to.z)
			Input.action_press("forward", 0.7)
			await get_tree().physics_frame
			frames += 1
			worst = maxf(worst, _foot_gap(p))
		if frames >= 900:
			_check(false, "stuck on the way to point %d %s, at %s" % [i, way[i], p.position])
			break
		if shots.has(i) and OS.get_environment("OUT") != "":
			await _photo(p, shots[i])
	Input.action_release("forward")
	_check(p.position.y < 0.4 and p.position.y > 0.05, "ends on the garage floor (%.2f)" % p.position.y)
	_check(p.position.distance_to(Vector3(19.2, 0.15, 14.2)) < 0.8, "reached Dre's garage")
	_check(worst < 0.06, "feet stay on the ground while walking (worst %.3f m)" % worst)
	for i in 30:
		await get_tree().physics_frame
	Input.action_press("jump")
	await get_tree().physics_frame
	Input.action_release("jump")
	var ground := p.position.y
	var top := 0.0
	for i in 60:
		await get_tree().physics_frame
		top = maxf(top, p.position.y - ground)
	_check(top > 0.8, "jumps (%.2f m)" % top)
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _foot_gap(p: Player) -> float:
	if not p.is_on_floor() or p.body._run > 0.05 or p.body._air > 0.02 or p.body._land > 0.0:
		return 0.0
	var low := 9.0
	for n in ["L", "R"]:
		low = minf(low, minf(p.body.skel.get_bone_global_pose(p.body._bone["Foot" + n]).origin.y - 0.11, p.body.skel.get_bone_global_pose(p.body._bone["Toe" + n]).origin.y - 0.03))
	return absf(low)


func _check(ok: bool, what: String) -> void:
	print("PASS " if ok else "FAIL ", what)
	fails += 0 if ok else 1


func _photo(_p: Player, named: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/" + named + ".png")
