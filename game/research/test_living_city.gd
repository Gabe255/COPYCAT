extends SceneTree
const CityState = preload("res://research/living_city_state.gd")
var failures: int = 0

func check(condition: bool, label: String) -> void:
	if not condition:
		push_error(label)
		failures += 1

func _initialize() -> void:
	var city = CityState.new()
	check(city.hour() == 18, "Initial hour")
	check(city.business_open(17, 2), "Overnight business opens in evening")
	check(not city.business_open(8, 17), "Daytime business closes")
	check(city.crew_activity("lex") == "basketball", "Lex has independent activity")
	check(city.crew_activity("elena") == "unavailable", "Elena respects story progression")
	city.story_flags["elena_joined"] = true
	check(city.crew_activity("elena") == "cafe", "Elena available after story event")
	check(city.set_weather("rain"), "Supported weather")
	check(not city.set_weather("invalid"), "Reject invalid weather")
	city.remember_contact("neighbor_01", "music")
	city.remember_contact("neighbor_01", "photos")
	check(city.contacts["neighbor_01"]["visits"] == 2, "NPC remembers conversations")
	check(city.invite("jade"), "Create invitation")
	check(not city.invite("jade"), "No duplicate invitations per day")
	check(city.reply("jade-0", true), "Accept invitation")
	check(not city.reply("jade-0", false), "Already answered")
	check(city.register_vehicle("miles_car", "fictional_coupe", "westbrook_garage"), "Own vehicle")
	check(not city.register_vehicle("miles_car", "other", "garage"), "Stable identity")
	check(city.customize_vehicle("miles_car", "paint", "violet"), "Customize vehicle")
	check(not city.customize_vehicle("miles_car", "unknown", "x"), "Reject unknown part")
	city.advance(8.0, 60.0)
	check(city.day() == 1 and city.hour() == 2, "Midnight rollover")
	check(city.invite("jade"), "Invitation available next day")
	var state: Dictionary = city.snapshot()
	var copy = CityState.new()
	check(copy.restore(state), "Restore snapshot")
	check(copy.snapshot() == state, "Round-trip snapshot")
	state["vehicles"]["miles_car"]["paint"] = "orange"
	check(copy.vehicles["miles_car"]["paint"] == "violet", "Snapshot isolation")
	check(not copy.restore({"version": 99}), "Reject unsupported save version")
	check(copy.vehicles["miles_car"]["paint"] == "violet", "Invalid restore leaves state intact")
	print("Living city tests: %d failure(s)" % failures)
	quit(0 if failures == 0 else 1)
