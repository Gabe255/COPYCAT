extends SceneTree

var failures := 0

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var pad := TouchPad.new()
	root.add_child(pad)
	pad.set_process(false)
	pad.size = Vector2(1280, 720)
	if not InputMap.has_action("jump"):
		InputMap.add_action("jump")
	var move := InputEventScreenTouch.new()
	move.index = 0
	move.position = Vector2(150, 580)
	move.pressed = true
	pad._input(move)
	var drag := InputEventScreenDrag.new()
	drag.index = 0
	drag.position = Vector2(200, 580)
	drag.relative = Vector2(50, 0)
	pad._input(drag)
	check(pad.stick.x > 0.4, "Movement finger was not registered")
	var button := InputEventScreenTouch.new()
	button.index = 1
	button.position = pad.size - TouchPad.FOOT.jump[0]
	button.pressed = true
	pad._input(button)
	check(Input.is_action_pressed("jump"), "Jump finger was not registered")
	check(pad.stick.x > 0.4, "Button press reset the joystick")
	var second := button.duplicate() as InputEventScreenTouch
	second.index = 2
	pad._input(second)
	button.pressed = false
	pad._input(button)
	check(Input.is_action_pressed("jump"), "First release canceled second finger")
	second.pressed = false
	pad._input(second)
	check(not Input.is_action_pressed("jump"), "Jump stuck after final release")
	check(pad.stick.x > 0.4, "Button release reset joystick")
	move.pressed = false
	pad._input(move)
	check(pad.stick == Vector2.ZERO, "Joystick stuck after release")
	pad.drop()
	check(pad.take_look() == Vector2.ZERO, "Camera delta stuck after reset")
	pad.queue_free()
	print("Touch regression failures: ", failures)
	quit(1 if failures else 0)
