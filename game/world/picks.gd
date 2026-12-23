class_name Picks extends Node
## Two thin bits of metal and a good ear. A pin rides up and down in the lock: press while it is in the light and it stays there.

const NEAR := 0.13                 # how close counts

var game: Game
var pins := 0                      # how many this lock has. 0: he is not at one
var done := 0
var at := 0.0                      # where the loose pin is, 0..1
var goal := 0.5
var bad := 0.0
var what := ""
var _t := 0.0
var _wait := 0.0
var _then: Callable


func begin(named: String, count: int, then: Callable) -> void:
	what = named
	pins = count
	done = 0
	_then = then
	_wait = 0.3
	_next()
	game.talk("picks", true)


func _next() -> void:
	goal = randf_range(0.22, 0.82)
	_t = randf() * TAU


func _physics_process(dt: float) -> void:
	bad = maxf(bad - dt * 2.5, 0.0)
	if pins == 0:
		return
	var p := game.player
	var want := maxf(Input.get_vector("left", "right", "forward", "back").length(), p.touch.stick.length())
	if game.out_of_play() or p.thief.held or p.body.down or want > 0.6 or Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("sneak"):
		pins = 0
		return
	_wait -= dt
	_t += dt * (2.3 + 0.6 * done)
	at = 0.5 - 0.5 * cos(_t)
	p.body.reach = maxf(p.body.reach, 0.6)
	if _wait > 0.0 or not Input.is_action_just_pressed("act"):
		return
	if absf(at - goal) < NEAR:
		done += 1
		Sound.play("tick", 0.0, 0.8 + 0.2 * done)
		if done == pins:
			pins = 0
			_then.call()
		else:
			_next()
	else:                                                         # it slips, one pin falls, and anybody close hears it
		bad = 1.0
		done = maxi(done - 1, 0)
		_next()
		Sound.play("thud", -13.0, 1.6)
		game.shadows.noise(p.global_position, 5.0, "thud")
