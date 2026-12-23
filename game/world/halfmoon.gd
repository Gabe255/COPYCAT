class_name Halfmoon extends House
## Halfmoon Pictures. On one side of the lane they make pictures about a man with two faces. On the other side somebody is making one about Miles.

const G := 0.15
const GATE := Vector3(-30.0, 0.15, -10.6)
const RING := Vector3(-18.0, 0.4, -43.0)               # where you stand to be looked at
const REEL := Vector3(-24.6, 1.15, -53.0)
const MARKS: Array[Vector3] = [Vector3(-46.0, 0.27, -47.2), Vector3(-42.0, 0.27, -49.6), Vector3(-38.0, 0.27, -47.2)]
var rex: Person
var margot: Person                                     # directing
var seen := 0.0                                        # how much of him is up on the screens
var filming := false                                   # nobody minds him on the set while the camera turns


func _ready() -> void:
	centre = Vector3(-30, G, -33)
	box = AABB(Vector3(-51, -1, -56), Vector3(42, 14, 46.8))
	roles.merge({"people/suit_8": "guard", "people/suit_9": "guard", "people/rex_0": "star", "people/blazer_4": "crew", "people/guy_12": "crew", "people/guy_13": "crew", "people/guy_14": "crew", "people/lady_12": "crew", "people/lady_13": "crew",
		"people/suit_5": "tech", "people/suit_6": "tech", "people/blazer_5": "tech"})
	rooms = [[Rect2(-27, -56, 18, 4.6), "The Archive", ["tech"]], [Rect2(-27, -51.4, 18, 19.4), "Stage 9", ["tech", "star"]], [Rect2(-51, -56, 18, 24), "Stage 4", ["crew", "star", "guard"]], [Rect2(-51, -56, 42, 46.8), "The Lot", ["crew", "star", "guard", "tech"]]]
	hire("people/suit", 8, "Earl", [[Vector3(-28.4, G, -13.4), 0.0, 99.0]])
	hire("people/suit", 9, "Cliff", [[Vector3(-30.0, G, -29.0), 0.0, 10.0], [Vector3(-30.4, G, -47.0), 0.0, 8.0], [Vector3(-14.0, G, -17.6), 1.2, 9.0], [Vector3(-38.0, G, -21.0), 2.4, 8.0]])
	hire("people/guy", 12, "Murph", [[Vector3(-47.0, G, -40.6), 2.9, 16.0], [Vector3(-36.4, G, -36.4), 1.6, 8.0]])
	hire("people/guy", 13, "Dez", [[Vector3(-40.0, G, -16.6), PI, 14.0], [Vector3(-45.0, G, -20.6), 2.4, 12.0]])
	hire("people/guy", 14, "Ozzie", [[Vector3(-19.0, G, -17.4), PI, 12.0], [Vector3(-26.8, G, -22.4), -1.2, 9.0], [Vector3(-34.6, G, -34.4), 1.6, 8.0]])
	hire("people/lady", 12, "Bea", [[Vector3(-40.4, G, -40.0), PI, 20.0], [Vector3(-31.4, G, -36.6), 1.0, 9.0]])
	hire("people/lady", 13, "Inez", [[Vector3(-42.9, G, -39.4), PI, 30.0]])
	margot = hire("people/blazer", 4, "Margot Vale", [[Vector3(-38.6, G, -40.6), 3.5, 40.0]])
	rex = hire("people/rex", 0, "Rex Valentine", [[Vector3(-15.2, G, -10.9), 0.2, 40.0], [Vector3(-20.6, G, -17.2), 2.6, 14.0]])
	hire("people/suit", 5, "Lindqvist", [[Vector3(-23.6, G, -33.8), PI, 22.0], [Vector3(-14.6, G, -37.6), 2.4, 10.0]])
	hire("people/suit", 6, "Osei", [[Vector3(-11.4, G, -46.0), -PI / 2.0, 12.0], [Vector3(-13.2, G, -33.8), PI, 14.0]])
	hire("people/blazer", 5, "Dr. Marsh", [[Vector3(-20.6, G, -53.2), PI, 16.0], [Vector3(-11.6, G, -49.4), 0.4, 9.0]])
	game.put(["token", "Golden Moon", 520, 1.4, Vector3(-37.4, 1.58, -52.4), 0.0])
	game.put(["records", "Lost Picture", 380, 1.2, Vector3(-11.6, 0.2, -29.6), 0.4])


func allowed(look: String, at: Vector3) -> bool:
	return filming or super(look, at)


func _physics_process(dt: float) -> void:
	rest(dt)
	var where := room(game.player.global_position)
	Sound.quiet = 1.0 if where in ["Stage 9", "The Archive"] else 0.0
	if Westbrook.screens and where in ["Stage 9", "The Archive"]:
		Westbrook.screens.set_shader_parameter("seen", seen)
