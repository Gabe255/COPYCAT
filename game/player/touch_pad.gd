class_name TouchPad extends Control
## Touch controls: a thumb stick wherever the left thumb lands, drag on the right to look, and buttons that press the real actions.

signal menu_requested(page: String)

const R := 78.0
const DEAD_ZONE := 0.08
const INK := Color(0.07, 0.05, 0.10, 0.58)
const GLOW := Color(0.66, 0.40, 1.0, 0.9)
const FONT := preload("res://assets/fonts/PermanentMarker-Regular.ttf")
## action: where from the bottom right corner, and how big. The thumb rests on FIRE; everything else is one roll away from it.
const FOOT := {"fire": [Vector2(130, 172), 58.0], "jump": [Vector2(66, 62), 46.0], "sneak": [Vector2(174, 54), 38.0], "copy": [Vector2(264, 118), 52.0], "act": [Vector2(236, 238), 50.0], "aim": [Vector2(60, 280), 42.0],
	"throw": [Vector2(146, 302), 36.0]}
const WHEEL := {"gas": [Vector2(92, 128), 62.0], "brake": [Vector2(226, 84), 50.0], "drift": [Vector2(212, 206), 40.0], "act": [Vector2(344, 98), 44.0], "horn": [Vector2(86, 262), 34.0]}
const TONES := {"act": Color(1.0, 0.76, 0.30), "throw": Color(1.0, 0.80, 0.35)}

var active := DisplayServer.is_touchscreen_available()
var pad := false                  # the last thing pressed was a controller
var stick := Vector2.ZERO
var driving := false
var labels := {"jump": "JUMP", "sneak": "SNEAK", "act": "", "copy": "COPY", "fire": "PUNCH", "aim": "AIM", "throw": "", "gas": "GAS", "brake": "BRAKE", "drift": "DRIFT", "horn": "HORN"}
var whose: Texture2D              # the face COPY would give him; null when nobody is in reach
var other := false                # he is somebody else: with nobody in reach the same button gives him himself back
var rush := false                 # the stick is pushed right past its ring
var taps := 0                     # fingers put down so far, for whoever is counting
var faces: Array[Vector2] = []    # where the HUD draws his faces, so they can be tapped
var spots := {}                   # other things on the glass he can tap: action -> [where, how big]
var progress := 0.0
var lit := {}
var _seen := 0
var _down := {}                   # finger -> action it is holding
var _was := {}                    # finger on a button -> where it was: it can still look round
const FINGER := 0x7fffffff         # an iPad may number a finger below zero, and in here that means nobody
var _move_id := -1
var _look_id := -1
var _home := Vector2.ZERO
var _thumb := -1                  # the finger that was steering when a scene or a menu took the controls away. It may still be there
var _thumb_home := Vector2.ZERO
var _look := Vector2.ZERO
var _look_at := Vector2.ZERO
var diagnostic_events := {"duplicate_touch": 0, "orphan_stick": 0, "slow_samples": 0, "touch_cancel": 0, "unowned_drag": 0, "movement_drop": 0, "run_state_drop": 0, "button_mismatch": 0}
var _previous_stick_strength := 0.0
var _previous_move_id := -1
var _previous_run := false
var _run_sample_valid := false
var _button_mismatch_active := false
var _unowned_drag_active := false
var _diagnostic_clock := 0.0
var _low_fps_streak := 0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _set_now() -> Dictionary:
	return WHEEL if driving else FOOT


func _hit(at: Vector2) -> String:
	var set_now := _set_now()
	var best := ""                                                  # a thumb that lands between two buttons means the nearer one
	var least := 22.0
	for a: String in set_now:
		var off: float = at.distance_to(size - set_now[a][0]) - set_now[a][1]
		if labels[a] != "" and off < least:
			least = off
			best = a
	if best:
		return best
	for a: String in spots:
		if at.distance_to(spots[a][0]) < spots[a][1] + 6.0:
			return a
	for i in faces.size():
		if at.distance_to(faces[i]) < 36.0:
			return "face%d" % (i + 1)
	return ""


func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		var event := make_input_local(e) as InputEventScreenTouch
		event.index &= FINGER
		if not event.pressed or event.canceled:
			if event.canceled and (event.index == _move_id or event.index == _look_id or _down.has(event.index)):
				_count_anomaly("touch_cancel")
			_release_finger(event.index)
			return
		if _thumb == event.index:
			_thumb = -1
		if not is_visible_in_tree() or get_tree().paused:
			if event.position.x < size.x * 0.5 and _thumb < 0:          # getting ready before the picture comes back
				_thumb = event.index
				_thumb_home = event.position
			return
		var woke := pad                                             # with a controller the little map sits where the thumb goes
		active = true
		pad = false
		if event.index == _move_id or event.index == _look_id or _down.has(event.index):
			diagnostic_events.duplicate_touch += 1
			return
		taps += 1
		_unowned_drag_active = false
		var a := "" if woke else _hit(event.position)
		if a in ["pause", "map", "phone"]:
			menu_requested.emit(a)
			return
		if a != "":
			var held := a in _down.values()
			_down[event.index] = a
			_was[event.index] = event.position
			if not held:
				Input.action_press(a)
		elif event.position.x < size.x * (0.5 if _move_id < 0 else 0.33):      # with a thumb already there: a browser may never say the last one was lifted
			_move_id = event.index
			_home = event.position
			stick = Vector2.ZERO
			rush = false
			queue_redraw()
		else:
			# A second free finger can look even near the middle of the screen. The newest one wins: the last may have gone without a word.
			_look_id = event.index
			_look_at = event.position
	elif e is InputEventScreenDrag:
		if not is_visible_in_tree() or get_tree().paused:
			return
		var event := make_input_local(e) as InputEventScreenDrag
		event.index &= FINGER
		if event.index == _thumb and _move_id < 0 and not _down.has(event.index) and event.index != _look_id:      # it never left the glass: carry on
			_move_id = _thumb
			_home = _thumb_home
			_thumb = -1
		if event.index == _move_id:
			_move_thumb(event.position)
		elif _look_id < 0 and not _down.has(event.index) and event.position.x > size.x * 0.33:      # held through a scene or a menu: carry on looking
			_look_id = event.index
			_look_at = event.position
		elif event.index == _look_id:
			# Absolute local positions stay independent of other moving fingers.
			_look += event.position - _look_at
			_look_at = event.position
		elif _was.has(event.index) and not driving:
			_look += event.position - _was[event.index]
			_was[event.index] = event.position
		elif not _down.has(event.index) and not _unowned_drag_active:
			_count_anomaly("unowned_drag")
			_unowned_drag_active = true
	elif _move_id < 0 and _look_id < 0 and _down.is_empty():
		if e is InputEventJoypadButton and e.pressed or e is InputEventKey and e.pressed and not e.echo or e is InputEventJoypadMotion and absf(e.axis_value) > 0.4:
			active = false
			pad = e is not InputEventKey


## Floating origin follows the thumb after its comfortable travel is exceeded.
func _move_thumb(at: Vector2) -> void:
	var delta := at - _home
	var distance := delta.length()
	var reach := R if driving else R * 1.2
	if distance > reach:
		_home = at - delta.normalized() * reach
		delta = at - _home
	var by := delta / R
	rush = not driving and by.length() > (0.75 if rush else 1.0)
	var strength := clampf((by.length() - DEAD_ZONE) / (1.0 - DEAD_ZONE), 0.0, 1.0)
	stick = by.normalized() * strength
	queue_redraw()


func _release_finger(index: int) -> void:
	if index == _thumb:
		_thumb = -1
	if index == _move_id:
		_move_id = -1
		stick = Vector2.ZERO
		rush = false
		queue_redraw()
	if index == _look_id:
		_look_id = -1
		_look_at = Vector2.ZERO
	if _down.has(index):
		var action: String = _down[index]
		_down.erase(index)
		_was.erase(index)
		if action not in _down.values():
			Input.action_release(action)


## Every finger off the glass.
func drop() -> void:
	_previous_move_id = -1
	_previous_stick_strength = 0.0
	_run_sample_valid = false
	_button_mismatch_active = false
	_unowned_drag_active = false
	for index: int in _down.keys():
		_release_finger(index)
	if _move_id >= 0:
		_thumb = _move_id
		_thumb_home = _home
	_move_id = -1
	_look_id = -1
	stick = Vector2.ZERO
	rush = false
	_look = Vector2.ZERO
	_look_at = Vector2.ZERO


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_WM_WINDOW_FOCUS_OUT or what == NOTIFICATION_PAUSED:
		drop()
	elif what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree():
		drop()


func take_look() -> Vector2:
	var l := _look
	_look = Vector2.ZERO
	return l


## Only drawn again when something on it changed: every shape costs a slow phone a little each time.
func _count_anomaly(kind: String) -> void:
	diagnostic_events[kind] = mini(9999, int(diagnostic_events.get(kind, 0)) + 1)


## Compare consecutive samples only; an intentional release is not an anomaly.
func observe_run_state(running: bool, eligible: bool) -> void:
	var valid := eligible and _move_id >= 0 and stick.length() >= 0.9
	if valid and _run_sample_valid and _previous_run and not running:
		_count_anomaly("run_state_drop")
	_previous_run = running
	_run_sample_valid = valid


func diagnostic_summary() -> String:
	var parts := PackedStringArray()
	for key: String in diagnostic_events:
		parts.append("%s: %d" % [key, diagnostic_events[key]])
	return " | ".join(parts)

func _sample_diagnostics(dt: float) -> void:
	var strength := stick.length()
	if _move_id >= 0 and _move_id == _previous_move_id and _previous_stick_strength >= 0.9 and strength <= 0.05:
		_count_anomaly("movement_drop")
	_previous_move_id = _move_id
	_previous_stick_strength = strength
	var mismatch := false
	for action: String in _down.values():
		if InputMap.has_action(action) and not Input.is_action_pressed(action):
			mismatch = true
	if mismatch and not _button_mismatch_active:
		_count_anomaly("button_mismatch")
	_button_mismatch_active = mismatch
	if _move_id < 0 and (stick != Vector2.ZERO or rush):
		diagnostic_events.orphan_stick += 1
		stick = Vector2.ZERO
		rush = false
	_diagnostic_clock += dt
	if _diagnostic_clock >= 1.0:
		_diagnostic_clock = 0.0
		if Engine.get_frames_per_second() < 24:
			_low_fps_streak += 1
			if _low_fps_streak == 3:
				diagnostic_events.slow_samples += 1
		else:
			_low_fps_streak = 0


func _process(_dt: float) -> void:
	_sample_diagnostics(_dt)
	var now := [active, pad, driving, rush, other, whose, size, faces.size(), snappedf(progress, 0.02), stick.snappedf(0.02), _move_id >= 0, _home, Input.is_action_pressed("copy"), labels.hash(), lit.hash(), _down.values().hash(), Time.get_ticks_msec() / 40 if whose else 0].hash()
	if now != _seen:
		_seen = now
		queue_redraw()


func joystick_display_origin() -> Vector2:
	return _home if _move_id >= 0 else Vector2(150.0, size.y - 128.0)


func _draw() -> void:
	if not active:
		if not driving:
			_draw_copy(size - Vector2(104, 104), 60.0, Player.called("copy", pad))
		return
	var home := joystick_display_origin()
	var held := _move_id >= 0
	draw_circle(home, R, Color(INK, 0.42 if held else 0.30))
	draw_arc(home, R, 0.0, TAU, 48, Color(1, 1, 1, 0.65 if held else 0.46), 2.0, true)
	if rush and held:
		for k in 2:
			_chevron(home + stick * (R + 22.0 + k * 13.0), stick.angle(), 13.0, Color(1, 1, 1, 0.95 - 0.35 * k))
	draw_circle(home + stick * R * 0.72 if held else home, 31.0, Color(1, 1, 1, 0.85 if held else 0.60))
	var set_now := _set_now()
	for a: String in set_now:
		if a == "copy":
			_draw_copy(size - FOOT.copy[0], FOOT.copy[1], "")
			continue
		if labels[a] == "":
			continue
		var c: Vector2 = size - set_now[a][0]
		var r: float = set_now[a][1]
		var on: bool = lit.get(a, false) or a in _down.values()
		var tone: Color = TONES.get(a, Color.WHITE)
		draw_circle(c, r, Color(1, 1, 1, 0.42) if on else INK)
		draw_arc(c, r, 0.0, TAU, 48, Color(tone, 1.0 if on or a in TONES else 0.50), 3.0 if a in TONES else 2.0, true)
		if a == "act" and progress > 0.0:
			draw_arc(c, r - 5.0, -PI / 2.0, -PI / 2.0 + TAU * progress, 48, Color.WHITE, 7.0, true)
		var drawn := _icon(a, c - Vector2(0, r * 0.14), r * 0.46)
		var px := minf(20.0 if not drawn else r * 0.30, 24.0 * (r * 1.62) / FONT.get_string_size(labels[a], HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x)
		draw_string(FONT, c + Vector2(-r, px * 0.36 if not drawn else r * 0.68), labels[a], HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, int(px), Color.WHITE)


func _chevron(c: Vector2, way: float, r: float, tone: Color) -> void:
	draw_polyline(PackedVector2Array([c + Vector2(-0.45, -0.8).rotated(way) * r, c + Vector2(0.45, 0).rotated(way) * r, c + Vector2(-0.45, 0.8).rotated(way) * r]), tone, r * 0.34, true)


## A picture for the button, so nobody has to read. False when there is none and the word has to do.
func _icon(a: String, c: Vector2, r: float) -> bool:
	var w := Color.WHITE
	match a:
		"fire":
			if labels.fire == "PUNCH":                                        # a fist, coming at you
				draw_circle(c + Vector2(0, 0.10) * r, r * 0.86, w)
				for i in 4:
					draw_circle(c + Vector2(-0.63 + i * 0.42, -0.62) * r, r * 0.27, w)
					if i:
						draw_line(c + Vector2(-0.84 + i * 0.42, -0.72) * r, c + Vector2(-0.84 + i * 0.42, -0.10) * r, Color(INK, 0.9), r * 0.10, true)
				draw_line(c + Vector2(-0.55, 0.12) * r, c + Vector2(0.45, 0.12) * r, Color(INK, 0.9), r * 0.13, true)
			else:                                                             # a round
				var t := Transform2D(-0.7, c)
				draw_colored_polygon(t * PackedVector2Array([Vector2(-0.85, -0.36) * r, Vector2(0.25, -0.36) * r, Vector2(0.65, -0.24) * r, Vector2(0.98, 0) * r, Vector2(0.65, 0.24) * r, Vector2(0.25, 0.36) * r, Vector2(-0.85, 0.36) * r]), w)
				draw_line(t * (Vector2(0.12, -0.36) * r), t * (Vector2(0.12, 0.36) * r), Color(INK, 0.9), r * 0.13, true)
				draw_line(t * (Vector2(-0.98, -0.42) * r), t * (Vector2(-0.98, 0.42) * r), w, r * 0.16, true)
		"aim":
			draw_arc(c, r * 0.72, 0.0, TAU, 32, w, r * 0.17, true)
			draw_circle(c, r * 0.14, w)
			for i in 4:
				var d := Vector2.from_angle(i * PI / 2.0)
				draw_line(c + d * r * 0.50, c + d * r * 1.05, w, r * 0.17, true)
		"jump", "gas":
			for k in 2:
				_chevron(c + Vector2(0, (0.42 - k * 0.80) * r), -PI / 2.0, r * 0.95, w)
		"sneak":
			for k in 2:
				_chevron(c + Vector2(0, (0.40 - k * 0.80) * r), PI / 2.0, r * 0.95, w)
		"brake":
			draw_rect(Rect2(c - Vector2(0.62, 0.62) * r, Vector2(1.24, 1.24) * r), w)
		"drift":
			draw_arc(c, r * 0.80, 0.0, TAU, 32, w, r * 0.17, true)
			draw_string(FONT, c + Vector2(-r, r * 0.40), "P", HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, int(r * 1.15), w)
		"throw" when labels.throw == "SMOKE":
			for k: Array in [[-0.36, 0.14, 0.40], [0.34, 0.16, 0.38], [0.0, -0.20, 0.50]]:
				draw_circle(c + Vector2(k[0], k[1]) * r, k[2] * r, Color(0.78, 0.70, 0.95))
		"throw":
			draw_circle(c, r * 0.80, Color(1.0, 0.80, 0.35))
			draw_arc(c, r * 0.56, 0.0, TAU, 32, Color(0.50, 0.32, 0.05), r * 0.12, true)
		_:
			return false
	return true


## His one real trick, so it never leaves the screen: dim with nobody in reach, wearing their face when somebody is.
func _draw_copy(c: Vector2, r: float, key: String) -> void:
	var tone := Color(0.22, 0.88, 1.0, 1.0 if whose or other else 0.40)
	var word := "COPY" if whose or not other else "BE YOU"
	draw_circle(c, r, INK)
	if whose:
		draw_texture_rect(whose, Rect2(c - Vector2(r, r) * 0.94, Vector2(r, r) * 1.88), false)
		var beat := fposmod(Time.get_ticks_msec() * 0.0014, 1.0)
		draw_arc(c, r + 4.0 + beat * 16.0, 0.0, TAU, 48, Color(tone, 1.0 - beat), 3.0, true)
	if Input.is_action_pressed("copy"):
		draw_circle(c, r, Color(tone, 0.45))
	draw_arc(c, r, 0.0, TAU, 48, tone, 5.0 if whose else 2.5, true)
	var at := c + Vector2(-r, r * 0.92 if whose else 9.0)
	draw_string_outline(FONT, at, word, HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, 28 if word == "COPY" else 22, 10, Color(0.04, 0.02, 0.07, tone.a))
	draw_string(FONT, at, word, HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, 28 if word == "COPY" else 22, Color(1, 1, 1, tone.a))
	if key:
		draw_circle(c + Vector2(-r, -r) * 0.72, 17.0, tone)
		draw_string(FONT, c + Vector2(-r, -r) * 0.72 + Vector2(-17, 8), key, HORIZONTAL_ALIGNMENT_CENTER, 34, 22, Color(0.04, 0.02, 0.07))
