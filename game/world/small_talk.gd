class_name SmallTalk
## Walk up to anybody and say hello. They know the hour, the weather, whose face he has on and whether they have met before,
## and now and then they know something worth knowing.

const HELLO := ["Hey.", "Evening.", "What's good?", "Do I know you?", "You from around here?", "If this is a survey, no.", "Nice shoes.", "Make it quick, my feet hurt."]
const LATE := ["It's %s. Go home, kid.", "%s and I'm still up. What's your excuse?", "Nothing good happens after %s."]
const DAY := ["Too early for this.", "You're blocking my sun.", "Lunch was a mistake.", "I'm supposed to be at work. Don't tell anyone."]
const RAIN := ["Got an umbrella? No? Me neither.", "It only rains when I wash my hair.", "My socks are wet. This is my villain origin story."]
const AGAIN := ["You again? Hi.", "Twice in one night. People will talk.", "Oh, it's you. My favorite stranger.", "We have to stop meeting like this."]
const GOSSIP := ["They say there's a guy who can be ANYBODY. My cousin saw him be a mailman.", "The arcade ate my last quarter. I'm not over it.", "Somebody's been putting star stickers everywhere. I have eleven questions.",
	"I heard Officer Dale is afraid of pigeons.", "My ex lives on that corner. If anyone asks, I was dancing.", "That fancy car on the lift at the garage? Been there since spring.", "I waved at myself last week. Across the street. I waved BACK."]
const COP := ["Move along.", "Seen anything strange? Stranger than you?", "Keep your hands where I can see them. Kidding. Mostly.", "Eleven hours on my feet and nobody brings me a donut.", "If you see a guy who looks like somebody else, call it in."]
const BADGE := ["Evening, officer. I didn't do it.", "Officer! Everything's legal here. Everything.", "Is this about the parking tickets?", "Finally, a cop when you need one. Forgot why, though."]
const PARTNER := ["Quiet night. I hate that word.", "Sarge is looking for you.", "Didn't you just go on break?", "You owe me a coffee, partner."]
const TIPS := {"loot": ["You didn't hear it from me, but nobody's watching that %s.", "See that %s? Been sitting there all night. Just saying."], "star": ["There's one of those star stickers round here. I'll show you on your map.", "Some girl was climbing around with stickers. Over there."]}


static func with(q: Person, game: Game) -> void:
	var t := game.player.thief
	var met: Dictionary = game.life.contacts.get(q.face_name, {})
	var hour := Day.clock(game.life.absolute_minute)
	var line: String = HELLO.pick_random()
	if "officer" in t.look():
		line = (PARTNER if q.cop else BADGE).pick_random()
	elif q.law():
		line = COP.pick_random()
	elif met and met.get("last_topic", "") == t.look() and randf() < 0.5:                 # they remember the face, not the man
		line = AGAIN.pick_random()
	elif randf() < 0.45:
		line = GOSSIP.pick_random()
	elif game.life.weather == "rain":
		line = RAIN.pick_random()
	elif randf() < 0.5:
		line = DAY.pick_random() if game.life.hour() in range(7, 18) else (LATE.pick_random() as String) % hour if LATE.size() else line
	if not q.law() and randf() < 0.30 and _tip(q, game):
		pass
	else:
		q.say(line, 3.4)
	q.listen(game.player.global_position, 4.0)
	game.player.body.chat = 0.8
	game.life.remember_contact(q.face_name, t.look())
	Sound.play("tick", -16.0, 0.8)


## Something nobody has told him yet, put on his map.
static func _tip(q: Person, game: Game) -> bool:
	var at := q.global_position
	var stars: Array = game.side._stars.filter(func(m: Node3D) -> bool: return m.visible)
	if stars and randf() < 0.6:
		stars.sort_custom(func(a: Node3D, b: Node3D) -> bool: return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
		game.hud.tip = stars[0].global_position
		q.say(TIPS.star.pick_random(), 3.8)
	else:
		var some: Array = game.loot.filter(func(l: Dictionary) -> bool: return l.there and l.worth < 1000 and l.node.global_position.distance_to(at) > 12.0)
		if some.is_empty():
			return false
		some.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.node.global_position.distance_squared_to(at) < b.node.global_position.distance_squared_to(at))
		game.hud.tip = some[0].node.global_position
		q.say((TIPS.loot.pick_random() as String) % some[0].name, 3.8)
	game.note("On your map", "gold", "follow the gold line")
	return true
