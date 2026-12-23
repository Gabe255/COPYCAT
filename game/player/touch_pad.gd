class_name TouchPad extends Control
## Touch controls: a thumb stick wherever the left thumb lands, drag on the right to look, and buttons that press the real actions.

const R := 78.0
const INK := Color(0.07, 0.05, 0.10, 0.58)
const GLOW := Color(0.66, 0.40, 1.0, 0.9)
const FONT := preload("res://assets/fonts/PermanentMarker-Regular.ttf")
## action: where from the bottom right corner, and how big
const BUTTONS := {"jump": [Vector2(100, 112), 52.0], "run": [Vector2(212, 70), 42.0], "sneak": [Vector2(82, 226), 38.0], "act": [Vector2(218, 184), 54.0], "copy": [Vector2(330, 112), 42.0]}

var active := DisplayServer.is_touchscreen_available()
var pad := false                  # the last thing pressed was a controller
var stick := Vector2.ZERO
var labels := {"jump": "JUMP", "run": "RUN", "sneak": "SNEAK", "act": "", "copy": ""}
var faces: Array[Vector2] = []    # where the HUD draws his faces, so they can be tapped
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


func _hit(at: Vector2) -> String:
	for a: String in BUTTONS:
		if labels[a] != "" and at.distance_to(size - BUTTONS[a][0]) < BUTTONS[a][1] + 9.0:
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
		elif e.index == _look_id:
			_look += e.relative
	elif e is InputEventJoypadButton or e is InputEventKey or e is InputEventJoypadMotion and absf(e.axis_value) > 0.4:
		active = false
		pad = e is not InputEventKey


func take_look() -> Vector2:
	var l := _look
	_look = Vector2.ZERO
	return l


func _process(_dt: float) -> void:
	queue_redraw()


func _draw() -> void:
	if not active:
		return
	var home := _home if _move_id >= 0 else Vector2(150.0, size.y - 128.0)
	draw_circle(home, R, INK)
	draw_arc(home, R, 0.0, TAU, 48, GLOW, 2.5, true)
	draw_circle(home + stick * R * 0.72, 30.0, Color(0.95, 0.90, 0.82, 0.85))
	for a: String in BUTTONS:
		if labels[a] == "":
			continue
		var c: Vector2 = size - BUTTONS[a][0]
		var r: float = BUTTONS[a][1]
		var tone: Color = {"act": Color(1.0, 0.76, 0.30), "copy": Color(0.22, 0.88, 1.0)}.get(a, GLOW)
		var on: bool = lit.get(a, false) or a in _down.values()
		draw_circle(c, r, Color(tone, 0.45) if on else INK)
		draw_arc(c, r, 0.0, TAU, 48, tone, 2.5, true)
		if a == "act" and progress > 0.0:
			draw_arc(c, r - 5.0, -PI / 2.0, -PI / 2.0 + TAU * progress, 48, Color.WHITE, 7.0, true)
		var fit := minf(20.0, 24.0 * (r * 1.62) / FONT.get_string_size(labels[a], HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x)
		draw_string(FONT, c + Vector2(-r, fit * 0.36), labels[a], HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, int(fit), Color.WHITE)
