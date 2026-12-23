class_name Shadows extends Node3D
## Not being seen: what people hear, a coin to look at, somewhere to climb into, and where everybody is looking.

const TOSS := 11.5                 # metres per second out of his hand
const RINGS := 9.0                 # how far a coin on concrete carries
const HALF := 1.137                # half of what a person takes in, matches Person.sees

var lit := 1.0                     # how well he can be seen: 0 in the dark, 1 under a lamp
var _ghost: Skeleton3D
var _ghost_on := false
var _ghost_mat := StandardMaterial3D.new()
var game: Game
var p: Player
var den := {}                      # what he is hiding in
var burned := false                # and somebody watched him climb in
var dragging: Person
var path := PackedVector3Array()   # where the coin would go
var _dens: Array[Dictionary] = []
var _coins: Array[Dictionary] = []
var smoke: Array = []              # [where, seconds left]
var _wait := 0.0
var _push := 0.0
var _seen_for := 0.0
var _fan := ImmediateMesh.new()
var _look := MeshInstance3D.new()
var _eyes: MeshInstance3D


func _ready() -> void:
	_ghost_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_ghost_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_ghost_mat.albedo_color = Color(0.25, 0.85, 1.0, 0.35)
	_ghost_mat.no_depth_test = false
	p = game.player
	_look.mesh = _fan
	_look.top_level = true
	_look.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_look.extra_cull_margin = 200.0
	var m := ShaderMaterial.new()
	m.shader = load("res://world/sight.gdshader")
	_look.material_override = m
	add_child(_look)
	_eyes = Motor.piece("eyes")
	_eyes.visible = false
	add_child(_eyes)
	for b: Array in Hud.plan.get("bins", []):
		var at := Vector3(b[0], 0.15, b[1])
		var lid := Motor.piece("lid")
		add_child(lid)
		var d := _den(at, b[2], "in the dumpster", lid, 1.40)
		d.hinge = Transform3D(Basis(Vector3.UP, d.yaw), at + Basis(Vector3.UP, d.yaw) * Vector3(0, 1.25, 0.59))
	for b: Array in City.at("dens"):
		var box := Motor.piece(b[2])
		add_child(box)
		box.global_transform = Transform3D(Basis(Vector3.UP, b[1]), b[0])
		Motor.light(box, b[0] + Vector3(0, 0.6, 0))
		var wall := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = Vector3(1.32, 0.95, 0.80)
		shape.position.y = 0.48
		wall.add_child(shape)
		box.add_child(wall)
		var top := Motor.piece("trunk_lid" if b[2] == "trunk" else "towels")
		add_child(top)
		var d := _den(b[0], b[1], "in the trunk" if b[2] == "trunk" else "in the laundry", top, 0.95)
		d.hinge = Transform3D(Basis(Vector3.UP, d.yaw), b[0] + Basis(Vector3.UP, d.yaw) * (Vector3(0, 0.84, 0.396) if b[2] == "trunk" else Vector3.ZERO))
		d.soft = b[2] == "cart"


func _den(at: Vector3, yaw: float, named: String, lid: MeshInstance3D, high: float) -> Dictionary:
	var spot := Node3D.new()
	add_child(spot)
	spot.global_position = at + Vector3(0, 0.6, 0)
	Motor.light(lid, spot.global_position)
	var d := {"at": at, "yaw": yaw, "node": spot, "lid": lid, "high": high, "open": 0.0, "to": 0.0, "soft": false, "who": null}
	_dens.append(d)
	game.uses.append({"verb": "HIDE", "name": named, "node": spot, "near": 1.95, "secs": 0.22, "do": hide_in.bind(d), "when": func() -> bool: return den.is_empty() and dragging == null and not p.car and p.global_position.distance_to(at) < 1.95 and d.who == null})
	return d


func hide_in(d: Dictionary) -> void:
	burned = game.people.any(func(q: Person) -> bool: return q.law() and q.mood == Person.CHASE and q.sees(p))
	d.out = p.global_position
	den = d
	p.gun.draw("")
	p.velocity = Vector3.ZERO
	p.sneaking = true
	p._box.set_deferred("disabled", true)
	p.global_position = d.at + Vector3(0, 0.42, 0)
	p.reset_physics_interpolation()
	d.open = 1.0
	_push = -0.5
	Sound.play("door", -13.0, 1.3)
	game.note("They saw you get in!" if burned else "Hidden", "bad" if burned else "face", "" if burned else "change faces in here and nobody will know")


func leave(way := Vector3.ZERO) -> void:
	if den.is_empty():
		return
	var out: Vector3 = den.out
	if way.length() > 0.1:                         # over the side he leans towards, if there is room
		var over: Vector3 = den.at + way.normalized() * 1.45 + Vector3(0, 0.12, 0)
		var space := get_world_3d().direct_space_state
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = p._box.shape
		q.transform.origin = over + Vector3(0, 1.0, 0)
		q.collision_mask = 1
		if space.intersect_shape(q, 1).is_empty() and space.intersect_ray(PhysicsRayQueryParameters3D.create(over + Vector3(0, 0.5, 0), over - Vector3(0, 0.6, 0), 1)):
			out = over
	den.open = 1.0
	den = {}
	burned = false
	p.global_position = out
	p._box.set_deferred("disabled", false)
	p.reset_physics_interpolation()
	Sound.play("door", -15.0, 1.5)


## Inside. Push the stick to climb out that way.
func lurk(want: Vector2, dt: float) -> void:
	p.velocity = Vector3.ZERO
	p.body.velocity = Vector3.ZERO
	_push = _push + dt if want.length() > 0.6 else minf(_push + dt, 0.0) if _push < 0.0 else 0.0
	if _push > 0.22 or Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("sneak"):
		leave(Basis(Vector3.UP, p.yaw) * Vector3(want.x, 0, want.y))


## In with him, or in there alone: nobody trips over them.
func stash(q: Person, d: Dictionary) -> void:
	dragging = null
	d.who = q
	d.open = 1.0
	q.down = maxf(q.down, 80.0)
	q.visible = false
	q.body.held = false
	q.global_position = d.at
	Sound.play("thud", -9.0, 0.8)
	game.note("Out of sight", "face", "sleep tight, %s" % q.face_name.get_slice(" ", 0))


func near_den() -> Dictionary:
	for d in _dens:
		if d.who == null and d.at.distance_to(p.global_position) < 2.5:
			return d
	return {}


func grab(q: Person) -> void:
	dragging = q
	p.gun.draw("")
	q.body.on_back = true


func let_go() -> void:
	if dragging:
		dragging.body.held = false
	dragging = null


## Something made a sound. Walls take the edge off it.
func noise(at: Vector3, loud: float, what: String) -> void:
	if game.doors.now:
		game.doors.now.heard(at, loud, what)
	for q in game.people:
		var far := q.global_position.distance_to(at)
		if q.crew or far > loud or absf(q.global_position.y - at.y) > 3.6:
			continue
		if far > loud * 0.55 and get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.5, 0), q.global_position + Vector3(0, 1.6, 0), 1)):
			continue
		q.hears(at, what)


## A foot came down.
func step(speed: float) -> void:
	noise(p.global_position, (8.0 if speed > 5.0 else 4.2 if speed > 2.4 else 2.0) * (0.5 if game.own.has("soles") else 1.0), "step")


## A little ball of Dre's, and nobody can see into it or out of it.
func can_puff() -> bool:
	return game.heat > 0 and int(game.own.get("smoke", 0)) > 0 and not p.car and not game.out_of_play() and den.is_empty()


func puff() -> void:
	game.own["smoke"] = int(game.own["smoke"]) - 1
	smoke.append([p.global_position, 8.0])
	Fx.cloud(game, p.global_position)
	Sound.play("whoosh", -2.0, 0.55)
	p.body.play("touch", 0.5)
	for q in game.people:
		if q.law() and q.mood == Person.CHASE and q.global_position.distance_to(p.global_position) < 30.0:
			q.baffled()


func smoky(at: Vector3) -> bool:
	return smoke.any(func(s: Array) -> bool: return s[0].distance_to(at) < 3.6)


## Hands free for a coin?
func can_toss() -> bool:
	return p.sneaking and den.is_empty() and dragging == null and not p.car and not game.out_of_play() and not p.gun.aiming and not p.slow and not p.body.down


func _hand() -> Vector3:
	return p.global_position + Vector3(0, 1.05 if p.sneaking else 1.4, 0) + Basis(Vector3.UP, p.yaw) * Vector3(0.28, 0, -0.2)


func _throw() -> Vector3:
	return Basis(Vector3.UP, p.yaw) * Basis(Vector3.RIGHT, clampf(p.pitch + 0.42, -0.5, 1.2)) * Vector3(0, 0, -TOSS)


func _fly(at: Vector3, v: Vector3, dt: float) -> Dictionary:
	var to := at + v * dt
	var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at, to, 1 | 8))
	return {"at": hit.position + hit.normal * 0.02 if hit else to, "v": v + Vector3(0, -Player.GRAVITY * dt, 0), "hit": hit}


## Where they think he still is: the last thing anybody saw, standing there in blue.
func _afterimage() -> void:
	var gone := game.heat > 0 and game.cool > 0.5 and not game.scene
	if gone == _ghost_on:
		if _ghost_on:
			_ghost_mat.albedo_color.a = 0.30 + 0.10 * sin(Time.get_ticks_msec() * 0.006)
		return
	_ghost_on = gone
	if _ghost:
		_ghost.queue_free()
		_ghost = null
	if not gone or p.car or game.last_known.distance_to(p.global_position) > 30.0:
		return
	_ghost = p.body.skel.duplicate(0)
	for m: MeshInstance3D in _ghost.find_children("*", "MeshInstance3D", true, false):
		m.material_override = _ghost_mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ghost)
	_ghost.global_transform = p.body.skel.global_transform
	_ghost.global_position += game.last_known - p.global_position
	for b in p.body.skel.get_bone_count():
		_ghost.set_bone_pose_position(b, p.body.skel.get_bone_pose_position(b))
		_ghost.set_bone_pose_rotation(b, p.body.skel.get_bone_pose_rotation(b))


func _physics_process(dt: float) -> void:
	_afterimage()
	if Engine.get_physics_frames() % 8 == 0:
		var l: Vector3 = StreetLight.lamp_at(p.global_position + Vector3(0, 1.35, 0))[1]
		lit = lerpf(lit, 1.0 if game.doors.now else smoothstep(0.25, 0.70, l[l.max_axis_index()]), 0.35)
	_wait -= dt
	for s: Array in smoke:
		s[1] -= dt
	smoke = smoke.filter(func(s: Array) -> bool: return s[1] > 0.0)
	if can_puff() and Input.is_action_just_pressed("throw"):
		puff()
		_wait = 0.6
	var was := path.size() > 1
	path.clear()
	if can_toss() and _wait <= 0.0 and Input.is_action_pressed("throw"):
		var at := _hand()
		var v := _throw()
		for i in 70:
			path.append(at)
			var f := _fly(at, v, 1.0 / 30.0)
			at = f.at
			v = f.v
			if f.hit:
				path.append(at)
				break
	elif was and can_toss() and not Input.is_action_pressed("throw"):
		_wait = 0.45
		var m := Motor.piece("coin")
		add_child(m)
		m.scale = Vector3.ONE * 1.5
		m.global_position = _hand()
		Motor.light(m, m.global_position)
		_coins.append({"node": m, "v": _throw(), "hops": 0, "left": 7.0})
		p.body.reach = 1.0
		Sound.play("take", -18.0, 1.9)
	for c in _coins.duplicate():
		c.left -= dt
		if c.hops < 4:
			var f := _fly(c.node.global_position, c.v, dt)
			c.v = f.v
			c.node.global_position = f.at
			c.node.rotation += Vector3(23.0, 11.0, 17.0) * dt
			if f.hit:
				c.v = c.v.bounce(f.hit.normal) * 0.42
				c.hops += 1
				Sound.play("coin", -4.0 - 6.0 * c.hops, 1.0 + 0.1 * c.hops)
				if c.hops == 1:
					Fx.sparks(game, f.at, Color(1.0, 0.85, 0.45), 4, f.hit.normal)
					noise(f.at, RINGS, "coin")
				if c.hops == 4:
					c.node.rotation = Vector3(0, 0, PI / 2.0)
		elif c.left <= 0.0:
			c.node.queue_free()
			_coins.erase(c)
	if dragging:
		if dragging.down <= 0.2 or game.out_of_play() or p.car:
			let_go()
		else:
			dragging.body.held = true
			var ahead := p.body.global_basis.z.normalized()
			dragging.global_position = dragging.global_position.lerp(p.global_position + ahead * 0.92, 1.0 - exp(-12.0 * dt))
			dragging.body.rotation.y = lerp_angle(dragging.body.rotation.y, atan2(ahead.x, ahead.z), 1.0 - exp(-10.0 * dt))
	for d in _dens:
		if d.who and d.who.down <= 0.0:
			d.who.global_position = d.at + Vector3(0, 0, 1.4).rotated(Vector3.UP, d.yaw)
			d.who = null
	_seen_for = move_toward(_seen_for, 1.0 if p.sneaking and den.is_empty() or not den.is_empty() or game.house.room(p.global_position) != "" and not game.house.allowed(p.thief.look(), p.global_position) else 0.0, dt * 4.0)
	if p.sneaking and den.is_empty() and Engine.get_physics_frames() % 30 == 0 and not game.scene and game.people.any(func(q: Person) -> bool: return q.law() and q.mood == Person.CALM and q.down <= 0.0 and q.global_position.distance_to(p.global_position) < 14.0):
		game.talk("coin", true)
	_look.visible = (_seen_for > 0.0 or path.size() > 1) and not game.out_of_play()
	var arc := path.size() > 1
	if (_look.visible or arc) and (arc or was or Engine.get_physics_frames() % 4 == 0):
		_sight()


func _process(dt: float) -> void:
	var hush: bool = not den.is_empty() and game.people.any(func(q: Person) -> bool: return q.law() and q.down <= 0.0 and q.global_position.distance_to(p.global_position) < 5.0)
	for d in _dens:
		var here: bool = not den.is_empty() and den == d
		d.to = 0.0 if not here or hush else 0.17 + 0.05 * sin(Time.get_ticks_msec() * 0.0011)
		d.open = lerpf(d.open, d.to, 1.0 - exp(-(6.0 if d.open > 0.4 else 9.0) * dt))
		if d.soft:
			d.lid.global_transform = d.hinge.translated(Vector3(0, 0.10 * d.open, 0))
		else:
			d.lid.global_transform = d.hinge * Transform3D(Basis(Vector3.RIGHT, minf(d.open, 1.0) * 1.15), Vector3.ZERO)
		if here:
			_eyes.visible = d.open > 0.06 and d.open < 0.6 and not game.out_of_play()
			var front: Vector3 = d.hinge.basis * Vector3(0, 0, -1)
			var side := Vector3(sin(p.yaw), 0, cos(p.yaw)).dot(d.hinge.basis.x) * 0.30
			_eyes.global_transform = Transform3D(Basis(Vector3.UP, atan2(front.x, front.z) + PI) * Basis(Vector3.UP, sin(Time.get_ticks_msec() * 0.0009) * 0.5), d.at + Vector3(0, d.high - (0.12 if not d.soft else -0.02), 0) + front * (0.44 if d.high > 1.0 else 0.24) + d.hinge.basis.x * side)
	if den.is_empty():
		_eyes.visible = false


## Dashes where the coin will go, and a ring round where they would hear it.
func _arc() -> void:
	if path.size() < 2:
		return
	var gold := Color(1.0, 0.82, 0.38, 0.95)
	for i in range(2, path.size() - 1, 2):            # as wide on the screen far off as they are up close
		var side := p.cam.global_basis.x * (0.008 + 0.0055 * path[i].distance_to(p.cam.global_position))
		_quad(path[i] - side, path[i] + side, path[i + 1] + side * 0.6, path[i + 1] - side * 0.6, gold)
	var flash := path[-1]
	var big := 0.03 * flash.distance_to(p.cam.global_position)
	var across := p.cam.global_basis.x * big
	var up := p.cam.global_basis.y * big
	_quad(flash - across, flash + up, flash + across, flash - up, gold)
	var under := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(path[-1] + Vector3(0, 0.1, 0), path[-1] - Vector3(0, 12, 0), 1))
	var at: Vector3 = (under.position if under else path[-1]) + Vector3(0, 0.18, 0)
	for i in 48:
		var a := Vector3(cos(TAU * i / 48.0), 0, sin(TAU * i / 48.0))
		var b := Vector3(cos(TAU * (i + 0.6) / 48.0), 0, sin(TAU * (i + 0.6) / 48.0))
		_quad(at + a * 0.20, at + b * 0.20, at + b * 0.26, at + a * 0.26, gold)
		_quad(at + a * RINGS, at + b * RINGS, at + b * (RINGS - 0.14), at + a * (RINGS - 0.14), Color(gold, 0.5))


func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, tone: Color) -> void:
	for v: Vector3 in [a, b, c, a, c, d]:
		_fan.surface_set_color(tone)
		_fan.surface_set_uv(Vector2(-1, 0.5))
		_fan.surface_add_vertex(v)


## What the nearest few people take in, painted on the ground.
func _sight() -> void:
	_fan.clear_surfaces()
	var here := p.global_position
	var who := game.people.filter(func(q: Person) -> bool: return not q.crew and q.down <= 0.0 and q.hands <= 0.0 and q.fear <= 0.0 and (q.law() or q.role != "" or q.post != Vector3.INF and not q.guest or q.alert > 0.05) and q.global_position.distance_squared_to(here) < 700.0 and absf(q.global_position.y - here.y) < 3.0)
	who.sort_custom(func(a: Person, b: Person) -> bool: return a.global_position.distance_squared_to(here) < b.global_position.distance_squared_to(here))
	if who.is_empty() and path.size() < 2:
		return
	_fan.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	_arc()
	var space := get_world_3d().direct_space_state
	for q: Person in who.slice(0, 6):
		var tone := Color(1.0, 0.22, 0.26) if q.mood == Person.CHASE or q.alert > 0.8 else Color(1.0, 0.74, 0.26) if q.mood != Person.CALM or q.alert > 0.1 else Color(0.35, 0.72, 1.0) if q.law() else Color(0.80, 0.78, 0.95)
		tone.a = _seen_for * (0.85 if q.law() else 0.5)
		var from := q.global_position + Vector3(0, 0.9, 0)
		var floor_at := q.global_position + Vector3(0, 0.20, 0)
		var far := q.eyesight(p)
		var last := Vector3.ZERO
		var last_u := 0.0
		for i in 19:
			var a := q.body.rotation.y + lerpf(-HALF, HALF, i / 18.0)
			var way := Vector3(sin(a), 0, cos(a))
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + way * far, 1))
			var reach := from.distance_to(hit.position) if hit else far
			var tip := floor_at + way * reach
			if i > 0:
				for v: Array in [[floor_at, 0.0, i - 0.5], [last, last_u, i - 1.0], [tip, reach / far, float(i)]]:
					_fan.surface_set_color(tone)
					_fan.surface_set_uv(Vector2(v[1], v[2] / 18.0))
					_fan.surface_add_vertex(v[0])
			last = tip
			last_u = reach / far
	_fan.surface_end()
