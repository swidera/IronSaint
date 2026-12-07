class_name InputSetup
## Registers the prototype's controls at start-up (keyboard + mouse + gamepad), so project.godot stays simple.

static func ensure() -> void:
	_key("move_forward", [KEY_W, KEY_UP])
	_key("move_back", [KEY_S, KEY_DOWN])
	_key("move_left", [KEY_A, KEY_LEFT])
	_key("move_right", [KEY_D, KEY_RIGHT])
	_key("sprint", [KEY_SHIFT])
	_key("jump", [KEY_SPACE])
	_key("dodge", [KEY_CTRL, KEY_ALT])
	_key("lock_on", [KEY_TAB])
	_key("toggle_mouse", [KEY_ESCAPE])
	_key("restart", [KEY_F5])
	_mouse("attack", MOUSE_BUTTON_LEFT)
	_mouse("block", MOUSE_BUTTON_RIGHT)
	_key("heavy", [KEY_F])
	_pad_button("jump", JOY_BUTTON_A)
	_pad_button("dodge", JOY_BUTTON_B)
	_pad_button("attack", JOY_BUTTON_X)
	_pad_button("heavy", JOY_BUTTON_Y)
	_pad_button("sprint", JOY_BUTTON_LEFT_STICK)
	_pad_button("block", JOY_BUTTON_LEFT_SHOULDER)
	_pad_axis("move_left", JOY_AXIS_LEFT_X, -1.0)
	_pad_axis("move_right", JOY_AXIS_LEFT_X, 1.0)
	_pad_axis("move_forward", JOY_AXIS_LEFT_Y, -1.0)
	_pad_axis("move_back", JOY_AXIS_LEFT_Y, 1.0)


static func _add(action: String) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action, 0.2)


static func _key(action: String, keys: Array) -> void:
	_add(action)
	for k in keys:
		var e := InputEventKey.new()
		e.physical_keycode = k
		InputMap.action_add_event(action, e)


static func _mouse(action: String, button: MouseButton) -> void:
	_add(action)
	var e := InputEventMouseButton.new()
	e.button_index = button
	InputMap.action_add_event(action, e)


static func _pad_button(action: String, button: JoyButton) -> void:
	_add(action)
	var e := InputEventJoypadButton.new()
	e.button_index = button
	InputMap.action_add_event(action, e)


static func _pad_axis(action: String, axis: JoyAxis, value: float) -> void:
	_add(action)
	var e := InputEventJoypadMotion.new()
	e.axis = axis
	e.axis_value = value
	InputMap.action_add_event(action, e)
