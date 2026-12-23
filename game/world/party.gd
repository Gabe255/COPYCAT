class_name Party extends Node3D
## The party every city has going on: a roof in Westbrook, the top of a very big boat in Miami, the front row of a drive-in in Los Angeles.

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
const DECK := 4.47                                          # the same, on the boat
const ABOARD := [
	[Vector2(-90.0, -7.3), Vector2(-90.0, 0.0), Avatar.DECKS, 4.47], [Vector2(-92.9, -1.4), Vector2(-90.0, 2.0), Avatar.CUP, 4.47], [Vector2(-87.1, -0.6), Vector2(-90.0, 2.0), Avatar.BOUNCE, 4.47], [Vector2(-87.0, 7.4), Vector2(-88.0, 7.8), Avatar.TALK, 4.47], [Vector2(-88.0, 7.8), Vector2(-87.0, 7.4), Avatar.CUP, 4.47],
	[Vector2(-93.6, -2.6), Vector2(-90.0, -2.4), Avatar.SIT, 4.47], [Vector2(-86.4, 5.4), Vector2(-90.0, 5.0), Avatar.SIT, 4.47], [Vector2(-88.2, 14.0), Vector2(-89.2, 14.4), Avatar.CUP, 1.22], [Vector2(-89.2, 14.4), Vector2(-88.2, 14.0), Avatar.TALK, 1.22], [Vector2(-92.4, 20.8), Vector2(-91.6, 21.6), Avatar.CUP, 1.22],
	[Vector2(-91.6, 21.7), Vector2(-92.4, 20.8), Avatar.CUP, 1.22], [Vector2(-94.2, 23.0), Vector2(-90.0, 23.0), Avatar.SIT, 1.22], [Vector2(-85.8, 19.0), Vector2(-90.0, 19.2), Avatar.SIT, 1.22], [Vector2(-90.6, 3.6), Vector2(-91.4, 4.4), Avatar.CUP, 1.22], [Vector2(-91.5, 4.5), Vector2(-90.6, 3.6), Avatar.TALK, 1.22]]
const LOT := 0.15                                           # and in front of the screen
const FRONT_ROW := [
	[Vector2(30.0, -51.2), Vector2(30.0, -40.0), Avatar.DECKS, 0.15], [Vector2(26.6, -45.2), Vector2(30.0, -51.0), Avatar.BOUNCE, 0.15], [Vector2(33.6, -45.4), Vector2(30.0, -51.0), Avatar.CUP, 0.15], [Vector2(41.6, -47.6), Vector2(30.0, -52.0), Avatar.CUP, 0.15], [Vector2(42.6, -46.8), Vector2(41.6, -47.6), Avatar.TALK, 0.15],
	[Vector2(18.6, -47.4), Vector2(30.0, -52.0), Avatar.STAND, 0.15], [Vector2(17.8, -46.6), Vector2(18.6, -47.4), Avatar.CUP, 0.15], [Vector2(12.6, -37.6), Vector2(30.0, -52.0), Avatar.STAND, 0.15], [Vector2(24.8, -29.0), Vector2(25.6, -26.0), Avatar.TALK, 0.15], [Vector2(35.0, -28.4), Vector2(34.0, -26.4), Avatar.CUP, 0.15]]
const ON_LOT := ["I've seen this one. The twin did it.", "Nobody's even watching the movie.", "My car's in row two. Somewhere.", "Rex Valentine was HERE. In a hat.", "They measure your face now. For parts.", "Is this popcorn from TODAY?", "I'm an actor. Well. I'm a waiter.", "Best seats in the hills, and it's five bucks."]
const ON_WATER := ["Is that a REAL seahorse?", "I own a boat. A smaller boat.", "Mr. Cross remembered my NAME.", "Nobody's ever seen him take those gloves off.", "What does MIRR even make?", "The shrimp has its own security.", "He sent a plane. For my DOG.", "I came with somebody. I forget who.", "This is a very good boat."]
const CHAT := ["This is my SONG!", "DJ's going OFF tonight!", "Who even lives here?", "Best roof in Westbrook.", "Somebody's grandma is dancing better than you.", "I'm never leaving this party.", "Louder!", "My feet hurt. Worth it."]

var game: Game
var guests: Array[Person] = []
var aboard := false
var lot := false
var _beams: Array[MeshInstance3D] = []
var _on := true
var _chat := 9.0


func _ready() -> void:
	aboard = City.now == "miami"
	lot = City.now == "losangeles"
	var places := (ABOARD if aboard else FRONT_ROW if lot else GUESTS).duplicate()
	var rings: Array = [Vector2(-91.1, 1.0), Vector2(-88.9, 3.0)] if aboard else [Vector2(28.6, -47.6), Vector2(31.6, -47.8), Vector2(24.2, -48.6), Vector2(36.2, -48.4)] if lot else RINGS
	for r in rings.size():                                   # circles of three, dancing with each other
		for k in 3:
			var out: Vector2 = rings[r] + Vector2.from_angle(TAU * k / 3.0 + r * 0.9) * 0.72
			places.append([out, rings[r], [Avatar.GROOVE, Avatar.SWAY, Avatar.BOUNCE][(r + k) % 3], DECK if aboard else LOT if lot else TOP])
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
		if aboard:
			game.house.roles[q.look()] = "guest"
	if aboard or lot:
		return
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
	if aboard:
		return absf(at.y - DECK) < 0.4 and Rect2(-92, 0, 4, 4).has_point(Vector2(at.x, at.z))
	if lot:
		return Rect2(22, -51, 16, 7).has_point(Vector2(at.x, at.z))
	return absf(at.y - TOP) < 0.4 and FLOOR.has_point(Vector2(at.x, at.z))


## 1 in the middle of it, 0 out on the street.
func closeness(at: Vector3) -> float:
	return clampf(1.0 - (at.distance_to(Vector3(-90.0, DECK, 2.0) if aboard else Vector3(30.0, LOT, -48.0) if lot else Vector3(15.5, TOP, -17.0)) - 9.0) / 22.0, 0.0, 1.0)


func _process(dt: float) -> void:
	var on := game.player.global_position.y > 9.0            # nobody can see the roof from the street, so it rests
	if aboard:
		on = game.player.global_position.x < -30.0
	elif lot:
		on = game.player.global_position.distance_to(Vector3(30.0, LOT, -48.0)) < 62.0
	on = on and (game.day.dark() or game.story.on or not Day.has(City.now))      # everybody has gone home by breakfast
	if on != _on:
		_on = on
		for q in guests:
			q.visible = on
			q.set_process(on)
			q.set_physics_process(on)
		for b in _beams:
			b.visible = on
	if on:
		_chatter(dt)
	if not on or aboard or lot:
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


func _chatter(dt: float) -> void:
	_chat -= dt
	if _chat <= 0.0 and game.heat == 0:
		_chat = randf_range(6.0, 11.0)
		var near := guests.filter(func(q: Person) -> bool: return q.global_position.distance_to(game.player.global_position) < 6.5 and q.says == "")
		if near:
			(near.pick_random() as Person).say((ON_WATER if aboard else ON_LOT if lot else CHAT).pick_random() if randf() < 0.75 or game.player.thief.now > 0 or aboard or lot else ["Miles! You made it!", "Yo, Miles! Get in here!"].pick_random(), 2.8)
