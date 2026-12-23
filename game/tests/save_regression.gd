extends SceneTree

var failures := 0

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)

func _initialize() -> void:
	var path := "user://copycat_save_test_%d.json" % Time.get_ticks_usec()
	Save._write(path, {"test": 1})
	check(int(Save._read(path).get("test", -1)) == 1, "Initial write failed")
	Save._write(path, {"test": 2})
	check(int(Save._read(path).get("test", -1)) == 2, "Replacement failed")
	check(int(Save._read(path + ".bak").get("test", -1)) == 1, "Backup failed")
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f:
		f.store_string("invalid json")
		f.close()
	check(int(Save._read(path).get("test", -1)) == 1, "Corruption recovery failed")
	Save._write(path, {"test": 3})
	check(int(Save._read(path).get("test", -1)) == 3, "Recovery write failed")
	check(int(Save._read(path + ".bak").get("test", -1)) == 1, "Valid backup overwritten by corrupt data")
	for suffix in ["", ".bak", ".new", ".bak.new"]:
		if FileAccess.file_exists(path + suffix):
			DirAccess.remove_absolute(path + suffix)
	print("Save regression failures: ", failures)
	quit(1 if failures else 0)
