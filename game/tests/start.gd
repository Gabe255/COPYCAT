extends Node3D
## From the first screen: a new game through the opening film, menus with real presses, a save, and Continue.

var game: Game
var fails := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	seed(4)
	for f: String in [Save.AT, Save.AT + ".bak", Save.PREFS]:
		if FileAccess.file_exists(f):
			DirAccess.rename_absolute(f, f + ".mine")               # put back at the end
	Game.intro = true
	Game.alive = true
	await _new()
	_ok(game.title and game.menu.page == "title" and game.menu.rows[0].text == "Play", "opens on the title")
	await _press("ui_accept")
	_ok(not game.title and game.film > 0.0, "play starts the opening film")
	await _wait(1.0)
	await _press("pause")
	_ok(game.menu.page == "", "no pausing the film")
	var t := 0.0
	while game.film > 0.0 and t < 100.0:
		t += await _wait(0.1)
	await _wait(0.5)
	_ok(game.story.step == 0 and game.hud.goal.begins_with("Stand next"), "the story starts after %.0f s: %s" % [t, game.hud.goal])
	await _press("pause")
	_ok(get_tree().paused and game.menu.page == "pause", "pause")
	await _press("ui_down")
	await _press("ui_down")
	await _press("ui_down")
	await _press("ui_accept")
	_ok(game.menu.page == "settings", "settings")
	game.menu.open("keys", "settings")
	game.menu._ready_at = 0
	game.menu.rows[0].act.call()
	var key := InputEventKey.new()
	key.physical_keycode = KEY_F                      # where COPY was
	key.pressed = true
	game.menu._input(key)
	_ok(Player.called("act", false) == "F" and Player.called("copy", false) == "E" and Save.prefs.keys.size() == 2, "his own buttons: the two change places")
	Save.load_prefs()
	_ok(Player.called("act", false) == "F", "and they are remembered")
	game.menu._as_new()
	_ok(Player.called("act", false) == "E" and Player.called("copy", false) == "F", "and all put back")
	game.menu.open("settings", "pause")
	await _wait(0.2)
	await _press("ui_right")
	_ok(is_equal_approx(Player.look_speed, 1.1), "look speed %.1f" % Player.look_speed)
	await _press("ui_cancel")
	await _press("ui_cancel")
	await _wait(0.3)
	_ok(not get_tree().paused, "and back")
	await _press("map")
	_ok(game.menu.page == "map" and get_tree().paused, "the map")
	await _press("map")
	await _wait(0.3)
	game.money = 777
	game.own["vest"] = true
	game.player.gun.give("shotgun", 12)
	game.side.found["3"] = true
	game.story.step = 3
	Save.store(game)
	Save.store(game)                                              # the copy beside it is the save before this one
	game.queue_free()
	await _wait(0.3)
	await _new()
	_ok(game.menu.rows[0].text == "Continue", "offers to continue")
	await _press("ui_accept")
	await _wait(1.0)
	_ok(game.money == 777 and game.own.has("vest") and game.player.gun.spare.has("shotgun") and game.side.found.has("3") and game.story.step == 3, "everything is back ($%d, job %d)" % [game.money, game.story.step])
	_ok(game.player.global_position.distance_to(Vector3(19.2, 0.2, 13.4)) < 3.0 and "has a job" in game.hud.goal, "at Dre's: %s" % game.hud.goal)
	FileAccess.open(Save.AT, FileAccess.WRITE).store_string("{ broken")
	game.queue_free()
	await _wait(0.3)
	await _new()
	await _press("ui_accept")
	await _wait(0.5)
	_ok(game.story.step == 3 and game.money == 777, "a broken save falls back to the copy kept beside it ($%d, job %d, copy: %s)" % [game.money, game.story.step, FileAccess.file_exists(Save.AT + ".bak")])
	for f: String in [Save.AT, Save.AT + ".bak"]:
		FileAccess.open(f, FileAccess.WRITE).store_string("{ broken")
	game.queue_free()
	await _wait(0.3)
	await _new()
	_ok(game.menu.rows[0].text == "Play", "with both broken it starts over instead of crashing")
	for f: String in [Save.AT, Save.AT + ".bak", Save.PREFS]:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(f)
		if FileAccess.file_exists(f + ".mine"):
			DirAccess.rename_absolute(f + ".mine", f)
	print("RESULT ", "PASS" if fails == 0 else "FAIL %d" % fails)
	get_tree().quit(fails)


func _new() -> void:
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	game.process_mode = Node.PROCESS_MODE_PAUSABLE
	await _wait(0.4)


func _wait(secs: float) -> float:
	for i in int(secs * 60.0):
		await get_tree().process_frame
	return secs


func _press(a: String) -> void:
	OS.delay_msec(130)
	for down: bool in [true, false]:
		var e := InputEventAction.new()
		e.action = a
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(0.05)


func _ok(ok: bool, what: String) -> void:
	print("PASS " if ok else "FAIL ", what)
	fails += 0 if ok else 1
