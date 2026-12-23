class_name City
## Where the night is happening. Whatever differs between one city and the next is written down here; everything else asks.

static var now: String = OS.get_environment("CITY") if OS.has_environment("CITY") else "westbrook"
static var landed := false         # the plane is on the ground: skip the title
static var bags := {}              # what he had on him when he got on it

const ALL := {
	"westbrook": {
		"name": "Westbrook", "scene": "res://world/westbrook.tscn", "home": Vector3(19.2, 0.2, 13.4), "deck": [["people/guy", Game.GUYS], ["people/lady", Game.LADIES]], "crew": [[Vector3(19.4, 0.2, 11.6), Vector3(10.8, 0.2, 14.2), Vector3(12.4, 0.2, 22.5), Vector3(16.6, 0.2, 21.4)], [0.2, 1.1, 2.7, 2.9], [Avatar.STAND, Avatar.STAND, Avatar.TALK, Avatar.GROOVE]], "calm": "night", "party": "party",
		"drop": Vector3(23.3, 0.58, 16.6), "kerb": Vector3(22.6, 0.1, 6.2), "airport": Vector3(29.6, 0.3, 7.6),
		"cross": [Vector3(-79, 0, -65), Vector3(0, 0, -65), Vector3(79, 0, -65), Vector3(-79, 0, 0), Vector3(0, 0, 0), Vector3(79, 0, 0), Vector3(-79, 0, 65), Vector3(0, 0, 65), Vector3(79, 0, 65)],
		"parked": Traffic.PARKED, "spots": Person.SPOTS, "loot": Game.LOOT, "stickers": Side.STICKERS, "gates": Side.GATES, "start": Side.START, "lap": 52.0,
		"sea": [Vector4(28, 245, 900, 330)], "low": -1.5, "steam": [Vector3(2.2, 0.0, -1.6), Vector3(-16, 0, 2.2), Vector3(24, 0, -2.4), Vector3(-40, 0, -1.5), Vector3(0.6, 0, -24), Vector3(79, 0, 20), Vector3(-79, 0, -30)],
		"walk": AABB(Vector3(-88, -1, -75), Vector3(241, 20.5, 199)), "eye": Vector3(-20, 3.0, 0.5), "map": Rect2(-92, -76, 248, 206), "base": Rect2(8, 9, 20, 16),
		"names": [[Vector3(18, 0, 17), "Dre's"], [Vector3(123, 0, 0), "Lantern House"], [Vector3(0, 0, 104), "Pier"], [Vector3(-80, 0, -11), "Cinema"]]},
	"miami": {
		"name": "Miami", "scene": "res://world/miami.tscn", "home": Vector3(20.0, 0.2, 25.6), "deck": [["people/shore", ["Santi", "Brody", "Curtis", "Javi", "Chad", "Mr. Ortega", "Tito", "Lars", "Beto"]], ["people/sun", ["Marisol", "Bianca", "Skye", "Roxy", "Lucia", "Daphne", "Imelda", "Saoirse", "Noor"]]], "crew": [[Vector3(22.5, 0.15, 26.9), Vector3(31.4, 0.15, 24.0), Vector3(14.2, 0.15, 27.4)], [0.0, 2.2, 0.4], [Avatar.CUP, Avatar.STAND, Avatar.TALK]], "calm": "coast", "party": "gala",
		"drop": Vector3(30.4, 0.58, 25.0), "kerb": Vector3(8.0, 0.1, 42.4), "airport": Vector3(7.2, 0.3, 36.0),
		"cross": [Vector3(-60, 0, -65), Vector3(0, 0, -65), Vector3(60, 0, -65), Vector3(-60, 0, 0), Vector3(0, 0, 0), Vector3(60, 0, 0), Vector3(-60, 0, 65), Vector3(0, 0, 65), Vector3(60, 0, 65)],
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
		"start": Vector3(12, 0, 67.2), "lap": 47.0, "sea": [Vector4(560, 0, 890, 900), Vector4(-286, 0, 420, 900)], "low": -0.42, "steam": [],
		"walk": AABB(Vector3(-106, -2, -91), Vector3(227, 9, 182)), "eye": Vector3(60, 2.6, 6), "map": Rect2(-112, -92, 234, 184), "base": Rect2(9, 9, 26, 47),
		"names": [[Vector3(22, 0, 34), "Seahorse Motel"], [Vector3(42, 0, 16), "Flamingo"], [Vector3(-30, 0, -32), "Art Walk"], [Vector3(-30, 0, 32), "Banyan Park"], [Vector3(-90, 0, -6), "The Mirage"], [Vector3(98, 0, 4), "Beach"]]}}


static func at(what: String) -> Variant:
	return ALL[now][what]


## Its own light, pictures and ways.
static func file(named: String) -> String:
	return "res://assets/%s/%s" % [now, named]


static func go(to: String) -> void:
	now = to
	StreetLight.spots = JSON.parse_string(FileAccess.get_file_as_string(file("lights.json")))
	StreetLight._grid.clear()
	Hud.plan = JSON.parse_string(FileAccess.get_file_as_string(file("map.json")))
