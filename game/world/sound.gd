class_name Sound
## Every sound in the game. art/sound.py makes the music and the odd ones, art/recorded.py cuts the real ones: cars, doors, shoes, fists.

const SEVERAL := {"step": 4, "thud": 3, "whoosh": 4}      # never the same one twice in a row

static var _on: Node
static var _calm: AudioStreamPlayer
static var _hunt: AudioStreamPlayer
static var _party: AudioStreamPlayer
static var _crowd: AudioStreamPlayer
static var _drive: AudioStreamPlayer
static var _heist: AudioStreamPlayer
static var _engine: AudioStreamPlayer
static var _revs: AudioStreamPlayer
static var _skid: AudioStreamPlayer
static var _siren: AudioStreamPlayer
static var _train: AudioStreamPlayer
static var _alarm: AudioStreamPlayer
static var _wet: AudioStreamPlayer
static var _chop: AudioStreamPlayer
static var chop := 999.0          # how far off the helicopter is
static var rain := 0.0            # how hard it is coming down
static var quiet := 0.0           # 1 while he is somewhere he should not be: the tiptoe music
static var still := false         # no music at all: something is about to be said
static var beat := 0.0            # beats since the night began; everything that dances reads this
static var _roof := 1.0
static var _low := 0.0             # 1 while there are words to be heard
static var _spare: Array[AudioStreamPlayer] = []
static var _all := {}             # loaded up front, so nothing stutters the first time it plays


static func ready(on: Node) -> void:
	_on = on
	_spare.clear()
	for i in 14:
		var p := AudioStreamPlayer.new()
		p.bus = "Sound"
		on.add_child(p)
		_spare.append(p)
	for named: String in ["horn2", "bell", "coin", "fall", "buzz", "take", "cash", "shift", "whistle", "caught", "clear", "horn", "crash", "dead", "shot", "boom", "zap", "empty", "reload", "door", "glass", "sticker", "win", "tick", "panic", "squeak", "creak", "meow", "snore"]:
		_all[named] = load("res://assets/sound/%s.ogg" % named)
	for named: String in SEVERAL:
		var mixed := AudioStreamRandomizer.new()
		mixed.random_volume_offset_db = 1.5
		for i in SEVERAL[named]:
			mixed.add_stream(-1, load("res://assets/sound/%s%s.ogg" % [named, i if i else ""]))
		_all[named] = mixed
	_calm = _loop(City.at("calm"), -13.0)
	_hunt = _loop("chase", -60.0)
	_party = _loop(City.at("party"), -60.0)
	_crowd = _loop("crowd", -60.0)
	_drive = _loop("drive", -60.0)
	_heist = _loop("heist", -60.0)
	_engine = _loop("engine", -60.0)
	_revs = _loop("revs", -60.0)
	_skid = _loop("skid", -60.0)
	_siren = _loop("siren", -60.0)
	_train = _loop("train", -60.0)
	_chop = _loop("chopper", -60.0)
	_wet = _loop("rain", -60.0)
	_alarm = _loop("alarm", -60.0)
	_alarm.stop()
	beat = 0.0
	still = false


static func _loop(named: String, db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.stream = load("res://assets/sound/%s.ogg" % named)
	(p.stream as AudioStreamOggVorbis).loop = true
	p.bus = "Music" if named in ["night", "chase", "party", "drive", "heist", "coast", "gala", "sunset"] else "Sound"
	p.volume_db = db
	_on.add_child(p)
	p.play()
	return p


## Another station: the same loudspeaker, another tape, somewhere in the middle of it.
static func tune(named: String) -> void:
	if _drive.get_meta("on", "drive") == named:
		return
	_drive.set_meta("on", named)
	if named:
		_drive.stream = load("res://assets/sound/%s.ogg" % named)
		(_drive.stream as AudioStreamOggVorbis).loop = true
		_drive.play(randf() * _drive.stream.get_length() * 0.7)


## The music and the street step back while somebody is talking, and come forward again after.
static func duck(on: bool, dt: float) -> void:
	_low = move_toward(_low, 1.0 if on else 0.0, dt * (5.0 if on else 1.6))
	for b: Array in [["Music", 8.0], ["Sound", 4.0]]:
		AudioServer.set_bus_volume_db(AudioServer.get_bus_index(b[0]), linear_to_db(maxf(Save.prefs[(b[0] as String).to_lower()], 0.0001)) - b[1] * _low)


static func alarm(on: bool) -> void:
	_alarm.volume_db = -17.0
	_alarm.playing = on


static func play(named: String, db := -6.0, pitch := 1.0) -> void:
	for p in _spare:
		if not p.playing:
			p.stream = _all[named]
			p.volume_db = db
			p.pitch_scale = pitch
			p.play()
			return


## Fades between the loops; they share a tempo, so the drums come in on the beat. roof: how close he is to the party.
static func mix(on: bool, roof: float, car: Car, siren: float, train: float, dt: float) -> void:
	beat += dt * 1.6
	if _party.playing:
		beat += wrapf(_party.get_playback_position() * 1.6 - beat, -16.0, 16.0) * 0.05
	_roof = lerpf(_roof, roof, 0.05)
	_party.volume_db = lerpf(-46.0, -7.0, sqrt(_roof)) - (7.0 if on else 0.0)
	_crowd.volume_db = lerpf(-60.0, -15.0, sqrt(_roof))
	if still:
		_party.volume_db = -60.0
		_crowd.volume_db = -60.0
	var wheel := car != null and not on
	_calm.volume_db = lerpf(_calm.volume_db, lerpf(-60.0 if still or wheel or quiet > 0.5 else -26.0 if on else -13.0, -50.0, _roof), 0.04)
	_drive.volume_db = lerpf(_drive.volume_db, -14.0 if wheel and _drive.get_meta("on", "drive") else -60.0, 0.06)
	_heist.volume_db = lerpf(_heist.volume_db, -11.0 if quiet > 0.5 and not on and not car else -60.0, 0.05)
	_siren.volume_db = lerpf(_siren.volume_db, -21.0 - siren * 0.20 if siren < 110.0 else -60.0, 0.1)
	_train.volume_db = lerpf(_train.volume_db, -13.0 - train * 0.35 if train < 120.0 else -60.0, 0.1)
	_wet.volume_db = lerpf(_wet.volume_db, lerpf(-44.0, -20.0, sqrt(rain)) if rain > 0.02 else -60.0, 0.05)
	_chop.volume_db = lerpf(_chop.volume_db, -7.0 - chop * 0.14 if chop < 200.0 else -60.0, 0.06)
	if car and car.fit > 0.0:
		var go := absf(car.speed())
		var gear := fposmod(go / 7.5, 1.0) if go < 30.0 else 1.0                     # it changes up and starts again
		var work := clampf(0.25 * go / 7.5 + maxf(car.gas, 0.0) * 0.6, 0.0, 1.0)      # ticking over, then pulling
		_engine.pitch_scale = lerpf(_engine.pitch_scale, 0.95 + 0.50 * gear, 0.12)
		_engine.volume_db = lerpf(_engine.volume_db, lerpf(-13.0, -24.0, work), 0.12)
		_revs.pitch_scale = lerpf(_revs.pitch_scale, 0.62 + 0.62 * gear + 0.008 * go + 0.10 * maxf(car.gas, 0.0), 0.12)
		_revs.volume_db = lerpf(_revs.volume_db, lerpf(-34.0, -14.0, sqrt(work)), 0.12)
		_skid.volume_db = lerpf(_skid.volume_db, lerpf(-46.0, -15.0, car.slip) if go > 4.0 else -60.0, 0.25)
	else:
		_engine.volume_db = lerpf(_engine.volume_db, -60.0, 0.12)
		_revs.volume_db = lerpf(_revs.volume_db, -60.0, 0.12)
		_skid.volume_db = lerpf(_skid.volume_db, -60.0, 0.2)
	_hunt.volume_db = lerpf(_hunt.volume_db, -11.0 if on else -60.0, 0.08 if on else 0.012)
