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
	# Use separate finger IDs, including a second touch near the middle.
	var look := InputEventScreenTouch.new()
	look.index = 7
	look.position = Vector2(530, 360)
	look.pressed = true
	pad._input(look)
	var look_drag := InputEventScreenDrag.new()
	look_drag.index = 7
	look_drag.position = Vector2(590, 380)
	look_drag.relative = Vector2.ZERO
	pad._input(look_drag)
	check(pad.take_look().is_equal_approx(Vector2(60, 20)), "Camera drag was lost during movement")
	check(pad.stick.x > 0.4, "Camera drag reset movement")
	drag.position = Vector2(210, 580)
	pad._input(drag)
	check(pad.take_look() == Vector2.ZERO, "Joystick drag leaked into camera")
	look.pressed = false
	pad._input(look)
	check(pad.stick.x > 0.4, "Camera release canceled joystick")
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
	pad.stick = Vector2(0.5, 0)
	pad._sample_diagnostics(0.0)
	check(pad.stick == Vector2.ZERO, "Orphan joystick was not reset")
	check(pad.diagnostic_events.orphan_stick == 1, "Orphan joystick was not counted")
	move.pressed = true
	pad._input(move)
	pad._input(move)
	check(pad.diagnostic_events.duplicate_touch == 1, "Duplicate touch was not counted")
	move.canceled = true
	move.pressed = false
	pad._input(move)
	check(pad._move_id == -1, "Canceled touch retained ownership")
	check(pad.diagnostic_events.touch_cancel == 1, "Canceled touch not counted")
	pad.drop()
	check(pad.take_look() == Vector2.ZERO, "Camera delta stuck after reset")
	# Camera-first order must also allow a joystick to join.
	look.position = Vector2(850, 300)
	look.pressed = true
	pad._input(look)
	move.canceled = false
	move.pressed = true
	pad._input(move)
	pad._input(drag)
	look_drag.position = Vector2(870, 310)
	pad._input(look_drag)
	check(pad.stick.x > 0.4, "Camera-first order blocked joystick")
	check(pad.take_look().is_equal_approx(Vector2(20, 10)), "Camera-first drag was lost")
	move.pressed = false
	pad._input(move)
	look_drag.position = Vector2(890, 320)
	pad._input(look_drag)
	check(pad.take_look().is_equal_approx(Vector2(20, 10)), "Joystick release canceled camera")
	pad.drop()
	check(pad.joystick_display_origin().is_equal_approx(Vector2(150.0, pad.size.y - 128.0)), "Idle joystick missing its resting origin")
	# A fresh touch chooses its own origin, and a long drag moves the base.
	move.position = Vector2(285, 440)
	move.pressed = true
	pad._input(move)
	check(pad._home.is_equal_approx(move.position), "Floating joystick did not spawn at touch")
	check(pad.joystick_display_origin().is_equal_approx(move.position), "Visible joystick did not follow touch origin")
	drag.position = move.position + Vector2(3, 0)
	pad._input(drag)
	check(pad.stick == Vector2.ZERO, "Joystick dead zone did not suppress jitter")
	drag.position = move.position + Vector2(220, 0)
	pad._input(drag)
	check(pad._home.x > move.position.x + 80, "Joystick base did not follow long drag")
	check(is_equal_approx(pad.stick.length(), 1.0), "Floating joystick lost full travel")
	drag.position = pad._home
	pad._input(drag)
	check(pad.stick == Vector2.ZERO, "Returning to floating origin did not stop movement")
	move.pressed = false
	pad._input(move)
	check(pad._move_id == -1 and pad.stick == Vector2.ZERO, "Floating joystick did not release")
	check(pad.joystick_display_origin().is_equal_approx(Vector2(150.0, pad.size.y - 128.0)), "Joystick did not return to resting origin")
	move.position = Vector2(90, 300)
	move.pressed = true
	pad._input(move)
	check(pad._home.is_equal_approx(move.position), "New touch reused the old origin")
	pad.drop()
	move.pressed = true
	pad._input(move)
	drag.position = move.position + Vector2(220, 0)
	pad._input(drag)
	pad.observe_run_state(true, true)
	pad.observe_run_state(false, true)
	pad.observe_run_state(false, true)
	check(pad.diagnostic_events.run_state_drop == 1, "Run-state interruption not counted once")
	pad.observe_run_state(true, true)
	pad.observe_run_state(false, false)
	check(pad.diagnostic_events.run_state_drop == 1, "Excluded state counted as interruption")
	pad._sample_diagnostics(0.0)
	pad.stick = Vector2.ZERO
	pad._sample_diagnostics(0.0)
	check(pad.diagnostic_events.movement_drop == 1, "Abrupt joystick drop not counted")
	button.pressed = true
	pad._input(button)
	Input.action_release("jump")
	pad._sample_diagnostics(0.0)
	pad._sample_diagnostics(0.0)
	check(pad.diagnostic_events.button_mismatch == 1, "Held action mismatch not counted once")
	pad.drop()
	var opened := []
	pad.menu_requested.connect(func(page: String) -> void: opened.append(page))
	pad.spots["phone"] = [Vector2(324, 48), 26.0]
	var phone_touch := InputEventScreenTouch.new()
	phone_touch.index = 9
	phone_touch.position = Vector2(324, 48)
	phone_touch.pressed = true
	pad._input(phone_touch)
	check(opened == ["phone"], "Phone shortcut did not emit menu request")
	check(pad._move_id == -1 and pad._look_id == -1, "Phone shortcut claimed a gameplay finger")
	pad.drop()
	# an iPad numbers fingers as it likes: huge, or below zero
	for id: int in [-1431655765, -1, 2147483647, -2147483648]:
		var thumb := InputEventScreenTouch.new()
		thumb.index = id
		thumb.position = Vector2(150, 580)
		thumb.pressed = true
		pad._input(thumb)
		var push := InputEventScreenDrag.new()
		push.index = id
		push.position = Vector2(150, 400)
		pad._input(push)
		pad._sample_diagnostics(0.0)
		check(pad.stick.length() > 0.9 and pad.rush, "Finger %d cannot run" % id)
		var turn := InputEventScreenTouch.new()
		turn.index = id + 1 if id < 0 else id - 1
		turn.position = Vector2(900, 300)
		turn.pressed = true
		pad._input(turn)
		var sweep := InputEventScreenDrag.new()
		sweep.index = turn.index
		sweep.position = Vector2(950, 300)
		pad._input(sweep)
		check(pad.take_look().x > 40.0 and pad.stick.length() > 0.9, "Finger %d cannot run and look" % id)
		for up: InputEventScreenTouch in [turn, thumb]:
			up.pressed = false
			pad._input(up)
		pad._sample_diagnostics(0.0)
		check(pad.stick == Vector2.ZERO and pad._move_id == -1 and pad._look_id == -1, "Finger %d was not let go" % id)
	pad.queue_free()
	print("Touch regression failures: ", failures)
	quit(1 if failures else 0)
