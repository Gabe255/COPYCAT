extends Node3D
## How long the game's own code takes each frame, with everyone out. Budget on an iPad is about 5 ms.


func _ready() -> void:
	Game.intro = false
	var game: Game = load("res://world/game.tscn").instantiate()
	add_child(game)
	for s: Array in [["party", Vector3(15.5, 17.5, -11.6) if City.now == "westbrook" else Vector3(-90, 4.6, 6)], ["street", City.at("cross")[4] + Vector3(6, 0.3, 2)]]:
		game.player.global_position = s[1]
		if s[0] == "street":
			game.accuse("miles/miles_body", s[1])
		Input.action_press("forward")
		for sec in 6:                                    # the engine reports the slowest frame of each second
			await get_tree().create_timer(1.05).timeout
			print("%s, second %d: slowest frame %.2f ms, slowest physics step %.2f ms" % [s[0], sec, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0])
		Input.action_release("forward")
	get_tree().quit()
