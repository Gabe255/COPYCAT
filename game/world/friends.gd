class_name Friends extends Node3D
## The crew when nobody is working: where each of them is at this hour, who texts him, and what an hour with them is like.
## Who does what when is written in research/living_city_state.gd. They only wander at home, in Westbrook.

## what they are up to -> where, which way they look, what the body does, how the phone puts it
const SPOT := {"scenic_drive": [Vector3(2.4, 0.3, 97.0), 0.5, Avatar.STAND, "at the pier"], "arcade": [Vector3(45.0, 0.15, -7.7), 0.4, Avatar.STAND, "outside the arcade"],
	"photo_walk": [Vector3(4.9, 0.15, 15.4), PI / 2.0, Avatar.STAND, "by the mural"], "basketball": [Vector3(38.4, 0.15, 17.0), PI / 2.0, Avatar.BOUNCE, "on the court"], "home": [Vector3.INF, 0.0, 0, "asleep"]}
const CALLS := {15: "jade", 16: "lex", 17: "kai", 18: "dre"}         # when each of them gets bored
## what he gets out of the first hour with each of them
const GIFTS := {"jade": "Jade brings your car for free now", "kai": "Borrowed faces last a little longer", "dre": "Dre's paint is on the house", "lex": "Lex's stickers are on your map"}

var game: Game
var who := {}
var _base := {}                    # where each of them belongs when there is work


func _ready() -> void:
	who = {"jade": game.story.jade, "dre": game.story.dre, "kai": game.story.kai}
	if game.story.lex:
		who["lex"] = game.story.lex
	var at: Array = City.at("crew")
	for id: String in who:
		var i := ["jade", "dre", "kai", "lex"].find(id)
		_base[id] = [at[0][i], at[1][i], at[2][i], "at Dre's" if City.now == "westbrook" else "with the others"]
		game.uses.append({"verb": "HANG OUT", "name": "with %s" % who[id].face_name, "node": who[id], "near": 2.2, "secs": 0.3, "do": hang.bind(id), "when": around.bind(id)})
	game.life.hour_changed.connect(_hour)


## Has he got time for him right now? Out in the city always; at the garage only if they asked him over.
func around(id: String) -> bool:
	return who[id].visible and not game.story.on and game.heat == 0 and not game.side.busy() and (_where(id) != _base[id] or not _asked(id).is_empty())


## The invitation he said yes to today.
func _asked(id: String) -> Dictionary:
	for m in game.life.inbox:
		if m.sender == id and m.status == "accepted" and m.id == "%s-%d" % [id, game.life.day()]:
			return m
	return {}


func _where(id: String) -> Array:
	var s := game.story
	if City.now != "westbrook" or s.on or id == "dre" or s.step < Story.JOBS.size() and Story.JOBS[s.step][2] == id:
		return _base[id]                                      # Dre lives upstairs, and whoever has a job for him waits with it
	return SPOT.get(game.life.crew_activity(id), _base[id])


func whereabouts(id: String) -> String:
	return _where(id)[3]


## Everybody to where they should be. Nobody is seen popping up or vanishing, unless there is a cut to hide it.
func settle(now := false) -> void:
	for id: String in who:
		var q: Person = who[id]
		var s := _where(id)
		var at: Vector3 = s[0] if s[0] != Vector3.INF else Vector3(_base[id][0].x, -60.0, _base[id][0].z)
		if q.post.is_equal_approx(at) and q.visible == (at.y > -50.0) or not now and (game.scene or q.visible and q._seen_by_camera.is_on_screen() or at.distance_to(game.player.global_position) < 24.0):
			continue
		q.visible = at.y > -50.0
		q.post = at
		q.global_position = at
		q.facing = s[1]
		q.body.rotation.y = s[1]
		q.body.act = s[2]
		q._habit = s[2]
		q.reset_physics_interpolation()


func _physics_process(_dt: float) -> void:
	if Engine.get_physics_frames() % 30 == 0 and game.doors.now == null and not game.story.on and game.film <= 0.0:
		settle()


func _hour(h: int) -> void:
	var id: String = CALLS.get(h, "")
	if id == "" or City.now != "westbrook" or game.story.step < 2 or game.story.on or not who.has(id) or _where(id) == _base[id] and id != "dre" or not game.life.invite(id):
		return
	Sound.play("buzz", -8.0)
	game.note(who[id].face_name, "face", game.life.inbox[-1].text)
	game.talk("call_" + id, true)


## He says yes: a marker, until they have met or the day is over.
func accept(m: Dictionary) -> void:
	game.life.reply(m.id, true)
	find(m.sender)


func find(id: String) -> void:
	game.hud.mark = who[id].post + Vector3(0, 0.2, 0)
	game.hud.tone_of_mark = Story.TONES[id]
	_going = id


var _going := ""


func _process(_dt: float) -> void:
	if _going == "":
		return
	if game.story.on or game.hud.mark == Vector3.INF or not who[_going].visible or game.player.global_position.distance_to(who[_going].global_position) < 3.0:
		if not game.story.on:
			game.hud.mark = Vector3.INF
		_going = ""


func met(id: String) -> int:
	return int(game.life.contacts.get(id, {}).get("visits", 0))


func hang(id: String) -> void:
	var q: Person = who[id]
	var times := met(id)
	var ids := range(1, 6).map(func(i: int) -> String: return "%s_%s_%d" % ["hang" if times % 2 == 0 else "again", id, i])
	var was := q.facing
	await game.story._meet(q, ids)
	game.doors.moving = true
	await game.doors._veil(1.0)
	game.story.cut()
	game.life.advance(60.0 if game.life.hour() != 19 else 30.0)          # an hour, gone like that
	game.life.remember_contact(id, ids[0])
	var m := _asked(id)
	if m:
		m.status = "done"
	q.facing = was
	q.body.rotation.y = was
	game.player.health = 100.0
	game.player.thief.stamina = 100.0
	Save.store(game)
	await get_tree().create_timer(0.35).timeout
	game.doors.moving = false
	await game.doors._veil(0.0)
	if times == 0:
		game.note("You and %s" % q.face_name, "gold", GIFTS[id])
	else:
		game.note("An hour with %s" % q.face_name, "face")
