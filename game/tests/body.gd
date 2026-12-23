extends Node3D
## In and out of cars, dancing for tips, a flinch, and a picture of each when OUT is set.

var game: Game
var p: Player
var bad := 0
var shot := 0
var cam := Camera3D.new()


func ok(what: String, yes: bool) -> void:
	bad += 0 if yes else 1
	print(("PASS " if yes else "FAIL ") + what)


func wait(secs: float) -> void:
	for i in roundi(secs * 60):
		await get_tree().physics_frame


func snap(at: Vector3, from: Vector3) -> void:
	if OS.get_environment("OUT") == "":
		return
	cam.make_current()
	cam.look_at_from_position(at + from, at)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/b%02d.png" % [OS.get_environment("OUT"), shot])
	shot += 1


func _ready() -> void:
	seed(5)
	Game.intro = false
	Game.alive = false
	game = load("res://world/game.tscn").instantiate()
	add_child(game)
	add_child(cam)
	game.hud.get_parent().visible = false
	p = game.player
	game.story.step = 99
	p.global_position = Vector3(-46, 0.2, 0.4)
	var c := game.traffic.make("sedan", Vector3(-44, 0.2, 2.6), 0.0)
	c.mode = Car.LOOSE
	await wait(0.6)
	p.get_in(c)
	ok("still on his way in", p.body.visible and p.car == c)
	Input.action_press("gas")
	var seen := 0
	for i in 5:
		await wait(0.09)
		seen += int(p.body.visible)
		await snap(c.global_position + Vector3(0, 0.9, 0), Vector3(-2.6, 1.2, -4.0))
	ok("seen all the way to the seat (%d of 5)" % seen, seen == 5)
	ok("the pedals wait for him", c.velocity.length() < 0.6)
	await wait(1.4)
	ok("then off he goes (%.1f m/s)" % c.velocity.length(), not p.body.visible and c.velocity.length() > 1.5 and p.body.position == Vector3.ZERO)
	Input.action_release("gas")
	c.velocity = Vector3.ZERO
	await wait(0.5)
	c.velocity = Vector3.ZERO
	p.get_out()
	for i in 4:
		await snap(p.global_position + Vector3(0, 0.9, 0), Vector3(-2.6, 1.0, -3.0))
		await wait(0.11)
	await wait(0.3)
	ok("out, on his own two feet", p.body.visible and p.body.position.length() < 0.01 and p.is_on_floor())
	p.get_in(c)
	await wait(0.1)
	p.get_out()
	await wait(0.7)
	ok("a change of mind halfway in", p.body.visible and p.body.position.length() < 0.01)
	p.hurt(5.0)
	await wait(0.12)
	ok("a hit shows", p.body.playing("stagger"))
	await snap(p.global_position + Vector3(0, 1.1, 0), Vector3(0.6, 0.6, 2.6).rotated(Vector3.UP, p.body.rotation.y))
	await wait(1.0)
	p.global_position = Vector3(-46, 0.2, 0.4)
	for i in 3:
		game.people[i].global_position = Vector3(-46 + 2.2 * cos(i * 2.0), 0.2, 0.4 + 2.2 * sin(i * 2.0))
	await wait(0.3)
	var had := game.money
	Input.action_press("dance")
	await wait(0.05)
	Input.action_release("dance")
	for i in 5:
		await wait(1.0)
		await snap(p.global_position + Vector3(0, 1.0, 0), Vector3(0.8, 0.6, 3.4))
	ok("dancing pays ($%d)" % (game.money - had), p.dancing == 0 and game.money > had)
	had = game.money
	Input.action_press("forward")
	await wait(0.4)
	Input.action_release("forward")
	ok("until he walks", p.dancing < 0)
	print("RESULT ", bad, " bad")
	get_tree().quit()
