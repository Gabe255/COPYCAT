class_name Smooth
## Keeps the frame rate up on slower screens: when a device falls behind, the 3D is drawn a little smaller, and only for as long as that really helps.

const LOW := 0.55
static var share := 1.0           # of the full picture size
static var _slow := 0             # seconds in a row behind
static var _fine := 0             # seconds in a row on time
static var _before := 0.0         # frames a second before the last step down; 0 = not waiting to see
static var _wait := 0             # leave it alone for this many seconds
static var _rest := 20            # seconds on time before trying a sharper picture; doubles each time that was wrong
static var _up := false


static func reset() -> void:
	share = 1.0
	_slow = 0
	_fine = 0
	_before = 0.0
	_wait = 4                     # a street that has just been loaded is always slow
	_rest = 20
	_up = false


## Once a second, with the frames drawn in it. True when the size changed.
static func second(fps: float) -> bool:
	if _wait > 0:
		_wait -= 1
		return false
	var was := share
	if _before > 0.0:
		if fps < 50.0 and fps < _before * 1.06:            # no help: it is not the picture that is slow, so give it back
			share = minf(share / 0.85, 1.0)
			_wait = 120
		_before = 0.0
		_slow = 0
		return share != was
	if fps < 50.0:
		_slow += 1
		_fine = 0
		if _up:                                            # a sharper one was too much after all
			_rest = mini(_rest * 2, 600)
			_up = false
		if _slow >= 2 and share > LOW:
			_before = fps
			share = maxf(share * 0.85, LOW)
			_slow = 0
			_wait = 1
	else:
		_slow = 0
		_fine += 1
		if fps >= 57.0 and _fine >= _rest and share < 1.0:
			share = minf(share / 0.85, 1.0)
			_fine = 0
			_up = true
	return share != was
