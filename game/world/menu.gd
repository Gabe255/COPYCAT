class_name Menu extends Control
## Title, pause, settings, Dre's shop and the big map. One list of rows, worked by keys, a controller or a finger.

const HEAD := {"pause": "Paused", "settings": "Settings", "shop": "Dre's back room", "guns": "The good drawer", "ammo": "Boxes of trouble", "toys": "Dre's toys", "sure": "Start over?", "wall": "The wall", "phone": "Phone", "car": "Your car", "keys": "Buttons", "diagnostics": "Diagnostics", "report": "Review report"}
const SHOP := ["shop", "guns", "ammo", "car", "toys"]
const PUFF := 60
const GEAR := [["vest", "Padded Vest", 500, "Hurts about half as much. Still hurts."], ["hands", "Quick Hands", 450, "Gloves. Everything lifts a lot faster."],
	["soles", "Soft Soles", 400, "Sneak right behind them. I tested it on Kai."], ["long", "Long Shift", 800, "Hold somebody's face nearly twice as long."],
	["pulse", "Pulse Sneakers", 600, "Faster on the ground. Higher off it."], ["lens", "Echo Lens", 700, "Sneak, and see everybody through the walls."]]

var game: Game
var page := ""
var _holding := 0.0                # how long he has leaned on something he cannot take back
var _down := false
var _said := ""
var _cursor := Vector2.INF         # on the big map, for a stick
var _pan := Vector2.ZERO           # how far that map has been pushed from him, in metres
var _grab := Vector2.INF           # where the finger that may be pushing it came down
var rows: Array[Dictionary] = []   # {text, side, act, step, off, note}
var at := 0
var _came := ""                    # the page behind this one
var _t := 0.0
var _boxes: Array[Rect2] = []
var _first_row := 0
var _visible_rows := 1
var _prev_rows := Rect2()
var _next_rows := Rect2()
var _pushed := Vector2i.ZERO       # which way the stick is held, and when it counts again
var _push_in := 0.0
var _ready_at := 0
var _tint := 0                     # the colour on the brush
var _asking := ""                  # the action waiting for a new button
var _board: Texture2D = load("res://assets/ui/wall.png")


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	game.player.touch.menu_requested.connect(_touch_menu)


func _touch_menu(requested: String) -> void:
	if page != "" or game.title or game.out_of_play() or get_tree().paused:
		return
	if requested in ["pause", "map", "phone"]:
		open(requested)


func open(to: String, back := "") -> void:
	page = to
	_came = back
	at = 0
	_first_row = 0
	_holding = 0.0
	_down = false
	_boxes.clear()
	_prev_rows = Rect2()
	_next_rows = Rect2()
	_t = 0.0
	_ready_at = Time.get_ticks_msec() + 120
	_list()
	if to != "title" and not game.title:
		get_tree().paused = true
		game.player.touch.drop()
	if to == "shop":
		game.talk("shop", true)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Sound.play("tick", -12.0)


func close() -> void:
	page = ""
	_down = false
	_holding = 0.0
	await get_tree().create_timer(0.09, true, false, true).timeout                  # the press that closed it is not also a jump
	get_tree().paused = false


func _back() -> void:
	if _came:
		open(_came)
	elif page != "title":
		close()


func _row(text: String, act := Callable(), side := "", step := Callable(), note := "", off := false) -> void:
	rows.append({"text": text, "side": side, "act": act, "step": step, "off": off, "note": note})


## The last one has to be held down: nobody does that by accident.
func _careful() -> void:
	rows[-1].hold = true


func _list() -> void:
	rows.clear()
	match page:
		"title":
			if Save.exists():
				_row("Continue", func() -> void: _play(false))
				_row("New game", func() -> void: open("sure", "title"))
			else:
				_row("Play", func() -> void: _play(true))
			_row("Settings", func() -> void: open("settings", "title"))
		"sure":
			_row("No, go back", _back)
			_row("Yes, a new night", func() -> void: _play(true), "", Callable(), "Hold it. The old one is gone for good.")
			_careful()
		"pause":
			_row("Resume", close)
			_row("Phone", func() -> void: open("phone", "pause"), "%d new" % game.life.inbox.filter(_new).size() if game.life.inbox.any(_new) else "")
			_row("Map", func() -> void: open("map", "pause"))
			_row("Settings", func() -> void: open("settings", "pause"))
			_row("Diagnostics", func() -> void: open("diagnostics", "pause"))
			_row("Report a problem", func() -> void: open("report", "pause"), "", Callable(), "Review a report before opening GitHub.")
			_row("Back to last save", restore, "", Callable(), "Hold it. Goes back to the last time the game saved. Your save is not changed." if Save.exists() else "Nothing saved yet.", not Save.exists())
			_careful()
			_row("Save and quit", _quit)
			_careful()
		"diagnostics":
			_row("Frame rate", Callable(), "%d FPS" % Engine.get_frames_per_second(), Callable(), "Local snapshot. Nothing is uploaded.", true)
			_row("Input mode", Callable(), "Touch" if game.player.touch.active else "Controller" if game.player.touch.pad else "Keyboard", Callable(), "", true)
			_row("Reset touch input", func() -> void: game.player.touch.drop(); _list(), "", Callable(), "Clears stuck fingers and buttons.")
			_row("Detected glitches", Callable(), str(game.player.touch.diagnostic_events.values().reduce(func(total: int, n: int) -> int: return total + n, 0)), Callable(), game.player.touch.diagnostic_summary(), true)
			_row("Browser diagnostics", Callable(), "", Callable(), _browser_diagnostics(), true)
			_row("Review bug report", func() -> void: open("report", "diagnostics"))
			_row("Refresh diagnostics", _list)
			_row("Back", _back)
		"report":
			_row("Report preview", Callable(), "", Callable(), game.player.touch.diagnostic_summary(), true)
			_row("Browser preview", Callable(), "", Callable(), _browser_diagnostics(), true)
			_row("Open report with diagnostics", _report_problem.bind(true), "", Callable(), "Shares these counts in a public GitHub issue draft. Review it before submitting.")
			_row("Open blank report", _report_problem.bind(false), "", Callable(), "No diagnostic counts included.")
			_row("Back", _back)
		"settings":
			for s: Array in [["look", "Look speed"], ["flip", "Flip up and down"], ["follow", "Camera follows you"], ["shake", "Camera shake"], ["shine", "Mirror reflections"], ["smooth", "Keep it smooth"], ["music", "Music"], ["voice", "Voices"], ["sound", "Sounds"], ["subs", "Subtitles"], ["names", "Names on subtitles"], ["text", "Subtitle size"]]:
				var v: Variant = Save.prefs[s[0]]
				_row(s[1], func() -> void: _turn(0, s[0]), ("On" if v else "Off") if v is bool else "%d%%" % roundi(v * 100.0), _turn.bind(s[0]), {"follow": "On a touch screen the camera swings round behind you while you run.", "shine": "Turn this off if the game runs slowly.", "smooth": "Softens the picture a little when your device falls behind."}.get(s[0], ""))
			_row("Buttons", func() -> void: open("keys", "settings"))
			_row("Back", _back)
		"keys":
			var pad := not Input.get_connected_joypads().is_empty()
			for group: Dictionary in Player.MOVABLE:
				for a: String in group:
					_row(group[a], func() -> void: _asking = a; _list(), "press one..." if _asking == a else Player.called(a, pad), Callable(), "Choose a row, then press the button you want for it.")
			_row("Put them all back", _as_new)
			_careful()
			_row("Back", _back)
		"phone":
			for m in game.life.inbox.filter(_new):
				_row(game.friends.who[m.sender].face_name + " texted", func() -> void: game.friends.accept(m); close(), "Say yes", Callable(), m.text)
			for id: String in game.friends.who:
				var here: bool = game.friends.who[id].visible
				_row(game.friends.who[id].face_name, func() -> void: game.friends.find(id); close(), game.friends.whereabouts(id), Callable(), "Put them on your map." if here else "Phone's off.", not here)
			_row("Dance", func() -> void: close(); game.player.dance(), "Right here", Callable(), "People tip if you are any good. You are any good.")
			if game.gigs.on:
				_row("This job", func() -> void: game.gigs.drop(); close(), "Drop it", Callable(), "Hold it. They'll find somebody else. They always do.")
				_careful()
			else:
				for i in game.gigs.givers.size():
					if game.gigs.open(i):
						_row("Work: " + Gigs.NAMES[game.gigs.kind(i)], func() -> void: game.hud.tip = game.gigs.givers[i].global_position + Vector3(0, 0.2, 0); close(), game.gigs.givers[i].face_name, Callable(), "Puts them on your map.")
			if game.story.rest > 0.0 and not game.story.on:
				_row("Ready for the next one", func() -> void: game.story.breathe(999.0); close(), "Tell them", Callable(), "The crew has a job. It can wait, or not.")
			var g := game.garage
			if g.mine():
				_row("My car", func() -> void: g.bring(); close(), "$%d" % g.fee() if g.fee() else "Bring it", Callable(), "Dre will have to tow it. And fix it. Again." if g.fee() == Garage.TOW else "Somebody leaves it at the nearest kerb.", game.money < g.fee() or game.player.car == g.car and g.car != null or game.story.on)
			_row("Back", _back)
		"car":
			var g := game.garage
			var c := g.outside()
			if c:
				_row("Keep the %s" % Car.KINDS[c.kind].name, func() -> void: g.keep(c); Sound.play("cash", -8.0); _list(), "$%d" % g.price(c), Callable(), "The one outside. New papers, new plates. Nobody will come looking for it.", game.money < g.price(c))
			elif g.mine().is_empty():
				_row("Nothing outside", Callable(), "", Callable(), "Park something you like in front of the garage first.", true)
			if g.mine():
				_row("Paint", func() -> void: g.paint(_tint); Sound.play("take"); _list(), Garage.TINTS[_tint], func(by: int) -> void: _tint = posmod(_tint + by, Garage.TINTS.size()); _list(),
					"On the house." if game.friends.met("dre") else "$%d a coat." % Garage.COAT, game.money < Garage.COAT and not game.friends.met("dre"))
			_row("Back", _back)
		"wall":
			var h := game.heist
			_row("Plan", _next.bind(1, "way"), Heist.WAYS[h.way][0], _next.bind("way"), Heist.WAYS[h.way][1])
			_row("Help", _next.bind(1, "who"), Heist.HELP[h.who][0], _next.bind("who"), Heist.HELP[h.who][2])
			_row("Do it", func() -> void: close(); h.go(), "", Callable(), "Dre has a buyer for the diamond, if nobody is looking for it.")
			_row("Not tonight", close)
		"shop":
			_row("Guns", func() -> void: open("guns", "shop"), "", Callable(), "Rubber rounds. Everybody gets up again. House rule.")
			_row("Rounds", func() -> void: open("ammo", "shop"), "", Callable(), "For whatever you already carry.")
			_row("Your car", func() -> void: open("car", "shop"), "", Callable(), "One that is actually yours. More or less.")
			_row("Gadgets", func() -> void: open("toys", "shop"), "", Callable(), "Things that make you harder to catch.")
			_row("That's all", close)
		"toys":
			_sell(["smoke", "Smoke x2", PUFF, "You have %d. When they're after you, throw one down and vanish." % int(game.own.get("smoke", 0))], false)
			for s: Array in GEAR:
				_sell(s, game.own.has(s[0]))
			_row("Back", _back)
		"guns":
			for k: String in Gun.KINDS:
				if Gun.KINDS[k].cost:
					_sell([k, Gun.KINDS[k].name, Gun.KINDS[k].cost, Gun.KINDS[k].say], game.player.gun.spare.has(k))
			_row("Back", _back)
		"ammo":
			for k: String in game.player.gun.spare:
				if Gun.KINDS[k].ammo:
					_sell(["+" + k, "%s x%d" % [Gun.KINDS[k].name, Gun.KINDS[k].box], Gun.KINDS[k].ammo, "You have %d." % game.player.gun.spare[k]], false)
			_row("Back", _back)


## A message he has not answered. They stop waiting at the end of the day.
func _new(m: Dictionary) -> bool:
	return m.status == "pending" and m.id == "%s-%d" % [m.sender, game.life.day()] and game.friends.who.has(m.sender)


## The next way to do it, or the next friend.
func _next(by: int, what: String) -> void:
	var all: Array = (Heist.WAYS if what == "way" else Heist.HELP).keys()
	game.heist.set(what, all[posmod(all.find(game.heist.get(what)) + by, all.size())])
	Sound.play("tick", -12.0, 1.2)
	_list()


## His plan of the place, and the way in that goes with this one, in paint.
func _draw_wall(inn: float) -> void:
	var h := game.heist
	var r := Rect2(size.x - 580.0 + 90.0 * (1.0 - inn), 150, 540, 341)
	draw_set_transform(r.get_center(), 0.015)
	var o := -r.size / 2
	draw_rect(Rect2(o - Vector2(12, 12), r.size + Vector2(24, 24)), Color(0.24, 0.14, 0.08, inn))
	draw_texture_rect(_board, Rect2(o, r.size), false, Color(1, 1, 1, inn))
	var k := r.size.x / 1216.0
	var on := func(x: float, y: float) -> Vector2: return o + Vector2(338.0 + x * 52.0, 702.0 - y * 52.0) * k
	var way: Array = {"quiet": [[0, 0.3], [0, 3.3], [1.1, 5.0], [2.9, 5.6], [2.9, 7.0], [2.3, 8.6]], "loud": [[0, 0.3], [-2.6, 1.6], [-2.7, 5.2], [0, 3.4], [2.7, 1.8], [2.7, 5.4], [-2.6, 5.8], [-2.9, 8.2], [-4.6, 8.5]], "switch": [[0.4, 0.3], [0.9, 2.2], [0.5, 3.4], [-0.6, 3.3], [-0.9, 1.8], [-0.4, 0.3]]}[h.way]
	var line := PackedVector2Array()
	for i in way.size() - 1:
		var a: Array = way[maxi(i - 1, 0)]
		var b: Array = way[mini(i + 2, way.size() - 1)]
		for j in 10:
			line.append(on.call(cubic_interpolate(way[i][0], way[i + 1][0], a[0], b[0], j * 0.1), cubic_interpolate(way[i][1], way[i + 1][1], a[1], b[1], j * 0.1)))
	line.append(on.call(way[-1][0], way[-1][1]))
	var far := clampi(int(_t * 60.0) % (line.size() + 70), 2, line.size())      # it paints itself, again and again
	var tone: Color = Heist.TONES[h.way]
	draw_polyline(line.slice(0, far), Color(0.05, 0.02, 0.08, 0.5 * inn), 11.0, true)
	draw_polyline(line.slice(0, far), Color(tone.lightened(0.15), inn), 7.0, true)
	var nose := (line[far - 1] - line[maxi(far - 4, 0)]).normalized()
	draw_colored_polygon(PackedVector2Array([line[far - 1] + nose * 15.0, line[far - 1] + nose.orthogonal() * 11.0, line[far - 1] - nose.orthogonal() * 11.0]), tone.lightened(0.15))
	var ring: Vector2 = {"kai": Vector2(1117, 380), "jade": Vector2(1055, 138), "dre": Vector2(772, 654), "none": Vector2.INF}[h.who]
	if ring != Vector2.INF:
		for i in 2:
			draw_arc(o + ring * k, (118.0 + i * 5.0) * k, 0.4 + i, 6.4 + i, 40, Color(1.0, 0.86, 0.25, inn), 4.5, true)
	draw_set_transform(Vector2.ZERO)
	var cut: int = Heist.HELP[h.who][1]
	game.hud._text_on(self, Vector2(r.position.x, 552), "The Encore  $1800     Dre's buyer  +$%d%s" % [Heist.BUYER[h.way], "     %s keeps %d%%" % [Heist.HELP[h.who][0], cut] if cut else ""], 25, Hud.GOLD)


func _play(fresh: bool) -> void:
	page = ""
	game.start(fresh)


func _browser_diagnostics() -> String:
	if not OS.has_feature("web"):
		return "Browser diagnostics are available in the web build."
	var raw: Variant = JavaScriptBridge.eval("typeof window.copycatDiagnostics === 'function' ? window.copycatDiagnostics() : '{}'", true)
	if not raw is String:
		return "Browser counters unavailable."
	var data: Variant = JSON.parse_string(raw)
	if not data is Dictionary or data.is_empty():
		return "Browser counters unavailable."
	var parts := PackedStringArray()
	for key: String in ["browserErrors", "rejectedPromises", "graphicsLosses", "touchCancels", "frameStalls"]:
		var n: Variant = data.get(key, 0)
		if n is int or n is float:
			parts.append("%s: %d" % [key, clampi(int(n), 0, 9999)])
	return " | ".join(parts)


func _report_problem(include_diagnostics: bool) -> void:
	var target := "https://github.com/Gabe255/COPYCAT/issues/new"
	var heading := "COPYCAT bug report"
	var description := "What happened?\n\nExpected behavior:\n\nDevice and browser (optional):\n\nBuild version (if known):\n"
	if include_diagnostics:
		description += "\nLocal diagnostics (review before sharing):\n" + game.player.touch.diagnostic_summary() + "\n" + _browser_diagnostics() + "\n"
	var url := target + "?title=" + heading.uri_encode() + "&body=" + description.uri_encode()
	var err := OS.shell_open(url)
	if err != OK:
		DisplayServer.clipboard_set(url)


## Start again from the file, without writing to it first. For when something has gone wrong and there is no way out.
func restore(reload := true) -> void:
	if not Save.exists():
		return
	get_tree().paused = false
	City.go(Save.city())
	City.landed = true
	if reload:
		get_tree().reload_current_scene()


func _quit() -> void:
	Save.store(game)
	get_tree().paused = false
	City.go("westbrook")                                                  # the first screen is always that roof
	get_tree().reload_current_scene()


func _turn(by: int, what: String) -> void:
	var v: Variant = Save.prefs[what]
	if v is bool:
		Save.prefs[what] = not v
	else:
		var low: float = {"look": 0.3, "text": 0.8}.get(what, 0.0)
		var high: float = {"look": 2.5, "text": 1.6}.get(what, 1.0)
		v = snappedf(v + 0.1 * (by if by else 1), 0.1)
		Save.prefs[what] = (low if by == 0 else high) if v > high + 0.01 else maxf(v, low)
	Save.store_prefs()
	game._fit()
	_list()


func _sell(s: Array, got: bool) -> void:
	_row(s[1], _buy.bind(s), "Yours" if got else "$%d" % s[2], Callable(), s[3], got or game.money < s[2])


func _buy(s: Array) -> void:
	game.money -= s[2]
	var id: String = s[0]
	if id.begins_with("+"):
		game.player.gun.give(id.substr(1), Gun.KINDS[id.substr(1)].box)
	elif Gun.KINDS.has(id):
		game.player.gun.give(id, Gun.KINDS[id].box)
	else:
		game.own[id] = true if id != "smoke" else int(game.own.get("smoke", 0)) + 2
	Sound.play("cash", -8.0)
	Save.store(game)
	_list()


## Every button where it was on the first day.
func _as_new() -> void:
	for a: String in Player.KEYS:
		InputMap.erase_action(a)
	Save.prefs.keys = {}
	Player.bind_keys()
	Save.store_prefs()
	_list()


## The next thing he presses is the button he wants.
func _hear(e: InputEvent) -> void:
	if not (e is InputEventKey or e is InputEventJoypadButton) or not e.pressed or e.is_echo():
		return
	get_viewport().set_input_as_handled()
	if not e.is_action_pressed("pause"):
		Player.rebind(_asking, e is InputEventJoypadButton, e.button_index if e is InputEventJoypadButton else e.physical_keycode)
		Save.store_prefs()
	_asking = ""
	_ready_at = Time.get_ticks_msec() + 200
	_list()


func _pick(sure := false) -> void:
	if at < rows.size() and rows[at].get("hold", false) and not sure:
		_holding = 0.001
		_down = true
	elif at < rows.size() and not rows[at].off and rows[at].act.is_valid():
		Sound.play("tick", -10.0)
		rows[at].act.call()
	else:
		Sound.play("empty", -12.0)


func _input(e: InputEvent) -> void:
	if page == "":
		if game.title or game.out_of_play() or get_tree().paused:
			return
		if e.is_action_pressed("pause"):
			get_viewport().set_input_as_handled()
			open("pause")
		elif e.is_action_pressed("map"):
			get_viewport().set_input_as_handled()
			open("map")
		return
	if e is InputEventScreenTouch and not e.pressed or e is InputEventMouseButton and not e.pressed or e.is_action_released("ui_accept"):
		_down = false
	if Time.get_ticks_msec() < _ready_at or e is InputEventJoypadMotion:
		return
	if _asking and not (e is InputEventMouse or e is InputEventScreenTouch):
		_hear(e)
		return
	_asking = _asking if e is InputEventMouseMotion else ""
	var tap := Vector2.INF
	if e is InputEventScreenTouch and e.pressed:
		tap = e.position
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		tap = e.position
	elif e is InputEventMouseMotion and page != "map":
		if not _down:
			for i in mini(_boxes.size(), rows.size()):
				if _boxes[i].has_point(e.position):
					at = i
		return
	if page == "map":
		if e.device == InputEvent.DEVICE_ID_EMULATION:                     # a finger comes twice, once as a mouse
			return
		if tap == Vector2.INF and e.is_action_pressed("ui_accept") and _cursor != Vector2.INF:
			tap = _cursor
		if e is InputEventScreenDrag or e is InputEventMouseMotion and _down:
			_push(-e.relative)
			if e.position.distance_to(_grab) > 16.0:
				_grab = Vector2.INF
		elif e is InputEventScreenTouch and not e.pressed or e is InputEventMouseButton and not e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			if _grab != Vector2.INF and not (e is InputEventScreenTouch and e.canceled):      # a tap, not a push
				get_viewport().set_input_as_handled()
				_point(_grab)
			_grab = Vector2.INF
		elif tap != Vector2.INF and tap.x < size.x - 300.0:                # a place to go
			get_viewport().set_input_as_handled()
			if e is InputEventAction or e.is_action_pressed("ui_accept"):
				_point(tap)
			else:
				_grab = tap
				_down = true
		elif tap != Vector2.INF or e.is_action_pressed("ui_cancel") or e.is_action_pressed("ui_accept") or e.is_action_pressed("map") or e.is_action_pressed("pause"):
			get_viewport().set_input_as_handled()
			_back()
		return
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		get_viewport().set_input_as_handled()
		_move(Vector2i(0, -1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1))
		return
	if tap != Vector2.INF:
		get_viewport().set_input_as_handled()
		if _prev_rows.has_point(tap) or _next_rows.has_point(tap):
			_holding = 0.0
			_down = false
			at = clampi(at + (-_visible_rows if _prev_rows.has_point(tap) else _visible_rows), 0, maxi(0, rows.size() - 1))
			return
		for i in mini(_boxes.size(), rows.size()):
			if _boxes[i].has_point(tap):
				at = i
				if rows[i].step.is_valid() and tap.x < _boxes[i].position.x + _boxes[i].size.x * 0.55 and (rows[i].side.ends_with("%") or page == "car"):
					rows[i].step.call(-1)
				else:
					_pick()
				return
	elif e.is_action_pressed("ui_down", true) or e.is_action_pressed("ui_up", true):
		get_viewport().set_input_as_handled()
		_move(Vector2i(0, 1 if e.is_action_pressed("ui_down", true) else -1))
	elif e.is_action_pressed("ui_left", true) or e.is_action_pressed("ui_right", true):
		get_viewport().set_input_as_handled()
		_move(Vector2i(1 if e.is_action_pressed("ui_right", true) else -1, 0))
	elif e.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		_pick()
	elif e.is_action_pressed("ui_cancel") or e.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		_back()


func _move(by: Vector2i) -> void:
	if by.y and rows:
		_holding = 0.0
		_down = false
		at = posmod(at + by.y, rows.size())
		Sound.play("tick", -18.0, 1.3)
	elif at < rows.size() and rows[at].step.is_valid():
		rows[at].step.call(by.x)


func _stick(dt: float) -> void:
	var v := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
	var way := Vector2i.ZERO
	if v.length() > (0.35 if _pushed else 0.6):
		way = Vector2i(0, int(signf(v.y))) if absf(v.y) >= absf(v.x) else Vector2i(int(signf(v.x)), 0)
	_push_in -= dt
	if way == Vector2i.ZERO:
		_push_in = 0.0
	elif way != _pushed or _push_in <= 0.0:
		_push_in = 0.42 if way != _pushed else 0.13
		if page != "map" and _asking == "" and Time.get_ticks_msec() >= _ready_at:
			_move(way)
	_pushed = way


func _process(dt: float) -> void:
	_t += dt / maxf(Engine.time_scale, 0.01)
	if visible != (page != ""):                 # only when it opens or shuts: a scene may have put the hud away itself
		visible = page != ""
		game.hud.visible = not visible
	if visible:
		_stick(dt / maxf(Engine.time_scale, 0.01))
		if _holding > 0.0:
			_holding = _holding + dt / maxf(Engine.time_scale, 0.01) if _down and at < rows.size() and rows[at].get("hold", false) else 0.0
			if _holding > 0.75:
				_holding = 0.0
				_pick(true)
		if page == "map":
			var v := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
			if v.length() > 0.25:
				var to := (_cursor if _cursor != Vector2.INF else size * 0.5) + v * 620.0 * dt / maxf(Engine.time_scale, 0.01)
				_cursor = to.clamp(Vector2(30, 30), size - Vector2(310, 30))
				_push(to - _cursor)
		else:
			_cursor = Vector2.INF
			_grab = Vector2.INF
			_pan = Vector2.ZERO
		queue_redraw()


func _draw() -> void:
	var h := game.hud
	var w := size.x
	var inn := smoothstep(0.0, 0.22, _t)
	if page == "map":
		_draw_map(w)
		return
	if page == "title" or game.title:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.01, 0.06, 0.28))
		draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(w * 0.62, 0), Vector2(w * 0.34, size.y), Vector2(0, size.y)]), PackedColorArray([Color(0.05, 0.02, 0.09, 0.92), Color(0.05, 0.02, 0.09, 0.0), Color(0.05, 0.02, 0.09, 0.0), Color(0.05, 0.02, 0.09, 0.92)]))
	else:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.03, 0.09, 0.86 * inn))
	var tone: Color = {"shop": Color(0.88, 0.42, 0.08), "guns": Color(0.88, 0.42, 0.08), "ammo": Color(0.88, 0.42, 0.08), "settings": Color(0.10, 0.62, 0.58), "keys": Color(0.10, 0.62, 0.58), "sure": Color(0.80, 0.14, 0.17), "wall": Heist.TONES[game.heist.way]}.get(page, Color(0.44, 0.20, 0.78))
	var top := 96.0
	if page == "title":
		draw_set_transform(Vector2(70 - 60.0 * (1.0 - inn), 150), -0.05)
		draw_texture_rect(Hud.WIDE, Rect2(-60, -92, 660, 176), false, Color(0.50, 0.24, 0.92, inn))
		draw_string(Hud.MARKER, Vector2(0, 40), "COPYCAT", HORIZONTAL_ALIGNMENT_LEFT, -1, 112, Color(1, 1, 1, inn))
		draw_set_transform(Vector2.ZERO)
		h._text_on(self, Vector2(84, 262), "Everybody has a face. Only one is yours.", 30, Color(1, 1, 1, inn))
		top = 330.0
	else:
		if page in ["pause", "settings", "keys"]:
			_draw_controls(w, inn)
		draw_set_transform(Vector2(56, 74), -0.04)
		draw_string(Hud.MARKER, Vector2(0, 0), HEAD.get(page, ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 58, Color(1, 1, 1, inn))
		draw_set_transform(Vector2.ZERO)
		if page in SHOP:
			h._text_on(self, Vector2(60, 116), "You have $%d" % game.money, 28, Hud.GOLD)
			top = 140.0
	if page == "wall":
		_draw_wall(inn)
		top = 150.0
	_boxes.clear()
	_prev_rows = Rect2()
	_next_rows = Rect2()
	if rows.is_empty():
		return
	at = clampi(at, 0, rows.size() - 1)
	var available := maxf(48.0, size.y - top - 100.0)
	_visible_rows = mini(rows.size(), maxi(1, floori(available / 48.0)))
	if at < _first_row:
		_first_row = at
	elif at >= _first_row + _visible_rows:
		_first_row = at - _visible_rows + 1
	_first_row = clampi(_first_row, 0, rows.size() - _visible_rows)
	var step := minf(62.0, available / _visible_rows)
	_boxes.resize(rows.size())
	for i in rows.size():
		_boxes[i] = Rect2()
	if rows.size() > _visible_rows:
		var nav_y := top + step * _visible_rows + 4.0
		if _first_row > 0:
			_prev_rows = Rect2(40, nav_y, 150, 34)
			draw_rect(_prev_rows, tone)
			h._text_on(self, Vector2(50, nav_y + 25), "Previous", 22)
		if _first_row + _visible_rows < rows.size():
			_next_rows = Rect2(490, nav_y, 150, 34)
			draw_rect(_next_rows, tone)
			h._text_on(self, Vector2(505, nav_y + 25), "Next", 22)
		h._text_on(self, Vector2(205, nav_y + 25), "%d–%d of %d" % [_first_row + 1, _first_row + _visible_rows, rows.size()], 22)
	for i in range(_first_row, _first_row + _visible_rows):
		var r := rows[i]
		var on := i == at
		var slide := (1.0 - smoothstep(0.03 * (i - _first_row), 0.03 * (i - _first_row) + 0.2, _t)) * -240.0
		var y := top + step * (i - _first_row + 0.5)
		_boxes[i] = Rect2(40, y - step * 0.5, 600, step)
		var px := int(step * (0.62 if on else 0.54))
		if on:
			draw_set_transform(Vector2(330 + slide, y), -0.02)
			draw_texture_rect(Hud.BRUSH, Rect2(-310, -step * 0.56, 640, step * 1.12), false, tone)
			draw_set_transform(Vector2.ZERO)
		if on and _holding > 0.0:
			draw_rect(Rect2(60, y + step * 0.36, 540.0 * minf(_holding / 0.75, 1.0), 6), Color.WHITE)
		var ink := Color(1, 1, 1, 0.38) if r.off and not on else Color.WHITE
		h._text_on(self, Vector2(64 + slide + (14 if on else 0), y + px * 0.34), r.text, px, ink, Hud.MARKER)
		if r.side:
			var side: String = "<  %s  >" % r.side if on and r.step.is_valid() else r.side
			var wide := Hud.MARKER.get_string_size(side, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
			h._text_on(self, Vector2(620 + slide - wide, y + px * 0.34), side, px, Hud.GOLD if page in SHOP and not r.off else ink, Hud.MARKER)
	if at < rows.size() and rows[at].note:
		h._text_on(self, Vector2(64, size.y - 30), rows[at].note, 27, Color(1, 1, 1, 0.9))


## What every button does, always one press of Pause away.
func _draw_controls(w: float, inn: float) -> void:
	var touch := game.player.touch
	var pad := touch.pad or not Input.get_connected_joypads().is_empty() and not touch.active
	var all: Array = [["Move", "left stick"], ["Look", "right stick"]] if pad else [["Move", "W A S D"], ["Look", "mouse"]]
	if touch.active and not pad:
		all = [["Move", "left thumb"], ["Run", "thumb to the edge of the ring"], ["Shoot", "hold FIRE, he finds them"], ["Look", "drag the right side"], ["Pick a gun", "hold the gun picture"], ["Put it away", "tap the gun picture"], ["Skip a scene", "hold the skip button"], ["Dance", "Phone, then Dance"]]
	else:
		for a: Array in [["run", "Run"], ["jump", "Jump, climb, vault"], ["sneak", "Sneak"], ["act", "Take, talk, get in"], ["copy", "Copy a face"], ["aim", "Aim"], ["fire", "Punch, shoot"], ["swap", "Holster  (hold: all guns)"], ["map", "Map"]]:
			all.append([a[1], Player.called(a[0], pad)])
		all.append(["Skip a scene", "hold %s" % Player.called("jump", pad)])
	var box := Rect2(w - 470.0 + 60.0 * (1.0 - inn), 120, 430, 46 + all.size() * 40.0)
	draw_rect(box, Color(0.10, 0.07, 0.16, 0.85 * inn))
	draw_rect(Rect2(box.position, Vector2(5, box.size.y)), Color(0.22, 0.88, 1.0, inn))
	for i in all.size():
		var y := box.position.y + 48.0 + i * 40.0
		game.hud._text_on(self, Vector2(box.position.x + 24, y), all[i][0], 25, Color(1, 1, 1, 0.85 * inn))
		var px := 25
		game.hud._text_on(self, Vector2(box.end.x - 24 - Hud.MARKER.get_string_size(all[i][1], HORIZONTAL_ALIGNMENT_LEFT, -1, px).x, y), all[i][1], px, Color(Hud.GOLD, inn), Hud.MARKER)


## The big map: how many pixels to the metre, and where the middle of the world comes out. A city too big for the screen opens around him.
func _sheet() -> Transform2D:
	var world: Rect2 = City.at("map")
	var room := size - Vector2(330, 60)
	var s := maxf(minf(room.x / world.size.x, room.y / world.size.y), 2.7)
	var half := (room / s / 2.0).min(world.size / 2.0)
	var me := Vector2(game.player.global_position.x, game.player.global_position.z)
	var mid := (me + _pan).clamp(world.position + half, world.end - half)
	_pan = mid - me
	return Transform2D(0.0, Vector2(s, s), 0.0, Vector2(30, 30) + room / 2.0 - mid * s)


func _push(by: Vector2) -> void:
	_pan += by / _sheet().get_scale().x


## Where that is on the ground, or the sign he meant.
func _point(tap: Vector2) -> void:
	var sheet := _sheet()
	var s := sheet.get_scale().x
	var at_ := sheet.affine_inverse() * tap
	var to := Vector3(at_.x, 0.15, at_.y)
	_said = ""
	for pl: Array in game.street.places():
		if Vector2(pl[0].x, pl[0].z).distance_to(at_) < 26.0 / s and (_said == "" or pl[0].distance_to(Vector3(at_.x, 0.15, at_.y)) < to.distance_to(Vector3(at_.x, 0.15, at_.y))):
			to = pl[0]
			_said = pl[2]
	if game.hud.tip != Vector3.INF and game.hud.tip.distance_to(to) < 30.0 / s:    # the same place again: never mind
		to = Vector3.INF
		_said = ""
	game.hud.tip = to
	Sound.play("tick", -10.0, 1.2)


func _draw_map(w: float) -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.03, 0.09, 0.94))
	var world: Rect2 = City.at("map")
	var sheet := _sheet()
	var s := sheet.get_scale().x
	var o := sheet.origin
	draw_set_transform(o, 0.0, Vector2(s, s))
	draw_rect(world, Color(0.10, 0.09, 0.15))
	for part: Array in [["water", Color(0.07, 0.15, 0.27)], ["sand", Color(0.52, 0.42, 0.34)], ["park", Color(0.16, 0.29, 0.23)], ["paved", Color(0.25, 0.22, 0.31)], ["roads", Color(0.36, 0.33, 0.44)], ["blocks", Color(0.16, 0.13, 0.22)], ["hall", Color(0.40, 0.24, 0.20)], ["pool", Color(0.15, 0.55, 0.62)], ["boat", Color(0.80, 0.78, 0.86)]]:
		for r: Array in Hud.plan.get(part[0], []):
			draw_rect(Rect2(r[0], r[1], r[2], r[3]).intersection(world), part[1])
	if Hud.plan.has("house"):
		var hs: Array = Hud.plan.house
		draw_rect(Rect2(hs[0], -hs[3], hs[2] - hs[0], hs[3] - hs[1]), Color(0.62, 0.40, 0.16))
	draw_rect(City.at("base"), Color(0.12, 0.50, 0.48))
	draw_set_transform(Vector2.ZERO)
	var spot := func(p: Vector3) -> Vector2: return o + Vector2(p.x, p.z) * s
	for l in game.loot:
		if l.there:
			var c: Vector2 = spot.call(l.node.global_position)
			draw_colored_polygon(PackedVector2Array([c + Vector2(0, -7), c + Vector2(7, 0), c + Vector2(0, 7), c + Vector2(-7, 0)]), Hud.GOLD)
	for i in game.side._stars.size():
		if game.side._stars[i].visible and game.friends.met("lex"):
			draw_circle(spot.call(game.side._stars[i].global_position), 5.0, Color(0.78, 0.55, 1.0))
	for id: String in game.friends.who:
		if game.friends.who[id].visible and game.friends.whereabouts(id) != "at Dre's":
			game.hud._text_on(self, spot.call(game.friends.who[id].global_position) + Vector2(-60, -8), game.friends.who[id].face_name, 20, Story.TONES[id].lightened(0.3), Hud.HAND, 120)
	if game.garage._alive():
		var p: Vector2 = spot.call(game.garage.car.global_position)
		draw_rect(Rect2(p - Vector2(7, 4), Vector2(14, 8)), Hud.CYAN)
	for q in game.people:
		if q.law():
			draw_circle(spot.call(q.global_position), 4.5, Hud.RED if q.mood == Person.CHASE else Color(0.35, 0.60, 1.0) if q.cop else Color(0.85, 0.55, 0.25))
	for n: Array in City.at("names") + ([[City.at("airport"), "Airport cab"]] if game.story.step > 6 else []):
		game.hud._text_on(self, spot.call(n[0]) + Vector2(-80, 6), n[1], 21, Color.WHITE, Hud.HAND, 160)
	for pl: Array in game.street.places():
		Hud.badge(self, spot.call(pl[0]), 11.0, pl[1], pl[3])
	if game.hud.tip != Vector3.INF:
		var c: Vector2 = spot.call(game.hud.tip)
		draw_circle(c + Vector2(0, -20), 11.0, Hud.INK)
		draw_colored_polygon(PackedVector2Array([c, c + Vector2(-10, -15), c + Vector2(10, -15)]), Hud.INK)
		draw_circle(c + Vector2(0, -20), 8.0, Hud.GOLD)
		if _said:
			game.hud._text_on(self, c + Vector2(-110, -40), _said, 24, Hud.GOLD, Hud.HAND, 220)
	if game.hud.mark != Vector3.INF:
		var c: Vector2 = spot.call(game.hud.mark)
		var big := 13.0 + 3.0 * sin(_t * 5.0)
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -big), c + Vector2(big, 0), c + Vector2(0, big), c + Vector2(-big, 0)]), Color.WHITE)
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, 4 - big), c + Vector2(big - 4, 0), c + Vector2(0, big - 4), c + Vector2(4 - big, 0)]), game.hud.tone_of_mark)
	var me: Vector2 = spot.call(game.player.global_position)
	var nose := Vector2(0, -16).rotated(-game.player.body.rotation.y + PI)
	draw_circle(me, 15.0, Color(0, 0, 0, 0.5))
	draw_colored_polygon(PackedVector2Array([me + nose, me + nose.rotated(2.5) * 0.8, me - nose * 0.25, me + nose.rotated(-2.5) * 0.8]), Color.WHITE)
	var x := w - 280.0
	draw_string(Hud.MARKER, Vector2(x, 84), City.at("name"), HORIZONTAL_ALIGNMENT_LEFT, -1, 42, Color.WHITE)
	var say := [["$%d" % game.money, Hud.GOLD], ["Stickers %d / %d" % [game.side.found.size(), City.at("stickers").size()], Color(0.78, 0.60, 1.0)], ["Best lap %.1f s" % game.side.best if game.side.best > 0.0 else "Jade's lap: not yet", Color(1.0, 0.45, 0.45)],
		["Dre wants a %s" % Car.KINDS[game.side.wanted()].name if game.side.wanted() else "Dre's list: done", Color(1.0, 0.65, 0.35)]]
	for i in say.size():
		game.hud._text_on(self, Vector2(x, 140 + i * 40), say[i][0], 28, say[i][1])
	var key := [["corner", "Corner shop"], ["gems", "Jeweler"], ["bank", "Bank"], ["arcade", "Arcade"], ["wash", "Laundry"], ["job", "Somebody with work"], ["hoop", "Hoops"], ["cups", "Three cups"], ["race", "Race"]]
	var got := game.street.places().map(func(pl: Array) -> String: return pl[1])
	var y := 440.0
	for k: Array in key:
		if k[0] in got:
			Hud.badge(self, Vector2(x + 12, y - 7), 11.0, k[0])
			game.hud._text_on(self, Vector2(x + 34, y), k[1], 21)
			y += 28.0
	game.hud._text_on(self, Vector2(x, size.y - 24), ("Tap a place, or drag" if world.size.y * s > size.y else "Tap a place to go there") if game.player.touch.active else "Pick a place to go there", 22, Hud.GOLD)
	if _cursor != Vector2.INF:
		draw_arc(_cursor, 15.0, 0.0, TAU, 28, Hud.INK, 7.0, true)
		draw_arc(_cursor, 15.0, 0.0, TAU, 28, Color.WHITE, 3.0, true)
	if game.hud.goal:
		draw_multiline_string(Hud.HAND, Vector2(x, 340), game.hud.goal, HORIZONTAL_ALIGNMENT_LEFT, 250, 27, -1, Color.WHITE)
