extends Node3D
## Which pieces of a city can be seen from which 8 m square of it, so the game need not draw what is behind the houses. Needs a window (xvfb).
## CITY=westbrook OUT=folder PART=0/3 looks from a third of the squares; JOIN=folder puts the parts together as assets/<city>/sight.json. Run again when block.glb changes shape.

const T := 8.0
const PIX := 160
const THIN := ["leaves", "fence", "frond", "glow", "neon", "signs", "marks", "art"]      # seen, but nothing hides behind them
const DOTS := "shader_type spatial; render_mode unshaded, cull_disabled; uniform vec3 id : source_color; void fragment() { if (mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) > 0.5) discard; ALBEDO = id; }"


func _ready() -> void:
	City.go(OS.get_environment("CITY") if OS.get_environment("CITY") else "westbrook")
	var map: Rect2 = City.at("map")
	var wide := ceili(map.size.x / T)
	var deep := ceili(map.size.y / T)
	if OS.get_environment("JOIN"):
		_join(OS.get_environment("JOIN"), wide, deep)
		return
	var block: Node3D = load(City.file("block.glb")).instantiate()
	add_child(block)
	var names := []
	for piece: MeshInstance3D in block.find_children("*", "MeshInstance3D", true, false):
		names.append(String(piece.name))
		var n := names.size()
		var id := Color((n % 5) / 4.0, (n / 5 % 5) / 4.0, (n / 25 % 5) / 4.0)
		var solid := StandardMaterial3D.new()
		solid.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		solid.albedo_color = id
		var thin := ShaderMaterial.new()
		thin.shader = Shader.new()
		thin.shader.code = DOTS
		thin.set_shader_parameter("id", id)
		var none := StandardMaterial3D.new()
		none.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		none.albedo_color = Color(0, 0, 0, 0)
		for i in piece.mesh.get_surface_count():
			var kind := piece.mesh.surface_get_material(i).resource_name
			piece.set_surface_override_material(i, none if kind == "col" else thin if kind in THIN else solid)
	assert(names.size() < 125)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	var eyes: Array[Camera3D] = []
	for i in 4:
		var view := SubViewport.new()
		view.size = Vector2i(PIX, PIX)
		view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		add_child(view)
		var eye := Camera3D.new()
		eye.fov = 92.0
		eye.far = 900.0
		eye.near = 0.1
		eye.environment = env
		eye.rotation.y = i * PI / 2.0
		view.add_child(eye)
		eyes.append(eye)
	get_viewport().disable_3d = true
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(City.file("map.json")))
	var walls: Array = plan.blocks.map(func(r: Array) -> Rect2: return Rect2(r[0], r[1], r[2], r[3]).grow(-0.3))
	var part := OS.get_environment("PART").split("/")
	var seen := {}
	var looks := 0
	for t in range(int(part[0]), wide * deep, int(part[1])):
		var got := {}
		for i in 4:
			var at := map.position + (Vector2(t % wide, t / wide) + Vector2(0.25 + 0.5 * (i % 2), 0.25 + 0.5 * (i / 2))) * T
			if walls.any(func(r: Rect2) -> bool: return r.has_point(at)):
				continue
			for eye in eyes:
				eye.position = Vector3(at.x, 1.5 if (t + i) % 2 else 4.2, at.y)
			await RenderingServer.frame_post_draw
			looks += 1
			for eye in eyes:
				var pix := (eye.get_parent() as SubViewport).get_texture().get_image()
				pix.convert(Image.FORMAT_RGBA8)
				for c in pix.get_data().to_int32_array():
					got[c] = true
		if not got.is_empty():
			var ids := {}
			for c: int in got:
				var n := roundi((c & 255) / 63.75) + 5 * roundi((c >> 8 & 255) / 63.75) + 25 * roundi((c >> 16 & 255) / 63.75)
				if n > 0:
					ids[n - 1] = true
			seen[t] = ids.keys()
	var f := FileAccess.open("%s/%s.json" % [OS.get_environment("OUT"), part[0]], FileAccess.WRITE)
	f.store_string(JSON.stringify({"names": names, "seen": seen}))
	f.close()
	print("LOOKED from ", looks, " places, squares ", seen.size())
	get_tree().quit()


## Each square sees what its neighbours see as well: nothing may pop up as he walks.
func _join(from: String, wide: int, deep: int) -> void:
	var seen := {}
	var names := []
	for file in DirAccess.get_files_at(from):
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(from + "/" + file))
		names = d.names
		for t: String in d.seen:
			seen[int(t)] = d.seen[t]
	var rows := []
	var most := 0
	var sum := 0
	for t in wide * deep:
		var all := {}
		for dz in range(-1, 2):
			for dx in range(-1, 2):
				var at := Vector2i(t % wide + dx, t / wide + dz)
				if at.x >= 0 and at.y >= 0 and at.x < wide and at.y < deep:
					for n: float in seen.get(at.y * wide + at.x, []):
						all[int(n)] = true
		var row := all.keys() if seen.has(t) else []            # nobody stood here: draw everything
		row.sort()
		rows.append(row)
		most = maxi(most, row.size())
		sum += row.size()
	var f := FileAccess.open(City.file("sight.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify({"wide": wide, "names": names, "seen": rows}).replace(".0", ""))
	f.close()
	print("SIGHT ", names.size(), " pieces, ", seen.size(), " squares, sees ", sum / maxi(seen.size(), 1), " on average, ", most, " at most")
	get_tree().quit()
