class_name TouchPad extends Control
## Touch controls: a thumb stick wherever the left thumb lands, drag on the right to look, and buttons that press the real actions.

const R := 78.0
const INK := Color(0.07, 0.05, 0.10, 0.58)
const GLOW := Color(0.66, 0.40, 1.0, 0.9)
const FONT := preload("res://assets/fonts/PermanentMarker-Regular.ttf")
## action: where from the bottom right corner, and how big
const FOOT := {"jump": [Vector2(100, 104), 50.0], "run": [Vector2(210, 66), 40.0], "sneak": [Vector2(70, 208), 34.0], "copy": [Vector2(204, 184), 58.0], "act": [Vector2(338, 108), 48.0], "fire": [Vector2(92, 318), 50.0], "aim": [Vector2(206, 300), 34.0], "throw": [Vector2(322, 226), 36.0]}
const WHEEL := {"gas": [Vector2(98, 130), 66.0], "brake": [Vector2(250, 84), 50.0], "drift": [Vector2(236, 206), 42.0], "act": [Vector2(384, 96), 44.0], "horn": [Vector2(86, 268), 34.0]}

const TONES := {"throw": Color(1.0, 0.80, 0.35), "act": Color(1.0, 0.76, 0.30), "fire": Color(1.0, 0.30, 0.34), "gas": Color(0.30, 0.90, 0.55), "brake": Color(1.0, 0.42, 0.36)}

var active := DisplayServer.is_touchscreen_available()
var pad := false                  # the last thing pressed was a controller
var stick := Vector2.ZERO
var driving := false
var labels := {"jump": "JUMP", "run": "RUN", "sneak": "SNEAK", "act": "", "copy": "COPY", "fire": "FIRE", "aim": "AIM", "throw": "", "gas": "GAS", "brake": "BRAKE", "drift": "DRIFT", "horn": "HONK"}
var whose: Texture2D              # the face COPY would give him; null when nobody is in reach
var faces: Array[Vector2] = []    # where the HUD draws his faces, so they can be tapped
var spots := {}                   # other things on the glass he can tap: action -> [where, how big]
var progress := 0.0
var lit := {}
var _down := {}                   # finger -> action it is holding
var _move_id := -1
var _look_id := -1
var _home := Vector2.ZERO
var _look := Vector2.ZERO


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _set_now() -> Dictionary:
	return WHEEL if driving else FOOT


func _hit(at: Vector2) -> String:
	var set_now := _set_now()
	for a: String in set_now:
		if labels[a] != "" and at.distance_to(size - set_now[a][0]) < set_now[a][1] + 9.0:
			return a
	for a: String in spots:
		if at.distance_to(spots[a][0]) < spots[a][1] + 6.0:
			return a
	for i in faces.size():
		if at.distance_to(faces[i]) < 36.0:
			return "face%d" % (i + 1)
	return ""


func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		active = true
		if not e.pressed:
			if e.index == _move_id:
				_move_id = -1
				stick = Vector2.ZERO
			if e.index == _look_id:
				_look_id = -1
			if _down.has(e.index):
				Input.action_release(_down[e.index])
				_down.erase(e.index)
			return
		var a := _hit(e.position)
		if a != "":
			_down[e.index] = a
			Input.action_press(a)
		elif e.position.x < size.x * 0.45 and _move_id < 0:
			_move_id = e.index
			_home = e.position
		elif _look_id < 0:
			_look_id = e.index
	elif e is InputEventScreenDrag:
		if e.index == _move_id:
			stick = ((e.position - _home) / R).limit_length(1.0)
		elif e.index == _look_id or _down.get(e.index, "") in ["fire", "aim", "swap", "throw"]:      # the shooting thumb can still look around
			_look += e.relative
	elif e is InputEventJoypadButton or e is InputEventKey or e is InputEventJoypadMotion and absf(e.axis_value) > 0.4:
		active = false
		pad = e is not InputEventKey


## Every finger off the glass.
func drop() -> void:
	for a: String in _down.values():
		Input.action_release(a)
	_down.clear()
	_move_id = -1
	_look_id = -1
	stick = Vector2.ZERO


func take_look() -> Vector2:
	var l := _look
	_look = Vector2.ZERO
	return l


func _process(_dt: float) -> void:
	queue_redraw()


func _draw() -> void:
	if not active:
		if not driving:
			_draw_copy(size - Vector2(104, 104), 60.0, Player.called("copy", pad))
		return
	var home := _home if _move_id >= 0 else Vector2(150.0, size.y - 128.0)
	draw_circle(home, R, INK)
	draw_arc(home, R, 0.0, TAU, 48, GLOW, 2.5, true)
	draw_circle(home + stick * R * 0.72, 30.0, Color(0.95, 0.90, 0.82, 0.85))
	var set_now := _set_now()
	for a: String in set_now:
		if a == "copy":
			_draw_copy(size - FOOT.copy[0], FOOT.copy[1], "")
			continue
		if labels[a] == "":
			continue
		var c: Vector2 = size - set_now[a][0]
		var r: float = set_now[a][1]
		var tone: Color = TONES.get(a, GLOW)
		var on: bool = lit.get(a, false) or a in _down.values()
		draw_circle(c, r, Color(tone, 0.45) if on else INK)
		draw_arc(c, r, 0.0, TAU, 48, tone, 2.5, true)
		if a == "act" and progress > 0.0:
			draw_arc(c, r - 5.0, -PI / 2.0, -PI / 2.0 + TAU * progress, 48, Color.WHITE, 7.0, true)
		var fit := minf(20.0, 24.0 * (r * 1.62) / FONT.get_string_size(labels[a], HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x)
		draw_string(FONT, c + Vector2(-r, fit * 0.36), labels[a], HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, int(fit), Color.WHITE)


## His one real trick, so it never leaves the screen: dim with nobody in reach, wearing their face when somebody is.
func _draw_copy(c: Vector2, r: float, key: String) -> void:
	var tone := Color(0.22, 0.88, 1.0, 1.0 if whose else 0.40)
	draw_circle(c, r, INK)
	if whose:
		draw_texture_rect(whose, Rect2(c - Vector2(r, r) * 0.94, Vector2(r, r) * 1.88), false)
		var beat := fposmod(Time.get_ticks_msec() * 0.0014, 1.0)
		draw_arc(c, r + 4.0 + beat * 16.0, 0.0, TAU, 48, Color(tone, 1.0 - beat), 3.0, true)
	if Input.is_action_pressed("copy"):
		draw_circle(c, r, Color(tone, 0.45))
	draw_arc(c, r, 0.0, TAU, 48, tone, 5.0 if whose else 2.5, true)
	var at := c + Vector2(-r, r * 0.92 if whose else 9.0)
	draw_string_outline(FONT, at, "COPY", HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, 28, 10, Color(0.04, 0.02, 0.07, tone.a))
	draw_string(FONT, at, "COPY", HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, 28, Color(1, 1, 1, tone.a))
	if key:
		draw_circle(c + Vector2(-r, -r) * 0.72, 17.0, tone)
		draw_string(FONT, c + Vector2(-r, -r) * 0.72 + Vector2(-17, 8), key, HORIZONTAL_ALIGNMENT_CENTER, 34, 22, Color(0.04, 0.02, 0.07))
