extends Node3D
## The opening and the reveal, as pictures. PART=1 the film, PART=2 the man in silver, the name, the raid.

var game: Game
var shots := 0
var every := 1.3


func snap() -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/o%s%02d.png" % [OS.get_environment("OUT"), OS.get_environment("PART"), shots])
	shots += 1


func _ready() -> void:
	seed(4)
	Game.intro = OS.get_environment("PART") == "1"
	Save.prefs.music = 0.0
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	await get_tree().process_frame
	var t := 0.0
	if Game.intro:
		game.menu.close()
		game.start(true)
		while game.film > 0.0 and t < 70.0:
			t += every
			await wait(every)
			await snap()
	else:
		var p := game.player
		game.story.begin(0)
		await wait(0.5)
		p.global_position = game.party.guests[8].global_position + Vector3(0.7, 0.1, 0.4)
		p.thief.faces.append({"look": "people/guy_2", "who": "people/guy", "skin": "_2", "name": "Andre"})
		p.thief.become(1, true)
		await wait(4.0)
		var chain: Dictionary = game.loot.filter(func(l: Dictionary) -> bool: return l.name == "DJ's Gold Chain")[0]
		p.global_position = chain.node.global_position + Vector3(0, 0.1, 1.0)
		await wait(0.3)
		Input.action_press("act")
		await wait(1.3)
		Input.action_release("act")
		while not game.hud.goal.contains("silver") and t < 20.0:
			t += every
			await wait(every)
			await snap()
		p.global_position = game.hud.mark + Vector3(-1.6, 0.1, 0.4)
		while not game.hud.goal.contains("roof") and t < 70.0:
			t += every
			await wait(every)
			await snap()
	print("RESULT %.0f s, %d pictures" % [t, shots])
	get_tree().quit()


func wait(secs: float) -> void:
	while secs > 0.0:
		await get_tree().process_frame
		secs -= get_process_delta_time()
