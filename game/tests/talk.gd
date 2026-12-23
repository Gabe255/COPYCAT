extends Node3D
## Voices first: the crew chat while he walks, stop when trouble starts, and pick it up again. Nothing repeats or talks over anything.

var game: Game
var fails := 0


func _ready() -> void:
	seed(4)
	Game.intro = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	await _wait(0.5)
	game.hud.talk("party")
	game.hud.talk("party")
	_ok(game.hud._queue.size() == 1, "the same line does not queue twice")
	await _wait(0.4)
	_ok(game.hud.now == "party" and game.hud._line.text.contains("Kai") and not game.hud.quiet(), "a line plays, with a name on it")
	await _wait(0.6)
	_ok(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")) < -6.0, "the music steps back")
	var moved: bool = game.player.touch.visible and not game.out_of_play()
	_ok(moved, "and he can still move")
	await _until(func() -> bool: return game.hud.quiet())
	await _wait(1.2)
	_ok(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")) > -0.5, "and comes back")
	game.hud.talk("party")
	_ok(game.hud._queue.is_empty(), "nobody says it again a moment later")
	Save.prefs.subs = false
	game.hud.talk("coin")
	await _wait(0.3)
	_ok(not game.hud._line.visible or game.hud._voices.coin == null, "subtitles off")
	Save.prefs.subs = true
	await _until(func() -> bool: return game.hud.quiet())
	var b := game.banter
	b.begin("cold")
	await _until(func() -> bool: return b.at == 2 and game.hud.now == "cold_2")
	_ok(b.at == 2, "a conversation goes back and forth")
	await _wait(0.4)
	_ok(not game.hud._line.text.contains("[sigh]"), "acting notes are not on screen")
	game.heat = 1
	await _wait(0.5)
	_ok(game.hud.quiet() or game.hud.now != "cold_2", "trouble stops it dead")
	await _wait(4.0)
	_ok(b.now == "cold" and b.at == 2, "they remember where they were")
	game._calm()
	game.heat = 0
	await _until(func() -> bool: return game.hud.now.begins_with("back_"))
	_ok(game.hud.now == "back_miles", "and pick it up: %s" % game.hud.now)
	await _until(func() -> bool: return game.hud.now == "cold_2")
	_ok(game.hud.now == "cold_2", "from the line that was cut off")
	await _until(func() -> bool: return b.now == "", 60.0)
	_ok(b.now == "" and b.rest > 30.0 and not b._fits("cold"), "then leave him be, and never tell it twice")
	var line := RegEx.create_from_string("[<>{}]")
	for id: String in Banter.TALKS:
		if not Lines.ALL.has(id + "_1"):
			_ok(false, "no words for " + id)
	for id: String in Lines.ALL:
		if line.search(Lines.ALL[id][1]):
			_ok(false, "odd marks in " + id)
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit()


func _ok(good: bool, what: String) -> void:
	print("  ok   " if good else "  FAIL ", what)
	fails += int(not good)


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _until(what: Callable, most := 25.0) -> void:
	while not what.call() and most > 0.0:
		await get_tree().process_frame
		most -= get_process_delta_time()
