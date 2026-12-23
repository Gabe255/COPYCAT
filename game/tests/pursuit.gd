extends Node3D
## Where do patrol cars go? Prints one line a second.


func _ready() -> void:
	seed(4)
	Game.intro = false
	Game.alive = false
	var game: Game = load("res://world/game.tscn").instantiate()
	add_child(game)
	var p := game.player
	for i in 20:
		await get_tree().physics_frame
	var c: Car = game.traffic.make("sedan", Vector3(40, 0, 2.2), 0.0)
	p.global_position = c.global_position
	p.get_in(c)
	game.accuse("miles/miles_body", p.global_position, 4)
	for s in 26:
		for i in 60:
			await get_tree().physics_frame
		var line := "%2d heat %d cool %.0f me %s |" % [s, game.heat, game.cool, Vector2i(int(p.global_position.x), int(p.global_position.z))]
		for law in game.traffic.patrol_cars():
			line += " %s go %.0f gas %.1f steer %.1f back %.1f fit %.0f |" % [Vector2i(int(law.global_position.x), int(law.global_position.z)), law.speed(), law.gas, law.steer, law._back, law.fit]
		print(line, " feet: ", game._cops().filter(func(q: Person) -> bool: return q.global_position.distance_to(p.global_position) < 40.0).size())
	print("RESULT PASS")
	get_tree().quit()
