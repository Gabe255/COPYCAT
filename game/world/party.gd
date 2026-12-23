class_name Party extends Node3D
## The roof party Miles starts in: who is there, what they are doing, and the lights that move with the music.

const TOP := 17.49                                          # the dance floor
const FLOOR := Rect2(12.5, -19.9, 6.0, 6.0)
const RINGS: Array[Vector2] = [Vector2(13.7, -15.3), Vector2(17.4, -15.1), Vector2(13.5, -18.2), Vector2(17.5, -18.0)]
## where, what they look at, what they are doing
const GUESTS := [
	[Vector2(15.5, -23.0), Vector2(15.5, -15.0), Avatar.DECKS, 17.76], [Vector2(24.4, -14.6), Vector2(21.0, -14.2), Avatar.STAND, 17.4],
	[Vector2(21.7, -12.8), Vector2(24.0, -13.6), Avatar.CUP, 17.4], [Vector2(21.6, -14.2), Vector2(21.6, -15.4), Avatar.TALK, 17.4], [Vector2(21.6, -15.4), Vector2(21.6, -14.2), Avatar.CUP, 17.4],
	[Vector2(13.6, -21.0), Vector2(15.5, -23.0), Avatar.BOUNCE, 17.4], [Vector2(12.7, -20.7), Vector2(15.5, -23.0), Avatar.BOUNCE, 17.4], [Vector2(18.9, -21.0), Vector2(15.5, -23.0), Avatar.BOUNCE, 17.4],
	[Vector2(10.6, -16.6), Vector2(10.4, -17.8), Avatar.TALK, 17.43], [Vector2(9.8, -17.7), Vector2(10.6, -17.0), Avatar.CUP, 17.43], [Vector2(11.1, -17.8), Vector2(10.3, -17.0), Avatar.CUP, 17.43],
	[Vector2(10.4, -13.7), Vector2(11.4, -14.2), Avatar.CUP, 17.43], [Vector2(11.4, -14.3), Vector2(10.4, -13.7), Avatar.TALK, 17.43],
	[Vector2(20.3, -18.8), Vector2(21.3, -19.2), Avatar.TALK, 17.43], [Vector2(21.4, -19.2), Vector2(20.3, -18.8), Avatar.CUP, 17.43], [Vector2(19.8, -11.8), Vector2(15.5, -17.0), Avatar.CUP, 17.43]]
const CHAT := ["This is my SONG!", "DJ's going OFF tonight!", "Who even lives here?", "Best roof in Westbrook.", "Somebody's grandma is dancing better than you.", "I'm never leaving this party.", "Louder!", "My feet hurt. Worth it."]

var game: Game
var guests: Array[Person] = []
var _beams: Array[MeshInstance3D] = []
var _on := true
var _chat := 9.0


func _ready() -> void:
	var places := GUESTS.duplicate()
	for r in RINGS.size():                                   # circles of three, dancing with each other
		for k in 3:
			var out := Vector2.from_angle(TAU * k / 3.0 + r * 0.9) * 0.72
			places.append([RINGS[r] + out, RINGS[r], [Avatar.GROOVE, Avatar.SWAY, Avatar.BOUNCE][(r + k) % 3], TOP])
	for g: Array in places:
		var q := game.stranger()
		var to: Vector2 = g[1] - g[0]
		q.guest = true
		q.post = Vector3(g[0].x, g[3], g[0].y)
		q.position = q.post
		q.facing = atan2(to.x, to.y)
		q.body.act = g[2]
		add_child(q)
		if g[2] == Avatar.CUP:
			q.body.hold_cup([Color(0.9, 0.2, 0.3), Color(0.1, 0.7, 0.7), Color(0.95, 0.7, 0.2)].pick_random())
		guests.append(q)
	var cone := CylinderMesh.new()
	cone.top_radius = 0.05
	cone.bottom_radius = 1.25
	cone.height = 1.0
	cone.cap_top = false
	cone.cap_bottom = false
	cone.radial_segments = 24
	for c: Vector3 in [Vector3(0.46, 0.14, 1.0), Vector3(1.0, 0.12, 0.46), Vector3(0.06, 0.86, 0.80), Vector3(1.0, 0.50, 0.12)]:
		var m := MeshInstance3D.new()
		var mat := ShaderMaterial.new()
		mat.shader = load("res://world/beam.gdshader")
		mat.set_shader_parameter("colour", c)
		m.mesh = cone
		m.material_override = mat
		m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(m)
		_beams.append(m)


func on_floor(at: Vector3) -> bool:
	return absf(at.y - TOP) < 0.4 and FLOOR.has_point(Vector2(at.x, at.z))


## 1 in the middle of it, 0 out on the street.
func closeness(at: Vector3) -> float:
	return clampf(1.0 - (at.distance_to(Vector3(15.5, TOP, -17.0)) - 9.0) / 22.0, 0.0, 1.0)


func _process(dt: float) -> void:
	var on := game.player.global_position.y > 9.0            # nobody can see the roof from the street, so it rests
	if on != _on:
		_on = on
		for q in guests:
			q.visible = on
			q.set_process(on)
			q.set_physics_process(on)
		for b in _beams:
			b.visible = on
	if not on:
		return
	var beat := Sound.beat
	var spots := Projection()
	for i in 4:
		var t := beat * 0.19 + i * TAU / 4.0
		var at := Vector2(15.5 + sin(t * (1.0 + i * 0.13)) * 3.4, -16.4 + cos(t * 0.83 + i) * 3.0)
		var power := 0.35 + 0.65 * pow(1.0 - fposmod(beat * 0.5 + i * 0.5, 1.0), 2.0)
		spots[i] = Vector4(at.x, at.y, power * 0.95, fposmod(beat, 512.0))
		var lamp := Vector3(12.6 + i * 1.95, 22.3, -24.2)
		var up := lamp - Vector3(at.x, TOP, at.y)
		var x := up.cross(Vector3.FORWARD).normalized()
		_beams[i].global_transform = Transform3D(Basis(x, up, x.cross(up).normalized()), lamp - up * 0.5)
		(_beams[i].material_override as ShaderMaterial).set_shader_parameter("power", power)
	RenderingServer.global_shader_parameter_set("party", spots)
	_chat -= dt
	if _chat <= 0.0 and game.heat == 0:
		_chat = randf_range(6.0, 11.0)
		var near := guests.filter(func(q: Person) -> bool: return q.global_position.distance_to(game.player.global_position) < 6.5 and q.says == "")
		if near:
			(near.pick_random() as Person).say(CHAT.pick_random() if randf() < 0.75 or game.player.thief.now > 0 else ["Miles! You made it!", "Yo, Miles! Get in here!"].pick_random(), 2.8)
