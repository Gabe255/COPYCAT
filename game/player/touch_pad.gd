class_name TouchPad extends Control
## Touch controls: thumb stick appears under the left thumb, drag on the right looks around, two buttons.

const R := 78.0
var active := DisplayServer.is_touchscreen_available()
var stick := Vector2.ZERO
var _move_id := -1
var _look_id := -1
var _home := Vector2.ZERO
var _look := Vector2.ZERO
var _run := false
var _jump := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _button(i: int) -> Vector2:
	return size - ([Vector2(110, 120), Vector2(225, 80)][i] as Vector2)


func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		active = true
		if not e.pressed:
			if e.index == _move_id:
				_move_id = -1
				stick = Vector2.ZERO
			if e.index == _look_id:
				_look_id = -1
		elif e.position.distance_to(_button(0)) < 62.0:
			_jump = true
		elif e.position.distance_to(_button(1)) < 50.0:
			_run = true
		elif e.position.x < size.x * 0.45 and _move_id < 0:
			_move_id = e.index
			_home = e.position
		elif _look_id < 0:
			_look_id = e.index
		queue_redraw()
	elif e is InputEventScreenDrag:
		if e.index == _move_id:
			stick = ((e.position - _home) / R).limit_length(1.0)
		elif e.index == _look_id:
			_look += e.relative
		queue_redraw()
	elif e is InputEventJoypadButton or e is InputEventKey:
		active = false
		queue_redraw()


func take_look() -> Vector2:
	var l := _look
	_look = Vector2.ZERO
	return l


func take_run() -> bool:
	var r := _run
	_run = false
	return r


func take_jump() -> bool:
	var j := _jump
	_jump = false
	return j


func _draw() -> void:
	if not active:
		return
	var ink := Color(0.10, 0.05, 0.16, 0.42)
	var glow := Color(0.72, 0.45, 1.0, 0.85)
	var home := _home if _move_id >= 0 else Vector2(150.0, size.y - 140.0)
	draw_circle(home, R, ink)
	draw_arc(home, R, 0.0, TAU, 48, glow, 2.5, true)
	draw_circle(home + stick * R * 0.72, 30.0, Color(0.95, 0.90, 0.82, 0.85))
	for i in 2:
		var c := _button(i)
		var r: float = [54.0, 42.0][i]
		draw_circle(c, r, ink)
		draw_arc(c, r, 0.0, TAU, 48, glow, 2.5, true)
		var t: String = ["JUMP", "RUN"][i]
		var f := ThemeDB.fallback_font
		draw_string(f, c + Vector2(-r, 7.0), t, HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, 19, Color(0.95, 0.90, 0.82))
