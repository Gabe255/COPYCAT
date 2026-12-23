class_name House extends Node3D
## Somewhere with rules: who works there, who may stand in which room, and what they do about it.

var game: Game
var roles := {}                    # a face -> what people take it for
var rooms: Array = []              # x, z, wide, deep: what it is called, who may be in it
var box := AABB()                  # outside this it is just the street
var centre := Vector3.ZERO
var dark := 0.0                    # seconds the lights stay off
var alarm := 0.0
var extra: Array = []              # rooms a job adds somewhere else
var loud := false                  # somebody raised a hand at him in here tonight
var _staff: Array[Person] = []


func hire(who: String, n: int, named: String, beat: Array) -> Person:
	var q := game._person(who, n, named)
	q.role = roles[q.look()]
	q.guard = q.role == "guard"
	q.home = centre
	q.leash = 36.0
	q.round = beat
	q.position = beat[0][0]
	q.facing = beat[0][1]
	q.wallet *= 2
	add_child(q)
	_staff.append(q)
	return q


## The name of the room this is, or nothing outside.
func room(at: Vector3) -> String:
	for r: Array in extra:
		if r[0].has_point(Vector2(at.x, at.z)):
			return r[1]
	if not box.has_point(at):
		return ""
	for r: Array in rooms:
		if r[0].has_point(Vector2(at.x, at.z)):
			return r[1]
	return ""


func allowed(look: String, at: Vector3) -> bool:
	var here := room(at)
	for r: Array in rooms + extra:
		if r[1] == here and r[2]:
			return roles.get(look, "guard" if "officer" in look else "") in r[2]
	return true


func copied(_q: Person) -> void:
	pass


func trouble(at: Vector3) -> void:
	if room(at) != "" and alarm <= 0.0:
		loud = true


## Nobody works while nobody is watching. True when he is close enough for it to matter.
func rest(dt: float) -> bool:
	var near := game.player.global_position.distance_to(centre) < 75.0
	for q in _staff:
		var here := near or q.global_position.distance_to(game.player.global_position) < 40.0             # or out for lunch
		q.process_mode = Node.PROCESS_MODE_INHERIT if here else Node.PROCESS_MODE_DISABLED
		q.visible = here
	if not near and game.heat == 0:
		loud = false
	if alarm > 0.0:
		alarm -= dt
		if alarm <= 0.0 or not near:
			alarm = 0.0
			Sound.alarm(false)
	return near
