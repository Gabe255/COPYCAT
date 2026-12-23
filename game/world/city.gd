class_name City
## Where the night is happening. Whatever differs between one city and the next is written down here; everything else asks.

static var now: String = OS.get_environment("CITY") if OS.has_environment("CITY") else "westbrook"
static var landed := false         # the plane is on the ground: skip the title
static var bags := {}              # what he had on him when he got on it

const ALL := {
	"westbrook": {
		"name": "Westbrook", "since": -1, "scene": "res://world/westbrook.tscn", "home": Vector3(19.2, 0.2, 13.4), "deck": [["people/guy", Game.GUYS], ["people/lady", Game.LADIES]], "crew": [[Vector3(19.4, 0.2, 11.6), Vector3(10.8, 0.2, 14.2), Vector3(12.4, 0.2, 22.5), Vector3(16.6, 0.2, 21.4)], [0.2, 1.1, 2.7, 2.9], [Avatar.STAND, Avatar.STAND, Avatar.TALK, Avatar.GROOVE]], "calm": "night", "party": "party",
		"drop": Vector3(23.3, 0.58, 16.6), "kerb": Vector3(22.6, 0.1, 6.2), "airport": Vector3(29.6, 0.3, 7.6),
		"cross": [Vector3(-79, 0, -65), Vector3(0, 0, -65), Vector3(79, 0, -65), Vector3(-79, 0, 0), Vector3(0, 0, 0), Vector3(79, 0, 0), Vector3(-79, 0, 65), Vector3(0, 0, 65), Vector3(79, 0, 65)],
		"dens": [[Vector3(124.58, 0.3, -7.39), 4.71, "cart"], [Vector3(124.58, 0.3, 8.95), 4.71, "trunk"], [Vector3(112.73, 0.15, -13.46), 0, "cart"], [Vector3(-87.64, 0.15, -19.98), 4.71, "trunk"], [Vector3(5.34, 0.15, 97.36), 1.57, "cart"], [Vector3(87.64, 0.15, 51.84), 1.57, "trunk"], [Vector3(-36.24, 0.15, -56.36), 0, "cart"]],
		"parked": Traffic.PARKED, "spots": Person.SPOTS, "loot": Game.LOOT, "stickers": Side.STICKERS, "gates": Side.GATES, "start": Side.START, "lap": 52.0,
		"sea": [Vector4(28, 245, 900, 330)], "low": -1.5, "wet": 1.0, "steam": [Vector3(2.2, 0.0, -1.6), Vector3(-16, 0, 2.2), Vector3(24, 0, -2.4), Vector3(-40, 0, -1.5), Vector3(0.6, 0, -24), Vector3(79, 0, 20), Vector3(-79, 0, -30)],
		"walk": AABB(Vector3(-88, -1, -75), Vector3(241, 20.5, 199)), "eye": Vector3(-20, 3.0, 0.5), "map": Rect2(-92, -76, 248, 206), "base": Rect2(8, 9, 20, 16),
		"names": [[Vector3(18, 0, 17), "Dre's"], [Vector3(123, 0, 0), "Lantern House"], [Vector3(0, 0, 104), "Pier"], [Vector3(-80, 0, -11), "Cinema"]]},
	"miami": {
		"name": "Miami", "since": 6, "scene": "res://world/miami.tscn", "home": Vector3(20.0, 0.2, 25.6), "deck": [["people/shore", ["Santi", "Brody", "Curtis", "Javi", "Chad", "Mr. Ortega", "Tito", "Lars", "Beto"]], ["people/sun", ["Marisol", "Bianca", "Skye", "Roxy", "Lucia", "Daphne", "Imelda", "Saoirse", "Noor"]]], "crew": [[Vector3(22.5, 0.15, 26.9), Vector3(31.4, 0.15, 24.0), Vector3(14.2, 0.15, 27.4)], [0.0, 2.2, 0.4], [Avatar.CUP, Avatar.STAND, Avatar.TALK]], "calm": "coast", "party": "gala",
		"drop": Vector3(30.4, 0.58, 25.0), "kerb": Vector3(8.0, 0.1, 42.4), "airport": Vector3(7.2, 0.3, 36.0),
		"cross": [Vector3(-60, 0, -65), Vector3(0, 0, -65), Vector3(60, 0, -65), Vector3(-60, 0, 0), Vector3(0, 0, 0), Vector3(60, 0, 0), Vector3(-60, 0, 65), Vector3(0, 0, 65), Vector3(60, 0, 65)],
		"dens": [[Vector3(-89.93, 1.21, -5.56), 0, "cart"], [Vector3(-32.54, 0.15, -50.01), 4.71, "trunk"], [Vector3(33.74, 0.15, 45.66), 1.57, "cart"], [Vector3(-51.46, 0.15, -30), 1.57, "trunk"], [Vector3(20.25, 0.15, -73.64), 3.14, "cart"], [Vector3(-90.04, 0.15, 38.34), 0, "cart"], [Vector3(-29.59, 0.7, 53.49), 0, "trunk"]],
		"parked": [[56.1, -34.0, -PI / 2, "sports"], [56.1, -46.0, -PI / 2, "sedan"], [56.1, 33.0, -PI / 2, "sedan"], [56.1, 47.0, -PI / 2, "sports"], [63.9, -22.0, PI / 2, "sedan"], [63.9, 28.0, PI / 2, "sports"], [63.9, 50.0, PI / 2, "van"],
			[24.0, 3.9, 0.0, "sedan"], [40.0, 3.9, 0.0, "taxi"], [30.0, -3.9, PI, "sedan"], [-24.0, 3.9, 0.0, "van"], [-40.0, -3.9, PI, "sports"], [-56.1, 24.0, -PI / 2, "sedan"], [-63.9, -30.0, PI / 2, "sedan"], [3.9, -30.0, PI / 2, "sedan"], [-3.9, 40.0, -PI / 2, "taxi"], [19.0, 45.6, PI / 2, "sedan", 0.15]],
		"spots": [Vector2(14, -7), Vector2(26, -7), Vector2(40, -7), Vector2(14, 7), Vector2(27, 7), Vector2(41, 7), Vector2(-14, -7), Vector2(-24, -7), Vector2(-40, -7), Vector2(-14, 7), Vector2(-28, 7), Vector2(-44, 7), Vector2(7, -16), Vector2(7, -30), Vector2(7, -44), Vector2(7, 14), Vector2(7, 52), Vector2(-7, -18), Vector2(-7, -34), Vector2(-7, -48), Vector2(-7, 18), Vector2(-7, 34), Vector2(-7, 50),
			Vector2(53, -14), Vector2(53.4, -31), Vector2(53, -47), Vector2(53, 14), Vector2(53.4, 29), Vector2(53, 46), Vector2(67.8, -58), Vector2(67.8, -40), Vector2(67.8, -20), Vector2(67.8, 0), Vector2(67.8, 20), Vector2(67.8, 40), Vector2(67.8, 58), Vector2(80, -70), Vector2(80, -48), Vector2(80, -30), Vector2(80, -8), Vector2(80, 14), Vector2(80, 34), Vector2(80, 54), Vector2(80, 72),
			Vector2(90, -40), Vector2(94, -6), Vector2(90, 18), Vector2(100, -64), Vector2(95, 47), Vector2(105, 8), Vector2(88, 64), Vector2(16, -58), Vector2(34, -58), Vector2(-16, -58), Vector2(-42, -58), Vector2(18, 58), Vector2(38, 58), Vector2(-18, 58), Vector2(-40, 58), Vector2(-52, -72), Vector2(-20, -72), Vector2(12, -72), Vector2(44, -72), Vector2(-50, 72), Vector2(-14, 72), Vector2(20, 72), Vector2(50, 72),
			Vector2(-53, -20), Vector2(-53, -44), Vector2(-53, 20), Vector2(-53, 44), Vector2(-67, -52), Vector2(-67, -24), Vector2(-67, 24), Vector2(-67, 52), Vector2(-72.4, -58), Vector2(-72.4, -34), Vector2(-72.4, -12), Vector2(-72.4, 12), Vector2(-72.4, 34), Vector2(-72.4, 58), Vector2(-30, -16), Vector2(-30, -31), Vector2(-30, -46), Vector2(-30, 16), Vector2(-30, 24), Vector2(-45, 32.5), Vector2(-16, 32.5), Vector2(-30, 45), Vector2(28, -30), Vector2(-90, -37.5), Vector2(-90, 50)],
		"loot": [["tips", "Tiki Tip Jar", 60, 0.6, Vector3(91.6, 0.12, -27.4), PI, Vector3(93.2, 0.12, -27.4)], ["boombox", "Beach Boombox", 120, 1.0, Vector3(93.6, 0.1, -9.4), PI, Vector3(95.6, 0.1, -9.8)], ["records", "First Pressing", 160, 1.0, Vector3(8.1, 0.15, -42.0), PI / 2, Vector3(8.0, 0.15, -39.8)],
			["chain", "Shell Necklace", 180, 1.0, Vector3(30.0, 0.15, -8.1), PI, Vector3(32.2, 0.15, -8.1)], ["token", "High Score Token", 240, 1.6, Vector3(-32.1, 0.15, -29.0), -PI / 2, Vector3(-32.1, 0.15, -26.6)], ["shoes", "Gold Slides", 200, 1.2, Vector3(-14.0, 0.15, -56.9), 0.0, Vector3(-16.2, 0.15, -56.9)]],
		"stickers": [Vector3(102.0, 2.75, -30.6), Vector3(28.9, 1.2, 41.6), Vector3(38.4, 1.3, -25.4), Vector3(22.0, 1.3, -43.2), Vector3(-32.4, 1.3, -55.4), Vector3(-30.0, 1.9, 52.2), Vector3(79.6, 1.2, -86.0), Vector3(-101.8, 1.2, -50.0), Vector3(-101.8, 1.2, 37.5), Vector3(-30.0, 1.5, 28.6), Vector3(84.2, 1.4, -9.0), Vector3(99.4, 2.75, 78.6)],
		"gates": [Vector3(46, 0, 67.2), Vector3(62.2, 0, 44), Vector3(62.2, 0, 0), Vector3(62.2, 0, -46), Vector3(40, 0, -67.2), Vector3(0, 0, -67.2), Vector3(-42, 0, -67.2), Vector3(-62.2, 0, -46), Vector3(-62.2, 0, 0), Vector3(-62.2, 0, 46), Vector3(-42, 0, 67.2), Vector3(12, 0, 67.2)],
		"start": Vector3(12, 0, 67.2), "lap": 47.0, "sea": [Vector4(560, 0, 890, 900), Vector4(-286, 0, 420, 900)], "low": -0.42, "wet": 1.0, "steam": [],
		"walk": AABB(Vector3(-106, -2, -91), Vector3(227, 9, 182)), "eye": Vector3(60, 2.6, 6), "map": Rect2(-112, -92, 234, 184), "base": Rect2(9, 9, 26, 47),
		"names": [[Vector3(22, 0, 34), "Seahorse Motel"], [Vector3(42, 0, 16), "Flamingo"], [Vector3(-30, 0, -32), "Art Walk"], [Vector3(-30, 0, 32), "Banyan Park"], [Vector3(-90, 0, -6), "The Mirage"], [Vector3(98, 0, 4), "Beach"]]},
	"losangeles": {
		"name": "Los Angeles", "since": 9, "scene": "res://world/losangeles.tscn", "home": Vector3(31.0, 0.25, -22.4), "deck": [["people/shore", ["Dashiell", "Knox", "Ollie", "Ray", "Desmond", "Mr. Alvarado", "Finn", "Boone", "Tycho"]], ["people/sun", ["Clementine", "Paloma", "Juno", "Delphine", "Mercy", "Harper", "Yesenia", "Opal", "Sloane"]]], "crew": [[Vector3(27.4, 0.25, -19.4), Vector3(34.6, 0.25, -23.4), Vector3(23.0, 0.25, -23.0), Vector3(36.0, 0.25, -21.2)], [PI, 0.6, 1.4, -1.2], [Avatar.STAND, Avatar.CUP, Avatar.TALK, Avatar.GROOVE]], "calm": "sunset", "party": "sunset",
		"drop": Vector3(33.0, 1.32, -25.0), "kerb": Vector3(13.4, 0.15, -16.4), "airport": Vector3(23.0, 0.3, -6.8),
		"cross": [Vector3(-60, 0, -65), Vector3(0, 0, -65), Vector3(60, 0, -65), Vector3(-60, 0, 0), Vector3(0, 0, 0), Vector3(60, 0, 0), Vector3(-60, 0, 65), Vector3(0, 0, 65), Vector3(60, 0, 65)],
		"dens": [[Vector3(-18.86, 0.16, -54.49), 3.14, "trunk"], [Vector3(-48.31, 0.27, -46.26), 4.71, "trunk"], [Vector3(-13.5, 0.16, -35.51), 0, "trunk"], [Vector3(-41.19, 0.55, -26.14), 3.14, "cart"], [Vector3(-12.01, 0.15, -15.21), 0, "trunk"], [Vector3(28.46, 0.15, 15.98), 4.71, "cart"], [Vector3(-35.94, 0.41, 30.19), 0, "cart"], [Vector3(51.46, 0.15, 48.03), 4.71, "trunk"], [Vector3(10.54, 0.15, 30), 1.57, "cart"]],
		"parked": [[23.0, -3.9, PI, "taxi"], [16.0, 3.9, 0.0, "sports"], [34.0, 3.9, 0.0, "sedan"], [-20.0, 3.9, 0.0, "van"], [-42.0, -3.9, PI, "sports"], [56.1, -30.0, -PI / 2, "sedan"], [56.1, 40.0, -PI / 2, "van"], [63.9, 20.0, PI / 2, "sports"], [63.9, -44.0, PI / 2, "sedan"], [-3.9, -34.0, -PI / 2, "sedan"], [3.9, 46.0, PI / 2, "taxi"], [-56.1, -40.0, -PI / 2, "sedan"], [-63.9, 34.0, PI / 2, "van"],
			[16.4, -36.4, PI / 2, "sedan", 0.16], [27.6, -36.4, PI / 2, "sports", 0.16], [38.8, -36.4, PI / 2, "van", 0.16], [22.0, -42.6, PI / 2, "sedan", 0.16], [33.2, -42.6, PI / 2, "taxi", 0.16], [44.4, -42.6, PI / 2, "sedan", 0.16], [32.6, 31.4, PI / 2, "sedan", 0.16], [41.9, 31.4, -PI / 2, "sports", 0.16], [-20.7, 40.4, PI / 2, "sedan", 0.16]],
		"spots": [Vector2(14, 7.4), Vector2(24, 7.4), Vector2(36, 7.4), Vector2(48, 7.4), Vector2(-14, 7.4), Vector2(-26, 7.4), Vector2(-40, 7.4), Vector2(-50, 7.4), Vector2(16, -7), Vector2(40, -7), Vector2(-14, -7), Vector2(-22, -7), Vector2(-38, -7), Vector2(-48, -7), Vector2(7, -16), Vector2(7, -34), Vector2(7, -50), Vector2(-7, -18), Vector2(-7, -34), Vector2(-7, -50), Vector2(7, 16), Vector2(7, 38), Vector2(7, 52), Vector2(-7, 18), Vector2(-7, 38), Vector2(-7, 52),
			Vector2(53, -14), Vector2(53, -34), Vector2(53, -50), Vector2(53, 18), Vector2(53, 38), Vector2(53, 54), Vector2(67.4, -56), Vector2(67.4, -30), Vector2(67.4, -8), Vector2(67.4, 14), Vector2(67.4, 36), Vector2(67.4, 58), Vector2(-53, -14), Vector2(-53, -34), Vector2(-53, -50), Vector2(-53, 14), Vector2(-53, 34), Vector2(-53, 50), Vector2(-67.4, -54), Vector2(-67.4, -24), Vector2(-67.4, 0), Vector2(-67.4, 24), Vector2(-67.4, 54),
			Vector2(14, -58), Vector2(32, -58), Vector2(46, -58), Vector2(-16, -58), Vector2(-34, -58), Vector2(-48, -58), Vector2(14, 58), Vector2(32, 58), Vector2(46, 58), Vector2(-16, 58), Vector2(-34, 58), Vector2(-48, 58), Vector2(-52, -72), Vector2(-20, -72), Vector2(12, -72), Vector2(44, -72), Vector2(-50, 72), Vector2(-14, 72), Vector2(20, 72), Vector2(50, 72),
			Vector2(12, 11.6), Vector2(26, 11.6), Vector2(14, 37.0), Vector2(20, 37.6), Vector2(46, 38), Vector2(-36, 42), Vector2(-29, 30), Vector2(-29, 48), Vector2(-18, 17), Vector2(-18, 28), Vector2(-13, 24), Vector2(-20, 36), Vector2(12, -30), Vector2(47, -30), Vector2(26, -31), Vector2(91, 0), Vector2(88, 4)],
		"loot": [["token", "Golden Pineapple", 420, 1.4, Vector3(-36.6, 1.65, 30.9), 0.0, Vector3(-36.6, 0.4, 29.4)], ["records", "Master Tape", 180, 1.0, Vector3(43.0, 0.15, 58.1), 0.0, Vector3(45.0, 0.15, 58.2)], ["chain", "Prop Diamonds", 90, 0.8, Vector3(-20.4, 0.15, -17.4), 0.0, Vector3(-20.4, 0.15, -16.2)],
			["boombox", "Court Boombox", 130, 1.0, Vector3(-14.0, 0.6, 11.4), PI, Vector3(-14.0, 0.15, 10.2)], ["tips", "Taco Tip Jar", 70, 0.6, Vector3(16.0, 0.92, 36.4), 0.0, Vector3(16.0, 0.15, 35.2)], ["shoes", "Stunt Boots", 220, 1.2, Vector3(-24.0, 0.15, -12.2), 0.0, Vector3(-25.6, 0.15, -12.2)]],
		"stickers": [Vector3(90.2, 7.6, 7.9), Vector3(-88.0, -2.6, -14.0), Vector3(-83.6, -2.6, 4.2), Vector3(30.0, 1.4, -54.6), Vector3(12.0, 1.4, 33.8), Vector3(-18.0, 1.4, 33.0), Vector3(-36.0, 1.5, 43.2), Vector3(-30.0, 1.5, -49.6), Vector3(38.8, 1.4, 27.0), Vector3(-42.6, 1.3, -30.4), Vector3(50.4, 1.4, -20.0), Vector3(-97.4, -3.0, 58.0)],
		"gates": [Vector3(46, 0, 67.2), Vector3(62.2, 0, 44), Vector3(62.2, 0, 0), Vector3(62.2, 0, -46), Vector3(40, 0, -67.2), Vector3(0, 0, -67.2), Vector3(-42, 0, -67.2), Vector3(-62.2, 0, -46), Vector3(-62.2, 0, 0), Vector3(-62.2, 0, 46), Vector3(-42, 0, 67.2), Vector3(12, 0, 67.2)],
		"start": Vector3(12, 0, 67.2), "lap": 47.0, "sea": [Vector4(-89, 0, 4.0, 184)], "low": -4.12, "wet": 0.10, "steam": [],
		"walk": AABB(Vector3(-107, -6, -90), Vector3(211, 24, 180)), "eye": Vector3(60, 2.6, 6), "map": Rect2(-112, -92, 220, 184), "base": Rect2(21, -27, 18, 10),
		"names": [[Vector3(30, 0, -36), "Moonbeam Drive-In"], [Vector3(-30, 0, -34), "Halfmoon Pictures"], [Vector3(18, 0, 22), "The Palisade"], [Vector3(-41, 0, 24), "Rex's Place"], [Vector3(-89, 0, 40), "The River"], [Vector3(88, 0, 0), "Lookout"]]}}
static func at(what: String) -> Variant:
	return ALL[now][what]


## Its own light, pictures and ways.
static func file(named: String) -> String:
	return "res://assets/%s/%s" % [now, named]


static func go(to: String) -> void:
	now = to
	StreetLight.spots = JSON.parse_string(FileAccess.get_file_as_string(file("lights.json")))
	StreetLight._grid.clear()
	var box: Rect2 = at("map")
	RenderingServer.global_shader_parameter_set("probes", load(file("probes.png")))
	RenderingServer.global_shader_parameter_set("probe_box", Vector4(box.position.x, box.position.y, box.size.x, box.size.y))
	Hud.plan = JSON.parse_string(FileAccess.get_file_as_string(file("map.json")))
