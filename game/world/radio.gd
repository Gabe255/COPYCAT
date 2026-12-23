class_name Radio extends Node
## Whatever is on in whatever he is driving. The same button that puts a gun away turns the dial.

const DIAL := [["Slow Lane 98.4", "drive"], ["Halfmoon Gold 91.7", "gala"], ["Tide 104", "coast"], ["WBRK News", "night"], ["Radio off", ""]]

var game: Game
var _in := 9.0                     # until somebody on the air opens their mouth
var _wild := false                 # there has been a chase tonight
var _was := false


func station() -> String:
	return DIAL[Save.prefs.radio][0]


func turn() -> void:
	Save.prefs.radio = (int(Save.prefs.radio) + 1) % DIAL.size()
	Save.store_prefs()
	Sound.play("tick", -8.0, 0.8)
	Sound.tune(DIAL[Save.prefs.radio][1])
	_in = randf_range(5.0, 9.0)


func _process(dt: float) -> void:
	_wild = _wild or game.heat >= 3
	var on := game.player.car != null and not game.out_of_play()
	if on and not _was:
		Sound.tune(DIAL[Save.prefs.radio][1])
		_in = randf_range(7.0, 13.0)
	_was = on
	if not on:
		return
	if Input.is_action_just_pressed("swap"):
		turn()
	_in -= dt
	if _in > 0.0 or game.heat > 0 or game.story.on or not game.hud.quiet():
		return
	if station() == "WBRK News":
		var news := ["news_1"]
		if _wild:
			news.append("news_chase")
		if City.at("doors").any(func(d: Array) -> bool: return game.doors.gone(d[0], "shut")):
			news.append("news_rob")
		if game.story.step > 7:
			news.append("news_mirr")
		game.talk(news.pick_random())
		_in = randf_range(24.0, 40.0)
	elif station() == "Slow Lane 98.4":
		game.talk(["dj_1", "dj_2", "dj_3", "dj_4"].pick_random())
		_in = randf_range(45.0, 80.0)
