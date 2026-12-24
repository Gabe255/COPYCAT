class_name Save
## One night's progress in one small file, and the settings in another. Written after anything worth keeping.

const AT := "user://copycat.json"
const PREFS := "user://settings.json"
static var prefs := {"look": 1.0, "flip": false, "follow": true, "shake": true, "shine": true, "smooth": true, "music": 1.0, "voice": 1.0, "sound": 1.0, "subs": true, "names": true, "text": 1.0, "keys": {}}


static func exists() -> bool:
	return not _read(AT).is_empty()


static func _read(at: String) -> Dictionary:
	for path: String in [at, at + ".bak"]:
		if FileAccess.file_exists(path):
			var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
			if d is Dictionary:
				return d
	return {}


static func _write(at: String, d: Dictionary) -> bool:
	var f := FileAccess.open(at + ".new", FileAccess.WRITE)            # whole or not at all
	if f == null:
		return false
	f.store_string(JSON.stringify(d))
	f.flush()
	var write_error := f.get_error()
	f.close()
	if write_error != OK:
		push_warning("Save write failed; existing files left untouched.")
		return false
	if FileAccess.file_exists(at):
		var old: Variant = JSON.parse_string(FileAccess.get_file_as_string(at))
		if old is Dictionary:
			if DirAccess.copy_absolute(at, at + ".bak.new") != OK or DirAccess.rename_absolute(at + ".bak.new", at + ".bak") != OK:
				push_warning("Could not preserve previous save; write skipped.")
				return false
	if DirAccess.rename_absolute(at + ".new", at) != OK:
		push_warning("Could not replace save; previous save preserved.")
		return false
	return true


static func city() -> String:
	var there: String = _read(AT).get("city", "westbrook") if Game.intro else City.now
	return there if City.ALL.has(there) else "westbrook"


static func store(game: Game, there := City.now) -> void:
	if not Game.intro:                                                    # tests leave his save alone
		return
	var g := game.player.gun
	if not _write(AT, {"city": there, "money": game.money, "step": game.story.step, "own": game.own, "spare": g.spare, "clip": g.clip, "side": game.side.keep(), "said": game._said.keys(), "grudge": game.doors.grudge, "life": game.life.snapshot()}):
		game.player.touch._count_anomaly("save_failed")


static func fetch(game: Game) -> void:
	var d := _read(AT)
	game.money = int(d.get("money", 0))
	game.own = d.get("own", {})
	for k: String in d.get("spare", {}):
		if Gun.KINDS.has(k):
			game.player.gun.give(k, int(d.spare[k]))
			game.player.gun.clip[k] = int(d.get("clip", {}).get(k, 0))
	for k: String in d.get("said", []):
		game._said[k] = true
	game.side.restore(d.get("side", {}))
	game.doors.grudge = d.get("grudge", {})
	if d.has("life"):
		game.life.restore(d.life)
		if game.garage.mine():
			game.garage.park(City.at("kerb"))
	game.story.begin(int(d.get("step", 0)))


static func settle() -> void:                                            # put the settings into effect
	Player.look_speed = prefs.look
	Player.look_flip = prefs.flip
	Player.shaky = prefs.shake
	Player.follows = prefs.follow
	RenderingServer.global_shader_parameter_set("shine", 1.0 if prefs.shine else 0.0)
	for b: String in ["Music", "Voice", "Sound"]:
		if AudioServer.get_bus_index(b) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
		AudioServer.set_bus_volume_db(AudioServer.get_bus_index(b), linear_to_db(maxf(prefs[b.to_lower()], 0.0001)))


static func load_prefs() -> void:
	var d := _read(PREFS)
	for k: String in prefs:
		if d.has(k) and typeof(d[k]) == typeof(prefs[k]):
			prefs[k] = d[k]
	for k: String in prefs.keys.keys():
		if InputMap.has_action(k.get_slice(".", 0)) or Player.KEYS.has(k.get_slice(".", 0)):
			Player._put(k.get_slice(".", 0), k.ends_with(".pad"), int(prefs.keys[k]))
	settle()


static func store_prefs() -> void:
	settle()
	_write(PREFS, prefs)
