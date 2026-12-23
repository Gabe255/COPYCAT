extends RefCounted
## Original portable world-state model. Presentation, navigation and saving are host responsibilities.
signal hour_changed(hour: int)
signal weather_changed(weather: String)
signal invitation_added(invitation: Dictionary)
signal vehicle_changed(id: String)

const DAY_MINUTES := 1440
const WEATHER := ["clear", "cloudy", "rain"]
const CREW := {
	"jade": [[0, "home"], [9, "garage"], [15, "scenic_drive"], [20, "garage"]],
	"kai": [[0, "home"], [10, "workshop"], [17, "arcade"], [21, "garage"]],
	"dre": [[0, "home"], [8, "garage"], [18, "garage_hangout"], [23, "home"]],
	"lex": [[0, "home"], [11, "photo_walk"], [16, "basketball"], [20, "garage"]],
	"elena": [[0, "home"], [9, "office"], [18, "cafe"], [22, "home"]]
}
const INVITES := {
	"jade": ["scenic_drive", "Drive out to the waterfront?"],
	"kai": ["arcade", "Rematch. This time you're losing."],
	"dre": ["garage_hangout", "Garage is open. Come hang."],
	"lex": ["photo_walk", "Sunset photos? Bring your camera."],
	"family": ["family_dinner", "Dinner at home tonight?"]
}

var absolute_minute: int = 18 * 60
var weather: String = "clear"
var contacts: Dictionary = {}
var vehicles: Dictionary = {}
var inbox: Array[Dictionary] = []
var invitation_days: Dictionary = {}
var story_flags: Dictionary = {}
var _fraction: float = 0.0

func day() -> int:
	return floori(float(absolute_minute) / DAY_MINUTES)

func hour() -> int:
	return floori(float(absolute_minute % DAY_MINUTES) / 60.0)

func advance(seconds: float, minutes_per_second: float = 1.0) -> void:
	if not is_finite(seconds) or not is_finite(minutes_per_second) or seconds < 0.0 or minutes_per_second < 0.0:
		return
	_fraction += minf(seconds * minutes_per_second, float(DAY_MINUTES * 7))
	var minutes: int = floori(_fraction)
	_fraction -= minutes
	var old_hour: int = floori(float(absolute_minute) / 60.0)
	absolute_minute += minutes
	var new_hour: int = floori(float(absolute_minute) / 60.0)
	for tick in range(old_hour + 1, new_hour + 1):
		hour_changed.emit(tick % 24)

func set_weather(value: String) -> bool:
	if not WEATHER.has(value):
		return false
	if weather != value:
		weather = value
		weather_changed.emit(weather)
	return true

func business_open(opens: int, closes: int) -> bool:
	if opens < 0 or opens > 23 or closes < 0 or closes > 23:
		return false
	if opens == closes:
		return true
	var h := hour()
	return (h >= opens and h < closes) if opens < closes else (h >= opens or h < closes)

func crew_activity(id: String) -> String:
	if not CREW.has(id):
		return ""
	if id == "elena" and not story_flags.get("elena_joined", false):
		return "unavailable"
	var entries: Array = CREW[id]
	var activity: String = entries[0][1]
	for entry: Array in entries:
		if hour() >= int(entry[0]):
			activity = str(entry[1])
	return activity

func remember_contact(id: String, topic: String) -> void:
	if id.is_empty() or topic.is_empty():
		return
	var contact: Dictionary = contacts.get(id, {"visits": 0, "last_topic": ""})
	contact["visits"] = int(contact.get("visits", 0)) + 1
	contact["last_topic"] = topic
	contact["last_seen"] = absolute_minute
	contacts[id] = contact

func invite(id: String) -> bool:
	if not INVITES.has(id) or invitation_days.get(id, -1) == day() or inbox.size() >= 50:
		return false
	var info: Array = INVITES[id]
	var item: Dictionary = {"id": "%s-%d" % [id, day()], "sender": id, "activity": info[0], "text": info[1], "status": "pending"}
	invitation_days[id] = day()
	inbox.append(item)
	invitation_added.emit(item.duplicate(true))
	return true

func reply(id: String, accept: bool) -> bool:
	for item: Dictionary in inbox:
		if item.get("id") == id and item.get("status") == "pending":
			item["status"] = "accepted" if accept else "declined"
			return true
	return false

func register_vehicle(id: String, model: String, garage: String) -> bool:
	if id.is_empty() or model.is_empty() or garage.is_empty() or vehicles.has(id):
		return false
	vehicles[id] = {"model": model, "garage": garage, "paint": "default", "wheels": "stock", "interior": "stock", "radio": "default"}
	vehicle_changed.emit(id)
	return true

func customize_vehicle(id: String, part: String, choice: String) -> bool:
	if not vehicles.has(id) or not ["paint", "wheels", "interior", "radio"].has(part) or choice.is_empty():
		return false
	vehicles[id][part] = choice
	vehicle_changed.emit(id)
	return true

func snapshot() -> Dictionary:
	return {"version": 1, "minute": absolute_minute, "fraction": _fraction, "weather": weather, "contacts": contacts.duplicate(true), "vehicles": vehicles.duplicate(true), "inbox": inbox.duplicate(true), "invitation_days": invitation_days.duplicate(true), "story_flags": story_flags.duplicate(true)}

func restore(data: Dictionary) -> bool:
	if int(data.get("version", 0)) != 1:
		return false
	for key: String in ["contacts", "vehicles", "invitation_days", "story_flags"]:
		if not data.get(key) is Dictionary:
			return false
	if not data.get("inbox") is Array:
		return false
	var restored_inbox: Array[Dictionary] = []
	for item: Variant in data["inbox"]:
		if not item is Dictionary:
			return false
		restored_inbox.append(item.duplicate(true))
	for key: Variant in data["contacts"]:
		if not data["contacts"][key] is Dictionary:
			return false
	for key: Variant in data["vehicles"]:
		if not data["vehicles"][key] is Dictionary:
			return false
	var next_weather: String = str(data.get("weather", "clear"))
	if not WEATHER.has(next_weather):
		return false
	absolute_minute = maxi(0, int(data.get("minute", 1080)))
	_fraction = clampf(float(data.get("fraction", 0.0)), 0.0, 0.999999)
	weather = next_weather
	contacts = data["contacts"].duplicate(true)
	vehicles = data["vehicles"].duplicate(true)
	inbox = restored_inbox
	invitation_days = data["invitation_days"].duplicate(true)
	story_flags = data["story_flags"].duplicate(true)
	return true
