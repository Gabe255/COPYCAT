class_name Sound
## Every sound in the game, made by art/sound.py.

static var _on: Node
static var _calm: AudioStreamPlayer
static var _hunt: AudioStreamPlayer
static var _spare: Array[AudioStreamPlayer] = []
static var _all := {}             # loaded up front, so nothing stutters the first time it plays


static func ready(on: Node) -> void:
	_on = on
	_spare.clear()
	for i in 8:
		var p := AudioStreamPlayer.new()
		on.add_child(p)
		_spare.append(p)
	for named: String in ["step", "take", "cash", "shift", "whistle", "caught", "clear"]:
		_all[named] = load("res://assets/sound/%s.ogg" % named)
	_calm = _loop("night", -13.0)
	_hunt = _loop("chase", -60.0)


static func _loop(named: String, db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.stream = load("res://assets/sound/%s.ogg" % named)
	(p.stream as AudioStreamOggVorbis).loop = true
	p.volume_db = db
	_on.add_child(p)
	p.play()
	return p


static func play(named: String, db := -6.0, pitch := 1.0) -> void:
	for p in _spare:
		if not p.playing:
			p.stream = _all[named]
			p.volume_db = db
			p.pitch_scale = pitch
			p.play()
			return


## Fades between the two loops; they share a tempo, so the drums come in on the beat.
static func chase(on: bool) -> void:
	_calm.volume_db = lerpf(_calm.volume_db, -26.0 if on else -13.0, 0.04)
	_hunt.volume_db = lerpf(_hunt.volume_db, -11.0 if on else -60.0, 0.08 if on else 0.012)
