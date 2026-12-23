class_name Banter extends Node
## The crew talking to each other in his ear while he gets on with things. It never stops him: it waits for a quiet moment,
## stops dead when something happens, and picks the conversation up again afterwards.

## what it is: where it fits (any, drive, walk, rain), from which job on, in which city ("" for all of them)
const TALKS := {"cold": ["any", 1, ""], "lunch": ["any", 2, ""], "gerald": ["any", 2, ""], "veg": ["walk", 2, ""], "cousin": ["walk", 2, ""], "checkers": ["any", 2, ""], "purple": ["walk", 2, ""],
	"pigeon": ["drive", 3, ""], "ramp": ["drive", 3, ""], "radio": ["drive", 3, ""], "bananas": ["any", 3, ""], "owes": ["walk", 3, ""], "bell": ["any", 4, ""], "yours": ["walk", 5, "westbrook"], "bagel": ["any", 6, "westbrook"],
	"hoodie": ["any", 6, "miami"], "coconut": ["walk", 6, "miami"], "smooth": ["any", 9, ""], "shoes": ["any", 9, "losangeles"], "jam": ["drive", 9, "losangeles"], "wet": ["rain", 1, "westbrook"], "tires": ["rain", 3, "westbrook"]}
var game: Game
var now := ""                      # the conversation, and how far into it they are
var at := 0
var rest := 25.0                   # seconds of quiet before anybody starts
var _heard := false                # this line got to its end
var _broke := false


func calm() -> bool:
	return fine() and not game.player.sneaking and game.player.thief.touching == null


## Good enough to finish a sentence: only trouble, a scene or a door cuts them off. Changing his face does not.
func fine() -> bool:
	return game.heat == 0 and not game.out_of_play() and game.doors.now == null


func _fits(id: String) -> bool:
	var t: Array = TALKS[id]
	var here: bool = {"any": true, "drive": game.player.car != null, "walk": game.player.car == null, "rain": Fx.wet > 0.5}[t[0]]
	return here and game.story.step >= t[1] and t[2] in ["", City.now] and not game._said.has(id + "_1")


func _process(dt: float) -> void:
	var hud := game.hud
	if now.is_empty():
		rest = rest - dt if calm() and hud.quiet() else maxf(rest, 6.0)
		if rest <= 0.0:
			rest = 30.0
			var some := TALKS.keys().filter(_fits)
			if some:
				begin(some.pick_random())
		return
	var line := "%s_%d" % [now, at]
	if hud.now == line and not hud.quiet():
		_heard = hud.left() < 1.3
		if not fine() and not _heard:
			hud.hush()
	elif not _heard:
		_broke = true
	if not hud.quiet() or not fine():
		if hud.now != line:
			rest = 3.0                                                # let whatever it was settle first
		return
	if _heard:
		at += 1
		_heard = false
		if not Lines.ALL.has("%s_%d" % [now, at]):
			now = ""
			rest = randf_range(45.0, 80.0)
			return
	elif _broke:
		rest -= dt
		if rest > 0.0:
			return
		_broke = false
		game.talk("back_" + Lines.ALL[line][0])
		hud.queue(line)
		return
	game.talk("%s_%d" % [now, at])


func begin(id: String) -> void:
	now = id
	at = 1
	_heard = false
	_broke = false
	game.talk(id + "_1")
