class_name Mirage extends House
## The Mirage: sixty metres of white boat, a party on top, and a study nobody but its owner goes into.

const F := 1.22                    # the deck
const GATE := Vector3(-84.6, 1.2, 0.0)
const STAND := Vector3(-91.6, 1.2, -9.6)      # what the study is for
var vincent: Person
var welcome := false               # he said to let him pass


func _ready() -> void:
	centre = Vector3(-90, F, 0)
	box = AABB(Vector3(-97, 0.6, -33), Vector3(13.8, 12, 62))
	roles.merge({"people/suit_0": "guard", "people/suit_1": "guard", "people/suit_2": "guard", "people/suit_3": "staff", "people/blazer_1": "staff", "people/blazer_2": "staff", "people/vincent_0": "boss"})
	rooms = [[Rect2(-94.3, -18, 5.6, 13), "The Study", ["boss"]], [Rect2(-88.7, -18, 3.1, 13), "Galley", ["boss", "guard", "staff"]], [Rect2(-97, -33, 13.8, 15), "The Bow", ["boss", "guard", "staff"]],
		[Rect2(-97, -18, 13.8, 47), "The Mirage", ["boss", "guard", "staff", "guest"]]]
	hire("people/suit", 0, "Falk", [[Vector3(-84.9, F, 2.2), PI / 2.0, 99.0]])
	hire("people/suit", 1, "Bram", [[Vector3(-92.8, F, 8.6), 2.4, 10.0], [Vector3(-90.0, F, 13.0), 0.0, 9.0], [Vector3(-84.9, F, -7.0), PI / 2.0, 9.0]])
	hire("people/suit", 2, "Ives", [[Vector3(-93.0, F, -3.2), 0.7, 22.0], [Vector3(-90.0, F, -21.0), PI, 12.0]])
	hire("people/suit", 3, "Teo", [[Vector3(-87.2, F, -12.0), PI / 2.0, 9.0], [Vector3(-87.6, F, 2.0), -1.0, 8.0], [Vector3(-90.0, F, 15.0), 0.4, 8.0]])
	hire("people/blazer", 1, "Odile", [[Vector3(-92.0, F, 1.6), PI / 2.0, 14.0], [Vector3(-87.2, F, -8.0), PI / 2.0, 9.0]])
	hire("people/blazer", 2, "Wren", [[Vector3(-87.2, F, -15.0), PI, 10.0], [Vector3(-85.0, F, 6.0), PI / 2.0, 7.0], [Vector3(-92.0, F, 24.0), 1.0, 9.0]])
	vincent = hire("people/vincent", 0, "Vincent Cross", [[Vector3(-90.0, 4.5, -6.6), 0.0, 40.0], [Vector3(-92.6, 4.5, 6.6), 0.8, 26.0]])
	vincent.gloves = true
	var back := CylinderMesh.new()
	back.top_radius = 0.30
	back.bottom_radius = 0.30
	back.height = 0.03
	back.radial_segments = 28
	var velvet := StandardMaterial3D.new()
	velvet.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	velvet.albedo_color = Color(0.10, 0.05, 0.13)
	back.material = velvet
	for i in 9:                                                                         # nine white faces that belong to nobody
		var m := Motor.piece("mask%d" % [0, 1, 2, 2, 0, 1, 1, 2, 0][i])
		m.position = Vector3(-94.10, 2.20 + (i / 3) * 0.62, -7.2 - (i % 3) * 1.25)
		m.rotation.y = PI / 2.0
		add_child(m)
		Motor.light(m, m.position + Vector3(0.4, 0, 0))
		var disc := MeshInstance3D.new()
		disc.mesh = back
		disc.rotation.x = PI / 2.0
		m.add_child(disc)
	game.put(["token", "Mirage Chip", 420, 1.3, Vector3(-93.6, F, 9.9), PI / 2.0])
	game.put(["chain", "Captain's Pearls", 650, 1.6, Vector3(-93.6, F, -16.8), 0.0])


func room(at: Vector3) -> String:
	return "The Mirage" if at.y > 4.0 and box.has_point(at) else super(at)


func allowed(look: String, at: Vector3) -> bool:
	return welcome or super(look, at)


func _physics_process(dt: float) -> void:
	rest(dt)
	roles["miles/miles_body"] = "guest" if game.story.step >= 9 else ""             # his name is on the list
	Sound.quiet = 1.0 if room(game.player.global_position) in ["The Study", "Galley", "The Bow"] else 0.0
