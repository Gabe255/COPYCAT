extends Node
## The picture size on five pretend devices.

var bad := 0


func ok(what: String, yes: bool) -> void:
	bad += 0 if yes else 1
	print(("PASS " if yes else "FAIL ") + what)


## A device that takes this long for the pixels of a full picture, and this long for everything else.
func play(secs: int, pixels: float, rest: float, cap := 60.0) -> Array:
	var sizes := []
	for i in secs:
		Smooth.second(minf(cap, 1000.0 / (pixels * Smooth.share * Smooth.share + rest)))
		sizes.append(Smooth.share)
	return sizes


func _ready() -> void:
	Smooth.reset()
	ok("a fast one keeps the full picture", play(200, 6.0, 5.0).min() == 1.0)
	Smooth.reset()
	var s := play(60, 24.0, 6.0)
	ok("a slow screen gets a smaller one (%.2f)" % s[-1], s[-1] < 0.9 and 24.0 * s[-1] * s[-1] + 6.0 <= 20.0)
	ok("and soon (%d s)" % s.find(s[-1]), s.find(s[-1]) < 25)
	s = play(1200, 24.0, 6.0)
	var turns := 0
	for i in range(1, s.size()):
		turns += int(s[i] != s[i - 1])
	ok("without going up and down all night (%d times in 20 minutes)" % turns, turns < 26)
	Smooth.reset()
	s = play(300, 2.0, 30.0)
	ok("when it is not the picture, the picture stays (%.2f)" % s[-1], s.count(1.0) > 270)
	Smooth.reset()
	s = play(300, 6.0, 5.0, 30.0)
	ok("a phone saving its battery at 30 keeps it too", s.count(1.0) > 270)
	Smooth.reset()
	play(60, 24.0, 6.0)
	ok("and it comes back when it can", play(200, 6.0, 5.0)[-1] == 1.0)
	print("RESULT ", bad, " bad")
	get_tree().quit(1 if bad else 0)
